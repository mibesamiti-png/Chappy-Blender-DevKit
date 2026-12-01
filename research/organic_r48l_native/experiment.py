"""R48L: sampled stroke input and isolated preview/commit contract.
Fixed rectangular height field; no drawing UI or arbitrary 3D patch claims.
"""
import bpy, math, pathlib, sys, json, hashlib, bisect, traceback, importlib.util
from dataclasses import dataclass, replace
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48k',R.parent/'organic_r48k_native'/'experiment.py')
k=importlib.util.module_from_spec(spec);spec.loader.exec_module(k)
def digest(obj):
 return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
@dataclass(frozen=True)
class Request:
 divisions:int
 points:tuple
def validate(n,points):
 if type(n) is not int or n not in (4,6,8,10,12):raise ValueError('even_divisions')
 if not 2<=len(points)<=128:raise ValueError('stroke_count')
 if any(len(p)!=2 or any(type(c) not in (int,float) or not math.isfinite(c) for c in p) for p in points):raise ValueError('coordinate')
 pts=tuple(tuple(float(c) for c in p) for p in points)
 if pts[0]!=(-1.,0.) or pts[-1]!=(1.,0.):raise ValueError('endpoints')
 if any(not -1<=x<=1 or abs(y)>.8 for x,y in pts):raise ValueError('domain')
 if any(b[0]<=a[0] for a,b in zip(pts,pts[1:])):raise ValueError('nonmonotone')
 return Request(n,pts)
def guide_at(req,x):
 xs=[p[0] for p in req.points];i=min(len(xs)-2,max(0,bisect.bisect_right(xs,x)-1))
 a,b=req.points[i:i+2];return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])
def dense_guide(tree,req):
 xs=sorted(set([p[0] for p in req.points]+[-1+2*i/96 for i in range(97)]))
 return [k.project(tree,x,guide_at(req,x)) for x in xs]
def guided(tree,req):
 n=req.divisions;v=[];f=[]
 for j in range(n+1):
  for i in range(n+1):
   x,y=-1+2*i/n,-1+2*j/n
   v.append(k.project(tree,x,y+guide_at(req,x)*(1-abs(y))))
 for j in range(n):
  for i in range(n):
   a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
 return v,f
def measure(tree,v,f,bound,guide,n):
 # R48K is immutable. Only adapt its fixed 49V/36Q budget check;
 # all other independent gates are used unchanged.
 a=k.gate(tree,v,f,bound,guide)
 reasons=[x for x in a['reasons'] if x!='budget']
 if a['vertices']!=(n+1)**2 or a['faces']!=n*n or a['quads']!=n*n:reasons.append('budget')
 a['reasons']=reasons
 return a
def target_hash(obj):
 v,f=k.audit.snapshot(obj.data)
 return digest([v,f])
@dataclass(frozen=True)
class Preview:
 request:Request
 target_before:str
 revision:int
 method:str
 vertices:tuple
 faces:tuple
 token:str
def token(req,target,revision,method,v,f):
 return digest([req.divisions,req.points,target,revision,method,v,f])
class Session:
 def __init__(self,obj,tree):
  self.obj=obj;self.tree=tree;self.revision=0;self.pending=None
 def inputs(self,req):
  k.N=req.divisions
  return [k.project(self.tree,*k.xy(i,j)) for i,j in k.perimeter()],dense_guide(self.tree,req)
 def preview(self,req):
  req=validate(req.divisions,req.points)
  self.pending=None;self.revision+=1
  before=target_hash(self.obj);bound,guide=self.inputs(req);attempts={}
  for mode in ('native_grid_fill','guided_chart'):
   v,f=k.grid_native(self.tree,bound) if mode=='native_grid_fill' else guided(self.tree,req)
   a=measure(self.tree,v,f,bound,guide,req.divisions);attempts[mode]=a
   if not a['reasons']:
    V=tuple(tuple(p) for p in v);F=tuple(tuple(q) for q in f)
    p=Preview(req,before,self.revision,mode,V,F,token(req,before,self.revision,mode,V,F))
    self.pending=p;assert target_hash(self.obj)==before
    return p,attempts
  assert target_hash(self.obj)==before
  return None,attempts
 def cancel(self):
  self.pending=None;self.revision+=1
 def commit(self,p):
  if self.pending is None or p!=self.pending or p.revision!=self.revision:raise ValueError('stale_or_modified')
  if target_hash(self.obj)!=p.target_before:raise ValueError('target_changed')
  if p.token!=token(p.request,p.target_before,p.revision,p.method,p.vertices,p.faces):raise ValueError('token')
  bound,guide=self.inputs(p.request)
  a=measure(self.tree,p.vertices,p.faces,bound,guide,p.request.divisions)
  if a['reasons']:raise ValueError('quality')
  new=k.make_mesh('committed_patch',p.vertices,[],p.faces)
  if target_hash(self.obj)!=p.target_before:
   bpy.data.meshes.remove(new);raise ValueError('target_changed')
  old=self.obj.data;self.obj.data=new
  self.cancel()
  if old.users==0:bpy.data.meshes.remove(old)
  return target_hash(self.obj)
def reject(fn):
 try:fn()
 except ValueError as e:return str(e)
 raise AssertionError('negative control accepted')
CASES={
 'straight_6':(6,((-1,0),(-.57,0),(.19,0),(1,0))),
 'asymmetric_8':(8,((-1,0),(-.75,.12),(-.50,.24),(-.25,.31),(0,.27),(.25,.17),(.5,.09),(.75,.03),(1,0))),
 's_curve_10':(10,((-1,0),(-.8,.14),(-.6,.24),(-.4,.25),(-.2,.14),(0,0),(.2,-.13),(.4,-.23),(.6,-.22),(.8,-.12),(1,0))),
 'low_resolution_4':(4,((-1,0),(-.75,.38),(-.5,-.38),(-.25,.38),(0,-.38),(.25,.38),(.5,-.38),(.75,.38),(1,0)))}
def run(name,cfg):
 obj=bpy.data.objects.new('isolated_'+name,bpy.data.meshes.new('empty'));bpy.context.collection.objects.link(obj)
 try:
  session=Session(obj,k.reference());req=validate(*cfg);before=target_hash(obj)
  p,attempts=session.preview(req);row={'attempts':attempts,'preview_unchanged':target_hash(obj)==before,'selected':p.method if p else 'UNCHANGED','controls':{}}
  assert row['preview_unchanged']
  if p is None:
   assert session.pending is None and target_hash(obj)==before
   return row
  # Test stale previews by regenerating without editing target; then cancel,
  # modified payload, wrong target revision, and repeated commit separately.
  original=p;p,_=session.preview(req)
  row['controls']['stale']=reject(lambda:session.commit(original))
  row['controls']['tamper']=reject(lambda:session.commit(replace(p,token='bad')))
  assert target_hash(obj)==before
  session.cancel();row['controls']['cancel']=reject(lambda:session.commit(p))
  p,_=session.preview(req)
  old=obj.data;obj.data=k.make_mesh('external_change',[(0,0,0)],[],[])
  changed=target_hash(obj)
  row['controls']['external_edit']=reject(lambda:session.commit(p));assert target_hash(obj)==changed
  temp=obj.data;obj.data=old;bpy.data.meshes.remove(temp)
  p,_=session.preview(req);h=session.commit(p);assert h!=before
  row['controls']['replay']=reject(lambda:session.commit(p));assert target_hash(obj)==h
  v,f=k.audit.snapshot(obj.data);bound,guide=session.inputs(req)
  a=measure(session.tree,v,f,bound,guide,req.divisions);assert not a['reasons']
  row['committed']=a;row['committed_hash']=h;k.save(name+'_committed',v,f)
  # k.save writes next to R48K; instead move the generated file into this run folder.
  (k.R/(name+'_committed.obj')).replace(R/(name+'_committed.obj'))
  return row
 finally:
  m=obj.data;bpy.data.objects.remove(obj,do_unlink=True)
  if m.users==0:bpy.data.meshes.remove(m)
def main():
 report={'blender':bpy.app.version_string,'invalid_inputs':{},'cases':{}}
 for name,n,pts in (
  ('odd',5,((-1,0),(1,0))),('missing_end',6,((-1,0),(.8,0))),
  ('backtrack',6,((-1,0),(.2,.1),(0,.2),(1,0))),
  ('outside',6,((-1,0),(0,.9),(1,0))),('nonfinite',6,((-1,0),(0,float('nan')),(1,0)))):
  report['invalid_inputs'][name]=reject(lambda:validate(n,pts))
 for name,cfg in CASES.items():
  try:report['cases'][name]=run(name,cfg)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48L_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 report['accepted']=sum(r.get('selected','UNCHANGED')!='UNCHANGED' for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
