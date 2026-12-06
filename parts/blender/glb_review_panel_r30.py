"""R30 opt-in read-only GLB focus navigation; no IO, geometry or peer execution."""
import re

import bpy

SIDES = ("reference", "candidate")
REASONS = ("sampled_surface_difference", "tentative_boundary_count_mismatch",
           "unpaired_boundary_observation")
ROW_FIELDS = {"side", "part_id", "triangle_count", "medium", "high",
              "boundary_edges", "reasons", "tentative_peer"}
ACTIONS = ("PREVIOUS", "NEXT", "SELECT")


def _digest(value):
    return type(value) is str and re.fullmatch("[0-9a-f]{64}", value) is not None


def _part(value):
    return (type(value) is str and re.fullmatch("part_[0-9]{3}", value) is not None
            and 1 <= int(value[5:]) <= 64)


def normalize_projection(projection, digest):
    """Validate the narrow in-memory display envelope, not measurement authenticity."""
    if (not _digest(digest) or type(projection) is not dict
            or set(projection) != {"status", "baseline_review_sha256", "rows"}
            or projection["baseline_review_sha256"] != digest
            or projection["status"] not in ("ready", "empty")
            or type(projection["rows"]) is not list or len(projection["rows"]) > 128
            or bool(projection["rows"]) != (projection["status"] == "ready")):
        raise ValueError("r30_projection_unavailable")
    seen = set()
    totals = dict.fromkeys(SIDES, 0)
    rows = []
    for row in projection["rows"]:
        if type(row) is not dict or set(row) != ROW_FIELDS:
            raise ValueError("r30_row_fields")
        side, part = row["side"], row["part_id"]
        if type(side) is not str or side not in SIDES or not _part(part) or (side, part) in seen:
            raise ValueError("r30_row_identity")
        seen.add((side, part))
        triangle, medium, high, boundary = (row[k] for k in ("triangle_count", "medium", "high", "boundary_edges"))
        if (any(type(v) is not int or v < 0 for v in (triangle, medium, high, boundary))
                or not 1 <= triangle <= 512 or medium + high > triangle or boundary > 3 * triangle):
            raise ValueError("r30_row_counts")
        totals[side] += triangle
        if totals[side] > 512:
            raise ValueError("r30_triangle_budget")
        reasons, peer = row["reasons"], row["tentative_peer"]
        if (type(reasons) is not list or not 1 <= len(reasons) <= len(REASONS)
                or any(type(v) is not str or v not in REASONS for v in reasons)
                or len(set(reasons)) != len(reasons) or (peer is not None and not _part(peer))):
            raise ValueError("r30_row_reasons")
        # Preserve validated upstream order; do not recompute focus ranking.
        rows.append(dict(side=side, part_id=part, triangle_count=triangle, medium=medium,
                         high=high, boundary_edges=boundary, reasons=tuple(reasons), tentative_peer=peer))
    return tuple(rows)


class LocalNavigation:
    """Ephemeral one-scene UI state; never writes RNA, selection or geometry."""
    def __init__(self):
        self.generation = 0
        self.reset()

    def reset(self):
        self.generation += 1
        self.scene_key = None
        self.run_id = None
        self.digest = None
        self.status = "unavailable"
        self.rows = ()
        self.cursor = None
        self.selected = dict.fromkeys(SIDES)

    def publish(self, scene_key, run_id, digest, projection):
        # Every explicit publish is a new snapshot; invalidate prior controls
        # even if the same digest or run ID is reused.
        self.reset()
        if (type(scene_key) is not int or scene_key <= 0 or type(run_id) is not str
                or re.fullmatch("[0-9a-f]{32}", run_id) is None):
            return False
        try:
            rows = normalize_projection(projection, digest)
        except (TypeError, ValueError, KeyError, OverflowError):
            return False
        self.scene_key, self.run_id, self.digest = scene_key, run_id, digest
        self.rows = rows
        self.status = "ready" if rows else "empty"
        return True

    def view(self, scene_key):
        valid = self.scene_key == scene_key and self.status in ("ready", "empty")
        rows = self.rows if valid else ()
        cursor = self.cursor if valid else None
        row = rows[cursor] if cursor is not None else None
        return dict(status=self.status if valid else "unavailable",
                    run_id=self.run_id if valid else None,
                    baseline_review_sha256=self.digest if valid else None,
                    generation=self.generation, cursor=cursor, count=len(rows),
                    current=None if row is None else dict(row, reasons=list(row["reasons"])),
                    selected=dict(self.selected) if valid else dict.fromkeys(SIDES),
                    can_previous=cursor is not None and cursor > 0,
                    can_next=bool(rows) and (cursor is None or cursor < len(rows)-1),
                    can_select=row is not None)

    def act(self, scene_key, generation, action):
        if type(generation) is not int or generation != self.generation or action not in ACTIONS:
            return False
        v = self.view(scene_key)
        if action == "PREVIOUS" and v["can_previous"]:
            self.cursor -= 1
        elif action == "NEXT" and v["can_next"]:
            self.cursor = 0 if self.cursor is None else self.cursor + 1
        elif action == "SELECT" and v["can_select"]:
            row = v["current"]
            self.selected[row["side"]] = row["part_id"]
        else:
            return False
        return True


_STATE = LocalNavigation()
OWNED = False


def publish_review(context, *, run_id, baseline_review_sha256, projection):
    """Trusted A supplies an already validated same-run, anonymous projection.

    Pass None for missing/invalid data or call clear_review on invalidation.
    No report loading, file path, browser launch or geometry mutation.
    """
    if not OWNED:
        raise RuntimeError("r30_registration_required")
    return _STATE.publish(context.scene.as_pointer(), run_id, baseline_review_sha256, projection)


def clear_review():
    _STATE.reset()


def current_view(context):
    return _STATE.view(context.scene.as_pointer())


class CBDK_OT_glb_review_navigation_r30(bpy.types.Operator):
    bl_idname = "cbdk.glb_review_navigation_r30"
    bl_label = "GLB 観測差分ナビゲーション"
    action: bpy.props.EnumProperty(items=[(x, x, "") for x in ACTIONS], options={"SKIP_SAVE"})
    generation: bpy.props.IntProperty(min=0, options={"HIDDEN", "SKIP_SAVE"})

    def execute(self, context):
        if not OWNED or not _STATE.act(context.scene.as_pointer(), self.generation, self.action):
            return {"CANCELLED"}
        if context.area:
            context.area.tag_redraw()
        return {"FINISHED"}


def draw_panel(layout, context):
    view = current_view(context)
    layout.label(text="固定GLB — 観測差分（確認専用）")
    layout.label(text="匿名部品・左右別 / 同一性や修復の証明ではない")
    if view["status"] == "unavailable":
        layout.label(text="unavailable / レビュー未取得・無効", icon="ERROR")
        return
    if view["status"] == "empty":
        layout.label(text="観測差分なし（形状一致の証明ではない）")
        layout.label(text="0 / 0")
        return
    position = 0 if view["cursor"] is None else view["cursor"] + 1
    layout.label(text=f'{position} / {view["count"]}')
    row = view["current"]
    if row is None:
        layout.label(text="未選択")
    else:
        layout.label(text=f'{row["side"]} / {row["part_id"]}')
        layout.label(text=f'中: {row["medium"]} / 高: {row["high"]} / 三角形: {row["triangle_count"]}')
        layout.label(text=f'境界辺: {row["boundary_edges"]}')
        for reason in row["reasons"]:
            layout.label(text=reason)
        if row["tentative_peer"] is not None:
            layout.label(text=f'暫定peer: {row["tentative_peer"]}（同一性未確定）')
    for side in SIDES:
        layout.label(text=f'{side} 選択: {view["selected"][side] or "なし"}')
    for action, key, label in (("PREVIOUS", "can_previous", "前"),
                               ("NEXT", "can_next", "次"),
                               ("SELECT", "can_select", "この側の観測部品を選択")):
        control = layout.row()
        control.enabled = view[key]
        control.operator_context = "EXEC_DEFAULT"
        op = control.operator(CBDK_OT_glb_review_navigation_r30.bl_idname, text=label)
        op.action, op.generation = action, view["generation"]
    layout.label(text="自動peer選択・修復・採用なし")


class CBDK_PT_glb_review_panel_r30(bpy.types.Panel):
    bl_idname = "CBDK_PT_glb_review_panel_r30"
    bl_label = "CBDK GLB 差分確認"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "CBDK"

    def draw(self, context):
        draw_panel(self.layout, context)


CLASSES = (CBDK_OT_glb_review_navigation_r30, CBDK_PT_glb_review_panel_r30)


def register():
    global OWNED
    if OWNED or any(cls.is_registered or hasattr(bpy.types, cls.__name__) for cls in CLASSES):
        raise RuntimeError("r30_duplicate_or_foreign_registration")
    done = []
    try:
        for cls in CLASSES:
            bpy.utils.register_class(cls)
            done.append(cls)
    except Exception:
        for cls in reversed(done):
            bpy.utils.unregister_class(cls)
        raise
    _STATE.reset()
    OWNED = True


def unregister():
    global OWNED
    if not OWNED or any(not cls.is_registered for cls in CLASSES):
        raise RuntimeError("r30_registration_not_owned")
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
    _STATE.reset()
    OWNED = False
