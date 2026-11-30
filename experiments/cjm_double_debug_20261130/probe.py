"""CJM v0.4.2 standalone double-joint reproduction; synthetic fixtures only."""
import hashlib
import json
from pathlib import Path
import sys
import subprocess
import tempfile
import time
import traceback
import zipfile

import bpy

PIN = "91700f02210e03940eee38f1939f6a7d9778ed9406f902e9359f73bf5f4a88c1"

def mesh_digest(obj):
    m = obj.data
    data = [[list(v.co) for v in m.vertices], [list(p.vertices) for p in m.polygons]]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()

def main():
    archive, case, destination, *offset_args = sys.argv[sys.argv.index("--")+1:]
    offsets = tuple(map(float, offset_args)) if offset_args else None
    assert offsets is None or (case == "DOUBLE_CENTRAL" and len(offsets) == 2)
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    report = {"case": case, "blender": bpy.app.version_string, "status": "failed", "stage": "preflight"}
    started = time.monotonic()
    registered = False
    addon = None
    try:
        assert bpy.app.background and case in {"DOUBLE", "DOUBLE_CENTRAL"}
        report["archive_sha256"] = hashlib.sha256(Path(archive).read_bytes()).hexdigest()
        assert report["archive_sha256"] == PIN
        with tempfile.TemporaryDirectory(prefix="cjm-double-") as tmp:
            root = Path(tmp).resolve()
            with zipfile.ZipFile(archive) as z:
                for member in z.infolist():
                    assert (root / member.filename).resolve().is_relative_to(root)
                z.extractall(root)
            sys.path.insert(0, str(root))
            report["stage"] = "register"
            import chappy_joint_maker as addon
            assert tuple(addon.bl_info["version"]) == (0, 4, 2)
            addon.register()
            registered = True
            for obj in list(bpy.data.objects):
                bpy.data.objects.remove(obj, do_unlink=True)
            report["stage"] = "fixture"
            bpy.context.scene.cjm_settings.debug_enabled = True
            assert bpy.ops.cjm.debug_fixture(case=case) == {"FINISHED"}
            s = bpy.context.scene.cjm_double
            sources = [s.object_a, s.object_b, s.object_c]
            before = [mesh_digest(o) for o in sources]
            before_ptr = {o.as_pointer() for o in bpy.context.scene.objects}
            report["design"] = s.design
            report["offsets_z"] = offsets
            if offsets is not None:
                s.upper.pivot.z += offsets[0]
                s.lower.pivot.z += offsets[1]
            report["pivots"] = [list(s.upper.pivot), list(s.lower.pivot)]
            before_visibility = [(o.hide_get(), o.hide_render) for o in sources]
            before_collections = {c.as_pointer() for c in bpy.data.collections}
            report["stage"] = "generate"
            t = time.monotonic()
            try:
                report["operator_result"] = sorted(bpy.ops.cjm.double_generate())
            except RuntimeError as exc:
                report["operator_error"] = str(exc)
                report["operator_result"] = ["ERROR"]
            finally:
                report["generation_seconds"] = time.monotonic() - t
                report["generation_status"] = s.status
                report["diagnostic"] = s.last_generation_diagnostic
                report["source_meshes_unchanged"] = before == [mesh_digest(o) for o in sources]
                report["outputs"] = [
                    {"owner": o.get("cjm_owner"), "vertices": len(o.data.vertices),
                     "faces": len(o.data.polygons), "name": o.name}
                    for o in bpy.context.scene.objects if o.as_pointer() not in before_ptr and o.type == "MESH"
                ]
            assert report["source_meshes_unchanged"]
            outputs = report["outputs"]
            if report["operator_result"] == ["FINISHED"]:
                assert len(outputs) == 3 and {o["owner"] for o in outputs} == {"A", "B", "C"}
                assert all(o["vertices"] > 0 and o["faces"] > 0 for o in outputs)
                report["generation_outcome"] = "generated"
            else:
                assert offsets is not None, report
                assert report["diagnostic"], report
                assert not outputs, report
                assert before_collections == {c.as_pointer() for c in bpy.data.collections}
                assert before_visibility == [(o.hide_get(), o.hide_render) for o in sources]
                report["generation_outcome"] = "rejected_with_diagnostic"
            report["stage"] = "unregister"
            addon.unregister()
            registered = False
            report["status"] = "passed"
            report["stage"] = "complete"
    except Exception:
        report["exception"] = traceback.format_exc()
    finally:
        if registered:
            try:
                addon.unregister()
            except Exception:
                report["cleanup_exception"] = traceback.format_exc()
        report["elapsed_seconds"] = time.monotonic() - started
        path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print("CJM_DOUBLE_REPORT", json.dumps(report, ensure_ascii=True), flush=True)
    if report["status"] != "passed":
        raise RuntimeError("CJM double fixture failed; see report")

if __name__ == "__main__":
    main()
    archive, case, destination, *offset_args = sys.argv[sys.argv.index("--")+1:]
    if case == "DOUBLE_CENTRAL" and not offset_args:
        for label, upper, lower in [("both_plus1", 1, 1), ("both_minus1", -1, -1), ("both_plus3", 3, 3), ("split", 1, -1)]:
            output = str(Path(destination).with_name(label + ".json"))
            subprocess.run([bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "7", "--python", str(Path(__file__).resolve()), "--", archive, case, output, str(upper), str(lower)], check=True, timeout=120)
