"""R49A native capture and overlay lifecycle tests.
GPU callback backend substituted for background run; not interactive graphics evidence.
"""
import bpy,pathlib,sys,importlib.util,json,traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49a_sidebar',R/'sidebar.py')
a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
z=a.z;x=z.x;k=z.k
def inventory():
 return tuple(set(d.keys()) for d in (bpy.data.objects,bpy.data.meshes,bpy.data.curves))
def run():
 ctx=bpy.context;scene=ctx.scene;s=scene.r48y
 src,g,corners=x.n.fixture('live',.8,.6,(.4,.3),(1,-.4,.6));frame=x.n.Frame(corners)
 s.source=src;s.mode='patch';s.guide=g
 for i,p in enumerate(corners):
  obj=bpy.data.objects.new('live_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=p;setattr(s,'corner'+str(i),obj)
 ctx.view_layer.update();base=inventory();before=x.signature(src,corners,{'test':True})
 checks={};calls=[];removed=[];registered=[];owner=(1,2,3,4);current=[owner]
 def add(fn,args,region,stage):
  assert args==() and region=='WINDOW' and stage=='POST_VIEW';registered.append(fn);return len(registered)
 def remove(handle,region):
  assert region=='WINDOW';removed.append(handle)
 def ray(st,px,py):
  origin=frame.world((px,py,1.7));direction=Vector(frame.world((px,py,-1.7)))-Vector(origin)
  return st.add_ray(origin,direction)
 st=z.Stroke(scene,'guide');live=a.Overlay(st,owner,add,remove,lambda:current[0],calls.append);live.install()
 registered[0]();assert not calls
 assert ray(st,-.7,0)=='added';registered[0]();assert len(calls[-1])==4
 assert ray(st,0,.1)=='added';registered[0]();assert len(calls[-1])==10
 assert ray(st,.7,0)=='added';registered[0]();assert len(calls[-1])==16
 checks['live_geometry_growth']=True
 current[0]=(1,2,99,4);n=len(calls);registered[0]();assert len(calls)==n;current[0]=owner
 checks['viewport_scope']=True
 try:live.install()
 except ValueError as e:assert str(e)=='overlay_already_installed'
 else:raise AssertionError('duplicate handler')
 checks['duplicate_install_rejected']=True
 assert inventory()==base;checks['no_scene_objects_during_draw']=True
 live.close();live.close();registered[0]();assert removed==[1] and len(calls)==n
 checks['idempotent_close']=True
 out=st.finish();assert out==s.guide and g.name in bpy.data.objects
 checks['finish_existing_curve_preserved']=True
 base=inventory();st=z.Stroke(scene,'guide');assert ray(st,0,0)=='added'
 def fail(pts):raise RuntimeError('synthetic GPU failure')
 live=a.Overlay(st,owner,add,remove,lambda:current[0],fail);live.install();live.draw()
 assert live.error=='RuntimeError: synthetic GPU failure';checks['render_error_recorded']=True
 key=scene.as_pointer();a.LIVE[key]=live;z.ACTIVE[key]=st
 a.clear_all();assert live.closed and st.closed and not a.LIVE and not z.ACTIVE and removed==[1,2]
 assert inventory()==base;checks['global_cleanup']=True
 assert x.signature(src,corners,{'test':True})==before;checks['source_unchanged']=True
 return {'checks':checks,'sample_vertex_counts':[4,10,16],'handler_adds':len(registered),'handler_removes':len(removed)}
def main():
 report={'blender':bpy.app.version_string,'gpu_backend':'mocked_lifecycle'}
 a.register()
 try:
  try:report['case']=run()
  except Exception:report['error']=traceback.format_exc()
 finally:a.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r48z') and not hasattr(bpy.types.Scene,'r48y') and a.clear_all not in bpy.app.handlers.load_pre
 report['complete']='error' not in report and report['unregistered']
 print('R49A_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
