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
# Synthetic haniwa-like solid: neck, wide head, raised side arms,
# flared base, protruding nose. Single manifold voxel union, not artist data.
# Each transverse (x,z) column is contiguous in Y and contains Y=0.
profile={0:range(-3,4),1:range(-3,4),2:range(-2,3),3:range(-2,3),
         4:range(-4,5),5:range(-4,5),6:range(-1,2),7:range(-2,3),
         8:range(-2,3),9:range(-2,3)}
cells=set()
for z,xs in profile.items():
    for x in xs:
        for y in (-1,0):cells.add((x,y,z))
# Rounded forms aren't required for a precise, repeatable Boolean fixture.
# Raised arms attach by shared faces, not edges.
for x in (-4,4):
    for z in (6,7):
        for y in (-1,0):cells.add((x,y,z))
cells.add((0,-2,8))  # nose facing -Y
corners=((0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1))
sides=(((0,0,-1),(0,3,2,1)),((0,0,1),(4,5,6,7)),
       ((0,-1,0),(0,1,5,4)),((1,0,0),(1,2,6,5)),
       ((0,1,0),(2,3,7,6)),((-1,0,0),(3,0,4,7)))
hv=[];hf=[];indices={}
for cell in sorted(cells):
    for d,quad in sides:
        if tuple(a+b for a,b in zip(cell,d)) in cells:continue
        ids=[]
        for j in quad:
            pt=tuple(a+b for a,b in zip(cell,corners[j]))
            if pt not in indices:
                indices[pt]=len(hv);hv.append((pt[0]+24,pt[1],pt[2]))
            ids.append(indices[pt])
        hf.append(tuple(ids))
haniwa=mb.create_mesh(ctx,"Haniwa_Synthetic",hv,hf,[])
ctx.view_layer.objects.active=haniwa;haniwa.select_set(True)
ctx.view_layer.update()
ms.axis="Z";ms.mode="TWO";ms.auto_plane=True;ms.margin=.5
q,v,f=mb.diagnose(ctx,haniwa,ms)
assert q["status"]=="blocked",q
assert bpy.ops.cic.mold_recommend()=={"FINISHED"}
assert ms.axis=="Y" and ms.recommend_summary.startswith("提案適用"),ms.recommend_summary
q,v,f=mb.diagnose(ctx,haniwa,ms)
assert q["status"]=="clear_ideal",q
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert ms.path_summary.startswith("直線経路に内部干渉なし"),ms.path_summary
haniwa_path=ms.path_summary
# Preview moves only sampled line coordinates, never actual objects.
parts=[haniwa,ms.lower,ms.upper]
original=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices]) for o in parts]
count=len(bpy.data.objects);before=(ctx.scene.frame_current,ctx.scene.frame_subframe)
ctx.view_layer.update()
assert bpy.ops.cic.mold_preview()=={"FINISHED"}
assert mb.preview_valid(ctx)
ctx.window_manager.cic_mold_preview_factor=0.
zero=mb.preview_lines(ctx)
ctx.window_manager.cic_mold_preview_factor=.5
half=mb.preview_lines(ctx)
ctx.window_manager.cic_mold_preview_factor=1.
end=mb.preview_lines(ctx)
import numpy as np
assert len(zero)==len(half)==len(end)==2
for (side,a),(_,b),(_,c) in zip(zero,half,end):
    assert np.allclose(b,(a+c)/2)
    assert np.array_equal(a[:,[0,2]],c[:,[0,2]])
    assert np.all(c[:,1]<a[:,1]) if side=="LOWER" else np.all(c[:,1]>a[:,1])
    assert c[:,1].max()<min(p[1] for p in v) if side=="LOWER" else c[:,1].min()>max(p[1] for p in v)
assert len(bpy.data.objects)==count and (ctx.scene.frame_current,ctx.scene.frame_subframe)==before
for o,(matrix,vertices) in zip(parts,original):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==vertices
assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"} and not mb.preview_valid(ctx)
assert bpy.ops.cic.mold_preview()=={"FINISHED"}
ms.axis="X"
assert not mb.preview_valid(ctx)
ms.axis="Y"
assert bpy.ops.cic.mold_preview()=={"FINISHED"}
ms.lower.location.x+=.125
ctx.view_layer.update()
assert not mb.preview_valid(ctx),"geometry update left a stale preview"
print("CIC_HANIWA_PREVIEW "+json.dumps({"version":bpy.app.version_string,"triangles":len(f),"axis":"Y","path":haniwa_path,"slider_samples":3,"non_destructive":True,"invalidation":True},ensure_ascii=False),flush=True)
# Asymmetric stepped master: a shoulder projects +X below the split.
# Lower mold cannot move -Z until its right-hand slab is separated.
# The right-hand insert can later move +X; original master is fixed.
from chappy_intersection_checker import mold_insert as mi
cells={(0,0,0),(1,0,0),(0,0,1)}
vv=[];ff=[];ii={}
for cell in sorted(cells):
    for d,quad in sides:
        if tuple(a+b for a,b in zip(cell,d)) in cells:continue
        ids=[]
        for j in quad:
            p=tuple(a+b for a,b in zip(cell,corners[j]))
            if p not in ii:ii[p]=len(vv);vv.append((p[0]+48,p[1],p[2]))
            ids.append(ii[p])
        ff.append(tuple(ids))
stepped=mb.create_mesh(ctx,"Stepped_Insert_Master",vv,ff,[])
ctx.view_layer.objects.active=stepped;stepped.select_set(True)
ctx.view_layer.update()
ms.mode="TWO";ms.axis="Z";ms.auto_plane=False;ms.plane=1.5;ms.margin=.5;ms.insert_localize=False
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert "LOWER: blocked" in ms.path_summary and "UPPER: clear_path" in ms.path_summary,ms.path_summary
orig=[stepped,ms.lower,ms.upper]
before=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices]) for o in orig]
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
q=mi.search_insert(ctx,*orig,"Z",.05,max_trials=0)
assert q["status"]=="no_candidate" and len(bpy.data.objects)==n and len(bpy.data.meshes)==nm,q
assert bpy.ops.cic.mold_insert()=={"FINISHED"},ms.insert_summary
assert ms.insert_summary.startswith("補助型候補"),ms.insert_summary
assert ms.insert_axis=="X" and ms.insert_side=="UPPER",mb.format_insert_order(ms)
assert ms.insert_source==orig[1] and ms.insert_other==orig[2]
assert len(bpy.data.objects)==n+2 and len(bpy.data.meshes)==nm+2
assert not any(o.name.startswith("CIC_insert_") for o in bpy.data.objects)
for o,(matrix,verts) in zip(orig,before):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts
assert abs(mi.volume(ms.insert_body)+mi.volume(ms.insert_piece)-mi.volume(orig[1]))<1e-6
assert bpy.ops.cic.mold_insert_recheck()=={"FINISHED"}
assert ms.insert_summary.startswith("再検査：3工程の経路合格"),ms.insert_summary
assert bpy.ops.cic.mold_insert_visibility(show_original=False)=={"FINISHED"}
assert orig[1].hide_get() and not ms.insert_body.hide_get() and not ms.insert_piece.hide_get()
assert bpy.ops.cic.mold_insert_visibility(show_original=True)=={"FINISHED"}
assert not orig[1].hide_get() and ms.insert_body.hide_get() and ms.insert_piece.hide_get()
assert bpy.ops.cic.mold_insert_visibility(show_original=False)=={"FINISHED"}
ms.insert_piece.location.x-=.125
ctx.view_layer.update()
assert bpy.ops.cic.mold_insert_recheck()=={"FINISHED"}
assert not ms.insert_summary.startswith("再検査：3工程の経路合格"),ms.insert_summary
ms.insert_piece.location.x+=.125
ctx.view_layer.update()
assert bpy.ops.cic.mold_insert_recheck()=={"FINISHED"}
assert ms.insert_summary.startswith("再検査：3工程の経路合格"),ms.insert_summary
# Sequential ghost preview: no live mesh, transform or frame edits.
ctx.view_layer.update()
assert bpy.ops.cic.mold_preview(insert_mode=True)=={"FINISHED"}
assert mb.preview_valid(ctx)
samples=[]
for t in (0.,1/3,2/3,1.):
    ctx.window_manager.cic_mold_preview_factor=t
    samples.append([a.copy() for _,a in mb.preview_lines(ctx)])
assert all(len(q)==3 for q in samples)
# At each third just one of the three parts changes position.
for stage in range(3):
    for j in range(3):
        if stage==j:assert not np.allclose(samples[stage][j],samples[stage+1][j])
        else:assert np.allclose(samples[stage][j],samples[stage+1][j],atol=1e-6)
assert np.all(samples[3][0][:,2]>samples[0][0][:,2])
assert np.all(samples[3][1][:,2]<samples[0][1][:,2])
assert np.all(samples[3][2][:,0]>samples[0][2][:,0])
assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
assert not mb.preview_valid(ctx)
for o,(matrix,verts) in zip(orig,before):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts
print("CIC_INSERT_NATIVE "+json.dumps({"version":bpy.app.version_string,
    "original_lower":"blocked","original_upper":"clear_path","order":mb.format_insert_order(ms),
    "partition_volume_error":abs(mi.volume(ms.insert_body)+mi.volume(ms.insert_piece)-mi.volume(orig[1])),
    "original_unchanged":True,"rollback":True,"visibility":True,"recheck":True,"staged_preview":True},ensure_ascii=False),flush=True)
# Registration of both main body and insert to the first-removed half.
from chappy_intersection_checker import mold_keys as mk
ms.key_style="SQUARE";ms.key_width=.125;ms.key_depth=.125;ms.key_clearance=.03125
old=[ms.insert_other,ms.insert_body,ms.insert_piece]
saved=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices],mi.volume(o)) for o in old]
count=len(bpy.data.objects);mesh_count=len(bpy.data.meshes)
assert bpy.ops.cic.mold_keys(insert_mode=True)=={"FINISHED"},ms.key_summary
assert ms.key_summary.startswith("キー 2 個生成"),ms.key_summary
assert len(bpy.data.objects)==count+3 and len(bpy.data.meshes)==mesh_count+3
assert not any(o.name.startswith("CIC_key_") for o in bpy.data.objects)
for o,(matrix,vertices,vol) in zip(old,saved):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==vertices and mi.volume(o)==vol
assert mi.volume(ms.key_female)<saved[0][2]
assert mi.volume(ms.key_body)>saved[1][2] and mi.volume(ms.key_insert)>saved[2][2]
assert bpy.ops.cic.mold_keys_recheck()=={"FINISHED"}
assert ms.key_summary.startswith("再検査：全取り外し経路合格"),ms.key_summary
assert bpy.ops.cic.mold_keys_visibility()=={"FINISHED"}
assert all(o.hide_get() for o in old) and not any(o.hide_get() for o in (ms.key_female,ms.key_body,ms.key_insert))
assert bpy.ops.cic.mold_keys_visibility(show_original=True)=={"FINISHED"}
assert not any(o.hide_get() for o in old)
# Deliberately translate socket half sideways: pegs meet solid material.
ms.key_female.location.x+=.25
ctx.view_layer.update()
assert bpy.ops.cic.mold_keys_recheck()=={"FINISHED"}
assert not ms.key_summary.startswith("再検査：全取り外し経路合格"),ms.key_summary
ms.key_female.location.x-=.25
ctx.view_layer.update()
assert bpy.ops.cic.mold_keys_recheck()=={"FINISHED"}
assert ms.key_summary.startswith("再検査：全取り外し経路合格"),ms.key_summary
insert_status=ms.key_summary
# Two-piece cube: two separate registration sites, no auxiliary insert.
ms.master=master;ms.lower=next(o for o in outputs if o.name.startswith("Mold_LOWER"))
ms.upper=next(o for o in outputs if o.name.startswith("Mold_UPPER"))
ms.axis="Z";ms.mode="TWO"
count=len(bpy.data.objects);mesh_count=len(bpy.data.meshes)
# Oversized keys must produce no output or temporary objects.
q=mk.generate_keys(ctx,master,ms.upper,[ms.lower],"Z","UPPER",100.,1.,.03125)
assert q["status"]=="no_candidate" and len(bpy.data.objects)==count and len(bpy.data.meshes)==mesh_count,q
assert bpy.ops.cic.mold_keys(insert_mode=False)=={"FINISHED"},ms.key_summary
assert ms.key_summary.startswith("キー 2 個生成") and ms.key_insert is None,ms.key_summary
assert len(bpy.data.objects)==count+2 and len(bpy.data.meshes)==mesh_count+2
assert bpy.ops.cic.mold_keys_recheck()=={"FINISHED"}
assert ms.key_summary.startswith("再検査：全取り外し経路合格"),ms.key_summary
print("CIC_KEYS_NATIVE "+json.dumps({"version":bpy.app.version_string,"insert":insert_status,
    "two_part":ms.key_summary,"misalignment_detected":True,"rollback":True,
    "original_unchanged":True,"visibility":True},ensure_ascii=False),flush=True)
# Profile winding/volume checks on every world axis and both signs.
for style in ("SQUARE","TAPER","ROUND"):
    for axis in ("X","Y","Z"):
        for sign in (-1,1):
            vv,ff=mk.profile_geometry((0.,0.),axis,sign,0.,[(0.,.5),(1.,.5 if style=="SQUARE" else .375)],style)
            q=mk.profile_volume(vv,ff)
            assert q>0,(style,axis,sign,q)
# Exercise actual keyed Boolean solids, not just profile geometry.
profile_rows=[]
for style in ("TAPER","ROUND"):
    ms.key_style=style
    for use_insert in (False,True):
        assert bpy.ops.cic.mold_keys(insert_mode=use_insert)=={"FINISHED"},ms.key_summary
        assert ms.key_summary.startswith("キー 2 個生成"),(style,use_insert,ms.key_summary)
        parts=[ms.key_female,ms.key_body]+([ms.key_insert] if use_insert else [])
        assert all(o.get("cic_key_style")==style for o in parts)
        assert bpy.ops.cic.mold_keys_recheck()=={"FINISHED"}
        assert ms.key_summary.startswith("再検査：全取り外し経路合格"),ms.key_summary
        original=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices]) for o in parts]
        ctx.view_layer.update()
        assert bpy.ops.cic.mold_preview(key_mode=True)=={"FINISHED"}
        assert mb._preview.get("kind")=="KEYS"
        n=len(parts);samples=[]
        for stage in range(n+1):
            ctx.window_manager.cic_mold_preview_factor=stage/n
            samples.append([a.copy() for _,a in mb.preview_lines(ctx)])
        for i in range(n):
            for j in range(n):
                if i==j:assert not np.allclose(samples[i][j],samples[i+1][j])
                else:assert np.allclose(samples[i][j],samples[i+1][j],atol=1e-6)
        ctx.window_manager.cic_mold_preview_factor=0.
        assert all(np.array_equal(a,b) for (_,a),b in zip(mb.preview_lines(ctx),samples[0]))
        assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
        for o,(matrix,vertices) in zip(parts,original):
            assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==vertices
        profile_rows.append(dict(style=style,insert=use_insert,stages=n,status="clear_path"))
print("CIC_KEY_PROFILE_NATIVE "+json.dumps({"version":bpy.app.version_string,"orientation_cases":18,
    "profiles":profile_rows,"reverse_preview":True,"non_destructive":True}),flush=True)
# Actual mold with exactly 0.125-unit wall versus 0.25 warning limit.
from chappy_intersection_checker.mold_thickness import inspect_thickness
ctx.view_layer.objects.active=master
ms.mode="TWO";ms.axis="Z";ms.auto_plane=True;ms.margin=.125
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
thin=ms.lower;tv,tf=mb.snapshot(ctx,thin)
q=inspect_thickness(tv,tf,.25)
assert q["status"]=="sampled" and q["minimum_sample"]==.125 and q["hits"],q
assert all(h["thickness"]<.25 for h in q["hits"]),q
ctx.view_layer.objects.active=thin
ms.thickness_min=.25
assert bpy.ops.cic.mold_thickness()=={"FINISHED"},ms.thickness_summary
assert "薄い面 "+str(len(q["hits"])) in ms.thickness_summary,ms.thickness_summary
assert "最小測定値 0.125" in ms.thickness_summary,ms.thickness_summary
assert cic._overlay.get("lines"),"missing thickness overlay"
# Also inspect actual generated keyed pieces; no unsupported safety claim.
key_rows=[]
for o in (ms.key_female,ms.key_body,ms.key_insert):
    if o is None:continue
    vv,ff=mb.snapshot(ctx,o)
    qk=inspect_thickness(vv,ff,.125)
    assert qk["status"]=="sampled" and qk["checked"]>0,qk
    key_rows.append(dict(name=o.name,checked=qk["checked"],ambiguous=qk["ambiguous"],thin=len(qk["hits"])))
print("CIC_THICKNESS_NATIVE "+json.dumps({"version":bpy.app.version_string,"thin_mold_minimum":q["minimum_sample"],
    "thin_faces":len(q["hits"]),"checked":q["checked"],"ambiguous":q["ambiguous"],"keyed":key_rows},ensure_ascii=False),flush=True)
# Localized shoulder on a long column: the full side slab is needlessly
# large along Y. Refine it while retaining the full continuous path checks.
cells={(0,y,z) for y in range(5) for z in (0,1)}
cells.add((1,2,0))
vv=[];ff=[];ii={}
for cell in sorted(cells):
    for d,quad in sides:
        if tuple(a+b for a,b in zip(cell,d)) in cells:continue
        ids=[]
        for j in quad:
            p=tuple(a+b for a,b in zip(cell,corners[j]))
            if p not in ii:ii[p]=len(vv);vv.append((p[0]+64,p[1],p[2]))
            ids.append(ii[p])
        ff.append(tuple(ids))
localized=mb.create_mesh(ctx,"Localized_Shoulder_Master",vv,ff,[])
ctx.view_layer.objects.active=localized;localized.select_set(True)
ctx.view_layer.update()
ms.mode="TWO";ms.axis="Z";ms.auto_plane=False;ms.plane=1.5;ms.margin=.5
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert "LOWER: blocked" in ms.path_summary and "UPPER: clear_path" in ms.path_summary,ms.path_summary
orig=[localized,ms.lower,ms.upper];original=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices]) for o in orig]
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
q=mi.search_insert(ctx,*orig,"Z",.125,seconds=60,localize=True)
assert q["status"]=="clear_path",q
assert q["localized"] and q["insert_volume"]<q["baseline_volume"]*.8,q
assert len(bpy.data.objects)==n+2 and len(bpy.data.meshes)==nm+2
assert not any(o.name.startswith("CIC_insert_") for o in bpy.data.objects)
assert any(step.get("obstacle")=="insert" and step["status"]=="clear_path" for step in q["steps"]),q
assert abs(mi.volume(q["body"])+mi.volume(q["insert"])-mi.volume(orig[1]))<1e-5
for o,(matrix,verts) in zip(orig,original):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts
# Verify an artificial overlap is not accepted via the old transverse AABB shortcut.
q["insert"].location.z-=.125
ctx.view_layer.update()
r=mi.verify_order(*(mb.snapshot(ctx,o) for o in (localized,q["other"],q["body"],q["insert"])),
                  q["axis"],q["side"],q["insert_axis"],q["insert_side"])
assert r["status"]!="clear_path",r
print("CIC_LOCAL_INSERT_NATIVE "+json.dumps({"version":bpy.app.version_string,
    "baseline_volume":q["baseline_volume"],"local_volume":q["insert_volume"],
    "ratio":q["insert_volume"]/q["baseline_volume"],"trials":q["trials"],
    "interpart_path":True,"misalignment_detected":True,"cleanup":True,"original_unchanged":True}),flush=True)
# Restore the verified local partition before adding registration keys.
q["insert"].location.z+=.125
ctx.view_layer.update()
r=mi.verify_order(*(mb.snapshot(ctx,o) for o in (localized,q["other"],q["body"],q["insert"])),
                  q["axis"],q["side"],q["insert_axis"],q["insert_side"])
assert r["status"]=="clear_path",r
ms.insert_master=localized;ms.insert_source=q["source"];ms.insert_other=q["other"]
ms.insert_body=q["body"];ms.insert_piece=q["insert"]
ms.insert_main_axis=q["axis"];ms.insert_main_side=q["side"]
ms.insert_axis=q["insert_axis"];ms.insert_side=q["insert_side"]
ms.key_style="ROUND";ms.key_width=.125;ms.key_depth=.125;ms.key_clearance=.03125
local_parts=[ms.insert_other,ms.insert_body,ms.insert_piece]
saved=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices],mi.volume(o)) for o in local_parts]
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
assert bpy.ops.cic.mold_keys(insert_mode=True)=={"FINISHED"},ms.key_summary
assert ms.key_summary.startswith("キー 2 個生成"),ms.key_summary
assert len(bpy.data.objects)==n+3 and len(bpy.data.meshes)==nm+3
keyed=[ms.key_female,ms.key_body,ms.key_insert]
assert all(o.get("cic_key_style")=="ROUND" for o in keyed)
assert mi.volume(keyed[2])>saved[2][2]
for o,(matrix,verts,vol) in zip(local_parts,saved):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts and mi.volume(o)==vol
assert bpy.ops.cic.mold_keys_recheck()=={"FINISHED"}
assert ms.key_summary.startswith("再検査：全取り外し経路合格"),ms.key_summary
res=mk.verify_key_order(mb.snapshot(ctx,localized),mb.snapshot(ctx,keyed[0]),
    [mb.snapshot(ctx,o) for o in keyed[1:]],ms.key_axis,ms.key_first_side,
    ms.key_insert_axis,ms.key_insert_side)
assert res["status"]=="clear_path" and len(res["steps"])==6,res
assert any(x["part"]=="body" and x["obstacle"]=="insert" and x["status"]=="clear_path" for x in res["steps"])
# Inspect thickness of the actual local keyed parts, preserving ambiguity.
thickness_rows=[]
for o in keyed:
    v,f=mb.snapshot(ctx,o)
    t=inspect_thickness(v,f,.125)
    assert t["status"]=="sampled" and t["checked"]>0,t
    thickness_rows.append(dict(checked=t["checked"],ambiguous=t["ambiguous"],thin=len(t["hits"]),minimum=t["minimum_sample"]))
ctx.view_layer.update()
assert bpy.ops.cic.mold_preview(key_mode=True)=={"FINISHED"}
assert mb._preview["kind"]=="KEYS" and mb._preview["stages"]==3
ctx.window_manager.cic_mold_preview_factor=0.
initial=[a.copy() for _,a in mb.preview_lines(ctx)]
ctx.window_manager.cic_mold_preview_factor=1.
assert all(not np.allclose(a,b) for a,(_,b) in zip(initial,mb.preview_lines(ctx)))
ctx.window_manager.cic_mold_preview_factor=0.
assert all(np.array_equal(a,b) for a,(_,b) in zip(initial,mb.preview_lines(ctx)))
assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
assert not any(o.name.startswith("CIC_key_") for o in bpy.data.objects)
ms.thickness_min=.125
assert bpy.ops.cic.mold_thickness(assembly=True)=={"FINISHED"},ms.thickness_summary
total_thin=sum(row["thin"] for row in thickness_rows)
total_checked=sum(row["checked"] for row in thickness_rows)
assert "3 部品" in ms.thickness_summary and f"薄い面 {total_thin}" in ms.thickness_summary,ms.thickness_summary
assert f"{total_checked}/" in ms.thickness_summary,ms.thickness_summary
assert len(ms.thickness_detail.splitlines())==3 and "未完了 0" in ms.thickness_summary
assert cic._overlay["total"]==total_thin,cic._overlay.get("total")
assembly_summary=ms.thickness_summary
ms.thickness_min=.25
assert ms.thickness_summary.startswith("閾値変更") and not ms.thickness_detail and not cic._overlay
print("CIC_LOCAL_KEY_NATIVE "+json.dumps({"version":bpy.app.version_string,"keys":2,
    "paths":len(res["steps"]),"local_insert_volume":saved[2][2],"keyed_insert_volume":mi.volume(keyed[2]),
    "thickness":thickness_rows,"assembly_summary":assembly_summary,"threshold_invalidation":True,"reverse_preview":True,"original_unchanged":True,"cleanup":True}),flush=True)
# Opposing shoulders: both original halves are blocked. Four parts must
# be verified against the fixed master and every remaining mold piece.
from chappy_intersection_checker import mold_multi as mm
cells={(0,y,z) for y in range(2) for z in range(4)}
cells.update((1,y,0) for y in range(2))
cells.update((-1,y,3) for y in range(2))
vv=[];ff=[];ii={}
for cell in sorted(cells):
    for d,quad in sides:
        if tuple(a+b for a,b in zip(cell,d)) in cells:continue
        ids=[]
        for j in quad:
            p=tuple(a+b for a,b in zip(cell,corners[j]))
            if p not in ii:ii[p]=len(vv);vv.append((p[0]+80,p[1],p[2]))
            ids.append(ii[p])
        ff.append(tuple(ids))
double=mb.create_mesh(ctx,"Double_Shoulder_Master",vv,ff,[])
ctx.view_layer.objects.active=double;double.select_set(True)
ctx.view_layer.update()
ms.mode="TWO";ms.axis="Z";ms.auto_plane=False;ms.plane=2.;ms.margin=.5
ms.insert_min_width=.125;ms.insert_localize=False
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
assert bpy.ops.cic.mold_path()=={"FINISHED"},ms.path_summary
assert "LOWER: blocked" in ms.path_summary and "UPPER: blocked" in ms.path_summary,ms.path_summary
orig=[double,ms.lower,ms.upper]
saved=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices]) for o in orig]
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
assert bpy.ops.cic.mold_multi()=={"FINISHED"},ms.multi_summary
assert ms.multi_summary.startswith("4部品：取り外し順合格"),ms.multi_summary
assert len(bpy.data.objects)==n+4 and len(bpy.data.meshes)==nm+4
parts=mb.multi_objects(ms)
assert abs(mi.volume(parts[0])+mi.volume(parts[1])-mi.volume(orig[1]))<1e-5
assert abs(mi.volume(parts[2])+mi.volume(parts[3])-mi.volume(orig[2]))<1e-5
for o,(matrix,verts) in zip(orig,saved):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts
assert not any(o.name.startswith(("CIC_multi_","CIC_insert_")) for o in bpy.data.objects)
assert bpy.ops.cic.mold_multi_recheck()=={"FINISHED"} and ms.multi_summary.startswith("再探索：4部品"),ms.multi_summary
master_shape,part_shapes=mb.multi_shapes(ctx,ms)
res=mm.solve_order(master_shape,part_shapes)
assert res["status"]=="clear_path" and sorted(res["order"])==list(range(4)),res
# Reverse the input list: order is searched rather than imposed by input.
rev=mm.solve_order(master_shape,part_shapes[::-1])
assert rev["status"]=="clear_path" and len(rev["order"])==4,rev
assert mm.solve_order(master_shape,part_shapes,seconds=0)["status"]=="unknown"
# Independent forced-order and impossible fixed-direction fixtures.
# A lies to the left of B. A+X cannot pass B; B+X can leave first.
def order_box(x,y,z):
    vv=[(x+a,y+b,z+c) for a,b,c in corners]
    ff=[(quad[0],quad[1],quad[2]) for _,quad in sides]+[(quad[0],quad[2],quad[3]) for _,quad in sides]
    return vv,ff
far=order_box(0,10,0);aa=order_box(0,0,0);bb=order_box(2,0,0)
forced=mm.solve_order(far,[("A",aa,"X","UPPER"),("B",bb,"X","UPPER")])
assert forced["status"]=="clear_path" and forced["names"]==["B","A"],forced
cycle=mm.solve_order(far,[("A",aa,"X","UPPER"),("B",bb,"X","LOWER")])
assert cycle["status"]=="blocked",cycle
assert bpy.ops.cic.mold_multi_visibility()=={"FINISHED"}
assert all(o.hide_get() for o in orig[1:]) and not any(o.hide_get() for o in parts)
assert bpy.ops.cic.mold_multi_visibility(show_original=True)=={"FINISHED"}
assert not any(o.hide_get() for o in orig[1:]) and all(o.hide_get() for o in parts)
assert bpy.ops.cic.mold_multi_visibility()=={"FINISHED"}
ctx.view_layer.update()
assert bpy.ops.cic.mold_preview(multi_mode=True)=={"FINISHED"}
assert mb._preview["kind"]=="MULTI" and mb._preview["stages"]==4
samples=[]
for k in range(5):
    ctx.window_manager.cic_mold_preview_factor=k/4
    samples.append([a.copy() for _,a in mb.preview_lines(ctx)])
for i in range(4):
    for j in range(4):
        if i==j:assert not np.allclose(samples[i][j],samples[i+1][j])
        else:assert np.array_equal(samples[i][j],samples[i+1][j])
ctx.window_manager.cic_mold_preview_factor=0.
assert all(np.array_equal(a,b) for (_,a),b in zip(mb.preview_lines(ctx),samples[0]))
assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
print("CIC_MULTI_NATIVE "+json.dumps({"version":bpy.app.version_string,"parts":4,
    "order":mb.multi_order_text(ms),"path_checks":res["path_checks"],"reversed_input":True,"forced_order":True,"fixed_direction_cycle":True,
    "reverse_preview":True,"original_unchanged":True,"cleanup":True,"timeout_unknown":True},ensure_ascii=False),flush=True)
# Unified thickness selection: independent direct results must match the
# operator aggregation for each registered assembly.
assembly_checks=[]
for target,objs in (
    ("BASE",[ms.lower,ms.upper]),
    ("INSERT",[ms.insert_other,ms.insert_body,ms.insert_piece]),
    ("MULTI",mb.multi_objects(ms)),
    ("KEYS",[ms.key_female,ms.key_body,ms.key_insert])):
    expected=[inspect_thickness(*mb.snapshot(ctx,o),.25) for o in objs]
    assert all(q["status"]=="sampled" for q in expected),expected
    ms.thickness_target=target
    assert not ms.thickness_detail and not cic._overlay
    assert bpy.ops.cic.mold_thickness(target=target)=={"FINISHED"},ms.thickness_summary
    thin=sum(len(q["hits"]) for q in expected)
    checked=sum(q["checked"] for q in expected)
    total=sum(q["faces"] for q in expected)
    assert f"{len(objs)} 部品" in ms.thickness_summary and f"薄い面 {thin}" in ms.thickness_summary
    assert f"{checked}/{total} 面" in ms.thickness_summary and "未完了 0" in ms.thickness_summary
    assert len(ms.thickness_detail.splitlines())==len(objs)
    assert all(o.name in ms.thickness_detail for o in objs)
    assert (cic._overlay.get("total",0)==thin),cic._overlay.get("total")
    assembly_checks.append(dict(target=target,parts=len(objs),thin=thin,checked=checked,total=total))
# Call the real panel's draw methods using an instrumented layout. This
# tests navigation and RNA/operator property usage, not visual readability.
class LayoutProbe:
    def __init__(self):self.ops=[];self.props=[]
    def label(self,**kwargs):pass
    def box(self):return self
    def row(self,**kwargs):return self
    def prop(self,obj,prop,**kwargs):
        assert hasattr(obj,prop),prop
        self.props.append(prop)
    def operator(self,name,**kwargs):
        namespace,op=name.split(".")
        rna=getattr(getattr(bpy.ops,namespace),op).get_rna_type()
        self.ops.append(name)
        class Proxy:
            def __setattr__(self,key,value):
                assert key in rna.properties,key
        return Proxy()
class PanelProbe:
    draw_design=mb.CIC_PT_mold.draw_design
    draw_parts=mb.CIC_PT_mold.draw_parts
    draw_check=mb.CIC_PT_mold.draw_check
stage_ops={}
for stage in ("DESIGN","PARTS","CHECK"):
    ctx.window_manager.cic_mold_ui_stage=stage
    panel=PanelProbe();panel.layout=LayoutProbe()
    mb.CIC_PT_mold.draw(panel,ctx)
    stage_ops[stage]=panel.layout.ops
    assert "cic_mold_ui_stage" in panel.layout.props
assert "cic.mold" in stage_ops["DESIGN"] and "cic.mold_multi" not in stage_ops["DESIGN"]
assert "cic.mold_multi" in stage_ops["PARTS"] and "cic.mold_keys" in stage_ops["PARTS"]
assert "cic.mold_thickness" in stage_ops["CHECK"] and "cic.mold_preview" in stage_ops["CHECK"]
assert "cic.mold_keys" not in stage_ops["CHECK"]
print("CIC_WORKFLOW_NATIVE "+json.dumps({"version":bpy.app.version_string,
    "assemblies":assembly_checks,"stage_ops":stage_ops,"target_invalidation":True},ensure_ascii=False),flush=True)
# Four-part registration: preserve the raw partition and test the same
# order / preview / thickness workflow on all four actual keyed solids.
raw=mb.multi_objects(ms)
saved=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices],mi.volume(o)) for o in raw]
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
ms.key_style="ROUND";ms.key_width=.125;ms.key_depth=.125;ms.key_clearance=.03125
assert bpy.ops.cic.mold_multi_keys()=={"FINISHED"},ms.multi_key_summary
assert ms.multi_key_summary.startswith("キー 4 個生成"),ms.multi_key_summary
assert len(bpy.data.objects)==n+4 and len(bpy.data.meshes)==nm+4
assert mb.multi_raw_objects(ms)==raw
for o,(matrix,verts,vol) in zip(raw,saved):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts and mi.volume(o)==vol
parts=mb.multi_objects(ms)
assert all(o.get("cic_key_style")=="ROUND" for o in parts)
assert not any(o.name.startswith(("CIC_multi_key_","CIC_insert_","CIC_key_")) for o in bpy.data.objects)
assert bpy.ops.cic.mold_multi_recheck()=={"FINISHED"} and ms.multi_summary.startswith("再探索：4部品"),ms.multi_summary
assert bpy.ops.cic.mold_multi_visibility(show_keyless=True)=={"FINISHED"}
assert not any(o.hide_get() for o in raw) and all(o.hide_get() for o in parts)
assert bpy.ops.cic.mold_multi_visibility()=={"FINISHED"}
assert all(o.hide_get() for o in raw) and not any(o.hide_get() for o in parts)
ctx.view_layer.update()
assert bpy.ops.cic.mold_preview(multi_mode=True)=={"FINISHED"}
assert mb._preview["stages"]==4
ctx.window_manager.cic_mold_preview_factor=0.
initial=[a.copy() for _,a in mb.preview_lines(ctx)]
ctx.window_manager.cic_mold_preview_factor=1.
assert all(not np.allclose(a,b) for a,(_,b) in zip(initial,mb.preview_lines(ctx)))
ctx.window_manager.cic_mold_preview_factor=0.
assert all(np.array_equal(a,b) for a,(_,b) in zip(initial,mb.preview_lines(ctx)))
assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
assert bpy.ops.cic.mold_thickness(target="MULTI")=={"FINISHED"},ms.thickness_summary
assert "4 部品" in ms.thickness_summary and "未完了 0" in ms.thickness_summary,ms.thickness_summary
assert all(o.name in ms.thickness_detail for o in parts)
summary=ms.thickness_summary
# Failed regeneration must keep the previous complete keyed set.
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
ms.key_width=100.
assert bpy.ops.cic.mold_multi_keys()=={"FINISHED"},ms.multi_key_summary
assert ms.multi_key_summary.startswith("候補なし"),ms.multi_key_summary
assert mb.multi_objects(ms)==parts and mb.multi_raw_objects(ms)==raw
assert len(bpy.data.objects)==n and len(bpy.data.meshes)==nm
print("CIC_MULTI_KEYS_NATIVE "+json.dumps({"version":bpy.app.version_string,"keys":4,"order":mb.multi_order_text(ms),
    "thickness":summary,"reverse_preview":True,"raw_comparison":True,"cleanup":True,"failed_regeneration_preserved":True},ensure_ascii=False),flush=True)
# Opposing local shoulders on a longer core. Compare the new refinement
# against its own verified slab baseline, not an unrelated model.
cells={(0,y,z) for y in range(5) for z in range(4)}
cells.add((1,2,0));cells.add((-1,2,3))
vv=[];ff=[];ii={}
for cell in sorted(cells):
    for d,quad in sides:
        if tuple(a+b for a,b in zip(cell,d)) in cells:continue
        ids=[]
        for j in quad:
            p=tuple(a+b for a,b in zip(cell,corners[j]))
            if p not in ii:ii[p]=len(vv);vv.append((p[0]+96,p[1],p[2]))
            ids.append(ii[p])
        ff.append(tuple(ids))
double_local=mb.create_mesh(ctx,"Double_Local_Shoulder",vv,ff,[])
ctx.view_layer.objects.active=double_local;double_local.select_set(True)
ctx.view_layer.update()
ms.mode="TWO";ms.axis="Z";ms.auto_plane=False;ms.plane=2.;ms.margin=.5
ms.insert_min_width=.125;ms.insert_localize=True
assert bpy.ops.cic.mold(make=True)=={"FINISHED"},ms.summary
original=[double_local,ms.lower,ms.upper]
saved=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices]) for o in original]
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
q=mm.search_two_inserts(ctx,*original,"Z",.125,seconds=90,localize=True)
assert q["status"]=="clear_path",q
assert q["localized"] and q["insert_volume"]<q["baseline_volume"],q
assert len(bpy.data.objects)==n+4 and len(bpy.data.meshes)==nm+4
assert not any(o.name.startswith(("CIC_multi_","CIC_insert_")) for o in bpy.data.objects)
parts=q["objects"]
assert abs(mi.volume(parts[0])+mi.volume(parts[1])-mi.volume(original[1]))<1e-5
assert abs(mi.volume(parts[2])+mi.volume(parts[3])-mi.volume(original[2]))<1e-5
for o,(matrix,verts) in zip(original,saved):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts
res=mm.solve_order(mb.snapshot(ctx,double_local),[(str(i),mb.snapshot(ctx,o),*d) for i,(o,d) in enumerate(zip(parts,q["directions"]))])
assert res["status"]=="clear_path" and len(res["order"])==4,res
print("CIC_MULTI_LOCAL_NATIVE "+json.dumps({"version":bpy.app.version_string,
    "baseline_volume":q["baseline_volume"],"local_volume":q["insert_volume"],
    "insert_volumes":q["insert_volumes"],"ratio":q["insert_volume"]/q["baseline_volume"],
    "refinement_trials":q["refinement_trials"],"order":res["order"],
    "cleanup":True,"original_unchanged":True}),flush=True)
# Integrate local refinement with all four registration keys. Use the
# actual localized solids, not a second artificial slab fixture.
ms.multi_master=double_local;ms.multi_lower=original[1];ms.multi_upper=original[2]
ms.multi_lb,ms.multi_li,ms.multi_ub,ms.multi_ui=parts
ms.multi_raw_lb=ms.multi_raw_li=ms.multi_raw_ub=ms.multi_raw_ui=None
ms.multi_directions=json.dumps(q["directions"]);ms.multi_order=json.dumps(q["order"])
local_raw=parts.copy()
local_saved=[(o.matrix_world.copy(),[tuple(v.co) for v in o.data.vertices],mi.volume(o)) for o in local_raw]
ms.key_width=.125;ms.key_depth=.125;ms.key_clearance=.03125;ms.key_style="ROUND"
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
assert bpy.ops.cic.mold_multi_keys()=={"FINISHED"},ms.multi_key_summary
assert ms.multi_key_summary.startswith("キー 4 個生成"),ms.multi_key_summary
local_keyed=mb.multi_objects(ms)
assert len(bpy.data.objects)==n+4 and len(bpy.data.meshes)==nm+4
assert mb.multi_raw_objects(ms)==local_raw
for o,(matrix,verts,vol) in zip(local_raw,local_saved):
    assert o.matrix_world==matrix and [tuple(v.co) for v in o.data.vertices]==verts and mi.volume(o)==vol
assert all(o.get("cic_key_style")=="ROUND" for o in local_keyed)
assert bpy.ops.cic.mold_multi_recheck()=={"FINISHED"} and ms.multi_summary.startswith("再探索：4部品"),ms.multi_summary
assert bpy.ops.cic.mold_multi_visibility()=={"FINISHED"}
ctx.view_layer.update()
assert bpy.ops.cic.mold_preview(multi_mode=True)=={"FINISHED"}
assert mb._preview["stages"]==4
ctx.window_manager.cic_mold_preview_factor=0.
initial=[a.copy() for _,a in mb.preview_lines(ctx)]
ctx.window_manager.cic_mold_preview_factor=1.
assert all(not np.allclose(a,b) for a,(_,b) in zip(initial,mb.preview_lines(ctx)))
ctx.window_manager.cic_mold_preview_factor=0.
assert all(np.array_equal(a,b) for a,(_,b) in zip(initial,mb.preview_lines(ctx)))
assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
ms.thickness_min=.125
assert bpy.ops.cic.mold_thickness(target="MULTI")=={"FINISHED"},ms.thickness_summary
assert "4 部品" in ms.thickness_summary and "未完了 0" in ms.thickness_summary,ms.thickness_summary
assert all(o.name in ms.thickness_detail for o in local_keyed)
local_summary=ms.thickness_summary
# The original slab volume is not the keyed baseline: measure actual
# localized inserts before and after adding pegs.
keyed_volume=mi.volume(local_keyed[1])+mi.volume(local_keyed[3])
assert keyed_volume>q["insert_volume"] and keyed_volume<q["baseline_volume"]
assert not any(o.name.startswith(("CIC_multi_key_","CIC_insert_","CIC_key_")) for o in bpy.data.objects)
n=len(bpy.data.objects);nm=len(bpy.data.meshes)
ms.key_width=100.
assert bpy.ops.cic.mold_multi_keys()=={"FINISHED"},ms.multi_key_summary
assert ms.multi_key_summary.startswith("候補なし"),ms.multi_key_summary
assert "指定寸法で候補位置なし" in ms.multi_key_detail and "対象:" in ms.multi_key_detail,ms.multi_key_detail
assert mb.multi_objects(ms)==local_keyed and mb.multi_raw_objects(ms)==local_raw
assert len(bpy.data.objects)==n and len(bpy.data.meshes)==nm
print("CIC_MULTI_LOCAL_KEYS_NATIVE "+json.dumps({"version":bpy.app.version_string,"keys":4,
    "baseline_volume":q["baseline_volume"],"local_volume":q["insert_volume"],"keyed_volume":keyed_volume,
    "order":mb.multi_order_text(ms),"thickness":local_summary,"reverse_preview":True,
    "failed_regeneration_preserved":True,"failure_detail":ms.multi_key_detail,"original_unchanged":True,"cleanup":True},ensure_ascii=False),flush=True)
cic.unregister()
assert not hasattr(bpy.types.Scene,"cic") and not hasattr(bpy.types.Scene,"cic_mold")
assert not mb._preview and mb.preview_invalidate not in bpy.app.handlers.depsgraph_update_post
assert not hasattr(bpy.types.WindowManager,'cic_mold_preview_factor')
assert not hasattr(bpy.types.WindowManager,'cic_mold_ui_stage')
