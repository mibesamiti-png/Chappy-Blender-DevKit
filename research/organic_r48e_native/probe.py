"""R48E: closed irregular meshes; compare native global remesh/simplification.
Research only. Sampled geometry checks, no exact collision certificate.
"""
import bpy,math,random,pathlib,sys,json,time,hashlib,traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r48c_native'))
import probe as prior
TARGET=160
POLICY=dict(vertices_min=120,vertices_max=200,relative_max=.035,relative_p95=.015,min_angle=5.,quad_ratio=.9)
CASES={'ellipsoid':401,'lobed':419,'dented':443}
def source(name,seed):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1)
 obj=bpy.context.object;obj.name=name+'_raw'
 rng=random.Random(seed)
 for v in obj.data.vertices:
  d=v.co.normalized();q=Vector([rng.uniform(-1,1) for _ in range(3)]);d=(d+.025*(q-d*q.dot(d))).normalized()
  x,y,z=d;theta=math.atan2(y,x)
  r=1.
  if name=='lobed':r+=.13*math.cos(3*theta)*(1-z*z)+.08*math.sin(5*z)
  if name=='dented':r-=.22*math.exp(-((x-.8)**2+(y-.3)**2+(z-.4)**2)/.075)
  v.co=(r*x*(1.18 if name=='ellipsoid' else 1.0),r*y*.85,r*z*1.3)
 obj.data.update();return obj
def digest(m):
 v,f=prior.snapshot(m);return hashlib.sha256(repr((v,f)).encode()).hexdigest()
def save(m,path):
 v,f=prior.snapshot(m)
 path.write_text('o '+path.stem+'\n' + ''.join('v %.12g %.12g %.12g\n'%tuple(p) for p in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
def measure(m,reference,diag):
 v,f=prior.snapshot(m);a=prior.prior.audit(v,f)
 tree,pts,tri=prior.sample(m);rt,rp=reference
 a['tessellation']=prior.prior.audit(v,tri)
 m.calc_loop_triangles();areas=[t.area for t in m.loop_triangles];ang=[]
 for p in tri:
  for i in range(3):
   x=Vector(v[p[i-1]])-Vector(v[p[i]]);y=Vector(v[p[(i+1)%3]])-Vector(v[p[i]])
   ang.append(math.degrees(x.angle(y,0)))
 a.update(min_angle=min(ang),min_area=min(areas),quad_ratio=a['quads']/a['faces'],ngons=sum(len(q)>4 for q in f),to_raw=prior.distances(rt,pts),from_raw=prior.distances(tree,rp))
 a['relative_max']=max(a['to_raw']['max'],a['from_raw']['max'])/diag
 a['relative_p95']=max(a['to_raw']['p95'],a['from_raw']['p95'])/diag
 a['topology_ok']=all(t['boundary']==0 and t['euler']==2 and t['components']==1 and t['invalid_links']==t['nonmanifold']==0 and t['winding'] for t in (a,a['tessellation'])) and a['min_area']>1e-10
 reasons=[]
 if not a['topology_ok']:reasons.append('topology')
 if not POLICY['vertices_min']<=a['vertices']<=POLICY['vertices_max']:reasons.append('budget')
 if a['relative_max']>POLICY['relative_max']:reasons.append('max_error')
 if a['relative_p95']>POLICY['relative_p95']:reasons.append('p95_error')
 if a['min_angle']<POLICY['min_angle']:reasons.append('angle')
 if a['ngons']:reasons.append('ngons')
 a['compression_reasons']=reasons
 a['quad_reasons']=reasons+(['quad_ratio'] if a['quad_ratio']<POLICY['quad_ratio'] else [])
 return a
def run(name,seed):
 raw=source(name,seed);h=digest(raw.data);v,f=prior.snapshot(raw.data)
 diag=Vector(tuple(max(p[i] for p in v)-min(p[i] for p in v) for i in range(3))).length
 tree,pts,_=prior.sample(raw.data);reference=(tree,pts)
 row={'raw':measure(raw.data,reference,diag),'input_sha256':h,'bbox_diagonal':diag,'methods':{}}
 assert row['raw']['topology_ok']
 save(raw.data,R/(name+'_raw.obj'))
 try:
  for method in ('decimate','quadriflow'):
   obj=raw.copy();obj.data=raw.data.copy();bpy.context.collection.objects.link(obj)
   try:
    bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
    t=time.perf_counter()
    if method=='decimate':
     mod=obj.modifiers.new('native_decimate','DECIMATE');mod.ratio=min(1.,2*(TARGET-2)/len(f))
     bpy.ops.object.modifier_apply(modifier=mod.name)
    else:
     result=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=TARGET,use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,seed=0)
     if 'FINISHED' not in result:raise RuntimeError(str(result))
    elapsed=time.perf_counter()-t
    a=measure(obj.data,reference,diag);a['operator_seconds']=elapsed;row['methods'][method]=a
    save(obj.data,R/(name+'_'+method+'.obj'))
   except Exception:row['methods'][method]={'error':traceback.format_exc()}
   finally:
    mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True)
    if mesh.users==0:bpy.data.meshes.remove(mesh)
  row['input_unchanged']=digest(raw.data)==h;assert row['input_unchanged']
  for task in ('compression','quad'):
   row[task+'_selected']='UNCHANGED'
   order=('decimate','quadriflow') if task=='compression' else ('quadriflow','decimate')
   for method in order:
    a=row['methods'][method]
    if 'error' not in a and not a[task+'_reasons']:
     row[task+'_selected']=method;break
  return row
 finally:
  mesh=raw.data;bpy.data.objects.remove(raw,do_unlink=True)
  if mesh.users==0:bpy.data.meshes.remove(mesh)
def main():
 report={'blender':bpy.app.version_string,'policy':POLICY,'target':TARGET,'cases':{}}
 for name,seed in CASES.items():
  try:report['cases'][name]=run(name,seed)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48E_CASE',name,json.dumps(report['cases'][name],allow_nan=False),flush=True)
 report['complete']=all('error' not in r and len(r['methods'])==2 and all('error' not in a for a in r['methods'].values()) for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2,allow_nan=False))
 print('R48E_COMPLETE',report['complete'],flush=True);assert report['complete']
if __name__=='__main__':main()
