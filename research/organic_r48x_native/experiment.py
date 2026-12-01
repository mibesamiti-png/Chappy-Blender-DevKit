"""R48X: bounded shared request/preview/commit API on real Blender source.
Research adapter, not production addon. Reuse verified geometry algorithms.
"""
import bpy,pathlib,sys,json,math,importlib.util,traceback
from dataclasses import dataclass
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48w',R.parent/'organic_r48w_native'/'experiment.py')
w=importlib.util.module_from_spec(spec);sys.modules[spec.name]=w;spec.loader.exec_module(w)
r=w.r;s=w.s;p=w.p;o=w.o;k=w.k;l=w.l;n=o.nmod;m=n.m
def canonical(req):
 return json.dumps(req,sort_keys=True,separators=(',',':'),allow_nan=False)
def chart(source,corners):
 if source.type!='MESH' or source.mode!='OBJECT' or source.modifiers:raise ValueError('source_object_mode_no_modifiers')
 frame=n.Frame(corners);v,_=m.mesh_points(source);v=[frame.local(pt) for pt in v]
 if len(v)>20000 or not all(math.isfinite(x) for pt in v for x in pt):raise ValueError('source_budget')
 source.data.calc_loop_triangles();tri=[tuple(t.vertices) for t in source.data.loop_triangles]
 return frame,n.ChartTree(v,tri)
def signature(source,corners,req):
 if source.type!='MESH' or source.mode!='OBJECT' or source.modifiers:raise ValueError('source_object_mode_no_modifiers')
 return l.digest([source.as_pointer(),m.mesh_points(source),corners,canonical(req)])
def strip_input(side):
 if not 2<=len(side)<=33 or any(len(pt)!=2 or not all(math.isfinite(x) and abs(x)<=1 for x in pt) for pt in side):raise ValueError('strip_domain')
 if any(b[1]<=a[1] for a,b in zip(side,side[1:])):raise ValueError('strip_order')
def solve(tree,req):
 mode=req.get('mode')
 if mode=='patch':
  if set(req)!=set(('mode','sides','guide','nx','ny')):raise ValueError('request_fields')
  nx,ny=req['nx'],req['ny']
  if any(type(x) is not int or x not in (4,6,8,10,12) for x in (nx,ny)):raise ValueError('division_budget')
  c=r.candidate(tree,(None,req['sides'],req['guide']),nx,ny)
  v,f,_,method,attempts=c
 elif mode=='transition':
  if set(req)!=set(('mode','left','right','a','b')):raise ValueError('request_fields')
  left,right=req['left'],req['right'];a,b=req['a'],req['b']
  if (a,b) not in ((4,8),(4,6),(6,4)):raise ValueError('unverified_transition_counts')
  strip_input(left);strip_input(right);attempts={}
  for i,plan in enumerate(dict.fromkeys(tuple(w.blocks(a,b,x)) for x in (False,True))):
   v,f,_,_,_,top,quality=w.strip(tree,left,right,a,b,plan)
   method='direct_blocks_'+str(i)
   ex=p.exact_check(v,f)
   reasons=[]
   if quality['min_projected_double_area']<=1e-9:reasons.append('projected_area')
   if quality['source_max']>.025:reasons.append('source_error')
   if ex['hits']:reasons.append('exact_contact')
   attempts[method]={'topology':top,'quality':quality,'exact':ex,'reasons':reasons}
   if not reasons:break
  else:
   if (a,b)!=(4,8) or len(left)!=3 or len(right)!=5:raise ValueError('quality_rejected')
   v,f,top,_,_,err,area=s.transition(tree,left,right);method='triangle_to_quads'
   attempts[method]={'topology':top,'source_max':err,'min_projected_double_area':area}
 else:raise ValueError('unknown_mode')
 a=k.audit.audit(v,f)
 if not(a['quads']==a['faces'] and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('final_topology')
 ex=p.exact_check(v,f)
 if ex['hits']:raise ValueError('exact_contact')
 return v,f,method,{'attempts':attempts,'topology':a,'exact':ex}
@dataclass(frozen=True)
class Payload:
 vertices:tuple
 faces:tuple
 method:str
 report_json:str
 token:str
class Session:
 def __init__(self,source,corners):
  self.source=source;self.corners=tuple(tuple(pt) for pt in corners);self.pending=None;self.rev=0
 def cancel(self):
  self.rev+=1;self.pending=None
 def preview(self,req):
  self.cancel();context=bpy.context
  if context.mode!='OBJECT':raise ValueError('object_mode_required')
  active=context.view_layer.objects.active;selected={obj.name for obj in context.selected_objects}
  try:
   before=signature(self.source,self.corners,req);frame,tree=chart(self.source,self.corners)
   v,f,method,report=solve(tree,json.loads(canonical(req)))
   if signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
   vv=tuple(tuple(pt) for pt in v);ff=tuple(tuple(face) for face in f);data=canonical(report)
   token=l.digest([self.rev,before,vv,ff,method,data]);payload=Payload(vv,ff,method,data,token)
   self.pending=(payload,before,frame,self.rev);return payload
  finally:m.restore(context,active,selected)
 def commit(self,req,payload):
  state=self.pending;self.pending=None
  if not state:raise ValueError('no_preview')
  old,before,frame,rev=state
  if payload is not old or rev!=self.rev:raise ValueError('stale_preview')
  if signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
  if l.digest([rev,before,payload.vertices,payload.faces,payload.method,payload.report_json])!=payload.token:raise ValueError('payload_changed')
  mesh=obj=None
  try:
   mesh=k.make_mesh('GL_shared_patch',tuple(frame.world(pt) for pt in payload.vertices),[],payload.faces)
   obj=bpy.data.objects.new('GL_shared_patch',mesh);bpy.context.scene.collection.objects.link(obj)
   vv,ff=k.audit.snapshot(mesh)
   assert len(vv)==len(payload.vertices) and tuple(tuple(face) for face in ff)==payload.faces
   if signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
   return obj
  except Exception:
   if obj:m.delete_owned(obj)
   elif mesh:bpy.data.meshes.remove(mesh)
   raise
def test(name,req):
 src,g,corners=n.fixture(name,.8,.6,(.4,.3),(1.,-.4,.6))
 session=Session(src,corners);before=signature(src,corners,req)
 objects=set(bpy.data.objects.keys());meshes=set(bpy.data.meshes.keys())
 active=bpy.context.view_layer.objects.active;selected={obj.name for obj in bpy.context.selected_objects}
 result=session.preview(req);assert set(bpy.data.objects.keys())==objects and set(bpy.data.meshes.keys())==meshes
 assert bpy.context.view_layer.objects.active==active and {obj.name for obj in bpy.context.selected_objects}==selected
 out=session.commit(req,result);assert signature(src,corners,req)==before
 report=json.loads(result.report_json);report['method']=result.method;report['controls']={}
 report['controls']['replay']=n.reject(lambda:session.commit(req,result),'no_preview');m.delete_owned(out)
 result=session.preview(req);session.cancel();report['controls']['cancel']=n.reject(lambda:session.commit(req,result),'no_preview')
 result=session.preview(req);src.location.x+=.02;bpy.context.view_layer.update()
 report['controls']['source_edit']=n.reject(lambda:session.commit(req,result),'input_changed')
 src.location.x-=.02;bpy.context.view_layer.update()
 result=session.preview(req);changed=dict(req);changed['mode']='invalid'
 report['controls']['request_edit']=n.reject(lambda:session.commit(changed,result),'input_changed')
 old=session.preview(req);new=session.preview(req)
 report['controls']['stale']=n.reject(lambda:session.commit(req,old),'stale_preview')
 assert set(bpy.data.objects.keys())==objects and set(bpy.data.meshes.keys())==meshes
 report['no_temporary_objects']=True;return report
def main():
 sides,g=o.fixture('curved');left,right,_=s.fixture(False)
 requests={'patch':{'mode':'patch','sides':sides,'guide':g,'nx':8,'ny':8},
 'transition':{'mode':'transition','left':left,'right':right,'a':4,'b':6}}
 report={'blender':bpy.app.version_string,'cases':{}}
 for name,req in requests.items():
  try:report['cases'][name]=test(name,req)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48X_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
