"""R48J: bounded three-port quad junction, shared IDs and native SubD.
Synthetic junction only. Reuse R48I exact audit and R47P topology audit.
"""
import bpy, math, pathlib, sys, json, importlib.util, traceback, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48i',R.parent/'organic_r48i_native'/'audit.py')
exact=importlib.util.module_from_spec(spec);spec.loader.exec_module(exact)
native=exact.native
N=6
# u cross v = outward normal for every face.
FRAMES=[((1,0,0),(0,1,0),(0,0,1)),((-1,0,0),(0,-1,0),(0,0,1)),((0,1,0),(-1,0,0),(0,0,1)),((0,-1,0),(1,0,0),(0,0,1)),((0,0,1),(1,0,0),(0,1,0)),((0,0,-1),(-1,0,0),(0,1,0))]
PORTS=(0,1,3)
def ring(n):
 return [(i,0) for i in range(n)]+[(n,j) for j in range(n)]+[(i,n) for i in range(n,0,-1)]+[(0,j) for j in range(n,0,-1)]
def make(name):
 V=[];F=[];ids={};interfaces=[]
 def add(p):V.append(tuple(p));return len(V)-1
 def hubkey(frame,i,j):
  n,u,v=frame;return tuple(N*n[k]+(2*i-N)*u[k]+(2*j-N)*v[k] for k in range(3))
 def hubid(frame,i,j):
  key=hubkey(frame,i,j)
  if key not in ids:
   p=Vector(key)/N;ids[key]=add(.65*(.7*p+.3*p.normalized()))
  return ids[key]
 for a,frame in enumerate(FRAMES):
  for i in range(N):
   for j in range(N):
    if a in PORTS and 1<=i<5 and 1<=j<5:continue
    F.append(tuple(hubid(frame,x,y) for x,y in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
 for port in PORTS:
  frame=FRAMES[port];n,u,v=map(Vector,frame);rim=ring(4)
  root=[hubid(frame,i+1,j+1) for i,j in rim];interfaces.append(root)
  center=sum((Vector(V[i]) for i in root),Vector((0,0,0)))/len(root)
  prev=root
  steps=5
  for s in range(1,steps+1):
   t=s/steps;length=1.05 if port!=3 else .85
   shift=Vector((0,.30*t*t,0)) if port!=3 else Vector((0,0,0))
   if name=='offset' and port==0:shift.z=.22*t*t
   radius=(.31 if port!=3 else .35)*(1-.20*t)
   cur=[]
   for k,(i,j) in enumerate(rim):
    x,z=(i-2)/2,(j-2)/2;theta=math.atan2(z,x)
    target=u*(radius*math.cos(theta))+v*(radius*(.82 if name=='offset' else 1)*math.sin(theta))
    off=(1-t)*(Vector(V[root[k]])-center)+t*target
    cur.append(add(center+length*t*n+shift+off))
   F.extend((a,b,d,c) for a,b,c,d in zip(prev,prev[1:]+prev[:1],cur,cur[1:]+cur[:1]))
   prev=cur
  # close branch with same rim IDs and planar square-to-disk cap
  cap={ij:i for ij,i in zip(rim,prev)}
  c=sum((Vector(V[i]) for i in prev),Vector((0,0,0)))/len(prev)
  for i in range(1,4):
   for j in range(1,4):
    x,z=(i-2)/2,(j-2)/2;theta=math.atan2(z,x);rho=max(abs(x),abs(z))
    cap[i,j]=add(c+rho*(u*radius*math.cos(theta)+v*radius*(.82 if name=='offset' else 1)*math.sin(theta)))
  for i in range(4):
   for j in range(4):F.append(tuple(cap[ij] for ij in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))))
 return V,F,interfaces
def closed(a):
 return a['euler']==2 and a['components']==1 and a['boundary']==a['invalid_links']==a['nonmanifold']==0 and a['winding']
def save(m,p):
 v,f=native.snapshot(m);p.write_text('o '+p.stem+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(q) for q in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
def measure(m):
 v,f=native.snapshot(m);a=native.audit(v,f);assert closed(a),a
 m.calc_loop_triangles();tri=[tuple(t.vertices) for t in m.loop_triangles];assert all(t.area>1e-10 for t in m.loop_triangles)
 assert closed(native.audit(v,tri))
 tree=BVHTree.FromPolygons([Vector(p) for p in v],tri,all_triangles=True)
 a['nonincident_bvh_flags']=sum(i<j and not set(tri[i]).intersection(tri[j]) for i,j in tree.overlap(tree))
 a['min_triangle_area']=min(t.area for t in m.loop_triangles)
 return a
def run(name):
 v,f,interfaces=make(name);a=native.audit(v,f);assert closed(a),a
 edges=collections.Counter(tuple(sorted((i,j))) for q in f for i,j in zip(q,q[1:]+q[:1]))
 assert len({i for loop in interfaces for i in loop})==48
 assert all(edges[tuple(sorted((i,j)))]==2 for loop in interfaces for i,j in zip(loop,loop[1:]+loop[:1]))
 # Negative control: a missing quad must be rejected.
 assert not closed(native.audit(v,f[:-1]))
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();assert not m.validate()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 try:
  row={'cage':measure(m),'shared_interface_edges':48,'missing_face_rejected':True}
  p=R/(name+'_cage.obj');save(m,p);row['exact_cage']=exact.audit_file(p)
  mod=o.modifiers.new('Native Catmull-Clark','SUBSURF');mod.levels=1
  bpy.context.view_layer.update();ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
  try:row['subd1']=measure(em);save(em,R/(name+'_subd1.obj'))
  finally:ev.to_mesh_clear()
  row['cage_clean']=row['exact_cage']['status']=='COMPLETE' and row['exact_cage']['hit_count']==0
  row['subd_bvh_clean']=row['subd1']['nonincident_bvh_flags']==0
  return row
 finally:bpy.data.objects.remove(o,do_unlink=True);bpy.data.meshes.remove(m)
def main():
 report={'blender':bpy.app.version_string,'controls':exact.controls(),'cases':{}}
 for name in ('symmetric','offset'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48J_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r and r['exact_cage']['status']=='COMPLETE' for r in report['cases'].values())
 report['clean']=report['complete'] and all(r['cage_clean'] and r['subd_bvh_clean'] for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
