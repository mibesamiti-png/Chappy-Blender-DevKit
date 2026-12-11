"""Actual Blender background acceptance; not a GUI draw test."""
import pathlib,sys,json
import bpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import chappy_intersection_checker as cic
bpy.ops.wm.read_factory_settings(use_empty=True)
cic.register()
def mesh(name,vertices):
    m=bpy.data.meshes.new(name); m.from_pydata(vertices,[],[(0,1,2)]); m.update()
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
a=mesh("A",[(0,0,0),(1,0,0),(0,1,0)])
b=mesh("B",[(.2,.2,1),(.2,.2,2),(.8,.1,1.5)])
ctx=bpy.context; s=ctx.scene.cic
ad=bpy.data.armatures.new("Rig"); rig=bpy.data.objects.new("Rig",ad); ctx.scene.collection.objects.link(rig)
ctx.view_layer.objects.active=rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bone=ad.edit_bones.new("Bone"); bone.head=(0,0,0); bone.tail=(0,1,0)
bpy.ops.object.mode_set(mode='OBJECT')
g=b.vertex_groups.new(name="Bone"); g.add([0,1,2],1.0,'REPLACE')
mod=b.modifiers.new("Skin","ARMATURE"); mod.object=rig
p=rig.pose.bones["Bone"]
for frame,z in ((1,0),(2,-1.5),(3,0)):
    p.location=(0,0,z); p.keyframe_insert(data_path="location",frame=frame)
# Subdivision changes triangle count; use evaluated topology, not base faces.
sub=a.modifiers.new("Subdivide","SUBSURF"); sub.subdivision_type='SIMPLE'; sub.levels=1
for o in (a,b): s.targets.add().obj=o
s.self_check=False; s.cross_check=True
s.first=1;s.last=3;s.step=1;s.seconds=30
ctx.scene.frame_set(1,subframe=.25)
before=(ctx.scene.frame_current,ctx.scene.frame_subframe)
assert bpy.ops.cic.check(range_mode=True)=={'FINISHED'}
assert (ctx.scene.frame_current,ctx.scene.frame_subframe)==before
rows=[(x.frame,x.hits,x.status,x.triangles) for x in s.results]
assert len(rows)==3 and all(x[2]=="complete" for x in rows),rows
assert rows[0][1]==0 and rows[1][1]>0 and rows[2][1]==0,rows
assert all(x[3]>2 for x in rows),rows
assert bpy.ops.cic.jump(index=1)=={'FINISHED'}
assert ctx.scene.frame_current==2 and cic._overlay.get("lines"),cic._overlay
assert len(s.results)==3
ga=a.vertex_groups.new(name="Allowed"); ga.add([0,1,2],1.0,'REPLACE')
rule=s.rules.add(); rule.a=a;rule.b=b;rule.ga="Allowed";rule.gb="Bone";rule.enabled=True
ctx.view_layer.update()
assert bpy.ops.cic.check()=={'FINISHED'}
assert len(s.results)==1 and s.results[0].status=="complete",s.summary
assert s.results[0].hits==0 and s.results[0].excluded>0,s.summary
rule.ga="Missing"
bpy.ops.cic.check()
assert len(s.results)==1 and s.results[0].status=="incomplete",s.summary
rule.enabled=False
assert bpy.ops.cic.check()=={'FINISHED'}
assert s.results[0].hits>0 and cic._overlay.get("lines"),s.summary
b.location.x=4;ctx.view_layer.update()
assert not cic._overlay,"stale overlay"
# Original topology is unmodified; no destructive highlight geometry.
assert len(a.data.polygons)==1 and len(b.data.polygons)==1
assert len(ctx.scene.objects)==3
# Shared job state used by GUI modal: cancel between frames, preserve partial
# history, restore exact frame/subframe, release lock and allow a new job.
ctx.scene.frame_set(3,subframe=.125)
before=(ctx.scene.frame_current,ctx.scene.frame_subframe)
job=cic.RangeJob(ctx,True)
assert not job.advance(ctx)
assert cic._running and len(s.results)==1 and s.progress>0
assert not bpy.ops.cic.check.poll()
summary=job.finish(cancelled=True)
assert "未完了" in summary and "ユーザー中断" in summary,summary
assert len(s.results)==1 and not cic._running
assert (ctx.scene.frame_current,ctx.scene.frame_subframe)==before
job=cic.RangeJob(ctx,True)
s.step=2
assert job.advance(ctx)
assert "未完了" in job.finish() and not cic._running
s.step=1
assert (ctx.scene.frame_current,ctx.scene.frame_subframe)==before
print("CIC_BLENDER_ACCEPTANCE "+json.dumps({"version":bpy.app.version_string,"frames":rows,"passed":True,"job_cancel":True}))
cic.unregister()
assert not hasattr(bpy.types.Scene,"cic")
