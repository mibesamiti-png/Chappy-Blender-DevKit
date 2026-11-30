"""R48C: compare built-in Blender operators to exact frozen R48B outputs.
No selection tuning on these development cases; native sampled distances, not Hausdorff proof.
"""
import bpy,bmesh,sys,pathlib,json,math,time,traceback,collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r47p_native'))
import native_acceptance as prior
def edge(a,b):return tuple(sorted((a,b)))
def key(p):return tuple(round(float(x),6) for x in Vector(p))
def ek(a,b):return edge(key(a),key(b))
def snapshot(mesh):return prior.snapshot(mesh)
def edges(v,f):
 return collections.Counter(ek(v[a],v[b]) for p in f for a,b in zip(p,p[1:]+p[:1]))
def build(name,v,f):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();assert not m.validate()
 return m
def sample(mesh):
 mesh.calc_loop_triangles()
 v=[p.co.copy() for p in mesh.vertices];f=[tuple(t.vertices) for t in mesh.loop_triangles]
 pts=list(v)
 for a,b,c in f:
  A,B,C=v[a],v[b],v[c];pts.extend([(A+B)/2,(B+C)/2,(C+A)/2,(A+B+C)/3])
 return BVHTree.FromPolygons(v,f,all_triangles=True),pts,f
def distances(tree,pts):
 d=[tree.find_nearest(p)[3] for p in pts];assert all(x is not None and math.isfinite(x) for x in d)
 d.sort();return {'max':max(d),'p95':d[math.ceil(.95*len(d))-1],'rms':math.sqrt(sum(x*x for x in d)/len(d))}
def assess(m,reference,base,protected,locked,detail):
 v,f=snapshot(m);a=prior.audit(v,f);e=edges(v,f);keys={key(p) for p in v}
 m.calc_loop_triangles();areas=[t.area for t in m.loop_triangles]
 tree,pts,tri=sample(m);ref_tree,ref_pts=reference
 angles=[]
 for p in tri:
  for i in range(3):
   x=Vector(v[p[i-1]])-Vector(v[p[i]]);y=Vector(v[p[(i+1)%3]])-Vector(v[p[i]])
   angles.append(math.degrees(x.angle(y,0)))
 topology=(a['boundary']==32 and a['euler']==0 and a['components']==1 and a['invalid_links']==a['nonmanifold']==0 and a['winding'])
 tess=prior.audit(v,tri);tess_ok=all(tess[k]==a[k] for k in ('boundary','euler','components','invalid_links','nonmanifold','winding')) and min(areas)>1e-10
 return dict(**a,triangles=sum(len(p)==3 for p in f),ngons=sum(len(p)>4 for p in f),topology_ok=topology,tessellation_ok=tess_ok,
  boundary_exact={e for e,n in e.items() if n==1}==base,protected_edges=len(protected&set(e)),locked_retained=locked<=keys,detail_retained=detail<=keys,
  min_native_angle=min(angles),to_raw=distances(ref_tree,pts),from_raw=distances(tree,ref_pts))
def dissolve(m,protected,locked,base,deg):
 bm=bmesh.new()
 try:
  bm.from_mesh(m);bm.normal_update()
  boundary_verts={p for e in base for p in e};fixed=locked|boundary_verts|{p for e in protected for p in e}
  es=[e for e in bm.edges if not e.is_boundary and ek(*[v.co for v in e.verts]) not in protected and not any(key(v.co) in locked for v in e.verts)]
  vs=[v for v in bm.verts if key(v.co) not in fixed]
  start=time.perf_counter()
  bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(deg),use_dissolve_boundaries=False,verts=vs,edges=es,delimit={'NORMAL'})
  elapsed=time.perf_counter()-start
  bm.to_mesh(m);m.update();return elapsed
 finally:bm.free()
def join(m,protected,influence):
 obj=bpy.data.objects.new('R48C_edit',m);bpy.context.collection.objects.link(obj)
 try:
  bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
  for e in m.edges:
   e.use_seam=ek(*[m.vertices[i].co for i in e.vertices]) in protected
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
  start=time.perf_counter()
  result=bpy.ops.mesh.tris_convert_to_quads(face_threshold=math.radians(40),shape_threshold=math.radians(40),topology_influence=influence,seam=True)
  elapsed=time.perf_counter()-start
  bpy.ops.object.mode_set(mode='OBJECT');assert 'FINISHED' in result;return elapsed
 finally:
  if obj.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
  bpy.data.objects.remove(obj,do_unlink=True)
def main():
 metadata=json.loads((R/'protection.json').read_text());report={'blender':bpy.app.version_string,'cases':{}}
 for name,meta in metadata.items():
  row={};report['cases'][name]=row
  raw_v,raw_f=prior.read_obj(R/(name+'_raw.obj'));raw=build(name+'_reference',raw_v,raw_f)
  rv,rf=snapshot(raw);base={e for e,n in edges(rv,rf).items() if n==1};protected={ek(rv[a],rv[b]) for a,b in meta['protected_edges']};locked={key(rv[i]) for i in meta['locked']};detail={key(rv[i]) for i in meta['detail']}
  assert len(base)==len(protected)==32 and len(locked)==len(detail)==1
  tree,pts,_=sample(raw);ref=(tree,pts)
  for mode in ('raw','clean','strict','relaxed','dissolve_exact','dissolve_default','clean_join_default','clean_join_flow','pipeline_default','pipeline_flow'):
   m=None
   try:
    source=mode if mode in ('raw','clean','strict','relaxed') else ('clean' if mode.startswith('clean_join') else 'raw')
    v,f=prior.read_obj(R/(name+'_'+source+'.obj'));m=build(name+'_'+mode,v,f);dt=jt=None
    if mode.startswith('dissolve') or mode.startswith('pipeline'):dt=dissolve(m,protected,locked,base,0.001 if mode=='dissolve_exact' else 5)
    if mode.startswith('clean_join') or mode.startswith('pipeline'):jt=join(m,protected,1.0 if mode.endswith('flow') else 0.0)
    a=assess(m,ref,base,protected,locked,detail);a.update(dissolve_seconds=dt,join_seconds=jt)
    a['geometry_guard']=a['topology_ok'] and a['tessellation_ok'] and a['boundary_exact'] and a['protected_edges']==32 and a['locked_retained'] and a['detail_retained']
    row[mode]=a
    if source==mode:assert a['geometry_guard'],(name,mode,a)
   except Exception as exc:
    row[mode]={'error':traceback.format_exc()}
   finally:
    if m is not None:bpy.data.meshes.remove(m)
  bpy.data.meshes.remove(raw)
  print('R48C_CASE',name,json.dumps(row,allow_nan=False),flush=True)
 report['complete']=all(len(r)==10 and all('error' not in x for x in r.values()) for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2,allow_nan=False))
 print('R48C_COMPLETE',report['complete'],flush=True);assert report['complete']
if __name__=='__main__':main()
