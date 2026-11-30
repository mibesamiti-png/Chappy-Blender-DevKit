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



def install_central_prototype(root):
    """Test central-first relief on an isolated extraction, not the provider ZIP."""
    folder = root / "chappy_joint_maker"
    def edit(name, replacements):
        source = folder / name
        data = source.read_text(encoding="utf-8")
        for old, new in replacements:
            assert data.count(old) == 1, (name, old)
            data = data.replace(old, new, 1)
        compile(data, str(source), "exec")
        source.write_text(data, encoding="utf-8")
    edit("double_joint.py", [
        ("def design_changed(self,context):", """def relief_changed(self,context):
    self.status='';self.last_generation_diagnostic='';self.last_shape_candidates='';self.last_shape_comparison='';ui.redraw(context)

def design_changed(self,context):"""),
        ("    upper:PointerProperty(type=CJM_DoubleSpec)", """    relief_mode:EnumProperty(name='本体の逃げ加工',items=[('OUTER','外側優先（従来）','A/Cを加工'),('CENTRAL_FIRST','中央優先（試作）','B本体を先に切削し必要な残りをA/Cで加工')],default='OUTER',update=relief_changed)
    upper:PointerProperty(type=CJM_DoubleSpec)"""),
        ("        if s.live_enabled:\n", "        if s.design=='CENTRAL':l.prop(s,'relief_mode')\n        if s.live_enabled:\n"),
        ("l.label(text='中央本体は余裕付き凸包で逃げ加工 / A-Cは検査のみ' if s.design=='CENTRAL' else '全可動範囲の外装干渉は未保証',icon='INFO')", "l.label(text=('中央優先：必要なA/C加工も実施' if s.relief_mode=='CENTRAL_FIRST' else '中央本体は余裕付き凸包で逃げ加工 / A-Cは検査のみ') if s.design=='CENTRAL' else '全可動範囲の外装干渉は未保証',icon='INFO')")
    ])
    edit("shape_candidates.py", [
        ("return json.dumps([s.design,s.axis,reg,data],sort_keys=True,allow_nan=False)", "return json.dumps([s.design,s.axis,getattr(s,'relief_mode','OUTER'),reg,data],sort_keys=True,allow_nan=False)")
    ])
    edit("central_joint.py", [
        ("    # Freeze the original evaluated B in world coordinates before adding hardware.", """    central_first=getattr(s,'relief_mode','OUTER')=='CENTRAL_FIRST'
    fallback=[set(),set()]
    if central_first:
        # Preserve the existing beam/body attachment material on BOTH axes.
        # Trial each cut on a disposable copy; rejected cuts use outer relief.
        roots=[beam(p,col,'CJM_Protected_Root') for j,p in pairs]
        root_vol=[intersect_volume(context,b,r,col) for r in roots]
        if any(v<=tolerance(solid(b)) for v in root_vol):
            raise ValueError('中央支持腕の初期結合領域が不足しています')
        for index,((j,p),outer) in enumerate(zip(pairs,(a,c))):
            side=('UPPER','LOWER')[index]
            with diag.operation('中央側逃げ加工',side,'B'):
                points,_=hull_geometry([outer.matrix_world @ v.co for v in outer.data.vertices])
                envelope=body_envelope(points,p,j,col)
                neutral=envelope.matrix_world.copy()
                try:
                    for angle in p['angles']:
                        envelope.matrix_world=pose(p,-cm.relative_angle(index,angle),neutral)
                        context.view_layer.update()
                        before=solid(b)
                        if intersect_volume(context,b,envelope,col)<=tolerance(before):continue
                        trial=stage(context,b,col,'CJM_Central_Relief_Trial')
                        accepted=False
                        try:
                            bj.boolean_apply(trial,envelope,'DIFFERENCE')
                            after=solid(trial)
                            if before-after<=tolerance(before):raise ValueError('中央側逃げ加工で体積が減りませんでした')
                            accepted=fh._mesh_components(trial.data)==islands[1] and all(
                                intersect_volume(context,trial,r,col)>=v-max(tolerance(v),v*1e-5)
                                for r,v in zip(roots,root_vol))
                            if accepted:
                                old_mesh=b.data
                                b.data=trial.data.copy()
                                import bpy
                                if old_mesh.users==0:bpy.data.meshes.remove(old_mesh)
                                context.view_layer.update()
                            else:fallback[index].add(angle)
                        except ValueError:
                            fallback[index].add(angle)
                        finally:fh._remove(trial)
                finally:fh._remove(envelope)
        for r in roots:fh._remove(r)
        b['cjm_central_body_removed']=original_vol[1]-solid(b)
        b['cjm_central_fallback_poses']=sum(map(len,fallback))
    # Freeze the original evaluated B in world coordinates before adding hardware."""),
        ("            envelope=body_envelope(body_points,p,j,col);body_neutral=envelope.matrix_world.copy()", "            envelope=body_envelope(body_points,p,j,col) if not central_first or fallback[index] else None;body_neutral=None if envelope is None else envelope.matrix_world.copy()"),
        ("                    envelope.matrix_world=pose(p,rel,body_neutral)", "                    if envelope is not None:envelope.matrix_world=pose(p,rel,body_neutral)"),
        ("                    if intersect_volume(context,target,envelope,col)>tolerance(before):", "                    if envelope is not None and (not central_first or angle in fallback[index]) and intersect_volume(context,target,envelope,col)>tolerance(before):"),
        ("        finally:fh._remove(envelope);fh._remove(probe)", "        finally:\n            if envelope is not None:fh._remove(envelope)\n            fh._remove(probe)")
    ])


def mesh_digest(obj):
    m = obj.data
    data = [[list(v.co) for v in m.vertices], [list(p.vertices) for p in m.polygons]]
    return hashlib.sha256(json.dumps(data).encode()).hexdigest()

def main():
    archive, case, destination, *offset_args = sys.argv[sys.argv.index("--")+1:]
    central = bool(offset_args and offset_args[0] == "central")
    offsets = tuple(map(float, offset_args)) if offset_args and not central else None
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
            if central:
                install_central_prototype(root)
                report["prototype"] = "central_first_relief"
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
            if central:
                s.relief_mode = "CENTRAL_FIRST"
                s.lower.maximum_angle = float(offset_args[1])
                report["lower_angle"] = s.lower.maximum_angle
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
                     "faces": len(o.data.polygons), "name": o.name,
                     "central_body_removed": o.get("cjm_central_body_removed"), "central_fallback_poses": o.get("cjm_central_fallback_poses") }
                    for o in bpy.context.scene.objects if o.as_pointer() not in before_ptr and o.type == "MESH"
                ]
            assert report["source_meshes_unchanged"]
            outputs = report["outputs"]
            if report["operator_result"] == ["FINISHED"]:
                assert len(outputs) == 3 and {o["owner"] for o in outputs} == {"A", "B", "C"}
                assert all(o["vertices"] > 0 and o["faces"] > 0 for o in outputs)
                report["generation_outcome"] = "generated"
                if central:
                    removed = next(o["central_body_removed"] for o in outputs if o["owner"]=="B")
                    assert removed is not None and removed >= -1e-9, report
                    report["central_body_removed"] = removed
                    report["central_fallback_poses"] = next(o["central_fallback_poses"] for o in outputs if o["owner"]=="B")
            else:
                assert offsets is not None or central, report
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

        for angle in (45, 90):
            output = str(Path(destination).with_name("central_relief_" + str(angle) + ".json"))
            subprocess.run([bpy.app.binary_path, "--background", "--factory-startup", "--python-exit-code", "7", "--python", str(Path(__file__).resolve()), "--", archive, case, output, "central", str(angle)], check=True, timeout=120)
