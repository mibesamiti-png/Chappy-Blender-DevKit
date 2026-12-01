"""R48K: bounded four-sided guide patch experiment, not a UI add-on.
Native Grid Fill first, chart fallback, identical surface projection and gate.
"""
import bpy, math, pathlib, sys, json, heapq, collections, traceback, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r47p_native'))
import native_acceptance as audit
N=6
CASES={'flat_guide':0.,'curved_guide':.25,'reverse_guide':-.30}
def surface(x,y):
 return .16*x*y+.10*math.cos(2*x)*math.cos(2*y)
def reference():
 n=48;v=[(x,y,surface(x,y)) for j in range(n+1) for i in range(n+1) for x,y in [(-1+2*i/n,-1+2*j/n)]]
 f=[]
 for j in range(n):
  for i in range(n):
   a=j*(n+1)+i;b=a+1;c=b+n+1;d=a+n+1;f.extend([(a,b,c),(a,c,d)])
 return BVHTree.FromPolygons(v,f,all_triangles=True)
def project(tree,x,y):
 p,_,_,_=tree.ray_cast(Vector((x,y,2)),Vector((0,0,-1)),4)
 if p is None:raise ValueError('outside source')
 return tuple(p)
def perimeter():
 return [(i,0) for i in range(N)]+[(N,j) for j in range(N)]+[(i,N) for i in range(N,0,-1)]+[(0,j) for j in range(N,0,-1)]
def xy(i,j):return -1+2*i/N,-1+2*j/N
def guide_y(x,amp):return amp*math.cos(math.pi*x/2)
def key(p):return tuple(round(float(x),6) for x in p)
def edge(a,b):return tuple(sorted((a,b)))
def distseg(p,a,b):
 p,a,b=map(Vector,(p,a,b));d=b-a
 t=max(0.,min(1.,(p-a).dot(d)/d.length_squared)) if d.length_squared else 0.
 return (p-a-t*d).length
def distpath(p,path):return min(distseg(p,a,b) for a,b in zip(path,path[1:]))
def digest(v,f):return hashlib.sha256(repr((v,f)).encode()).hexdigest()
def make_mesh(name,v,e,f):
 m=bpy.data.meshes.new(name);m.from_pydata(v,e,f);m.update();assert not m.validate();return m
def grid_native(tree,bound):
 m=make_mesh('gridfill',bound,[(i,(i+1)%len(bound)) for i in range(len(bound))],[])
 o=bpy.data.objects.new('gridfill',m);bpy.context.collection.objects.link(o)
 try:
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
  bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT')
  result=bpy.ops.mesh.fill_grid(span=N,offset=0,use_interp_simple=False)
  if 'FINISHED' not in result:raise RuntimeError(str(result))
  bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
  fixed={key(p) for p in bound}
  for v in m.vertices:
   if key(v.co) not in fixed:v.co=project(tree,v.co.x,v.co.y)
  m.update();v,f=audit.snapshot(m)
  # Normalize only whole-patch orientation to the prescribed positive-XY convention.
  signed=sum(v[a][0]*v[b][1]-v[b][0]*v[a][1] for q in f for a,b in zip(q,q[1:]+q[:1]))
  if signed<0:f=[q[::-1] for q in f]
  return v,f
 finally:
  if o.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
  bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(m)
def grid_guided(tree,amp):
 v=[]
 for j in range(N+1):
  for i in range(N+1):
   x,y=xy(i,j);y+=guide_y(x,amp)*(1-abs(y));v.append(project(tree,x,y))
 f=[]
 for j in range(N):
  for i in range(N):
   a=j*(N+1)+i;f.append((a,a+1,a+N+2,a+N+1))
 return v,f
def trace(v,f,guide):
 # Connectivity-constrained path; endpoints fixed, boundary detours forbidden.
 owners=collections.Counter(edge(a,b) for q in f for a,b in zip(q,q[1:]+q[:1]))
 border={i for e,n in owners.items() if n==1 for i in e}
 ends=[min(range(len(v)),key=lambda i:math.dist(v[i],p)) for p in (guide[0],guide[-1])]
 assert all(math.dist(v[i],p)<1e-5 for i,p in zip(ends,(guide[0],guide[-1])))
 start,end=ends;adj=collections.defaultdict(list)
 for a,b in owners:
  if any(i in border and i not in ends for i in (a,b)):continue
  mid=(Vector(v[a])+Vector(v[b]))/2
  cost=math.dist(v[a],v[b])+4*distpath(mid,guide);adj[a].append((b,cost));adj[b].append((a,cost))
 d={start:0};prev={};queue=[(0,start)]
 while queue:
  cost,i=heapq.heappop(queue)
  if cost!=d[i]:continue
  if i==end:break
  for j,w in adj[i]:
   if cost+w<d.get(j,math.inf):d[j]=cost+w;prev[j]=i;heapq.heappush(queue,(d[j],j))
 if end not in d:return {'path':[],'guide_error':None}
 ids=[end]
 while ids[-1]!=start:ids.append(prev[ids[-1]])
 path=[v[i] for i in ids[::-1]]
 samples=[Vector(a).lerp(Vector(b),t/8) for a,b in zip(path,path[1:]) for t in range(9)]
 return {'path':ids[::-1],'guide_error':max(max(distpath(p,path) for p in guide),max(distpath(p,guide) for p in samples))}
def gate(tree,v,f,bound,guide):
 a=audit.audit(v,f);edges=collections.Counter(edge(key(v[i]),key(v[j])) for q in f for i,j in zip(q,q[1:]+q[:1]))
 expected={edge(key(p),key(q)) for p,q in zip(bound,bound[1:]+bound[:1])}
 b={e for e,n in edges.items() if n==1}
 m=make_mesh('candidate',v,[],f)
 try:
  m.calc_loop_triangles();tri=[tuple(t.vertices) for t in m.loop_triangles]
  va,fa=audit.snapshot(m);t=audit.audit(va,tri)
  # Fixed graph projection: every native triangle must be positive in XY.
  # Together with simple boundary and manifold disk this guards foldovers.
  projected=[(Vector(va[j])-Vector(va[i])).cross(Vector(va[k])-Vector(va[i])).z for i,j,k in tri]
  pts=[Vector(p) for p in va]
  for i,j,k in tri:pts.extend([(Vector(va[i])+Vector(va[j]))/2,(Vector(va[i])+Vector(va[j])+Vector(va[k]))/3])
  err=max(tree.find_nearest(p)[3] for p in pts);g=trace(va,fa,guide)
  reasons=[]
  if a['euler']!=1 or a['components']!=1 or a['invalid_links'] or a['nonmanifold'] or not a['winding']:reasons.append('topology')
  if t['euler']!=1 or t['invalid_links'] or t['nonmanifold'] or not t['winding']:reasons.append('tessellation')
  if b!=expected:reasons.append('boundary')
  if a['vertices']!=49 or a['quads']!=36 or a['faces']!=36:reasons.append('budget')
  if min(projected)<=1e-9:reasons.append('projected_orientation')
  if err>.025:reasons.append('surface_error')
  if g['guide_error'] is None or g['guide_error']>.025:reasons.append('guide_error')
  return dict(**a,boundary_exact=b==expected,source_sample_error=err,min_projected_double_area=min(projected),**g,reasons=reasons)
 finally:bpy.data.meshes.remove(m)
def save(name,v,f):
 p=R/(name+'.obj');p.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(x) for x in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
def run(name,amp):
 tree=reference();bound=[project(tree,*xy(i,j)) for i,j in perimeter()]
 guide=[project(tree,x,guide_y(x,amp)) for x in [-1+2*i/96 for i in range(97)]]
 h=digest(bound,guide);row={'attempts':{},'selected':'UNCHANGED','fallback_invocations':0}
 for mode in ('native_grid_fill','guided_chart'):
  if mode=='guided_chart':row['fallback_invocations']+=1
  try:
   v,f=grid_native(tree,bound) if mode=='native_grid_fill' else grid_guided(tree,amp)
   a=gate(tree,v,f,bound,guide);row['attempts'][mode]=a;save(name+'_'+mode,v,f)
   if not a['reasons']:
    row['selected']=mode;break
  except Exception:row['attempts'][mode]={'error':traceback.format_exc()}
 row['input_unchanged']=digest(bound,guide)==h;assert row['input_unchanged']
 # No mesh is committed to a user object; isolated outputs only.
 return row
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 tree=reference()
 try:project(tree,0,1.2)
 except ValueError:report['outside_guide_rejected']=True
 else:raise AssertionError('outside guide')
 for name,amp in CASES.items():
  report['cases'][name]=run(name,amp);print('R48K_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all(r['input_unchanged'] and r['fallback_invocations']<=1 and all('error' not in a for a in r['attempts'].values()) for r in report['cases'].values())
 report['accepted']=sum(r['selected']!='UNCHANGED' for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
