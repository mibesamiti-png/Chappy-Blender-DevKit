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


def install_shift_prototype(root):
    """Patch the temporary extraction only; never change the pinned ZIP."""
    source = root / "chappy_joint_maker" / "double_joint.py"
    data = source.read_text(encoding="utf-8")
    def replace(old, new):
        nonlocal data
        assert data.count(old) == 1, old
        data = data.replace(old, new, 1)
    replace("import bpy,bmesh\n", "import bpy,bmesh\nfrom math import isfinite\n")
    replace("    live_enabled:BoolProperty(name='3D LIVE'", """    shift_axis:EnumProperty(name='前後方向（ワールド軸）',items=AXES,default='Z')
    shift_distance:FloatProperty(name='移動量（符号付き）',default=1.)
    live_enabled:BoolProperty(name='3D LIVE'""")
    replace("class CJM_OT_double_clear(Operator):", """class CJM_OT_double_shift_pivots(Operator):
    bl_idname='cjm.double_shift_pivots';bl_label='軸中心を前後移動';bl_options={'REGISTER','UNDO'}
    side:EnumProperty(items=[('UPPER','上側',''),('LOWER','下側',''),('BOTH','両方','')])
    @classmethod
    def poll(cls,context):
        return ui.visible(context,'DOUBLE') and context.mode=='OBJECT'
    def execute(self,context):
        s=context.scene.cjm_double
        targets=[s.upper,s.lower] if self.side=='BOTH' else [s.upper if self.side=='UPPER' else s.lower]
        if s.shift_axis==s.axis or not all(j.pivot_set for j in targets):
            self.report({'WARNING'},'回転軸と異なる移動方向・登録済み軸中心が必要です')
            return {'CANCELLED'}
        amount=float(s.shift_distance)
        index='XYZ'.index(s.shift_axis)
        before=[tuple(j.pivot) for j in targets]
        after=[list(v) for v in before]
        for v in after:v[index]+=amount
        if not amount or not all(isfinite(x) for v in after for x in v):
            self.report({'WARNING'},'有限の非ゼロ移動量を指定してください')
            return {'CANCELLED'}
        try:
            for j,v in zip(targets,after):j.pivot=v
            if not all(j.pivot[index]!=old[index] and all(isfinite(x) for x in j.pivot) for j,old in zip(targets,before)):
                raise ValueError('移動量が小さすぎるか範囲外です')
        except (ValueError,TypeError,RuntimeError,OverflowError) as exc:
            for j,v in zip(targets,before):j.pivot=v
            if any(tuple(j.pivot)!=v for j,v in zip(targets,before)):
                raise RuntimeError('軸中心の復元に失敗しました') from exc
            self.report({'WARNING'},str(exc))
            return {'CANCELLED'}
        s.status='';s.last_generation_diagnostic='';s.last_shape_candidates='';s.last_shape_comparison=''
        ui.redraw(context)
        return {'FINISHED'}

class CJM_OT_double_clear(Operator):""")
    replace("        l.operator('cjm.double_clear',icon='X');l.prop(s,'axis',expand=True)\n", """        l.operator('cjm.double_clear',icon='X');l.prop(s,'axis',expand=True)
        shift=l.box();shift.label(text='ヒンジの前後位置（原本は移動しない）')
        shift.prop(s,'shift_axis',expand=True);shift.prop(s,'shift_distance')
        row=shift.row(align=True);row.enabled=context.mode=='OBJECT' and s.shift_axis!=s.axis
        for side,title in [('UPPER','上側'),('LOWER','下側'),('BOTH','両方')]:
            sub=row.row(align=True)
            sub.enabled=(s.upper.pivot_set if side=='UPPER' else s.lower.pivot_set if side=='LOWER' else s.upper.pivot_set and s.lower.pivot_set)
            sub.operator('cjm.double_shift_pivots',text=title).side=side
        shift.label(text='移動量は現在位置からの差分')
""")
    replace("CJM_OT_double_pivot,CJM_OT_double_clear,", "CJM_OT_double_pivot,CJM_OT_double_shift_pivots,CJM_OT_double_clear,")
    compile(data, str(source), "exec")
    source.write_text(data, encoding="utf-8")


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
            if offsets is not None:
                install_shift_prototype(root)
                report["prototype"] = "incremental_world_axis_shift"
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
                before_pivots = [tuple(s.upper.pivot), tuple(s.lower.pivot)]
                s.shift_axis = s.axis
                s.shift_distance = 1.0
                assert bpy.ops.cjm.double_shift_pivots(side="BOTH") == {"CANCELLED"}
                assert before_pivots == [tuple(s.upper.pivot), tuple(s.lower.pivot)]
                s.shift_axis = "Z"
                if offsets[0] == offsets[1]:
                    s.shift_distance = offsets[0]
                    assert bpy.ops.cjm.double_shift_pivots(side="BOTH") == {"FINISHED"}
                else:
                    for side, delta in zip(("UPPER", "LOWER"), offsets):
                        s.shift_distance = delta
                        assert bpy.ops.cjm.double_shift_pivots(side=side) == {"FINISHED"}
                for j, old, delta in zip((s.upper, s.lower), before_pivots, offsets):
                    assert tuple(j.pivot) == (old[0], old[1], old[2]+delta)
                assert not s.last_shape_candidates and not s.last_shape_comparison
                report["shift_operator_checked"] = True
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
