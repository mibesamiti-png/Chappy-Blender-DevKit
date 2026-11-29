"""R30 native fixed-stub panel draw/operator smoke; no GUI click or GLB measurement."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace as NS

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import bpy
from parts.blender import glb_review_panel_r30 as panel
from parts.blender import joint_preview as prior
from parts.blender import joint_panel_r29 as r29

DIGEST = "a" * 64
RUN_ID = "1" * 32


def fixed_projection():
    def row(side, part, high, peer):
        return dict(side=side, part_id=part, triangle_count=12, medium=1, high=high,
                    boundary_edges=0, reasons=["sampled_surface_difference"], tentative_peer=peer)
    return dict(status="ready", baseline_review_sha256=DIGEST,
                rows=[row("candidate", "part_002", 5, "part_001"),
                      row("reference", "part_001", 4, "part_002"),
                      row("reference", "part_002", 1, None)])


class Layout:
    def __init__(self, log=None):
        self.log = [] if log is None else log
        self.enabled = True
        self.operator_context = "EXEC_DEFAULT"

    def label(self, **kw):
        self.log.append(dict(kind="label", **kw))

    def row(self):
        return Layout(self.log)

    def operator(self, op_id, **kw):
        entry = NS(kind="operator", op_id=op_id, enabled=self.enabled, invocation=self.operator_context, **kw)
        self.log.append(entry)
        return entry


def capture_draw(context):
    layout = Layout()
    panel.CBDK_PT_glb_review_panel_r30.draw(NS(layout=layout), context)
    return [vars(x) if isinstance(x, NS) else x for x in layout.log]


def run_stub_smoke(output):
    if not bpy.app.background or panel.OWNED:
        raise AssertionError("r30 fresh background smoke required")
    ctx = bpy.context
    origin = prior.scene_signature(ctx)
    records = []
    def record(case, status, cursor, selected, enabled):
        v = panel.current_view(ctx)
        trace = capture_draw(ctx)
        ops = [x for x in trace if x["kind"] == "operator"]
        assert v["status"] == status and v["cursor"] == cursor and v["selected"] == selected, v
        assert [x["action"] for x in ops if x["enabled"]] == enabled, trace
        assert all(x["op_id"] == "cbdk.glb_review_navigation_r30" and x["invocation"] == "EXEC_DEFAULT"
                   and x["generation"] == v["generation"] for x in ops)
        assert prior.scene_signature(ctx) == origin
        records.append(dict(case=case, view=v, draw=trace))
    def op(action, generation=None):
        g = panel.current_view(ctx)["generation"] if generation is None else generation
        return bpy.ops.cbdk.glb_review_navigation_r30(action=action, generation=g)
    blank = dict(reference=None, candidate=None)
    # Existing R29 and foreign class must be preserved, not registered by R30.
    class CBDK_PT_r30_foreign_control(bpy.types.Panel):
        bl_label = "R30 foreign control"
        bl_space_type = "VIEW_3D"
        bl_region_type = "UI"
        def draw(self, context):
            self.layout.label(text="foreign")
    own_prior = not prior.OWNED
    own_r29 = not r29.OWNED
    if own_prior:
        prior.register()
    if own_r29:
        r29.register(lambda **kw: None)
    bpy.utils.register_class(CBDK_PT_r30_foreign_control)
    try:
        panel.register()
        try:
            try:
                panel.register()
                raise AssertionError("duplicate accepted")
            except RuntimeError as e:
                assert str(e) == "r30_duplicate_or_foreign_registration"
            assert all(c.is_registered for c in panel.CLASSES)
            record("missing", "unavailable", None, blank, [])
            assert op("NEXT") == {"CANCELLED"}
            data = fixed_projection()
            assert panel.publish_review(ctx, run_id=RUN_ID, baseline_review_sha256=DIGEST, projection=data)
            record("initial", "ready", None, blank, ["NEXT"])
            assert op("PREVIOUS") == {"CANCELLED"} and op("SELECT") == {"CANCELLED"}
            assert op("NEXT") == {"FINISHED"}
            record("first", "ready", 0, blank, ["NEXT", "SELECT"])
            assert op("SELECT") == {"FINISHED"}
            cand = dict(reference=None, candidate="part_002")
            record("select_candidate", "ready", 0, cand, ["NEXT", "SELECT"])
            assert op("NEXT") == {"FINISHED"}
            record("second", "ready", 1, cand, ["PREVIOUS", "NEXT", "SELECT"])
            assert op("SELECT") == {"FINISHED"}
            both = dict(reference="part_001", candidate="part_002")
            record("select_reference", "ready", 1, both, ["PREVIOUS", "NEXT", "SELECT"])
            assert op("NEXT") == {"FINISHED"}
            record("last", "ready", 2, both, ["PREVIOUS", "SELECT"])
            assert op("NEXT") == {"CANCELLED"}
            assert op("SELECT") == {"FINISHED"}
            last = dict(reference="part_002", candidate="part_002")
            record("same_numeric_id_separate_sides", "ready", 2, last, ["PREVIOUS", "SELECT"])
            assert op("PREVIOUS") == {"FINISHED"}
            record("previous", "ready", 1, last, ["PREVIOUS", "NEXT", "SELECT"])
            stale = panel.current_view(ctx)["generation"]
            assert panel.publish_review(ctx, run_id="2"*32, baseline_review_sha256=DIGEST, projection=data)
            assert op("SELECT", stale) == {"CANCELLED"} and op("NEXT", stale) == {"CANCELLED"}
            record("replaced_reset", "ready", None, blank, ["NEXT"])
            assert not panel.publish_review(ctx, run_id=RUN_ID, baseline_review_sha256="b"*64, projection=data)
            record("digest_mismatch", "unavailable", None, blank, [])
            assert op("NEXT") == {"CANCELLED"}
            assert panel.publish_review(ctx, run_id=RUN_ID, baseline_review_sha256=DIGEST,
                                        projection=dict(status="empty", baseline_review_sha256=DIGEST, rows=[]))
            record("empty", "empty", None, blank, [])
            assert op("NEXT") == {"CANCELLED"}
            panel.clear_review()
            record("cleared", "unavailable", None, blank, [])
        finally:
            panel.unregister()
        assert all(not c.is_registered for c in panel.CLASSES)
        assert r29.CBDK_PT_joint_panel_r29.is_registered and CBDK_PT_r30_foreign_control.is_registered
        assert all(c.is_registered for c in prior.CLASSES)
        try:
            panel.unregister()
            raise AssertionError("unowned unregister accepted")
        except RuntimeError as e:
            assert str(e) == "r30_registration_not_owned"
    finally:
        bpy.utils.unregister_class(CBDK_PT_r30_foreign_control)
        if own_r29:
            r29.unregister()
        if own_prior:
            prior.unregister()
    assert prior.scene_signature(ctx) == origin
    result = dict(blender_version=".".join(map(str, bpy.app.version)), projection_origin="fixed_stub",
                  draw_mode="panel_draw_layout_recorder", operator_mode="native_direct",
                  records=records, registration_verified=True, duplicate_registration_refused=True,
                  unregister_verified=True, prior_r29_preserved=True, foreign_preserved=True,
                  scene_unchanged=True, gui_clicks=False, actual_glb_report=False,
                  undo_verified=False, automatic_peer=False, repair=False, approval=False)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("CBDK_R30_GLB_REVIEW_PANEL_STUB_PASS " + json.dumps(result, ensure_ascii=True, sort_keys=True), flush=True)
    return result


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--")+1:]
    if args != ["reports/ci/glb_review_panel_r30_stub.json"]:
        raise SystemExit("fixed R30 output only")
    run_stub_smoke(ROOT / args[0])
