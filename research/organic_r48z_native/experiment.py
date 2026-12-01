"""R48Z native ray acquisition and downstream sidebar acceptance."""
import bpy,pathlib,sys,importlib.util,json,traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48z_sidebar',R/'sidebar.py')
z=importlib.util.module_from_spec(spec);sys.modules[spec.name]=z;spec.loader.exec_module(z)
y=z.y;x=z.x;k=z.k;m=z.m
def reject(fn,reason):
 try:fn()
 except ValueError as e:assert str(e)==reason,(str(e),reason);return True
 raise AssertionError('unexpected acceptance')
def inventory():
 return tuple(set(data.keys()) for data in (bpy.data.objects,bpy.data.meshes,bpy.data.curves))
def run():
 ctx=bpy.context;scene=ctx.scene;settings=scene.r48y
 src,old,corners=x.n.fixture('stroke',.8,.6,(.4,.3),(1.,-.4,.6));frame=x.n.Frame(corners)
 settings.source=src;settings.mode='patch';settings.nx=settings.ny='8'
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('stroke_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=pt
  setattr(settings,'corner'+str(i),obj)
 settings.guide=old;ctx.view_layer.update()
 before=x.signature(src,corners,{'test':True});source_location=src.location.copy();marker_location=settings.corner0.location.copy();checks={};counts={}
 def ray(stroke,a,b):
  origin=frame.world((a,b,1.7));direction=Vector(frame.world((a,b,-1.7)))-Vector(origin)
  return stroke.add_ray(origin,direction)
 base=inventory();st=z.Stroke(scene,'guide')
 assert ray(st,0,0)=='added' and ray(st,0,0)=='near'
 assert ray(st,2,2)=='miss';st.cancel();assert inventory()==base
 checks['cancel_miss_near']=True
 checks['closed']=reject(lambda:st.finish(),'stroke_closed')
 st=z.Stroke(scene,'guide');assert ray(st,0,0)=='added'
 checks['short']=reject(st.finish,'stroke_too_short');assert inventory()==base
 st=z.Stroke(scene,'guide')
 for a in (-.7,.7):assert ray(st,a,0)=='added'
 src.location.x+=.01;ctx.view_layer.update()
 checks['source_edit']=reject(st.finish,'stroke_input_changed');assert inventory()==base
 src.location=source_location;ctx.view_layer.update()
 assert x.signature(src,corners,{'test':True})==before,'source restore mismatch'
 st=z.Stroke(scene,'guide')
 for a in (-.7,.7):assert ray(st,a,0)=='added'
 settings.corner0.location.x+=.01;ctx.view_layer.update()
 checks['marker_edit']=reject(st.finish,'stroke_input_changed');assert inventory()==base
 settings.corner0.location=marker_location;ctx.view_layer.update()
 assert tuple(settings.corner0.location)==tuple(marker_location),'marker restore mismatch'
 # Bounded capture and invalid ray; no scene mutation before finish.
 st=z.Stroke(scene,'bottom')
 checks['invalid_ray']=reject(lambda:st.add_ray((0,0,0),(0,0,0)),'invalid_ray')
 for i in range(33):assert ray(st,-.8+i*.04,-.5)=='added'
 assert ray(st,.7,-.5)=='full';st.cancel();assert inventory()==base
 checks['bounded']=True
 assert x.signature(src,corners,{'test':True})==before,'source changed before drawing'
 sides,guide=x.o.fixture('curved')
 for slot,points in zip(z.SLOTS,(*sides,guide)):
  st=z.Stroke(scene,slot);inv=inventory()
  for a,b in points:assert ray(st,a,b)=='added'
  assert inventory()==inv
  obj=st.finish();assert getattr(settings,slot)==obj and obj.type=='CURVE'
  counts[slot]=len(obj.data.splines[0].points)
  assert counts[slot]==len(points)
  ctx.view_layer.update()
 assert old.name in bpy.data.objects
 checks['old_curve_preserved']=True
 assert bpy.ops.gl_shared.preview()=={'FINISHED'},settings.status
 state=y.ACTIVE[scene.as_pointer()];assert len(state['overlay'].data.polygons)==64
 assert bpy.ops.gl_shared.commit()=={'FINISHED'},settings.status
 checks['downstream_commit']=True
 assert x.signature(src,corners,{'test':True})==before
 checks['source_unchanged']=True
 assert not y.ACTIVE and not z.ACTIVE
 return {'checks':checks,'points':counts,'quads':64}
def main():
 report={'blender':bpy.app.version_string}
 z.register()
 try:
  try:report['case']=run()
  except Exception:report['error']=traceback.format_exc()
 finally:z.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r48z') and not hasattr(bpy.types.Scene,'r48y')
 report['complete']='error' not in report and report['unregistered']
 print('R48Z_RESULT',json.dumps(report),flush=True)
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
