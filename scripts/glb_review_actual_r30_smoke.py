"""Bounded R30 integration smoke: fresh native GLB launcher -> B -> C.

Only existing authored fixed fixtures; temporary geometry never uploaded.
This proves native draw recorder/direct operator callbacks, not GUI clicks.
D independent evidence reduction and Chromium input are separate gates.
"""
from __future__ import annotations

import hashlib
import os
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import uuid

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from cbdk.glb_review_binding_r30 import bind_fixed_review
from cbdk.glb_synthetic_conditions import aggregate_review_digest

ORDERS = {"shifted": [("candidate", "part_002"), ("reference", "part_002")],
          "control": []}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sources(root, fixture):
    return {"reference": root / "multipart_reference.glb",
            "candidate": root / ("multipart_candidate.glb" if fixture == "shifted"
                                 else "multipart_control.glb")}


def hashes(paths):
    return {side: sha(path) for side, path in paths.items()}


def run(blender, script, args):
    subprocess.run([blender, "--background", "--factory-startup",
                    "--disable-autoexec", "--python-exit-code", "7",
                    "--python", str(script), "--", *map(str, args)],
                   cwd=ROOT, check=True)


def launcher(blender):
    with tempfile.TemporaryDirectory(prefix="cbdk_r30_fixed_") as tmp:
        root = Path(tmp)
        run(blender, ROOT / "scripts/blender_make_glb_diff_parts_fixture.py", [root])
        shutil.copyfile(root / "multipart_reference.glb", root / "multipart_control.glb")
        for fixture in ORDERS:
            pair = sources(root, fixture)
            before = hashes(pair)
            out = root / fixture
            assert not out.exists()
            run_id = uuid.uuid4().hex
            subprocess.run([sys.executable, "-m", "cbdk", "glb-diff-visualize",
                            str(pair["reference"]), str(pair["candidate"]),
                            "--blender", blender, "--output", str(out),
                            "--timeout", "180"], cwd=ROOT, check=True)
            assert hashes(pair) == before
            # Capture from the successful trusted launcher return, before
            # publishing anything to either UI.
            visual = json.loads((out / "review.json").read_text(encoding="utf-8"))
            digest = aggregate_review_digest(visual)
            viewer_sha = sha(out / "compare_viewer.html")
            run(blender, Path(__file__).resolve(),
                ["native", root, fixture, run_id, digest, viewer_sha,
                 before["reference"], before["candidate"]])
            assert hashes(pair) == before
            from cbdk.glb_review_evidence_r30 import reduce_navigation_evidence
            evidence = json.loads((out / "r30_native_evidence.json").read_text(encoding="utf-8"))
            assert evidence["record"]["source_after"] == hashes(pair)
            summary = reduce_navigation_evidence(
                evidence["record"], run_id=run_id, fixture=fixture, mode="native",
                blender_version=evidence["version"], visual=visual,
                expected_review_sha256=digest, expected_sources=before,
                scene_sha=evidence["scene_sha"], measured=evidence["measured"])
            assert summary["status"] == "verified_native_navigation", summary
            print("CBDK_R30_D_NATIVE_PASS", fixture, json.dumps(summary, sort_keys=True), flush=True)
            if os.environ.get("CBDK_R30_NATIVE_BROWSER") == "1":
                from scripts.glb_review_browser_evidence_r30 import verify_browser
                original=(out/"compare_viewer.html").read_bytes()
                bound=bind_fixed_review(visual,original,run_id=run_id,
                    retained_review_digest=digest,retained_viewer_sha256=viewer_sha,
                    sources_before=before,sources_after=hashes(pair))
                target=out/"r30_navigation.html"
                with target.open("xb") as handle:
                    handle.write(bound["viewer"])
                verify_browser(target,fixture,visual,bound,original,before,lambda:hashes(pair))
                print("CBDK_R30_NATIVE_GLB_BROWSER_PASS",fixture,flush=True)



def native(root, fixture, run_id, digest, viewer_sha, ref_sha, cand_sha):
    import bpy
    from parts.blender import glb_review_panel_r30 as panel
    from parts.blender import joint_preview as prior
    from scripts.blender_glb_review_panel_r30_smoke import capture_draw

    assert bpy.app.background and fixture in ORDERS
    pair = sources(root, fixture)
    before = {"reference": ref_sha, "candidate": cand_sha}
    out = root / fixture
    visual = json.loads((out / "review.json").read_text(encoding="utf-8"))
    viewer = (out / "compare_viewer.html").read_bytes()
    bound = bind_fixed_review(visual, viewer, run_id=run_id,
                              retained_review_digest=digest,
                              retained_viewer_sha256=viewer_sha,
                              sources_before=before, sources_after=hashes(pair))
    rows = bound["panel"]["rows"]
    expected = ORDERS[fixture]
    assert [(r["side"], r["part_id"]) for r in rows] == expected
    assert all(r["triangle_count"] == r["high"] == 1 and r["medium"] == 0
               and r["boundary_edges"] == 3 for r in rows)
    # Negative retained hash: must not create a replacement binding.
    try:
        bind_fixed_review(visual, viewer, run_id=run_id,
                          retained_review_digest=digest,
                          retained_viewer_sha256="0" * 64,
                          sources_before=before, sources_after=hashes(pair))
    except ValueError:
        pass
    else:
        raise AssertionError("changed retained viewer accepted")
    ctx = bpy.context
    scene = prior.scene_signature(ctx)
    panel.register()
    try:
        assert panel.publish_review(ctx, run_id=run_id,
                                    baseline_review_sha256=digest,
                                    projection=bound["panel"])
        def view():
            return panel.current_view(ctx)
        def act(action, generation=None):
            return bpy.ops.cbdk.glb_review_navigation_r30(
                action=action, generation=view()["generation"] if generation is None
                else generation)
        def check(cursor, selected):
            v = view()
            assert v["cursor"] == cursor and v["selected"] == selected
            assert v["count"] == len(expected)
            assert v["status"] == ("ready" if expected else "empty")
            assert v["baseline_review_sha256"] == digest
            assert v["current"] == (None if cursor is None else rows[cursor])
            trace = capture_draw(ctx)
            actual = [x["action"] for x in trace
                      if x["kind"] == "operator" and x["enabled"]]
            wanted = [a for a,k in (("PREVIOUS","can_previous"),
                                     ("NEXT","can_next"),("SELECT","can_select"))
                      if v[k]]
            assert actual == wanted
            assert prior.scene_signature(ctx) == scene
        selected = {"reference": None, "candidate": None}
        check(None, selected)
        assert act("PREVIOUS") == {"CANCELLED"}
        assert act("SELECT") == {"CANCELLED"}
        for i,(side,part) in enumerate(expected):
            assert act("NEXT") == {"FINISHED"}
            check(i, selected)
            assert act("SELECT") == {"FINISHED"}
            selected[side] = part
            check(i, selected)
        assert act("NEXT") == {"CANCELLED"}
        for i in range(len(expected)-2, -1, -1):
            assert act("PREVIOUS") == {"FINISHED"}
            check(i, selected)
        assert act("PREVIOUS") == {"CANCELLED"}
        generation = view()["generation"]
        assert panel.publish_review(ctx, run_id=uuid.uuid4().hex,
                                    baseline_review_sha256=digest,
                                    projection=bound["panel"])
        assert act("NEXT", generation) == {"CANCELLED"}
        check(None, {"reference": None, "candidate": None})
        panel.clear_review()
        assert view()["status"] == "unavailable"
        assert act("NEXT") == {"CANCELLED"}
    finally:
        panel.unregister()
    assert not any(c.is_registered for c in panel.CLASSES)
    assert prior.scene_signature(ctx) == scene
    assert hashes(pair) == before
    assert sha(out / "compare_viewer.html") == viewer_sha
    from scripts.glb_review_native_evidence_r30 import capture_evidence
    evidence = capture_evidence(ctx, bound, viewer, visual, fixture, pair, before)
    with (out / "r30_native_evidence.json").open("x", encoding="utf-8") as handle:
        json.dump(evidence, handle, allow_nan=False)
    print("CBDK_R30_ACTUAL_PANEL_PASS", fixture, json.dumps({
        "blender_version": ".".join(map(str, bpy.app.version)),
        "baseline_review_sha256": digest, "observed_order": expected,
        "actual_report": True, "source_unchanged": True, "scene_unchanged": True,
        "gui_clicks": False, "independent_reducer_verified": False
    }, sort_keys=True), flush=True)


if __name__ == "__main__":
    if "--" in sys.argv:
        args = sys.argv[sys.argv.index("--")+1:]
        assert len(args) == 8 and args[0] == "native"
        native(Path(args[1]), *args[2:])
    else:
        assert len(sys.argv) == 2
        launcher(sys.argv[1])
