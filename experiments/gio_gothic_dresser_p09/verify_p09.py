"""P09 isolated native Blender check; exact P08 code is the input."""
import bpy, runpy, json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parent/'native'
bpy.ops.wm.read_factory_settings(use_empty=True)
runpy.run_path(str(R/'verify_blender.py'),run_name='__main__')
p=R/'Gio_Gothic_Dresser.blend'
assert p.is_file()
bpy.ops.wm.open_mainfile(filepath=str(p))
coll=bpy.data.collections['Gio Gothic Dresser']
meshes=[o for o in coll.objects if o.type=='MESH']
assert len(meshes)==176
assert len([o for o in bpy.context.scene.objects if o.type=='MESH'])==176
parents=[bpy.data.objects[f'Drawer_{i}'] for i in range(1,5)]
def state(values):
    for ob,v in zip(parents,values):
        ob['open_percent']=float(v)
        ob.update_tag()
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    for ob,v in zip(parents,values):
        y=-.003*v
        assert abs(ob.evaluated_get(dg).matrix_world.translation.y-y)<1e-6,(ob.name,v)
        for child in ob.children:
            assert abs(child.evaluated_get(dg).matrix_world.translation.y-y)<1e-6,child.name
    return dg
def bounds(dg):
    pts=[o.evaluated_get(dg).matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    return [max(v[i] for v in pts)-min(v[i] for v in pts) for i in range(3)]
def export(name):
    bpy.ops.export_scene.gltf(filepath=str(R/name),export_format='GLB',export_animations=False)
dg=state([0]*4)
dims=bounds(dg)
assert all(abs(a-b)<1e-5 for a,b in zip(dims,(.8,.4,.9))),dims
export('closed_native.glb')
state([100,75,50,25])
export('open_native.glb')
state([100]*4)
state([0]*4)
report={'status':'PASS','blender':bpy.app.version_string,'meshes':176,'reopened':True,'closed_dimensions_m':dims,'verified_reopen_states':4,'scope':'native dependency graph, saved/reopened blend, child transforms, dimensions and GLB exports; not GUI'}
(R/'reopen_report.json').write_text(json.dumps(report,indent=2))
print('GIO_P09_REOPEN_PASS',json.dumps(report))
