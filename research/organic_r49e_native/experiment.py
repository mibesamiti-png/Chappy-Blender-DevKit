"""R49E: actual foreground cue rendering and GUI rejection; reuse R49C environment."""
import bpy,pathlib,sys,importlib.util,json,traceback,math,time
from mathutils import Vector,Quaternion
from bpy_extras.view3d_utils import location_3d_to_region_2d
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49e_d',R.parent/'organic_r49d_native'/'sidebar.py')
d=importlib.util.module_from_spec(spec);sys.modules[spec.name]=d;spec.loader.exec_module(d)
c=d.c;a=c.a;z=c.z;y=c.y;x=c.x;k=c.k
state={'stage':0,'checks':{},'gpu_draws':0,'started':time.monotonic()}
original_render=a.gpu_render
def render(positions):
 original_render(positions)
 state['gpu_draws']+=1
 state['last_gpu_vertices']=len(positions)
a.gpu_render=render
original_cues=d.render_cues
def cue_render(groups):
 original_cues(groups)
 state['cue_draws']=state.get('cue_draws',0)+1
 state['cue_states']=[near for _,_,near in groups]
d.render_cues=cue_render
def inventory():
 return tuple(set(d.keys()) for d in (bpy.data.objects,bpy.data.meshes,bpy.data.curves))
def setup():
 d.register();ctx=bpy.context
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
 report={'blender':bpy.app.version_string,'background':bpy.app.background,'checks':state['checks'],'gpu_draws':state['gpu_draws'],'last_gpu_vertices':state.get('last_gpu_vertices',0),'complete':error is None,'cue_draws':state.get('cue_draws',0),'cue_states_seen':state.get('seen',[])}
 if error:report['error']=error
 try:
  d.unregister();report['unregistered']=not a.LIVE and not z.ACTIVE and not hasattr(bpy.types.Scene,'r48z')
 except Exception:report['teardown_error']=traceback.format_exc();report['complete']=False
 report['complete']=report['complete'] and report.get('unregistered',False)
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R49E_RESULT',json.dumps(report),flush=True)
 bpy.ops.wm.quit_blender()
def prepare_dependencies():
 scene=state['win'].scene;frame=state['frame']
 sides,g=x.o.fixture('curved');points=dict(zip(('bottom','right','top','left'),sides))
 for slot in ('bottom','right','left'):
  st=c.Stroke(scene,slot)
  for px,py in points[slot]:
   origin=frame.world((px,py,1.7));direction=Vector(frame.world((px,py,-1.7)))-Vector(origin)
   assert st.add_ray(origin,direction)=='added'
  st.finish();bpy.context.view_layer.update()
 state['base']=inventory();state['old_guide']=scene.r48y.guide;state['seen']=[]
def expect_cues(expected,name):
 live=a.LIVE[state['win'].scene.as_pointer()]
 assert not live.error,live.error
 assert state.get('cue_draws',0)>0 and state.get('cue_states')==expected,(state.get('cue_states'),expected)
 state['seen'].append(expected);state['checks'][name]=True
def tick():
 try:
  if time.monotonic()-state['started']>90:raise RuntimeError('timer_budget')
  i=state['stage'];state['stage']+=1
  if i==0:setup();prepare_dependencies()
  elif i==1:invoke()
  elif i==2:
   expect_cues([False,False],'initial_amber_targets');shot('targets_amber.png')
   click((-.70,0))
  elif i==3:click((0,-.22))
  elif i==4:click((.86,0))
  elif i==5:
   expect_cues([True,False],'mixed_target_states')
   assert inventory()==state['base'];shot('targets_mixed.png');event('RET','PRESS')
  elif i==6:
   scene=state['win'].scene
   assert not a.LIVE and not z.ACTIVE and inventory()==state['base'] and scene.r48y.guide==state['old_guide']
   state['checks']['distant_gui_rejected']=True;invoke()
  elif i==7:click((-.85,.008))
  elif i==8:click((0,-.22))
  elif i==9:click((.85,.008))
  elif i==10:
   expect_cues([True,True],'both_green_targets');shot('targets_green.png');event('RET','PRESS')
  elif i==11:
   scene=state['win'].scene;g=scene.r48y.guide
   assert not a.LIVE and not z.ACTIVE and g!=state['old_guide'] and len(g.data.splines[0].points)==3
   assert state['old_guide'].name in bpy.data.objects
   assert x.signature(state['src'],state['corners'],{'test':True})==state['before']
   state['checks']['valid_gui_commit']=True;state['checks']['source_unchanged']=True
   finish();return None
  return .65
 except Exception:finish(traceback.format_exc());return None
if __name__=='__main__':bpy.app.timers.register(tick,first_interval=1.5)
