"""R48N: local rectangular chart adapter, native-first R48L reuse.
Bounded single-valued surface projection; no arbitrary stroke or GUI claim.
"""
import bpy, math, pathlib, sys, json, importlib.util, traceback
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48m',R.parent/'organic_r48m_native'/'sidebar.py')
m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
l=m.l;k=m.k
class Frame:
 def __init__(self,corners):
  if len(corners)!=4:raise ValueError('four_corners')
  a,b,c,d=map(Vector,corners);u=b-a;v=d-a
  if min(u.length,v.length)<.05 or max(u.length,v.length)>20:raise ValueError('frame_size')
  if abs(u.normalized().dot(v.normalized()))>1e-5 or (a+u+v-c).length>1e-5*max(u.length,v.length):raise ValueError('not_rectangular')
  self.o=(a+c)/2;self.u=u.normalized();self.v=v.normalized();self.w=self.u.cross(self.v).normalized()
  self.sx=u.length/2;self.sy=v.length/2;self.sz=min(self.sx,self.sy)
  if max(self.sx,self.sy)/self.sz>4:raise ValueError('aspect_budget')
 def local(self,p):
  d=Vector(p)-self.o;return (d.dot(self.u)/self.sx,d.dot(self.v)/self.sy,d.dot(self.w)/self.sz)
 def world(self,p):
  return tuple(self.o+self.u*(p[0]*self.sx)+self.v*(p[1]*self.sy)+self.w*(p[2]*self.sz))
class ChartTree:
 """Check all projected triangle hits in a bucket before choosing a hit.
 Shared simplex hits allowed; other coincident/layered hits rejected.
 Numerical guard, not an exact ray-intersection certificate.
 """
 def __init__(self,v,tri):
  if not tri or len(tri)>12000:raise ValueError('triangle_budget')
  self.v=v;self.tri=tri;self.tree=BVHTree.FromPolygons(v,tri,all_triangles=True);self.bins={};self.queries=0
  if len({tuple(sorted(t)) for t in tri})!=len(tri):raise ValueError('duplicate_triangle')
  for i,t in enumerate(tri):
   a,b,c=[v[j] for j in t];lo=[min(a[j],b[j],c[j]) for j in (0,1)];hi=[max(a[j],b[j],c[j]) for j in (0,1)]
   if any(hi[j]<-1-1e-6 or lo[j]>1+1e-6 for j in (0,1)):continue
   det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
   if abs(det)<1e-10:raise ValueError('degenerate_projection')
   for x in range(self.cell(lo[0]-1e-6),self.cell(hi[0]+1e-6)+1):
    for y in range(self.cell(lo[1]-1e-6),self.cell(hi[1]+1e-6)+1):self.bins.setdefault((x,y),[]).append((i,det))
 @staticmethod
 def cell(x):return min(15,max(0,math.floor((x+1)*8)))
 def ray_cast(self,o,d,length):
  x,y=float(o.x),float(o.y);self.queries+=1
  if not -1-1e-6<=x<=1+1e-6 or not -1-1e-6<=y<=1+1e-6:raise ValueError('outside_chart')
  hits=[]
  for i,det in self.bins.get((self.cell(x),self.cell(y)),[]):
   t=self.tri[i];a,b,c=[self.v[j] for j in t];dx=x-a[0];dy=y-a[1]
   u=(dx*(c[1]-a[1])-dy*(c[0]-a[0]))/det;v=((b[0]-a[0])*dy-(b[1]-a[1])*dx)/det
   w=(1-u-v,u,v)
   if min(w)<-1e-7 or max(w)>1+1e-7:continue
   z=sum(q*self.v[j][2] for j,q in zip(t,w))
   support=frozenset(j for j,q in zip(t,w) if q>1e-6)
   hits.append((z,support,i))
  if not hits:raise ValueError('missing_projection')
  z,support,i=hits[0]
  if any(abs(a-z)>2e-6 or b!=support for a,b,_ in hits[1:]):raise ValueError('ambiguous_projection')
  if abs(z)>=1.9:raise ValueError('height_budget')
  return Vector((x,y,z)),None,i,2-z
 def find_nearest(self,p):return self.tree.find_nearest(p)
def signature(source,guide,corners,n):
 return l.digest([source.as_pointer(),guide.as_pointer(),m.mesh_points(source),m.curve_points(guide),corners,n])
def prepare(source,guide,corners,n):
 if source.type!='MESH' or source.mode!='OBJECT' or source.modifiers:raise ValueError('source_object_mode_no_modifiers')
 frame=Frame(corners);v,_=m.mesh_points(source);v=[frame.local(p) for p in v]
 if len(v)>20000 or not all(math.isfinite(c) for p in v for c in p):raise ValueError('source_budget')
 source.data.calc_loop_triangles();tri=[tuple(t.vertices) for t in source.data.loop_triangles];tree=ChartTree(v,tri)
 pts=[frame.local(p) for p in m.curve_points(guide)]
 if not pts:raise ValueError('missing_guide')
 xy=[]
 for i,(x,y,z) in enumerate(pts):
  endpoint=(-1.,0.) if i==0 else (1.,0.) if i==len(pts)-1 else None
  if endpoint and math.hypot(x-endpoint[0],y-endpoint[1])<2e-5:x,y=endpoint
  p=k.project(tree,x,y)
  if abs(z-p[2])>.035:raise ValueError('guide_off_surface')
  xy.append((x,y))
 return frame,tree,l.validate(n,xy)
class LocalPreview:
 def __init__(self,source,guide,corners,n):
  self.source=source;self.guide=guide;self.corners=tuple(tuple(p) for p in corners);self.n=n;self.target=None;self.payload=None
  self.before=signature(source,guide,self.corners,n)
  self.frame,self.tree,req=prepare(source,guide,self.corners,n)
  self.target=bpy.data.objects.new('R48N_owned',bpy.data.meshes.new('R48N_empty'));bpy.context.scene.collection.objects.link(self.target)
  try:
   self.session=l.Session(self.target,self.tree);self.payload,self.attempts=self.session.preview(req)
   if self.payload is None:raise ValueError('quality_rejected')
   assert signature(source,guide,self.corners,n)==self.before
  except Exception:self.cancel();raise
 def cancel(self):
  if self.target:
   self.session.cancel();m.delete_owned(self.target);self.target=None
  self.payload=None
 def commit(self):
  if self.target is None or self.payload is None:raise ValueError('no_preview')
  try:
   if signature(self.source,self.guide,self.corners,self.n)!=self.before:raise ValueError('input_changed')
   self.session.commit(self.payload)
   for v in self.target.data.vertices:v.co=self.frame.world(v.co)
   self.target.data.update()
   out=self.target;self.target=None;self.payload=None;out.name='R48N_committed'
   return out
  except Exception:self.cancel();raise
def fixture(name,sx,sy,rot,offset,layer=False,hole=False):
 # Build world source and Curve with independently stored local object coordinates.
 M=Matrix.Rotation(rot[0],4,'X')@Matrix.Rotation(rot[1],4,'Z');M.translation=Vector(offset)
 def world(x,y,z):return tuple(M@Vector((sx*x,sy*y,min(sx,sy)*z)))
 n=24;V=[];F=[]
 for j in range(n+1):
  for i in range(n+1):
   x,y=-1.1+2.2*i/n,-1.1+2.2*j/n;V.append(world(x,y,k.surface(x,y)))
 for j in range(n):
  for i in range(n):
   if hole and 10<=i<=13 and 10<=j<=13:continue
   a=j*(n+1)+i;F.append((a,a+1,a+n+2,a+n+1))
 if layer:
  count=len(V);V+= [tuple(Vector(p)+M.to_3x3()@Vector((0,0,.2*min(sx,sy)))) for p in V];F+= [tuple(i+count for i in q) for q in F]
 src=bpy.data.objects.new(name+'_source',k.make_mesh(name+'_mesh',V,[],F));bpy.context.scene.collection.objects.link(src)
 pts=l.CASES['asymmetric_8'][1];c=bpy.data.curves.new(name+'_curve','CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,(x,y) in zip(s.points,pts):p.co=(*world(x,y,k.surface(x,y)),1)
 guide=bpy.data.objects.new(name+'_guide',c);bpy.context.scene.collection.objects.link(guide)
 corners=[world(x,y,0) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
 bpy.context.view_layer.update();return src,guide,corners
def reject(fn,reason):
 try:fn()
 except ValueError as e:
  assert str(e)==reason,(str(e),reason);return str(e)
 raise AssertionError('negative accepted '+reason)
def run(name,cfg):
 src,guide,corners=fixture(name,*cfg);before=signature(src,guide,corners,8);p=LocalPreview(src,guide,corners,8);row={'method':p.payload.method,'attempts':p.attempts,'queries':p.tree.queries}
 assert signature(src,guide,corners,8)==before
 payload=p.payload;frame=p.frame;out=p.commit();v,f=k.audit.snapshot(out.data);a=k.audit.audit(v,f)
 assert len(v)==81 and len(f)==64 and a['quads']==64 and a['euler']==1
 err=max(math.dist(x,frame.world(y)) for x,y in zip(v,payload.vertices));assert err<2e-6
 row.update(world_roundtrip_error=err,vertices=len(v),quads=a['quads'],input_unchanged=signature(src,guide,corners,8)==before)
 assert row['input_unchanged'];row['replay']=reject(p.commit,'no_preview')
 p=LocalPreview(src,guide,corners,8);guide.location.x+=.03;bpy.context.view_layer.update();row['guide_transform']=reject(p.commit,'input_changed')
 guide.location.x-=.03;bpy.context.view_layer.update()
 p=LocalPreview(src,guide,corners,8);src.location.z+=.03;bpy.context.view_layer.update();row['source_transform']=reject(p.commit,'input_changed')
 m.delete_owned(out);return row
def main():
 report={'cases':{},'controls':{}}
 for name,cfg in {'tilted_square':(.65,.65,(.6,.4),(2.,-.7,.8)),'rotated_rect':(.9,.45,(-.8,1.1),(-1.,1.5,.3))}.items():
  try:report['cases'][name]=run(name,cfg)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48N_CASE',name,json.dumps(report['cases'][name]),flush=True)
 try:
  src,g,c=fixture('layer',.7,.7,(.2,.3),(0,0,0),layer=True);report['controls']['layer']=reject(lambda:LocalPreview(src,g,c,8),'ambiguous_projection')
  src,g,c=fixture('hole',.7,.7,(.2,.3),(0,0,0),hole=True);report['controls']['hole']=reject(lambda:LocalPreview(src,g,c,8),'missing_projection')
  bad=list(c);bad[2]=tuple(Vector(bad[2])+Vector((.1,0,0)));report['controls']['skew']=reject(lambda:Frame(bad),'not_rectangular')
  report['controls']['no_pending']=not any(o.name.startswith('R48N_owned') for o in bpy.data.objects);assert report['controls']['no_pending']
 except Exception:report['control_error']=traceback.format_exc()
 report['complete']=all('error' not in r for r in report['cases'].values()) and 'control_error' not in report
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R48N_SUMMARY',json.dumps(report['controls']),flush=True);assert report['complete'],report
if __name__=='__main__':main()
