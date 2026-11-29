"""Public, independently authored nonhuman fixture; run only in trusted Blender."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
mode, target = args
out = Path(target).resolve()
out.mkdir(parents=True, exist_ok=True)

def meshes():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]

def snapshot(evaluated=True):
    deps = bpy.context.evaluated_depsgraph_get()
    pts, counts = [], []
    for obj in meshes():
        eo = obj.evaluated_get(deps) if evaluated else obj
        mesh = eo.to_mesh()
        try:
            mesh.calc_loop_triangles()
            pts.extend(tuple(eo.matrix_world @ v.co) for v in mesh.vertices)
            counts.append({"name":obj.name, "vertices":len(mesh.vertices),
                           "triangles":len(mesh.loop_triangles)})
        finally:
            eo.to_mesh_clear()
    if not pts or not all(math.isfinite(c) for p in pts for c in p):
        raise RuntimeError("missing/nonfinite geometry")
    return {"objects":len(counts), "parts":counts,
            "triangles":sum(x["triangles"] for x in counts),
            "bounds":[[min(p[k] for p in pts) for k in range(3)],
                      [max(p[k] for p in pts) for k in range(3)]]}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def write(name, data):
    (out / name).write_text(json.dumps(data, indent=2)+"\n")

if mode == "generate":
    reset()
    bpy.ops.mesh.primitive_cube_add(size=2, location=(-0.65, 0, 0))
    a = bpy.context.object
    a.name = "rounded_block"
    a.scale = (0.75, 0.62, 0.92)
    mod = a.modifiers.new("editable_subdivision", "SUBSURF")
    mod.levels = mod.render_levels = 1
    for p in a.data.polygons:
        p.use_smooth = True
    bpy.ops.mesh.primitive_cube_add(size=2, location=(0.55, -0.28, 0.25))
    b = bpy.context.object
    b.name = "offset_block"
    b.scale = (0.28, 0.42, 0.50)
    b.rotation_euler.z = 0.28
    # Deliberately distinct neutral materials for future renderer capability checks.
    for obj, color in [(a,(0.25,0.45,0.7,1)),(b,(0.7,0.3,0.15,1))]:
        mat = bpy.data.materials.new(obj.name + "_material")
        mat.diffuse_color = color
        obj.data.materials.append(mat)
    bpy.context.view_layer.update()
    raw = snapshot(False)
    expected = snapshot()
    assert raw["objects"] == 2 and raw["triangles"] == 24
    assert expected["triangles"] == 60, expected
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"fixture.blend"), compress=False)
    bpy.ops.wm.obj_export(filepath=str(out/"fixture.obj"), apply_modifiers=True,
                          export_triangulated_mesh=True, export_materials=False)
    bpy.ops.export_scene.gltf(filepath=str(out/"fixture.glb"), export_format="GLB",
                              export_apply=True)
    write("generated.json", {"blender":bpy.app.version_string,"raw":raw,"evaluated":expected})
elif mode == "verify":
    baseline = json.loads((out/"generated.json").read_text())
    expected = baseline["evaluated"]
    results = {}
    for ext in ("blend","obj","glb"):
        reset()
        p = str(out/("fixture."+ext))
        if ext == "blend":
            bpy.ops.wm.open_mainfile(filepath=p, load_ui=False)
            obj = bpy.data.objects["rounded_block"]
            assert len(obj.data.vertices) == 8
            assert len(obj.modifiers) == 1 and obj.modifiers[0].type == "SUBSURF"
        elif ext == "obj":
            bpy.ops.wm.obj_import(filepath=p)
        else:
            bpy.ops.import_scene.gltf(filepath=p)
        bpy.context.view_layer.update()
        got = snapshot()
        error = max(abs(a-b) for ra,rb in zip(expected["bounds"],got["bounds"])
                    for a,b in zip(ra,rb))
        assert got["objects"] == 2 and got["triangles"] == expected["triangles"], (ext,got)
        assert error <= 2e-5, (ext,error)
        results[ext] = {"snapshot":got,"bounds_max_abs_error":error}
    write("verified.json", {"blender":bpy.app.version_string,"results":results,
                            "editable_subdivision_retained_in_blend":True})
else:
    raise ValueError(mode)
