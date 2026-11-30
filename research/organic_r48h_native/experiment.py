"""R48H: integrate fixed-budget regional density with two linked joints.
Prescribed synthetic limb chart; native armature and independent surface audit.
"""
import bpy, math, pathlib, sys, json, hashlib, traceback, importlib.util, bisect
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48g',R.parent/'organic_r48g_native'/'experiment.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
old=g.old;prior=g.prior
CASES={'asymmetric':701,'double_bulge':733}
POSES=((0,0),(35,0),(0,-35),(35,-40),(-50,40))
JOINTS=(-.5,.5)
def center(name,y):
 return .08*math.sin(2*y)+(.05*y*y if name=='asymmetric' else -.03*y*y)
def point(name,x,z,y,cap=False):
 if x==z==0:rho=t=0.
 elif abs(x)>abs(z):rho=x;t=math.pi/4*z/x
 else:rho=z;t=math.pi/2-math.pi/4*x/z
 u=rho*math.cos(t);v=rho*math.sin(t);rho=abs(rho)
 a=.34*(1-.10*y+.13*math.exp(-((y+.8)/.31)**2)+(.20*math.exp(-((y-.8)/.33)**2) if name=='double_bulge' else .09*math.sin(3*y)))
 b=a*(.78+.08*math.cos(2*y));ang=.24*y
 X=a*u;Z=b*v
 return (X*math.cos(ang)-Z*math.sin(ang)+center(name,y),y+(math.copysign(.12*(1-rho*rho),y) if cap else 0.),X*math.sin(ang)+Z*math.cos(ang))
g.point=point;old.center=center
def smooth(y,j):
 t=max(0.,min(1.,(y-j+.34)/.68));return t*t*(3-2*t)
def weights(y):
 a,b=(smooth(y,j) for j in JOINTS);return (1-a,a-b,b)
def rotate(p,j,a):
 x,y,z=p;c,s=math.cos(a),math.sin(a);return Vector((x,j+c*(y-j)-s*z,s*(y-j)+c*z))
def analytic(p,pose):
 a,b=map(math.radians,pose);v=Vector(p);w=weights(v.y)
 return w[0]*v+w[1]*rotate(v,-.5,a)+w[2]*rotate(rotate(v,.5,b),-.5,a)
def knots(name):
 # Fixed four intervals per region. Density from rest curvature and two
 # prescribed design motions; no candidate search or evaluation-pose tuning.
 out=[];h=.01;rim=[(-1+2*i/8,-1+2*k/8) for i,k in g.perimeter(8)]
 for lo,hi in zip((-1.5,-.5,.5),(-.5,.5,1.5)):
  grid=[lo+(hi-lo)*i/100 for i in range(101)];den=[]
  for y in grid:
   peak=0.
   for x,z in rim:
    a,b,c=[Vector(point(name,x,z,y+d)) for d in (-h,0,h)]
    peak=max(peak,(a-2*b+c).length/h**2)
    for p in ((30,0),(0,-30),(30,-30)):
     aa,bb,cc=[analytic(v,p)-v for v in (a,b,c)]
     peak=max(peak,(aa-2*bb+cc).length/h**2)
   den.append(math.sqrt(peak))
  floor=.25*sum(den)/len(den);den=[max(floor,d) for d in den];cum=[0.]
  for a,b in zip(den,den[1:]):cum.append(cum[-1]+.005*(a+b))
  for k in range(4):
   target=cum[-1]*k/4;j=min(99,max(0,bisect.bisect_right(cum,target)-1));t=(target-cum[j])/(cum[j+1]-cum[j])
   adaptive=grid[j]+t*(grid[j+1]-grid[j]);out.append(.5*(lo+(hi-lo)*k/4)+.5*adaptive)
 out.append(1.5);assert out[4]==-.5 and out[8]==.5
 return out
def rig_create():
 d=bpy.data.armatures.new('R48H_rig');o=bpy.data.objects.new('R48H_rig',d);bpy.context.collection.objects.link(o)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
 last=None
 for name,h,t in [('Root',-1.5,-.5),('Mid',-.5,.5),('Tip',.5,1.5)]:
  b=d.edit_bones.new(name);b.head=(0,h,0);b.tail=(0,t,0)
  if last:b.parent=last;b.use_connect=True
  last=b
 bpy.ops.object.mode_set(mode='OBJECT')
 for name in ('Mid','Tip'):o.pose.bones[name].rotation_mode='XYZ'
 return o
def bind(o,rig):
 groups=[o.vertex_groups.new(name=n) for n in ('Root','Mid','Tip')]
 for v in o.data.vertices:
  ws=weights(v.co.y);assert min(ws)>=-1e-9 and abs(sum(ws)-1)<1e-9
  for gr,w in zip(groups,ws):gr.add([v.index],w,'REPLACE')
 m=o.modifiers.new('Native LBS','ARMATURE');m.object=rig;m.use_vertex_groups=True;m.use_bone_envelopes=False;m.use_deform_preserve_volume=False
def interfaces(name,m):
 # Use old real vertex-loop trace in a shifted coordinate frame per joint.
 # Measure exact seam from actual topology: induced same-y ring degree two,
 # connected, and regular valence four (not merely vertex coordinates).
 v,f=prior.snapshot(m);adj=[set() for _ in v]
 for q in f:
  for a,b in zip(q,q[1:]+q[:1]):adj[a].add(b);adj[b].add(a)
 rows=[]
 for y in JOINTS:
  ids={i for i,p in enumerate(v) if abs(p[1]-y)<1e-6}
  ok=bool(ids) and all(len(adj[i])==4 and len(adj[i]&ids)==2 for i in ids)
  if ok:
   seen={next(iter(ids))};stack=list(seen)
   while stack:
    new=(adj[stack.pop()]&ids)-seen;seen|=new;stack.extend(new)
   ok=seen==ids
  rows.append({'joint':y,'vertices':len(ids),'closed_regular_ring':bool(ok)})
 return rows
def measure(m,rest,pose,reference,diag):
 a=old.audit(m);v,f=prior.snapshot(m);err=max((Vector(p)-analytic(q,pose)).length for p,q in zip(v,rest));assert err<4e-6,err
 tree,pts,tri=prior.sample(m);m.calc_loop_triangles();areas=[t.area for t in m.loop_triangles];assert min(areas)>1e-10
 tess=prior.prior.audit(v,tri);assert all(tess[k]==a[k] for k in ('boundary','euler','components','invalid_links','nonmanifold','winding'))
 angles=[]
 for q in tri:
  for i in range(3):
   x=Vector(v[q[i-1]])-Vector(v[q[i]]);y=Vector(v[q[(i+1)%3]])-Vector(v[q[i]])
   angles.append(math.degrees(x.angle(y,0)))
 flags=sum(i<j and not set(tri[i]).intersection(tri[j]) for i,j in tree.overlap(tree))
 row=dict(lbs_error=err,min_angle=min(angles),nonincident_bvh_flags=flags)
 if reference:
  rt,rp=reference;d1=prior.distances(rt,pts);d2=prior.distances(tree,rp);row.update(relative_max=max(d1['max'],d2['max'])/diag,relative_p95=max(d1['p95'],d2['p95'])/diag)
 return row,(tree,pts)
def run(name,seed):
 raw=old.obj(name+'_raw',*g.mesh_data(name,16,[-1.5+3*j/36 for j in range(37)],True,seed))
 v,f=prior.snapshot(raw.data);h=hashlib.sha256(repr((v,f)).encode()).hexdigest();objects={'raw':raw};rig=None
 try:
  for mode,ys in [('uniform',[-1.5+3*j/12 for j in range(13)]),('regional',knots(name))]:
   V,F=g.mesh_data(name,5,ys);assert len(V)==292 and len(F)==290;objects[mode]=old.obj(name+'_'+mode,V,F)
  q=raw.copy();q.data=raw.data.copy();bpy.context.collection.objects.link(q);objects['quadriflow']=q
  bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.context.view_layer.objects.active=q
  assert 'FINISHED' in bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=290,use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,seed=0)
  rig=rig_create();rows={};rests={}
  for k,o in objects.items():
   rests[k]=prior.snapshot(o.data)[0];rows[k]={'audit':old.audit(o.data),'interfaces':interfaces(name,o.data),'poses':{}}
   if k in ('uniform','regional'):assert all(r['closed_regular_ring'] and r['vertices']==20 for r in rows[k]['interfaces'])
   bind(o,rig)
  diag=Vector(tuple(max(p[i] for p in v)-min(p[i] for p in v) for i in range(3))).length
  for p in POSES:
   for bone,angle in zip(('Mid','Tip'),p):rig.pose.bones[bone].rotation_euler=(math.radians(angle),0,0)
   bpy.context.view_layer.update();ref=None
   for k,o in objects.items():
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
    try:
     a,s=measure(em,rests[k],p,ref,diag);rows[k]['poses'][str(p)]=a
     if k=='raw':ref=s
     elif p in ((0,0),(-50,40)):old.save(em,R/f'{name}_{k}_{p[0]}_{p[1]}.obj')
    finally:ev.to_mesh_clear()
  assert prior.snapshot(raw.data)==(v,f)
  ratio=len(q.data.vertices)/292
  return {'source_unchanged':True,'source_sha256':h,'native_budget_ratio':ratio,'budget_comparable':.85<=ratio<=1.15,'methods':rows}
 finally:
  for o in objects.values():old.drop(o)
  if rig:
   d=rig.data;bpy.data.objects.remove(rig,do_unlink=True);bpy.data.armatures.remove(d)
def main():
 report={'blender':bpy.app.version_string,'poses':POSES,'cases':{}}
 for name,seed in CASES.items():
  try:report['cases'][name]=run(name,seed)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48H_CASE',name,json.dumps(report['cases'][name],allow_nan=False),flush=True)
 report['complete']=len(report['cases'])==2 and all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2,allow_nan=False));assert report['complete']
if __name__=='__main__':main()
