"""R48O: curved four-sided outlines, fixed boundary and guide.
Native Grid Fill first, independent transfinite interpolation fallback.
Local height-field chart only, bounded synthetic research.
"""
import bpy, math, pathlib, sys, json, importlib.util, traceback, bisect, collections
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48n',R.parent/'organic_r48n_native'/'experiment.py')
nmod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=nmod;spec.loader.exec_module(nmod)
k=nmod.k;l=nmod.l
N=8
def interpolate(points,t):
 x=t*(len(points)-1);i=min(len(points)-2,max(0,int(x)));a,b=points[i:i+2]
 return Vector(a).lerp(Vector(b),x-i)
def cross(a,b,c):
 return (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)
def orient(a,b,c):return cross(a,b,c)
def touches(a,b,c,d):
 # Reject proper crossings and collinear touching/overlap, except adjacent edges
 # handled by the caller. All values in normalized chart.
 eps=1e-8
 def on(p,q,r):
  return abs(orient(p,q,r))<=eps and all(min(p[i],q[i])-eps<=r[i]<=max(p[i],q[i])+eps for i in (0,1))
 return (orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0) or any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b)))
class Outline:
 def __init__(self,sides,guide):
  if len(sides)!=4 or any(len(s)<2 or len(s)>33 for s in sides) or not 2<=len(guide)<=65:raise ValueError('input_count')
  if any(len(p)!=2 or not all(math.isfinite(x) and abs(x)<=1 for x in p) for s in (*sides,guide) for p in s):raise ValueError('domain')
  # Oriented sides: bottom L->R, right B->T, top L->R, left B->T.
  self.b,self.r,self.t,self.l=[tuple(Vector(p) for p in s) for s in sides];self.guide=tuple(Vector(p) for p in guide)
  if any((a-b).length>1e-7 for a,b in ((self.b[0],self.l[0]),(self.b[-1],self.r[0]),(self.t[0],self.l[-1]),(self.t[-1],self.r[-1]))):raise ValueError('corner_mismatch')
  if any((b-a).length<1e-6 for s in (self.b,self.r,self.t,self.l,self.guide) for a,b in zip(s,s[1:])):raise ValueError('duplicate_point')
  loop=list(self.b[:-1])+list(self.r[:-1])+list(self.t[:0:-1])+list(self.l[:0:-1])
  self.loop=loop;edges=list(zip(loop,loop[1:]+loop[:1]))
  if any(touches(a,b,c,d) for i,(a,b) in enumerate(edges) for j,(c,d) in enumerate(edges) if j>i+1 and not(i==0 and j==len(edges)-1)):raise ValueError('self_crossing_boundary')
  if sum(a.x*b.y-b.x*a.y for a,b in edges)<=1e-6:raise ValueError('orientation')
  if (self.guide[0]-interpolate(self.l,.5)).length>1e-7 or (self.guide[-1]-interpolate(self.r,.5)).length>1e-7:raise ValueError('guide_endpoints')
  if any(b.x<=a.x for a,b in zip(self.guide,self.guide[1:])):raise ValueError('guide_backtrack')
  if any(not self.inside(p) for p in self.guide[1:-1]):raise ValueError('guide_outside')
  if any(touches(a,b,c,d) for i,(a,b) in enumerate(zip(self.guide,self.guide[1:])) for c,d in edges if not ((i==0 and abs(cross(c,d,a))<1e-7) or (i==len(self.guide)-2 and abs(cross(c,d,b))<1e-7))):raise ValueError('guide_crossing_boundary')
 def inside(self,p):
  # Odd-even crossing; boundary is inside.
  inside=False
  for a,b in zip(self.loop,self.loop[1:]+self.loop[:1]):
   if abs(cross(a,b,p))<1e-7 and all(min(a[i],b[i])-1e-7<=p[i]<=max(a[i],b[i])+1e-7 for i in (0,1)):return True
   if (a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x:inside=not inside
  return inside
 def coons(self,u,v):
  # Evaluate prescribed boundaries directly, rather than subtracting nearly
  # equal float32 Coons terms. No geometric acceptance threshold changed.
  if v==0:return interpolate(self.b,u)
  if v==1:return interpolate(self.t,u)
  if u==0:return interpolate(self.l,v)
  if u==1:return interpolate(self.r,v)
  b,t=interpolate(self.b,u),interpolate(self.t,u);a,c=interpolate(self.l,v),interpolate(self.r,v)
  bil=(1-u)*(1-v)*self.b[0]+u*(1-v)*self.b[-1]+(1-u)*v*self.t[0]+u*v*self.t[-1]
  return (1-v)*b+v*t+(1-u)*a+u*c-bil
 def guided(self,u,v):
  if u in (0,1) or v in (0,1):return self.coons(u,v)
  return self.coons(u,v)+(1-abs(2*v-1))*(interpolate(self.guide,u)-self.coons(u,.5))
 def boundary(self,tree):
  return [k.project(tree,*self.coons(i/N,j/N)) for i,j in k.perimeter()]
def fixture(name):
 # Fixed polylines, no fitting or tuning from outcomes.
 if name=='straight':
  b=[(-.8,-.7),(-.4,-.7),(0,-.7),(.4,-.7),(.8,-.7)];t=[(x,.7) for x,y in b]
  left=[(-.8,-.7),(-.8,-.35),(-.8,0),(-.8,.35),(-.8,.7)];right=[(.8,y) for x,y in left]
  g=[(-.8,0),(-.4,0),(0,0),(.4,0),(.8,0)]
 elif name=='trapezoid':
  b=[(-.85,-.7),(-.425,-.7),(0,-.7),(.425,-.7),(.85,-.7)]
  t=[(-.55,.75),(-.275,.75),(0,.75),(.275,.75),(.55,.75)]
  left=[(-.85,-.7),(-.775,-.3375),(-.7,.025),(-.625,.3875),(-.55,.75)];right=[(-x,y) for x,y in left]
  g=[(-.7,.025),(-.35,.17),(0,.24),(.35,.12),(.7,.025)]
 else:
  b=[(-.7,-.65),(-.35,-.76),(0,-.8),(.35,-.76),(.7,-.65)]
  t=[(-.7,.65),(-.35,.74),(0,.82),(.35,.74),(.7,.65)]
  left=[(-.7,-.65),(-.81,-.325),(-.86,0),(-.81,.325),(-.7,.65)];right=[(-x,y) for x,y in left]
  g=[(-.86,0),(-.43,-.17),(0,-.22),(.43,.09),(.86,0)]
 return (b,right,t,left),g
def guided_mesh(tree,o):
 v=[];f=[]
 for j in range(N+1):
  for i in range(N+1):
   p=o.guided(i/N,j/N)
   if not o.inside(p):raise ValueError('candidate_outside')
   v.append(k.project(tree,*p))
 for j in range(N):
  for i in range(N):
   a=j*(N+1)+i;f.append((a,a+1,a+N+2,a+N+1))
 return v,f
def run(name):
 sides,g=fixture(name);o=Outline(sides,g);tree=k.reference();k.N=N
 bound=o.boundary(tree);guide=[k.project(tree,*interpolate(o.guide,i/96)) for i in range(97)]
 before=l.digest([sides,g]);row={'attempts':{},'selected':'UNCHANGED'}
 for mode in ('native_grid_fill','guided_coons'):
  try:
   v,f=k.grid_native(tree,bound) if mode=='native_grid_fill' else guided_mesh(tree,o)
   a=l.measure(tree,v,f,bound,guide,N)
   if any(not o.inside(Vector(p[:2])) for p in v):a['reasons'].append('outside_outline')
   row['attempts'][mode]=a
   if not a['reasons']:
    row['selected']=mode
    p=R/(name+'_selected.obj');p.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(q) for q in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f));break
  except Exception:row['attempts'][mode]={'error':traceback.format_exc()}
 row['input_unchanged']=l.digest([sides,g])==before;assert row['input_unchanged']
 return row
def reject(fn,reason):
 try:fn()
 except ValueError as e:assert str(e)==reason,(str(e),reason);return str(e)
 raise AssertionError('negative accepted')
def main():
 report={'blender':bpy.app.version_string,'cases':{},'controls':{}}
 for name in ('straight','trapezoid','curved'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48O_CASE',name,json.dumps(report['cases'][name]),flush=True)
 try:
  sides,g=fixture('straight');bad=[list(s) for s in sides];bad[0][0]=(-.75,-.7)
  report['controls']['corner']=reject(lambda:Outline(bad,g),'corner_mismatch')
  bad=[list(s) for s in sides];bad[0][2]=(0,.85)
  report['controls']['crossing']=reject(lambda:Outline(bad,g),'self_crossing_boundary')
  report['controls']['guide_outside']=reject(lambda:Outline(sides,[(-.8,0),(0,.9),(.8,0)]),'guide_outside')
  for name in ('straight','trapezoid','curved'):
   o=Outline(*fixture(name))
   for i,j in k.perimeter():
    u,v=i/N,j/N
    expected=interpolate(o.b,u) if j==0 else interpolate(o.t,u) if j==N else interpolate(o.l,v) if i==0 else interpolate(o.r,v)
    assert o.coons(u,v)==expected and o.guided(u,v)==expected
  report['controls']['direct_boundary_samples']=96
  assert not Outline(*fixture('straight')).inside(Vector((0,-.70001)))
  report['controls']['outside_not_relaxed']=True
 except Exception:report['control_error']=traceback.format_exc()
 report['complete']=all('error' not in r and all('error' not in a for a in r['attempts'].values()) for r in report['cases'].values()) and 'control_error' not in report
 report['accepted']=sum(r.get('selected','UNCHANGED')!='UNCHANGED' for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R48O_SUMMARY',json.dumps({'controls':report['controls'],'accepted':report['accepted'],'complete':report['complete']}),flush=True);assert report['complete']
if __name__=='__main__':main()
