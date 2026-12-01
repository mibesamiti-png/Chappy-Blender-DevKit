"""R48U: bounded native armature bending of archived 4-to-8 transitions.
No regeneration or optimization; synthetic open chart, not anatomy.
"""
import bpy, pathlib, sys, json, math, collections, importlib.util, traceback, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48p',R.parent/'organic_r48p_native'/'experiment.py')
p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;spec.loader.exec_module(p)
k=p.k
POSES=(0,30,60,-45)
def weight(x):
 t=max(0.,min(1.,(x+.4)/.8));return t*t*(3-2*t)
def analytic(pt,angle):
 x,y,z=pt;c=math.cos(angle);s=math.sin(angle);w=weight(x)
 # World +Y axis, pivot at origin.
 return Vector((x*(1-w)+w*(c*x+s*z),y,z*(1-w)+w*(-s*x+c*z)))
def rig():
 data=bpy.data.armatures.new('R48U_rig');obj=bpy.data.objects.new('R48U_rig',data);bpy.context.scene.collection.objects.link(obj)
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.object.mode_set(mode='EDIT')
 root=data.edit_bones.new('Root');root.head=(-1,0,0);root.tail=(0,0,0)
 tip=data.edit_bones.new('Tip');tip.head=(0,0,0);tip.tail=(1,0,0);tip.parent=root;tip.use_connect=True
 bpy.ops.object.mode_set(mode='OBJECT')
 # Derive local rotation axis from the actual rest bone matrix.
 axis=obj.data.bones['Tip'].matrix_local.to_3x3().inverted()@Vector((0,1,0))
 tip=obj.pose.bones['Tip'];tip.rotation_mode='AXIS_ANGLE'
 return obj,tip,axis
def metrics(mesh,rest=None):
 v,f=k.audit.snapshot(mesh);a=k.audit.audit(v,f)
 assert a['euler']==1 and a['components']==1 and a['quads']==a['faces'] and a['nonmanifold']==a['invalid_links']==0 and a['winding']
 mesh.calc_loop_triangles();tri=[tuple(t.vertices) for t in mesh.loop_triangles]
 assert all(t.area>1e-10 for t in mesh.loop_triangles)
 t=k.audit.audit(v,tri);assert all(t[x]==a[x] for x in ('euler','components','nonmanifold','invalid_links','winding'))
 tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
 flags=sum(i<j and not set(tri[i]).intersection(tri[j]) for i,j in tree.overlap(tree))
 angles=[];edges=collections.Counter(tuple(sorted((i,j))) for face in f for i,j in zip(face,face[1:]+face[:1]))
 for face in f:
  pts=[Vector(v[i]) for i in face]
  for i in range(4):angles.append(math.degrees((pts[i-1]-pts[i]).angle(pts[(i+1)%4]-pts[i],0)))
 row={'topology':a,'min_quad_angle':min(angles),'nonincident_bvh_flags':flags,'min_triangle_area':min(t.area for t in mesh.loop_triangles)}
 if rest is not None:
  degree=collections.Counter(i for e in edges for i in e);border={i for e,n in edges.items() if n==1 for i in e}
  poles={i for i in degree if i not in border and degree[i]!=4}
  groups={'pole_incident':[],'transition_other':[],'outside':[]}
  for i,j in edges:
   a0,b0=rest[i],rest[j];ratio=math.dist(v[i],v[j])/math.dist(a0,b0)
   name='pole_incident' if i in poles or j in poles else 'transition_other' if abs((a0[0]+b0[0])/2)<=.4 else 'outside'
   groups[name].append(ratio)
  row['stretch']={name:{'count':len(vals),'min':min(vals),'max':max(vals),'max_abs_log':max(abs(math.log(x)) for x in vals)} for name,vals in groups.items() if vals}
 return row,v,f
def run(path):
 v,f=k.audit.read_obj(path);mesh=k.make_mesh('R48U_cage',v,[],f);obj=bpy.data.objects.new(path.stem,mesh);bpy.context.scene.collection.objects.link(obj)
 arm,tip,axis=rig()
 try:
  rest,faces=k.audit.snapshot(mesh)
  assert len(rest)==83 and len(faces)==66
  groups=[obj.vertex_groups.new(name=n) for n in ('Root','Tip')]
  for i,pt in enumerate(rest):
   w=weight(pt[0]);groups[0].add([i],1-w,'REPLACE');groups[1].add([i],w,'REPLACE')
  mod=obj.modifiers.new('Native LBS','ARMATURE');mod.object=arm;mod.use_deform_preserve_volume=False
  sub=obj.modifiers.new('Native Catmull-Clark','SUBSURF');sub.levels=1;sub.boundary_smooth='PRESERVE_CORNERS'
  result={'archive_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'poses':{}}
  for deg in POSES:
   angle=math.radians(deg);tip.rotation_axis_angle=(angle,*axis)
   row={}
   for level in (0,1):
    sub.show_viewport=bool(level);bpy.context.view_layer.update()
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
    try:
     a,vv,ff=metrics(em,rest if level==0 else None)
     assert len(ff)==66*4**level
     if level==0:
      err=max((Vector(pt)-analytic(r,angle)).length for pt,r in zip(vv,rest));assert err<3e-6,err
      a['lbs_error']=err;a['exact']=p.exact_check(vv,ff)
     row[str(level)]=a
     if deg in (60,-45):
      out=R/(path.stem+'_pose'+str(deg)+'_subd'+str(level)+'.obj')
      out.write_text('o '+out.stem+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in vv)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in ff))
    finally:ev.to_mesh_clear()
   result['poses'][str(deg)]=row
  result['source_unchanged']=k.audit.snapshot(mesh)==(rest,faces);assert result['source_unchanged']
  result['all_cage_exact_clean']=all(not a['0']['exact']['hits'] for a in result['poses'].values())
  result['all_nonincident_bvh_clean']=all(not m['nonincident_bvh_flags'] for a in result['poses'].values() for m in a.values())
  return result
 finally:
  bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
  data=arm.data;bpy.data.objects.remove(arm,do_unlink=True);bpy.data.armatures.remove(data)
def main():
 report={'blender':bpy.app.version_string,'source_run':46632675843,'cases':{}}
 files={p.name:p for p in (R/'archived').rglob('*.obj')};assert set(files)=={'straight_merged.obj','curved_merged.obj'}
 for name,path in sorted(files.items()):
  try:report['cases'][name]=run(path)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48U_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in a for a in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
