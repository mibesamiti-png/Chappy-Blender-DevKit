"""R30 native evidence: independently observe panel state and draw output.

A normalized navigation step comprises a native PREVIOUS/NEXT callback
and, if it succeeds, a separate explicit SELECT callback. No auto-selection
is introduced in the product. Background scene/viewport invariants are not
GUI proof. Only fixed temporary reports are accepted by the caller.
"""
from __future__ import annotations

import hashlib
import json
import re

import bpy
from parts.blender import glb_review_panel_r30 as panel
from parts.blender import joint_preview as prior
from parts.blender import joint_panel_r29 as r29
from scripts.blender_glb_review_panel_r30_smoke import capture_draw
from cbdk.glb_diff_viewer import TEMPLATE, MARKER

SIDES = ("reference", "candidate")
FIELDS = ("side", "part_id", "triangle_count", "medium", "high",
          "boundary_edges", "reasons", "tentative_peer")


def payload(html):
    left, right = TEMPLATE.read_text(encoding="utf-8").split(MARKER)
    text = html.decode("utf-8")
    assert text.startswith(left) and text.endswith(right)
    return json.loads(text[len(left):len(text)-len(right)])


def inventory(data):
    matches = data["part_suggestions"]["reference_parts"]
    forward = {row["reference_part_id"]: row["candidate_part_ids"][0]
               for row in matches if row["status"] == "suggested"}
    reverse = {v:k for k,v in forward.items()}
    assert len(reverse) == len(forward)
    result = {}
    for side in SIDES:
        peers = forward if side == "reference" else reverse
        parts = data[side]["parts"]
        edges = data["boundary_observations"][side]
        assert len(parts) == len(edges)
        result[side] = []
        for row, edge in zip(parts, edges):
            assert row["part_id"] == edge["part_id"]
            result[side].append({
                **{k: row[k] for k in ("part_id", "triangle_count", "medium", "high")},
                "boundary_edges": edge["boundary_edges"],
                "tentative_peer": peers.get(row["part_id"]),
            })
    return result


def viewport(ctx):
    result = []
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    region = space.region_3d
                    result.append((screen.as_pointer(), area.as_pointer(), space.as_pointer(),
                                   None if region is None else (
                                       tuple(region.view_rotation), tuple(region.view_location),
                                       region.view_distance, region.view_perspective),
                                   space.overlay.show_overlays, space.overlay.show_floor,
                                   space.overlay.show_axis_x, space.overlay.show_axis_y))
    return result


def capture_evidence(ctx, bound, original_viewer, visual, fixture, pair, source_before):
    digest = bound["baseline_review_sha256"]
    version = ".".join(map(str, bpy.app.version))
    original_data = payload(original_viewer)
    actual_data = payload(bound["viewer"])
    rows = [{**{k:r[k] for k in FIELDS}, "baseline_review_sha256":digest}
            for r in actual_data["navigation"]["rows"]]
    assert actual_data["navigation"]["baseline_review_sha256"] == digest
    source_now = lambda: {side:hashlib.sha256(path.read_bytes()).hexdigest()
                          for side,path in pair.items()}
    assert source_now() == source_before
    # The parent reducer gets a second channel from actual Panel.draw text.
    # No rows or transitions are copied into that channel from current_view.
    seen_draw = {}
    def from_view():
        v = panel.current_view(ctx)
        row = v["current"]
        return dict(status=v["status"], cursor=v["cursor"], count=v["count"],
                    current=None if row is None else {**row, "baseline_review_sha256":v["baseline_review_sha256"]},
                    previous_enabled=v["can_previous"], next_enabled=v["can_next"],
                    selection=v["selected"])

    def from_draw():
        trace = capture_draw(ctx)
        labels = [x["text"] for x in trace if x["kind"] == "label"]
        position = next((re.fullmatch(r"(\d+) / (\d+)", x) for x in labels
                         if re.fullmatch(r"(\d+) / (\d+)", x)), None)
        ops = {x["action"]:x["enabled"] for x in trace if x["kind"] == "operator"}
        if position is None:
            assert any("unavailable" in x for x in labels)
            return dict(status="unavailable", cursor=None, count=0, current=None,
                        previous_enabled=False, next_enabled=False, selection=dict.fromkeys(SIDES))
        pos, count = map(int, position.groups())
        cursor = pos-1 if pos else None
        selection = dict.fromkeys(SIDES)
        for side in SIDES:
            prefix = side+" 選択: "
            found = [x[len(prefix):] for x in labels if x.startswith(prefix)]
            if count:
                assert len(found)==1
                selection[side] = None if found[0]=="なし" else found[0]
        row = None
        if cursor is not None:
            ident = next(re.fullmatch(r"(reference|candidate) / (part_\d{3})", x)
                         for x in labels if re.fullmatch(r"(reference|candidate) / (part_\d{3})", x))
            numbers = next(re.fullmatch(r"中: (\d+) / 高: (\d+) / 三角形: (\d+)", x)
                           for x in labels if x.startswith("中: "))
            edge = next(int(x.split(": ")[1]) for x in labels if x.startswith("境界辺: "))
            peers = [re.match(r"暫定peer: (part_\d{3})", x).group(1)
                     for x in labels if x.startswith("暫定peer: ")]
            medium, high, triangles = map(int, numbers.groups())
            row = dict(side=ident.group(1), part_id=ident.group(2), medium=medium,
                       high=high, triangle_count=triangles, boundary_edges=edge,
                       reasons=[x for x in labels if x in panel.REASONS],
                       tentative_peer=peers[0] if peers else None,
                       baseline_review_sha256=digest)
            if cursor in seen_draw:
                assert seen_draw[cursor] == row
            seen_draw[cursor] = row
        return dict(status="ready" if count else "empty", cursor=cursor, count=count,
                    current=row, previous_enabled=ops.get("PREVIOUS",False),
                    next_enabled=ops.get("NEXT",False), selection=selection)

    scene_before = prior.scene_signature(ctx)
    viewport_before = viewport(ctx)
    registration = lambda: tuple(c.is_registered for c in (*prior.CLASSES,r29.CBDK_PT_joint_panel_r29))
    existing_before = registration()
    own_prior, own_r29 = not prior.OWNED, not r29.OWNED
    if own_prior:
        prior.register()
    if own_r29:
        r29.register(lambda **kw: None)
    protected = registration()
    assert all(protected)
    steps, draw_steps = [], []
    panel.register()
    registered = all(c.is_registered for c in panel.CLASSES)
    try:
        assert panel.publish_review(ctx,run_id=bound["run_id"],
                                    baseline_review_sha256=digest,projection=bound["panel"])
        def act(action):
            v = panel.current_view(ctx)
            return bpy.ops.cbdk.glb_review_navigation_r30(action=action,generation=v["generation"])
        for action in ["PREVIOUS"]+["NEXT"]*(len(rows)+1)+["PREVIOUS"]*max(1,len(rows)):
            before, draw_before = from_view(), from_draw()
            assert before == draw_before
            enabled = before["next_enabled"] if action=="NEXT" else before["previous_enabled"]
            if enabled:
                assert act(action)=={"FINISHED"}
                # Navigation itself must not select a peer or any part.
                assert panel.current_view(ctx)["selected"]==before["selection"]
                assert act("SELECT")=={"FINISHED"}
            else:
                # Disabled UI control is an observed no-op.
                assert not (draw_before["next_enabled"] if action=="NEXT" else draw_before["previous_enabled"])
            after, draw_after = from_view(), from_draw()
            assert after == draw_after
            steps.append(dict(action=action,before=before,after=after))
            draw_steps.append(dict(action=action,before=draw_before,after=draw_after))
            assert prior.scene_signature(ctx)==scene_before
            assert viewport(ctx)==viewport_before and registration()==protected
    finally:
        panel.unregister()
        unregistered = not any(c.is_registered for c in panel.CLASSES)
        preserved = registration()==protected
        if own_r29:
            r29.unregister()
        if own_prior:
            prior.unregister()
    assert registration()==existing_before and preserved
    scene_after = prior.scene_signature(ctx)
    assert scene_before==scene_after and viewport(ctx)==viewport_before
    assert source_now()==source_before
    assert set(seen_draw)==set(range(len(rows)))
    # Native background only. No browser/network operation is performed by
    # this local callback path; runtime failures abort before evidence output.
    common = dict(run_id=bound["run_id"], fixture=fixture, mode="native",
                  blender_version=version, baseline_review_sha256=digest, fresh=True,
                  local_only=visual["viewer_local_only"], method="native_panel_draw_operator_callback",
                  network_requests=0, runtime_errors=0, registered=registered,
                  unregistered=unregistered, existing_registration_unchanged=preserved,
                  camera_preserved=viewport(ctx)==viewport_before,
                  overlays_preserved=viewport(ctx)==viewport_before,
                  source_before=source_before, source_after=source_now(),
                  scene_before=scene_before, scene_after=scene_after)
    record = dict(**common, rows=rows, inventory=inventory(actual_data), steps=steps)
    measured = dict(**common, rows=[seen_draw[i] for i in range(len(rows))],
                    inventory=inventory(original_data), steps=draw_steps)
    return dict(record=record, measured=measured, version=version, scene_sha=scene_before)
