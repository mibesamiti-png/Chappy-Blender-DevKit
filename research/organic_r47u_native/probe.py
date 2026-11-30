"""R47U: actual two-bone linear-blend Armature vs analytic reference, fixed inputs."""
import bpy, math, pathlib, json, sys, hashlib, traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r47p_native'))
import native_acceptance as prior
CASES={'joint7':(7,1.05,.16,.18,.10,.3,3),'joint9':(9,.82,-.22,-.18,.12,1.1,2),'joint11':(11,1.2,.14,.09,.16,2.0,5),'joint13':(13,.9,.22,-.12,.22,2.6,10)}
POSES=[0,-35,35,-60,60,-20,20]
def chart(cfg):
 n,sy,sh,shift,phase,axis,j=cfg
 c,s=math.cos(axis),math.sin(axis)
 uv=[]
 for k in range(n):
  t=2*math.pi*k/n+.07*math.sin(3*2*math.pi*k/n+phase);y=sy*math.sin(t);x=math.cos(t)+sh*y;uv.append((x*c-y*s,x*s+y*c))
 uv.append((shift*c-.03*s,shift*s+.03*c));return uv
def rest(uv):
 return [(x,y,.08*x*y+.06*(x*x-y*y)) for x,y in uv]
def weight(y):
 t=max(0,min(1,(y+.65)/1.3));return t*t*(3-2*t)
def reference(v,p):
 x,y,z=v;w=weight(y);a=math.radians(p);c,s=math.cos(a),math.sin(a)
 return Vector((x,(1-w)*y+w*(c*y-s*z),(1-w)*z+w*(s*y+c*z)))
def faces(n,j):
 return [[n,j,(j+1)%n]]+[[n,(j+i)%n,(j+i+1)%n,(j+i+2)%n] for i in range(1,n,2)]
def run(name,cfg,row):
 n,*_,j=cfg;v=rest(chart(cfg));f=faces(n,j)
 source=prior.audit(v,f);assert source['boundary']==n and source['quads']==(n-1)//2 and source['invalid_links']==source['nonmanifold']==0
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(v,[],f);mesh.update();assert not mesh.validate()
 obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
 rigdata=bpy.data.armatures.new(name+'_rig');rig=bpy.data.objects.new(name+'_rig',rigdata);bpy.context.collection.objects.link(rig)
 try:
  bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
  for bone,head,tail in [('Fixed',(0,-1,0),(0,0,0)),('Bend',(0,0,0),(0,1,0))]:
   b=rigdata.edit_bones.new(bone);b.head=head;b.tail=tail
  bpy.ops.object.mode_set(mode='OBJECT')
  a=obj.vertex_groups.new(name='Fixed');b=obj.vertex_groups.new(name='Bend')
  for i,xyz in enumerate(v):
   w=weight(xyz[1]);a.add([i],1-w,'REPLACE');b.add([i],w,'REPLACE')
  mod=obj.modifiers.new('Actual LBS','ARMATURE');mod.object=rig;mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.use_deform_preserve_volume=False
  pb=rig.pose.bones['Bend'];pb.rotation_mode='XYZ'
  row['poses']={}
  for p in POSES:
   pb.rotation_euler=(math.radians(p),0,0);bpy.context.view_layer.update()
   ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
   try:
    vv,ff=prior.snapshot(em);audit=prior.audit(vv,ff);assert audit==source and ff==[tuple(x) for x in f]
    err=max((Vector(x)-reference(y,p)).length for x,y in zip(vv,v))
    em.calc_loop_triangles();areas=[t.area for t in em.loop_triangles]
    positive=all((Vector(vv[t.vertices[1]])-Vector(vv[t.vertices[0]])).cross(Vector(vv[t.vertices[2]])-Vector(vv[t.vertices[0]])).z>1e-9 for t in em.loop_triangles)
    row['poses'][str(p)]={'max_reference_error':err,'min_triangle_area':min(areas),'positive_xy':positive,'audit':audit}
    assert err<2e-6 and positive and min(areas)>1e-10
   finally:ev.to_mesh_clear()
 finally:
  if rig.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
  bpy.data.objects.remove(obj,do_unlink=True);bpy.data.objects.remove(rig,do_unlink=True);bpy.data.meshes.remove(mesh);bpy.data.armatures.remove(rigdata)
def main():
 report={'blender':bpy.app.version_string,'probe_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'cases':{}}
 for name,cfg in CASES.items():
  row={};report['cases'][name]=row
  try:run(name,cfg,row);row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':main()
