"""Native Blender acceptance for the eight frozen R47P synthetic fixtures."""
import bpy, collections, hashlib, json, math, pathlib, sys, traceback
R=pathlib.Path(__file__).resolve().parent
def read_obj(path):
 v=[];f=[]
 for line in path.read_text().splitlines():
  t=line.split()
  if not t:continue
  if t[0]=='v':v.append(tuple(map(float,t[1:])))
  elif t[0]=='f':f.append(tuple(int(i)-1 for i in t[1:]))
  elif t[0] not in ('o','s'):raise ValueError(t[0])
 assert v and f and all(len(p)>=3 and len(set(p))==len(p) and all(0<=i<len(v) for i in p) for p in f)
 assert all(math.isfinite(c) for p in v for c in p)
 return v,f
def audit(v,f):
 edges=collections.Counter(); direction=collections.Counter(); links=[collections.defaultdict(list) for _ in v]; graph=[set() for _ in v]
 for p in f:
  for i,b in enumerate(p):
   a,c=p[i-1],p[(i+1)%len(p)]
   links[b][a].append(c);links[b][c].append(a)
   edges[tuple(sorted((b,c)))]+=1;direction[b,c]+=1;graph[b].add(c);graph[c].add(b)
 invalid=0
 for link in links:
  if not link:invalid+=1;continue
  todo=set(link);stack=[todo.pop()]
  while stack:
   found=set(link[stack.pop()])&todo;todo-=found;stack.extend(found)
  deg=[len(x) for x in link.values()]
  invalid+=bool(todo) or any(d not in (1,2) for d in deg) or deg.count(1) not in (0,2)
 todo=set(range(len(v)));components=0
 while todo:
  stack=[todo.pop()];components+=1
  while stack:
   found=graph[stack.pop()]&todo;todo-=found;stack.extend(found)
 return dict(vertices=len(v),faces=len(f),quads=sum(len(p)==4 for p in f),boundary=sum(n==1 for n in edges.values()),nonmanifold=sum(n>2 for n in edges.values()),euler=len(v)-len(edges)+len(f),components=components,invalid_links=invalid,winding=all(n!=2 or direction[e]==direction[e[::-1]]==1 for e,n in edges.items()))
def snapshot(mesh):
 return [tuple(p.co) for p in mesh.vertices],[tuple(p.vertices) for p in mesh.polygons]
def run(path,row):
 v,f=read_obj(path);base=audit(v,f);negative=path.stem.endswith('_naive')
 assert base['nonmanifold']==0 and base['winding'] and base['components']==1
 assert base['invalid_links']==(24 if negative else 0)
 if not negative:assert base['euler']==1
 row['source']=base
 mesh=bpy.data.meshes.new(path.stem);mesh.from_pydata(v,[],f);mesh.update()
 obj=bpy.data.objects.new(path.stem,mesh);bpy.context.collection.objects.link(obj)
 try:
  assert not mesh.validate(verbose=True)
  nv,nf=snapshot(mesh);assert audit(nv,nf)==base
  mesh.calc_loop_triangles();tri=[tuple(t.vertices) for t in mesh.loop_triangles];areas=[t.area for t in mesh.loop_triangles]
  tess=audit(nv,tri);row['native_tessellation']=tess;row['min_triangle_area']=min(areas)
  for k in ('boundary','euler','components','invalid_links','nonmanifold','winding'):assert tess[k]==base[k],(k,tess[k],base[k])
  # The fixture is a graph over XY. A nonplanar polygon's Blender area
  # need not equal its tessellated 3D area. Compare signed XY area per
  # original face instead, preserving positive area and topology gates.
  def xy_area(poly):
   return .5*math.fsum(nv[a][0]*nv[b][1]-nv[b][0]*nv[a][1] for a,b in zip(poly,poly[1:]+poly[:1]))
  expected=[xy_area(p) for p in nf];by_face=[[] for _ in nf]
  for t,p in zip(mesh.loop_triangles,tri):by_face[t.polygon_index].append(xy_area(p))
  residuals=[abs(math.fsum(vals)-a) for vals,a in zip(by_face,expected)]
  row['max_projected_face_area_residual']=max(residuals)
  row['legacy_3d_area_delta']=abs(math.fsum(areas)-math.fsum(p.area for p in mesh.polygons))
  row['degenerate_triangles']=sum(not math.isfinite(a) or a<=1e-10 for a in areas)
  row['nonpositive_xy_triangles']=sum(a<=1e-10 for vals in by_face for a in vals)
  assert all(a>0 for a in expected)
  assert max(residuals)<1e-8
  assert row['degenerate_triangles']==0 and row['nonpositive_xy_triangles']==0, 'Degenerate or reversed native tessellation'
  if negative:row['subd']='SKIPPED_INVALID_CONTROL';return
  mod=obj.modifiers.new('Native Catmull-Clark','SUBSURF');mod.levels=2;mod.render_levels=2
  bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
  try:
   evv,evf=snapshot(em);sub=audit(evv,evf);row['subd']=sub
   assert all(math.isfinite(c) for p in evv for c in p)
   assert sub['invalid_links']==sub['nonmanifold']==0 and sub['winding']
   assert sub['euler']==base['euler'] and sub['components']==base['components']
   assert sub['boundary']==4*base['boundary'] and sub['quads']==sub['faces']
   em.calc_loop_triangles();assert all(t.area>1e-12 for t in em.loop_triangles)
  finally:ev.to_mesh_clear()
 finally:bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
def main():
 paths=sorted((R/'fixtures').glob('*.obj'))
 assert len(paths)==8
 report={'blender_version':bpy.app.version_string,'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'cases':{}}
 for path in paths:
  row={'sha256':hashlib.sha256(path.read_bytes()).hexdigest()};report['cases'][path.stem]=row
  try:run(path,row);row['status']='EXPECTED_REJECTION' if path.stem.endswith('_naive') else 'PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='NATIVE_PASS' if all(row['status'] in ('PASS','EXPECTED_REJECTION') for row in report['cases'].values()) else 'NATIVE_FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(report['status'],flush=True)
 assert report['status']=='NATIVE_PASS'
if __name__=='__main__':main()
