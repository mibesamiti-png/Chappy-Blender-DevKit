"""R48G: equal-budget axis/rim allocation and Phase59-style density.
New prescribed charts, frozen selection before holdout poses. Native Armature.
"""
import bpy,math,pathlib,sys,json,random,traceback,hashlib,importlib.util,bisect
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48f',R.parent/'organic_r48f_native'/'probe.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
prior=old.prior
CASES={'offset':601,'bulge':631,'twist':659}
TRAIN=(0,-35,35);HOLD=(-20,20,-55,55)
LAYOUTS=((7,4),(5,8),(3,16));MIX=(0.,.5,1.)
BASE='n5_m8_mix0'
def center(name,y):
 return .09*math.sin(1.7*y)+.035*y*y if name=='offset' else -.045*y*y if name=='bulge' else .035*math.sin(2*y)
def point(name,x,z,y,cap=False):
 # Concentric square-to-disk map; uniformly spaced perimeter angles.
 if x==z==0:rho=t=0.
 elif abs(x)>abs(z):rho=x;t=math.pi/4*z/x
 else:rho=z;t=math.pi/2-math.pi/4*x/z
 u=rho*math.cos(t);v=rho*math.sin(t);rho=abs(rho)
 a=.39*(1+.10*math.sin(2.1*y)+(.23*math.exp(-((y-.22)/.42)**2) if name=='bulge' else 0.))
 b=a*(.70+.08*math.cos(1.3*y) if name=='twist' else .92)
 angle=.48*y+.13*math.sin(y*2) if name=='twist' else .07*y
 X=a*u;Z=b*v
 return (X*math.cos(angle)-Z*math.sin(angle)+center(name,y),y+(math.copysign(.13*(1-rho*rho),y) if cap else 0.),X*math.sin(angle)+Z*math.cos(angle))
old.center=center
def perimeter(n):
 return [(i,0) for i in range(n)]+[(n,i) for i in range(n)]+[(i,n) for i in range(n,0,-1)]+[(0,i) for i in range(n,0,-1)]
def knots(name,m,mix):
 uniform=[-1.5+3*j/m for j in range(m+1)]
 if mix==0:return uniform
 # Phase59-inspired second derivative of rest and displacement; inverse density separately
 # on both halves to preserve exact joint and end rings.
 h=.015;grid=[-1.5+3*i/200 for i in range(201)];coords=[-1+2*i/8 for i in range(9)]
 rim=[(coords[i],coords[k]) for i,k in perimeter(8)]
 den=[]
 for y in grid:
  peak=0.
  for x,z in rim:
   a,b,c=[Vector(point(name,x,z,y+d)) for d in (-h,0,h)]
   peak=max(peak,(a-2*b+c).length/h**2)
   for p in TRAIN[1:]:
    ang=math.radians(p);aa,bb,cc=[old.analytic(v,ang)-v for v in (a,b,c)]
    peak=max(peak,(aa-2*bb+cc).length/h**2)
  den.append(math.sqrt(peak))
 floor=.25*sum(den)/len(den);den=[max(x,floor) for x in den]
 out=[]
 for a,b in ((0,100),(100,200)):
  cum=[0.]
  for i in range(a,b):cum.append(cum[-1]+(den[i]+den[i+1])*.5*(grid[i+1]-grid[i]))
  for k in range(m//2+1):
   target=cum[-1]*k/(m//2);j=min(len(cum)-2,max(0,bisect.bisect_right(cum,target)-1))
   q=(target-cum[j])/(cum[j+1]-cum[j]);out.append(grid[a+j]+q*(grid[a+j+1]-grid[a+j]))
  if a==0:out.pop()
 out=[(1-mix)*a+mix*b for a,b in zip(uniform,out)];out[0],out[m//2],out[-1]=-1.5,0.,1.5
 return out
def mesh_data(name,n,ys,tri=False,seed=0):
 m=len(ys)-1;coords=[-1+2*i/n for i in range(n+1)];per=perimeter(n);V=[];F=[];ids={}
 for j,y in enumerate(ys):
  for i,k in per:
   ids[i,k,j]=len(V);V.append(point(name,coords[i],coords[k],y))
 for j in range(m):
  for k,(i,l) in enumerate(per):
   a,b=per[(k+1)%len(per)];F.append((ids[i,l,j],ids[i,l,j+1],ids[a,b,j+1],ids[a,b,j]))
 for j in (0,m):
  for i in range(1,n):
   for k in range(1,n):
    ids[i,k,j]=len(V);V.append(point(name,coords[i],coords[k],ys[j],True))
  for i in range(n):
   for k in range(n):
    q=(ids[i,k,j],ids[i+1,k,j],ids[i+1,k+1,j],ids[i,k+1,j]);F.append(q if j==0 else q[::-1])
 if tri:
  rng=random.Random(seed);out=[]
  for a,b,c,d in F:out.extend([(a,b,c),(a,c,d)] if rng.random()<.5 else [(a,b,d),(b,c,d)])
  perm=list(range(len(V)));rng.shuffle(perm);inv={i:j for j,i in enumerate(perm)};V=[V[i] for i in perm];F=[tuple(inv[i] for i in q) for q in out];rng.shuffle(F)
 return V,F
def evaluate(o,rest,rig,p,reference,diag):
 rig.pose.bones['Bend'].rotation_euler=(math.radians(p),0,0);bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
 try:return old.sample_pose(em,rest,math.radians(p),reference,diag)
 finally:ev.to_mesh_clear()
def summarize(rows,poses):
 r=[rows[str(p)] for p in poses]
 return dict(max=max(x['relative_max'] for x in r),p95=max(x['relative_p95'] for x in r),angle=min(x['min_angle'] for x in r),flags=sum(x['nonincident_bvh_flags'] for x in r))
def run(name,seed):
 raw=old.obj(name+'_raw',*mesh_data(name,24,[-1.5+3*j/32 for j in range(33)],True,seed));v,f=prior.snapshot(raw.data);rig=None;objects={'raw':raw}
 try:
  q=raw.copy();q.data=raw.data.copy();bpy.context.collection.objects.link(q);objects['quadriflow']=q
  bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.context.view_layer.objects.active=q
  assert 'FINISHED' in bpy.ops.object.quadriflow_remesh(mode='FACES',target_faces=210,use_mesh_symmetry=False,use_preserve_sharp=False,use_preserve_boundary=False,seed=0)
  layouts={}
  for n,m in LAYOUTS:
   for mix in MIX:
    k=f'n{n}_m{m}_mix{mix:g}';ys=knots(name,m,mix);V,F=mesh_data(name,n,ys);assert len(V)==212 and len(F)==210
    objects[k]=old.obj(k,V,F);s=[b-a for a,b in zip(ys,ys[1:])]
    layouts[k]={'knots':ys,'spacing_ok':min(s)>=.35*3/m and max(s)<=2.5*3/m}
  rig=old.rig_create();rests={};rows={}
  for k,o in objects.items():
   rests[k]=prior.snapshot(o.data)[0];rows[k]={'audit':old.audit(o.data),'loops':old.loop_trace(name,o.data) if k!='raw' else [],'poses':{}}
   if k in layouts:rows[k].update(layouts[k])
   old.bind(o,rig)
  diag=Vector(tuple(max(p[i] for p in v)-min(p[i] for p in v) for i in range(3))).length
  for p in TRAIN:
   ref=None
   for k,o in objects.items():
    a,s=evaluate(o,rests[k],rig,p,ref,diag);rows[k]['poses'][str(p)]=a
    if k=='raw':ref=s
  base=summarize(rows[BASE]['poses'],TRAIN);eligible=[]
  for k in layouts:
   a=summarize(rows[k]['poses'],TRAIN);s=rows[k]['poses']['0'];b=rows[BASE]['poses']['0'];reasons=[]
   if not rows[k]['spacing_ok']:reasons.append('spacing')
   if a['flags']:reasons.append('overlap_flag')
   if a['angle']<max(5.,.85*base['angle']):reasons.append('angle')
   if s['relative_max']>1.10*b['relative_max']+1e-8 or s['relative_p95']>1.10*b['relative_p95']+1e-8:reasons.append('rest_error')
   if a['max']>base['max']+1e-8:reasons.append('train_max')
   rows[k]['train_summary']=a;rows[k]['reasons']=reasons
   if not reasons:eligible.append(k)
  chosen=min(eligible,key=lambda k:(rows[k]['train_summary']['p95'],rows[k]['train_summary']['max'],k!=BASE,k)) if eligible else None
  # No holdout result can change this choice. If baseline does not qualify, report no selection.
  keep=list(dict.fromkeys(['raw','quadriflow',BASE]+([chosen] if chosen else [])))
  for p in HOLD:
   ref=None
   for k in keep:
    a,s=evaluate(objects[k],rests[k],rig,p,ref,diag);rows[k]['poses'][str(p)]=a
    if k=='raw':ref=s
    elif p==55:
     ev=objects[k].evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
     try:old.save(em,R/f'{name}_{k}_55.obj')
     finally:ev.to_mesh_clear()
  for k in keep[1:]:rows[k]['hold_summary']=summarize(rows[k]['poses'],HOLD)
  for k in keep[1:]:old.save(objects[k].data,R/f'{name}_{k}_rest.obj')
  assert prior.snapshot(raw.data)==(v,f)
  return {'chosen':chosen,'eligible':eligible,'source_unchanged':True,'budget_ratio':len(q.data.vertices)/212,'budget_comparable':.85<=len(q.data.vertices)/212<=1.15,'methods':rows}
 finally:
  for o in objects.values():old.drop(o)
  if rig:
   d=rig.data;bpy.data.objects.remove(rig,do_unlink=True);bpy.data.armatures.remove(d)
def main():
 report={'blender':bpy.app.version_string,'train':TRAIN,'holdout':HOLD,'base':BASE,'cases':{}}
 for name,seed in CASES.items():
  try:report['cases'][name]=run(name,seed)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48G_CASE',name,json.dumps(report['cases'][name],allow_nan=False),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2,allow_nan=False));assert report['complete']
if __name__=='__main__':main()
