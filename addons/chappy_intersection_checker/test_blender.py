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
# Multi-part synthetic rig: torso, outer garment, moving arm, accessory.
# Independent expected geometry: first and last arm AABB separated, middle
# arm crosses both nested ellipsoid surfaces. This is not a real artist asset.
import math,time
for o in list(ctx.scene.objects): bpy.data.objects.remove(o,do_unlink=True)
s.targets.clear(); s.rules.clear()
def ellipsoid(name,center,radii,n,m):
    cx,cy,cz=center; rx,ry,rz=radii
    v=[(cx,cy,cz+rz)]
    for i in range(1,m):
        t=math.pi*i/m
        for j in range(n):
            a=2*math.pi*j/n
            v.append((cx+rx*math.sin(t)*math.cos(a),cy+ry*math.sin(t)*math.sin(a),cz+rz*math.cos(t)))
    v.append((cx,cy,cz-rz)); bottom=len(v)-1
    f=[]
    for j in range(n):
        k=(j+1)%n
        f.append((0,1+j,1+k))
    for i in range(m-2):
        for j in range(n):
            a=1+i*n+j; b=1+i*n+(j+1)%n; c=a+n; d=b+n
            f.extend(((a,c,d),(a,d,b)))
    for j in range(n):
        a=1+(m-2)*n+j; b=1+(m-2)*n+(j+1)%n
        f.append((a,b,bottom))
    data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update()
    o=bpy.data.objects.new(name,data);ctx.scene.collection.objects.link(o);return o
body=ellipsoid("Torso",(0,0,0),(.9,.5,1.2),48,48)
cloth=ellipsoid("Shirt",(0,0,0),(1,.57,1.3),48,48)
arm=ellipsoid("Arm",(1.7,0,.25),(.38,.24,.65),32,32)
acc=ellipsoid("Accessory",(0,0,1.65),(.13,.13,.13),16,16)
ad=bpy.data.armatures.new("PoseRig"); rig=bpy.data.objects.new("PoseRig",ad)
ctx.scene.collection.objects.link(rig);ctx.view_layer.objects.active=rig;rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
bone=ad.edit_bones.new("ArmBone");bone.head=(0,0,0);bone.tail=(0,1,0)
bpy.ops.object.mode_set(mode='OBJECT')
g=arm.vertex_groups.new(name="ArmBone");g.add(list(range(len(arm.data.vertices))),1.0,'REPLACE')
mod=arm.modifiers.new("ArmDeform","ARMATURE");mod.object=rig
p=rig.pose.bones["ArmBone"]
for frame,x in ((1,0),(2,-.75),(3,0)):
    p.location=(x,0,0);p.keyframe_insert(data_path="location",frame=frame)
objs=[body,cloth,arm,acc]
for o in objs:s.targets.add().obj=o
s.self_check=True;s.cross_check=True;s.budget=10000000;s.seconds=30
s.first=1;s.last=3;s.step=1
ctx.scene.frame_set(1,subframe=.25);before=(ctx.scene.frame_current,ctx.scene.frame_subframe)
start=time.monotonic()
assert bpy.ops.cic.check(range_mode=True)=={'FINISHED'}
elapsed=time.monotonic()-start
assert (ctx.scene.frame_current,ctx.scene.frame_subframe)==before
dense=[dict(frame=x.frame,hits=x.hits,status=x.status,reason=x.reason,triangles=x.triangles,
            scanned=x.scanned,candidates=x.candidates,seconds=x.elapsed) for x in s.results]
# All cases must complete with the normal default limits; if not, retain the
# evidence and fail explicitly rather than raising the limits.
print("CIC_DENSE_EVIDENCE "+json.dumps({"version":bpy.app.version_string,"rows":dense,"total_seconds":elapsed}),flush=True)
assert len(dense)==3 and all(x["status"]=="complete" for x in dense),dense
assert dense[0]["hits"]==dense[2]["hits"]==0 and dense[1]["hits"]>0,dense
ctx.scene.frame_set(2)
res,v,f,labels=cic.evaluate(ctx,objs,s,30)
pairs={tuple(sorted((labels[i][0],labels[j][0]))) for i,j in res["hits"]}
assert res["status"]=="complete" and pairs=={("Arm","Shirt"),("Arm","Torso")},(res["status"],pairs)
# Excluding only arm/shirt must leave arm/torso intersection intact.
rule=s.rules.add();rule.a=arm;rule.b=cloth;rule.enabled=True
res2,v,f,labels=cic.evaluate(ctx,objs,s,30)
pairs2={tuple(sorted((labels[i][0],labels[j][0]))) for i,j in res2["hits"]}
assert res2["status"]=="complete" and pairs2=={("Arm","Torso")} and res2["excluded"]>0,(res2["status"],pairs2)
print("CIC_DENSE_ACCEPTANCE "+json.dumps({"pairs":sorted(pairs),"remaining":sorted(pairs2),"remaining_hits":len(res2["hits"]),"excluded_candidates":res2["excluded"]}),flush=True)
# Actual native Boolean mold generation: a 2x2x2 master and 0.5
# exterior padding yields two 3x3x1.5 blocks minus half the master.
from chappy_intersection_checker import mold_blender as mb
import bmesh
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.mesh.primitive_cube_add(size=2,location=(4,3,2))
master=bpy.context.active_object
before_mesh=[tuple(v.co) for v in master.data.vertices]
before_matrix=master.matrix_world.copy()
ms=ctx.scene.cic_mold;ms.mode="TWO";ms.axis="Z";ms.auto_plane=True;ms.margin=.5
q,v,f=mb.diagnose(ctx,master,ms)
assert q["status"]=="clear_ideal" and q["plane"]==2.,q
assert bpy.ops.cic.mold(make=False)=={"FINISHED"}
before=set(bpy.data.objects)
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
outputs=[o for o in bpy.data.objects if o not in before]
assert len(outputs)==2 and all(o.get("cic_mold_preview") for o in outputs),outputs
volumes=[]
for o in outputs:
    bm=bmesh.new();bm.from_mesh(o.data)
    assert all(e.is_manifold for e in bm.edges),o.name
    volume=bm.calc_volume(signed=True);bm.free()
    assert abs(volume-9.5)<1e-5,(o.name,volume)
    assert o.get("cic_actual_solid_verified")==False
    volumes.append(volume)
assert before_mesh==[tuple(v.co) for v in master.data.vertices]
assert master.matrix_world==before_matrix
assert not any(o.name.startswith("CIC_temp_") for o in bpy.data.objects)
print("CIC_MOLD_NATIVE "+json.dumps({"version":bpy.app.version_string,"ideal":q["status"],"volumes":volumes,"master_unchanged":True}),flush=True)
assert ms.master==master and ms.lower in outputs and ms.upper in outputs
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert ms.path_summary.startswith("直線経路に内部干渉なし"),ms.path_summary
cube_result=ms.path_summary
# Native Boolean of a bulged master: one-piece mold obstructs,
# split at widest section clears. Coordinates are exactly representable.
verts=[(x*scale+8,y*scale,z) for z,scale in ((0,.5),(1,1),(2,.5))
       for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
faces=[(0,2,1),(0,3,2)]
for i in range(2):
    for j in range(4):
        a=4*i+j;b=4*i+(j+1)%4;c=b+4;d=a+4
        faces.extend(((a,b,c),(a,c,d)))
faces.extend(((8,9,10),(8,10,11)))
bulge=mb.create_mesh(ctx,"BulgedMaster",verts,faces,[])
ctx.view_layer.objects.active=bulge;bulge.select_set(True)
ms.mode="LOWER";ms.auto_plane=True
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert ms.path_summary.startswith("経路に干渉あり"),ms.path_summary
blocked_result=ms.path_summary
ms.mode="TWO"
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert ms.path_summary.startswith("直線経路に内部干渉なし"),ms.path_summary
print("CIC_PATH_NATIVE "+json.dumps({"version":bpy.app.version_string,"cube":cube_result,"bulge_one_piece":blocked_result,"bulge_two_piece":ms.path_summary},ensure_ascii=False),flush=True)
# Auto-proposal: same bulge, the transverse X/Y interval is wider
# than the single exact Z split. Apply it and verify actual Boolean outputs.
ms.axis="Z";ms.mode="TWO";ms.auto_plane=False;ms.plane=.25
assert bpy.ops.cic.mold_recommend()=={"FINISHED"},ms.recommend_summary
assert ms.axis in ("X","Y") and not ms.auto_plane and ms.recommend_summary.startswith("提案適用"),ms.recommend_summary
chosen=(ms.axis,ms.plane)
q,v,f=mb.diagnose(ctx,bulge,ms)
assert q["status"]=="clear_ideal",q
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert ms.path_summary.startswith("直線経路に内部干渉なし"),ms.path_summary
print("CIC_RECOMMEND_NATIVE "+json.dumps({"version":bpy.app.version_string,"axis":chosen[0],"plane":chosen[1],"path":ms.path_summary},ensure_ascii=False),flush=True)
cic.unregister()
assert not hasattr(bpy.types.Scene,"cic") and not hasattr(bpy.types.Scene,"cic_mold")
