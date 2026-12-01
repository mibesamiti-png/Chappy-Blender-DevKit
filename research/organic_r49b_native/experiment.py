"""R49B: actual foreground Blender, simulated window events, real GPU overlay.
Fixed virtual display trial; no manual/user usability claim.
"""
import bpy,pathlib,sys,importlib.util,json,traceback,math,time
from mathutils import Vector,Quaternion
from bpy_extras.view3d_utils import location_3d_to_region_2d
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49b_a',R.parent/'organic_r49a_native'/'sidebar.py')
a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
z=a.z;y=z.y;x=z.x;k=z.k
state={'stage':0,'checks':{},'gpu_draws':0,'started':time.monotonic()}
original_render=a.gpu_render
def render(positions):
 original_render(positions)
 state['gpu_draws']+=1
 state['last_gpu_vertices']=len(positions)
a.gpu_render=render
def inventory():
 return tuple(set(d.keys()) for d in (bpy.data.objects,bpy.data.meshes,bpy.data.curves))
def setup():
 a.register();ctx=bpy.context
 win=ctx.window_manager.windows[0];area=next(ar for ar in win.screen.areas if ar.type=='VIEW_3D')
 region=next(r for r in area.regions if r.type=='WINDOW')
 src,g,corners=x.n.fixture('gui',.8,.6,(0,0),(0,0,0))
 frame=x.n.Frame(corners);s=win.scene.r48y;s.source=src;s.mode='patch';s.guide=g;win.scene.r48z.slot='guide'
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('gui_corner'+str(i),None);win.scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 # Default startup objects can obscure the source; hide them in viewport only.
 for obj in win.scene.objects:
  if obj not in (src,g) and not obj.name.startswith('gui_corner'):obj.hide_set(True)
 g.hide_set(True)
 rv=area.spaces.active.region_3d;rv.view_rotation=Quaternion((1,0,0,0));rv.view_perspective='ORTHO';rv.view_location=(0,0,0);rv.view_distance=3.5
 area.spaces.active.show_region_ui=True;area.spaces.active.overlay.show_overlays=False
 bpy.context.view_layer.update();area.tag_redraw()
 state.update(win=win,area=area,region=region,src=src,old=g,corners=corners,frame=frame,base=inventory(),before=x.signature(src,corners,{'test':True}))
def invoke():
 win,area,region=state['win'],state['area'],state['region']
 with bpy.context.temp_override(window=win,area=area,region=region):
  result=bpy.ops.gl_stroke.draw('INVOKE_DEFAULT')
 assert result=={'RUNNING_MODAL'},result
def event(kind,value,xy=None):
 win=state['win'];region=state['region'];area=state['area']
 if xy is None:px,py=region.width//2,region.height//2
 else:
  pt=Vector(state['frame'].world((*xy,k.surface(*xy))))
  co=location_3d_to_region_2d(region,area.spaces.active.region_3d,pt)
  assert co is not None and 10<co.x<region.width-10 and 10<co.y<region.height-10,co
  px,py=round(co.x),round(co.y)
 win.event_simulate(type=kind,value=value,x=region.x+px,y=region.y+py)
def click(xy):
 event('LEFTMOUSE','PRESS',xy);event('LEFTMOUSE','RELEASE',xy)
def shot(name):
 with bpy.context.temp_override(window=state['win'],area=state['area'],region=state['region']):
  assert bpy.ops.screen.screenshot(filepath=str(R/name))=={'FINISHED'}
def finish(error=None):
 report={'blender':bpy.app.version_string,'background':bpy.app.background,'checks':state['checks'],'gpu_draws':state['gpu_draws'],'last_gpu_vertices':state.get('last_gpu_vertices',0),'complete':error is None}
 if error:report['error']=error
 try:
  a.unregister();report['unregistered']=not a.LIVE and not z.ACTIVE and not hasattr(bpy.types.Scene,'r48z')
 except Exception:report['teardown_error']=traceback.format_exc();report['complete']=False
 report['complete']=report['complete'] and report.get('unregistered',False)
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R49B_RESULT',json.dumps(report),flush=True)
 bpy.ops.wm.quit_blender()
def tick():
 try:
  if time.monotonic()-state['started']>90:raise RuntimeError('timer_budget')
  i=state['stage'];state['stage']+=1
  if i==0:setup()
  elif i==1:invoke()
  elif i==2:click((-.65,0))
  elif i==3:click((0,.1))
  elif i==4:click((.65,0))
  elif i==5:
   live=a.LIVE[state['win'].scene.as_pointer()]
   assert len(live.stroke.points)==3,(len(live.stroke.points),live.error)
   assert not live.error and state['gpu_draws']>0 and state['last_gpu_vertices']==16,(live.error,state['gpu_draws'])
   assert inventory()==state['base'];state['checks']['real_gpu_and_events']=True
   shot('live_stroke.png');state['checks']['screenshot_saved']=True
   event('RET','PRESS')
  elif i==6:
   assert not a.LIVE and not z.ACTIVE
   g=state['win'].scene.r48y.guide
   assert g!=state['old'] and len(g.data.splines[0].points)==3 and state['old'].name in bpy.data.objects
   state['checks']['finish']=True;state['base_after']=inventory();invoke()
  elif i==7:click((-.5,.2))
  elif i==8:
   assert len(a.LIVE[state['win'].scene.as_pointer()].stroke.points)==1
   event('ESC','PRESS')
  elif i==9:
   assert not a.LIVE and not z.ACTIVE and inventory()==state['base_after']
   state['checks']['cancel']=True
   assert x.signature(state['src'],state['corners'],{'test':True})==state['before']
   state['checks']['source_unchanged']=True;shot('after_cancel.png');finish();return None
  return .65
 except Exception:finish(traceback.format_exc());return None
if __name__=='__main__':bpy.app.timers.register(tick,first_interval=1.5)
