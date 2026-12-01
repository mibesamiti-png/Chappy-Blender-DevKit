"""R48V: compare fixed direct 4-to-8 quad transition with R48S archived cage.
Same sampled boundary, adjacent patches, weight field, poses; fewer faces.
"""
import bpy, pathlib, sys, json, math, collections, importlib.util, traceback, hashlib
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
s=load('r48s',R.parent/'organic_r48s_native'/'experiment.py')
u=load('r48u',R.parent/'organic_r48u_native'/'experiment.py')
k=s.k;p=s.p
def direct_strip(tree,left,right):
 # Boundary polygon: left 5 samples, right 9, plus two end midpoints.
 # Pair each two low-side segments with four high-side segments.
 # Each half is a 10-sided disk (including end/separator midpoint), filled
 # using one interior vertex and five quads. One shared separator midpoint.
 L=s.samples(tree,left,4);H=s.samples(tree,right,8)
 v=L+H
 for i in (0,2,4):
  j=i*2;v.append(k.project(tree,(L[i][0]+H[j][0])/2,(L[i][1]+H[j][1])/2))
 f=[]
 for h in range(2):
  a=h*2;b=h*4
  loop=[a,14+h,5+b,6+b,7+b,8+b,9+b,15+h,a+2,a+1]
  # 10-sided polygon, five quads around center.
  # Fixed phase. Collinear boundary triples may degrade native tessellation;
  # the unchanged projected triangle gate must reject a degenerate result.
  loop=loop[1:]+loop[:1]
  center=len(v);xy=[v[i] for i in loop]
  v.append(k.project(tree,sum(t[0] for t in xy)/len(xy),sum(t[1] for t in xy)/len(xy)))
  for j in range(0,10,2):f.append((loop[j],loop[(j+1)%10],loop[(j+2)%10],center))
 a=k.audit.audit(v,f)
 assert a['vertices']==19 and a['quads']==a['faces']==10 and a['boundary']==16 and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding'],a
 return v,f,a,L,H
def strip_quality(tree,v,f):
 m=k.make_mesh('R48V_quality',v,[],f)
 try:
  m.calc_loop_triangles();vv,ff=k.audit.snapshot(m)
  projected=[];pts=[Vector(pt) for pt in vv]
  for t in m.loop_triangles:
   a,b,c=[Vector(vv[i]) for i in t.vertices]
   projected.append((b-a).cross(c-a).z);pts.extend([(a+b)/2,(b+c)/2,(c+a)/2,(a+b+c)/3])
  return {'min_projected_double_area':min(projected),'source_max':max(tree.find_nearest(pt)[3] for pt in pts)}
 finally:bpy.data.meshes.remove(m)
def alternative(name,path):
 # Use the first 18 archived faces (strip), then the 16/32 adjacent faces.
 # Compact adjacent regions from archive; do not regenerate them.
 v,f=k.audit.read_obj(path);assert len(v)==83 and len(f)==66
 tree=k.reference();left,right,_=s.fixture(name=='curved')
 strip=direct_strip(tree,left,right);sv,sf=strip[:2]
 q=strip_quality(tree,sv,sf)
 if q['min_projected_double_area']<=1e-9 or q['source_max']>.025:return None,{'status':'REJECTED','strip_quality':q}
 regions=[]
 for faces,expected in ((f[18:34],strip[3]),(f[34:],strip[4])):
  used=sorted({i for face in faces for i in face});remap={i:j for j,i in enumerate(used)}
  cv=[v[i] for i in used];cf=[tuple(remap[i] for i in face) for face in faces]
  sv,sf,reg,ids=s.attach(sv,sf,(cv,cf),expected);regions.append(reg)
 a=k.audit.audit(sv,sf)
 assert a['vertices']==75 and a['quads']==a['faces']==58 and a['boundary']==32 and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding'],a
 ex=p.exact_check(sv,sf)
 if ex['hits']:return None,{'status':'REJECTED','strip_quality':q,'exact':ex}
 out=R/(name+'_alternative.obj');out.write_text('o '+out.stem+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in sv)+''.join('f '+' '.join(str(i+1) for i in face)+'\n' for face in sf))
 return out,{'status':'ACCEPTED','strip_quality':q,'topology':a,'exact':ex}
def measure(path):
 v,f=k.audit.read_obj(path);mesh=k.make_mesh('R48V_cage',v,[],f);obj=bpy.data.objects.new(path.stem,mesh);bpy.context.scene.collection.objects.link(obj)
 arm,tip,axis=u.rig()
 try:
  rest,faces=k.audit.snapshot(mesh);groups=[obj.vertex_groups.new(name=n) for n in ('Root','Tip')]
  for i,pt in enumerate(rest):
   w=u.weight(pt[0]);groups[0].add([i],1-w,'REPLACE');groups[1].add([i],w,'REPLACE')
  mod=obj.modifiers.new('Native LBS','ARMATURE');mod.object=arm;mod.use_deform_preserve_volume=False
  sub=obj.modifiers.new('Native SubD','SUBSURF');sub.levels=1;sub.boundary_smooth='PRESERVE_CORNERS'
  owners=collections.Counter(tuple(sorted((i,j))) for face in f for i,j in zip(face,face[1:]+face[:1]))
  degree=collections.Counter(i for e in owners for i in e);border={i for e,n in owners.items() if n==1 for i in e}
  val=collections.Counter(degree[i] for i in degree if i not in border)
  result={'vertices':len(rest),'quads':len(faces),'interior_valence':dict(val),'extraordinary':sum(n for d,n in val.items() if d!=4),'poses':{}}
  for deg in u.POSES:
   angle=math.radians(deg);tip.rotation_axis_angle=(angle,*axis);row={}
   for lev in (0,1):
    sub.show_viewport=bool(lev);bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
    try:
     a,vv,ff=u.metrics(em,rest if lev==0 else None);assert len(ff)==len(faces)*4**lev
     if lev==0:
      err=max((Vector(pt)-u.analytic(r,angle)).length for pt,r in zip(vv,rest));assert err<3e-6
      a['lbs_error']=err;a['exact']=p.exact_check(vv,ff)
      # Same spatial transition region, independent of extraordinary labels.
      ratios=[math.dist(vv[i],vv[j])/math.dist(rest[i],rest[j]) for i,j in owners if abs((rest[i][0]+rest[j][0])/2)<=.4]
      a['transition_all']={'min':min(ratios),'max':max(ratios),'max_abs_log':max(abs(math.log(x)) for x in ratios)}
     row[str(lev)]=a
    finally:ev.to_mesh_clear()
   result['poses'][str(deg)]=row
  assert k.audit.snapshot(mesh)==(rest,faces);return result
 finally:
  bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh);data=arm.data;bpy.data.objects.remove(arm,do_unlink=True);bpy.data.armatures.remove(data)
def main():
 report={'blender':bpy.app.version_string,'source_run':46632675843,'cases':{}}
 files={p.name:p for p in (R/'archived').rglob('*.obj')};assert set(files)=={'straight_merged.obj','curved_merged.obj'}
 for name in ('straight','curved'):
  try:
   path=files[name+'_merged.obj'];alt,status=alternative(name,path);row={'alternative_gate':status,'baseline':measure(path)}
   if alt:row['alternative']=measure(alt)
   report['cases'][name]=row
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48V_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in a for a in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
