"""R48F: matched-budget closed limb cages vs native QuadriFlow, native Armature.
Prescribed chart/landmarks, not automatic anatomical retopology. Research only."""
import bpy,math,pathlib,sys,json,random,traceback,collections,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r48c_native'))
import probe as prior
sys.path.insert(0,str(R.parent/'organic_r47u_native'))
# Both rig convention and smoothstep weights follow R47U.
CASES={'taper':501,'curved':523,'elliptic':547}
POSES=(0,-30,30,-60,60)
def center(name,y):
 return .12*y*y if name=='curved' else .07*math.sin(1.5*y) if name=='elliptic' else 0.
def point(name,x,z,y,cap=False):
 rho=max(abs(x),abs(z));t=math.atan2(z,x);r=.42*(1-.10*y+.07*math.cos(2*y))
 rz=r*(.75 if name=='elliptic' else 1.)
 twist=.3*y if name=='elliptic' else 0.
 X=r*rho*math.cos(t);Z=rz*rho*math.sin(t)
 X,Z=X*math.cos(twist)-Z*math.sin(twist),X*math.sin(twist)+Z*math.cos(twist)
 Y=y+(math.copysign(.16*(1-rho*rho),y) if cap else 0.)
 return (X+center(name,y),Y,Z)
def mesh_data(name,n,tri=False,seed=0):
 # Square perimeter -> disk; common cap/side boundary IDs. Ring y coordinates prescribed.
 coords=[-1+2*i/n for i in range(n+1)]
 perimeter=[(i,0) for i in range(n)]+[(n,i) for i in range(n)]+[(i,n) for i in range(n,0,-1)]+[(0,i) for i in range(n,0,-1)]
 V=[];F=[];ids={}
 for j in range(n+1):
  y=-1.5+3*j/n
  for i,k in perimeter:
   ids[i,k,j]=len(V);V.append(point(name,coords[i],coords[k],y))
 for j in range(n):
  for k,(i,l) in enumerate(perimeter):
   a,b=perimeter[(k+1)%len(perimeter)]
   F.append((ids[i,l,j],ids[i,l,j+1],ids[a,b,j+1],ids[a,b,j]))
 for j in (0,n):
  y=-1.5+3*j/n
  for i in range(1,n):
   for k in range(1,n):
    ids[i,k,j]=len(V);V.append(point(name,coords[i],coords[k],y,True))
  for i in range(n):
   for k in range(n):
    q=(ids[i,k,j],ids[i+1,k,j],ids[i+1,k+1,j],ids[i,k+1,j])
    F.append(q if j==0 else q[::-1])
 if tri:
  rng=random.Random(seed);out=[]
  for a,b,c,d in F:
   out.extend([(a,b,c),(a,c,d)] if rng.random()<.5 else [(a,b,d),(b,c,d)])
  perm=list(range(len(V)));rng.shuffle(perm);inv={i:j for j,i in enumerate(perm)}
  V=[V[i] for i in perm];F=[tuple(inv[i] for i in q) for q in out];rng.shuffle(F)
 return V,F
def obj(name,v,f):
 m=prior.build(name,v,f);o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);return o
def drop(o):
 m=o.data;bpy.data.objects.remove(o,do_unlink=True)
 if m.users==0:bpy.data.meshes.remove(m)
def weight(y):
 t=max(0,min(1,(y+.65)/1.3));return t*t*(3-2*t)
def analytic(p,angle):
 x,y,z=p;w=weight(y);c,s=math.cos(angle),math.sin(angle)
 return Vector((x,(1-w)*y+w*(c*y-s*z),(1-w)*z+w*(s*y+c*z)))
def rig_create():
 d=bpy.data.armatures.new('R48F_rig');o=bpy.data.objects.new('R48F_rig',d);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
 for name,h,t in [('Fixed',(0,-1,0),(0,0,0)),('Bend',(0,0,0),(0,1,0))]:
  b=d.edit_bones.new(name);b.head=h;b.tail=t
 bpy.ops.object.mode_set(mode='OBJECT');o.pose.bones['Bend'].rotation_mode='XYZ';return o
def bind(o,rig):
 a=o.vertex_groups.new(name='Fixed');b=o.vertex_groups.new(name='Bend')
 for p in o.data.vertices:
  w=weight(p.co.y);a.add([p.index],1-w,'REPLACE');b.add([p.index],w,'REPLACE')
 m=o.modifiers.new('LBS','ARMATURE');m.object=rig;m.use_vertex_groups=True;m.use_bone_envelopes=False;m.use_deform_preserve_volume=False
def audit(m):
 v,f=prior.snapshot(m);a=prior.prior.audit(v,f);assert a['components']==1 and a['euler']==2 and a['boundary']==a['invalid_links']==a['nonmanifold']==0 and a['winding'],a
 return a
def loop_trace(name,m):
 v,f=prior.snapshot(m);adj=collections.defaultdict(set);corners=collections.defaultdict(lambda:collections.defaultdict(set))
 for q in f:
  if len(q)!=4:continue
  for j,b in enumerate(q):
   a,c=q[j-1],q[(j+1)%4];adj[b].update((a,c));corners[b][a].add(c);corners[b][c].add(a)
 def nxt(a,b):
  if len(adj[b])!=4 or len(corners[b][a])!=2:return None
  k=adj[b]-{a}-corners[b][a]
  return next(iter(k)) if len(k)==1 else None
 seen=set();cycles=[]
 for a in sorted(adj):
  for b in sorted(adj[a]):
   if (a,b) in seen:continue
   start=(a,b);cur=start;seq=[];local=set()
   while cur not in local and cur not in seen:
    local.add(cur);seq.append(cur[0]);c=nxt(*cur)
    if c is None:cur=None;break
    cur=(cur[1],c)
   seen.update(local);seen.update((b,a) for a,b in local)
   if cur!=start or len(set(seq))!=len(seq):continue
   ys=[v[i][1] for i in seq];ts=[math.atan2(v[i][2],v[i][0]-center(name,v[i][1])) for i in seq]
   winding=sum(math.atan2(math.sin(b-a),math.cos(b-a)) for a,b in zip(ts,ts[1:]+ts[:1]))/(2*math.pi)
   if abs(abs(winding)-1)<1e-5 and max(ys)-min(ys)<=.45 and abs(sum(ys)/len(ys))<=.30:
    cycles.append({'vertices':len(seq),'mean_y':sum(ys)/len(ys),'span_y':max(ys)-min(ys)})
 return cycles
def sample_pose(m,rest,angle,reference=None,diag=1):
 a=audit(m);v,f=prior.snapshot(m);err=max((Vector(p)-analytic(q,angle)).length for p,q in zip(v,rest));assert err<3e-6,err
 tree,pts,tri=prior.sample(m);m.calc_loop_triangles()
 areas=[t.area for t in m.loop_triangles];assert min(areas)>1e-10
 tess=prior.prior.audit(v,tri);assert all(tess[k]==a[k] for k in ('boundary','euler','components','invalid_links','nonmanifold','winding'))
 angles=[]
 for q in tri:
  for i in range(3):
   x=Vector(v[q[i-1]])-Vector(v[q[i]]);y=Vector(v[q[(i+1)%3]])-Vector(v[q[i]])
   angles.append(math.degrees(x.angle(y,0)))
 # BVH triangle overlap flags for disjoint vertex IDs; not exact predicates.
 flags=sum(i<j and not set(tri[i]).intersection(tri[j]) for i,j in tree.overlap(tree))
 row=dict(max_lbs_error=err,min_area=min(areas),min_angle=min(angles),nonincident_bvh_flags=flags)
 if reference:
  rt,rp=reference;d1=prior.distances(rt,pts);d2=prior.distances(tree,rp)
  row.update(relative_max=max(d1['max'],d2['max'])/diag,relative_p95=max(d1['p95'],d2['p95'])/diag)
 return row,(tree,pts)
def save(m,path):
 v,f=prior.snapshot(m);path.write_text('o '+path.stem+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(p) for p in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
def run(name,seed):
 raw=obj(name+'_raw',*mesh_data(name,24,True,seed));v,f=prior.snapshot(raw.data);h=hashlib.sha256(repr((v,f)).encode()).hexdigest()
 cage=obj(name+'_cage',*mesh_data(name,6));q=raw.copy();q.data=raw.data.copy();bpy.context.collection.objects.link(q);q.name=name+'_quadriflow'
 rig=None
 try:
  bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.context.view_layer.objects.active=q
  result=bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=len(cage.data.polygons),use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,seed=0)
  assert 'FINISHED' in result
  objects={'raw':raw,'structured':cage,'quadriflow':q};row={'methods':{},'source_unchanged':prior.snapshot(raw.data)==(v,f),'source_sha256':h}
  assert row['source_unchanged']
  diag=Vector(tuple(max(p[i] for p in v)-min(p[i] for p in v) for i in range(3))).length
  rig=rig_create();rests={}
  for k,o in objects.items():
   a=audit(o.data);rests[k]=prior.snapshot(o.data)[0];row['methods'][k]={'audit':a,'loops':loop_trace(name,o.data) if k!='raw' else [],'poses':{}}
   bind(o,rig)
  row['budget_ratio']=len(q.data.vertices)/len(cage.data.vertices)
  row['budget_comparable']=.85<=row['budget_ratio']<=1.15
  for p in POSES:
   angle=math.radians(p);rig.pose.bones['Bend'].rotation_euler=(angle,0,0);bpy.context.view_layer.update()
   ref=None
   for k,o in objects.items():
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=ev.to_mesh()
    try:
     metrics,samples=sample_pose(m,rests[k],angle,ref,diag)
     if k=='raw':ref=samples
     row['methods'][k]['poses'][str(p)]=metrics
     if k!='raw' and p in (0,60):save(m,R/f'{name}_{k}_{p}.obj')
    finally:ev.to_mesh_clear()
  assert prior.snapshot(raw.data)==(v,f)
  return row
 finally:
  for o in (raw,cage,q):drop(o)
  if rig:
   d=rig.data;bpy.data.objects.remove(rig,do_unlink=True);bpy.data.armatures.remove(d)
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name,seed in CASES.items():
  try:report['cases'][name]=run(name,seed)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48F_CASE',name,json.dumps(report['cases'][name],allow_nan=False),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2,allow_nan=False));assert report['complete']
if __name__=='__main__':main()
