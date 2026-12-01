"""R48Y background operator acceptance; no interactive viewport claim."""
import bpy,pathlib,sys,importlib.util,json,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48y_sidebar',R/'sidebar.py')
ui=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ui;spec.loader.exec_module(ui)
x=ui.x;k=ui.k;m=ui.m
def curve(name,points,frame):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
 sp=data.splines.new('POLY');sp.points.add(len(points)-1)
 for pt,(a,b) in zip(sp.points,points):pt.co=(*frame.world((a,b,k.surface(a,b))),1)
 obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);return obj
def inventory():
 return (set(bpy.data.objects.keys()),set(bpy.data.meshes.keys()))
def run(mode):
 ctx=bpy.context;scene=ctx.scene;settings=scene.r48y
 src,_,corners=x.n.fixture(mode,.8,.6,(.4,.3),(1.,-.4,.6));frame=x.n.Frame(corners)
 settings.source=src;settings.mode=mode
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new(mode+'_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=pt
  setattr(settings,'corner'+str(i),obj)
 if mode=='patch':
  sides,g=x.o.fixture('curved')
  for name,points in zip(('bottom','right','top','left','guide'),(*sides,g)):
   setattr(settings,name,curve(mode+'_'+name,points,frame))
  settings.nx=settings.ny='8';expected=64
 else:
  left,right,_=x.s.fixture(False)
  settings.left=curve(mode+'_left',left,frame);settings.right=curve(mode+'_right',right,frame)
  settings.ratio='4:6';expected=9
 ctx.view_layer.update()
 original=ui.read(ctx)[3];base=inventory()
 active=ctx.view_layer.objects.active;selected={obj.name for obj in ctx.selected_objects}
 checks={}
 def preview():
  assert bpy.ops.gl_shared.preview()=={'FINISHED'},settings.status
  state=ui.ACTIVE[scene.as_pointer()];assert len(state['overlay'].data.polygons)==expected
  assert state['overlay'].display_type=='WIRE' and state['overlay'].hide_render
  assert ui.read(ctx)[3]==original
  assert ctx.view_layer.objects.active==active and {obj.name for obj in ctx.selected_objects}==selected
  return state
 def clean():
  assert scene.as_pointer() not in ui.ACTIVE and inventory()==base
 state=preview();method=state['payload'].method;before=inventory()
 assert bpy.ops.gl_shared.commit()=={'FINISHED'},settings.status
 fresh=set(bpy.data.objects.keys())-base[0];assert len(fresh)==1
 out=bpy.data.objects[next(iter(fresh))];assert out!=src and len(out.data.polygons)==expected
 assert ui.read(ctx)[3]==original;checks['commit']=True;m.delete_owned(out);clean()
 assert bpy.ops.gl_shared.commit()=={'CANCELLED'};checks['replay']=True
 preview();assert bpy.ops.gl_shared.cancel()=={'FINISHED'};clean();checks['cancel']=True
 state=preview();state['overlay'].location.x+=.01;ctx.view_layer.update()
 assert bpy.ops.gl_shared.commit()=={'CANCELLED'} and settings.status=='preview_changed',settings.status
 clean();checks['overlay_transform']=True
 state=preview();state['overlay'].data.vertices[0].co.x+=.01;state['overlay'].data.update()
 assert bpy.ops.gl_shared.commit()=={'CANCELLED'} and settings.status=='preview_changed',settings.status
 clean();checks['overlay_mesh']=True
 preview()
 if mode=='patch':settings.nx='6'
 else:settings.ratio='4:8'
 assert bpy.ops.gl_shared.commit()=={'CANCELLED'} and settings.status=='input_changed',settings.status
 clean();checks['settings_change']=True
 if mode=='patch':settings.nx='8'
 else:settings.ratio='4:6'
 preview();c=settings.left;c.location.z+=.1;ctx.view_layer.update()
 assert bpy.ops.gl_shared.commit()=={'CANCELLED'},settings.status
 clean();checks['curve_change']=True;c.location.z-=.1;ctx.view_layer.update()
 # Re-read after floating transform round trip.
 original=ui.read(ctx)[3]
 preview();settings.corner0.location.x+=.01;ctx.view_layer.update()
 assert bpy.ops.gl_shared.commit()=={'CANCELLED'},settings.status
 clean();checks['marker_change']=True;settings.corner0.location.x-=.01;ctx.view_layer.update()
 checks['no_temporary_objects']=True
 return {'method':method,'quads':expected,'checks':checks}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 ui.register()
 try:
  for mode in ('patch','transition'):
   try:report['cases'][mode]=run(mode)
   except Exception:report['cases'][mode]={'error':traceback.format_exc()}
   print('R48Y_CASE',mode,json.dumps(report['cases'][mode]),flush=True)
 finally:ui.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r48y') and not ui.ACTIVE
 report['complete']=report['unregistered'] and all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
