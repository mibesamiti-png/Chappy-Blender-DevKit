"""R49C: five screen-space strokes with declared endpoint snap and native patch commit."""
import bpy,pathlib,sys,importlib.util,json,traceback,math,time
from mathutils import Vector,Quaternion
from bpy_extras.view3d_utils import location_3d_to_region_2d
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49c_sidebar',R/'sidebar.py')
c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
a=c.a;z=c.z;y=c.y;x=c.x;k=c.k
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
 c.register();ctx=bpy.context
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
 report={'blender':bpy.app.version_string,'background':bpy.app.background,'checks':state['checks'],'gpu_draws':state['gpu_draws'],'last_gpu_vertices':state.get('last_gpu_vertices',0),'complete':error is None,'snaps':state.get('snaps',{})}
 if error:report['error']=error
 try:
  c.unregister();report['unregistered']=not a.LIVE and not z.ACTIVE and not hasattr(bpy.types.Scene,'r48z')
 except Exception:report['teardown_error']=traceback.format_exc();report['complete']=False
 report['complete']=report['complete'] and report.get('unregistered',False)
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R49C_RESULT',json.dumps(report),flush=True)
 bpy.ops.wm.quit_blender()
def setup_actions():
 sides,guide=x.o.fixture('curved')
 actions=[]
 # Input dependencies: both lateral curves must exist before top/guide.
 points_by_slot=dict(zip(('bottom','right','top','left','guide'),(*sides,guide)))
 for slot in ('bottom','right','left','top','guide'):
  points=points_by_slot[slot]
  actions.append(('start',slot))
  for j,(px,py) in enumerate(points):
   # Deliberate small endpoint displacement within declared snap radius.
   if slot!='bottom' and j in (0,len(points)-1):px+=.009;py+=.007
   actions.append(('click',(px,py)))
  actions.extend([('finish',slot),('verify',slot)])
 actions.extend([('preview',None),('commit',None),('verify_output',None)])
 return actions
ACTIONS=setup_actions()
def tick():
 try:
  if time.monotonic()-state['started']>90:raise RuntimeError('timer_budget')
  i=state['stage'];state['stage']+=1
  if i==0:setup();state['snaps']={};return .65
  task,arg=ACTIONS[i-1];scene=state['win'].scene;key=scene.as_pointer()
  if task=='start':
   scene.r48z.slot=arg;state['capture_base']=inventory();invoke()
  elif task=='click':click(arg)
  elif task=='finish':
   live=a.LIVE[key];assert len(live.stroke.points)==5,(arg,len(live.stroke.points),live.error)
   assert not live.error and inventory()==state['capture_base']
   state['stroke']=live.stroke
   if arg=='guide':shot('guide_live.png')
   event('RET','PRESS')
  elif task=='verify':
   assert not a.LIVE and not z.ACTIVE
   obj=getattr(scene.r48y,arg);assert obj and len(obj.data.splines[0].points)==5
   distances=state['stroke'].snapped;assert len(distances)==({'bottom':0,'right':1,'left':1,'top':2,'guide':2}[arg]),distances
   assert all(v<=c.SNAP for v in distances.values())
   state['snaps'][arg]=distances;state['checks']['capture_'+arg]=True
  elif task=='preview':
   with bpy.context.temp_override(window=state['win'],area=state['area'],region=state['region']):
    assert bpy.ops.gl_shared.preview()=={'FINISHED'},scene.r48y.status
   st=y.ACTIVE[key];assert len(st['overlay'].data.polygons)==64;state['checks']['preview']=True
   state['before_commit']=inventory();shot('patch_preview.png')
  elif task=='commit':
   with bpy.context.temp_override(window=state['win'],area=state['area'],region=state['region']):
    assert bpy.ops.gl_shared.commit()=={'FINISHED'},scene.r48y.status
  elif task=='verify_output':
   assert not a.LIVE and not z.ACTIVE and not y.ACTIVE
   out=[obj for obj in scene.objects if obj.name.startswith('GL_shared_patch')];assert len(out)==1 and len(out[0].data.polygons)==64
   assert state['old'].name in bpy.data.objects and x.signature(state['src'],state['corners'],{'test':True})==state['before']
   assert state['gpu_draws']>0
   state['checks']['commit']=True;state['checks']['source_unchanged']=True;shot('patch_committed.png');finish();return None
  return .45
 except Exception:finish(traceback.format_exc());return None
if __name__=='__main__':bpy.app.timers.register(tick,first_interval=1.5)
