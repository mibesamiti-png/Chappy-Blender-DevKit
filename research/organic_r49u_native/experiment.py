"""R49U: four next-patch screen-space strokes, inherited seam, joined commit."""
import bpy,pathlib,sys,importlib.util,json,traceback,math,time
from mathutils import Vector,Quaternion
from bpy_extras.view3d_utils import location_3d_to_region_2d
R=pathlib.Path(__file__).resolve().parent
import os
PACKAGE='chappy_patch_lab'
archive=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert bpy.ops.preferences.addon_install(filepath=str(archive),overwrite=True)=={'FINISHED'}
assert bpy.ops.preferences.addon_enable(module=PACKAGE)=={'FINISHED'}
pkg=sys.modules[PACKAGE];bridge=pkg.adapter
root=pathlib.Path(pkg.__file__).resolve().parent
assert root.is_relative_to(pathlib.Path(os.environ['BLENDER_USER_SCRIPTS']).resolve())
assert pkg.bl_info['version']==(0,2,0)
assert 'native_acceptance' not in sys.modules and 'cbdk_geometry' not in sys.modules
for name,mod in tuple(sys.modules.items()):
 if name.startswith(PACKAGE+'.') and getattr(mod,'__file__',None):
  assert pathlib.Path(mod.__file__).resolve().is_relative_to(root),(name,mod.__file__)
h=bridge.h;u=bridge.u
g=h.g;c=h.c;a=h.a;z=h.z;y=h.y;x=h.x;k=h.k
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
 ctx=bpy.context;state['checks']['installed_package']=True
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
  result=bpy.ops.gl_next.draw('INVOKE_DEFAULT')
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
 report={'blender':bpy.app.version_string,'background':bpy.app.background,'installed_root':str(root),'checks':state['checks'],'gpu_draws':state['gpu_draws'],'last_gpu_vertices':state.get('last_gpu_vertices',0),'complete':error is None,'snaps':state.get('snaps',{})}
 if error:report['error']=error
 try:
  assert bpy.ops.preferences.addon_disable(module=PACKAGE)=={'FINISHED'};report['unregistered']=not hasattr(bpy.types.Scene,'r49m') and not hasattr(bpy.types.Scene,'r49g') and not hasattr(bpy.types.Scene,'r48y') and not hasattr(bpy.types.Scene,'r49l') and not a.LIVE and not z.ACTIVE and not hasattr(bpy.types.Scene,'r48z')
 except Exception:report['teardown_error']=traceback.format_exc();report['complete']=False
 report['complete']=report['complete'] and report.get('unregistered',False)
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R49U_RESULT',json.dumps(report),flush=True)
 bpy.ops.wm.quit_blender()
def prepare_first():
 scene=state['win'].scene;frame=state['frame'];s=scene.r48y
 s.nx=s.ny='8';scene.r49g.nx='8'
 seam,rows=g.f.p.fixture('curved');sides,guide=rows[0]
 points=dict(zip(('bottom','right','top','left','guide'),(*sides,guide)))
 for slot in ('bottom','right','left','top','guide'):
  st=c.Stroke(scene,slot)
  for px,py in points[slot]:
   origin=frame.world((px,py,1.7));direction=Vector(frame.world((px,py,-1.7)))-Vector(origin)
   assert st.add_ray(origin,direction)=='added'
  st.finish();bpy.context.view_layer.update()
 state['first_sig']=y.read(bpy.context)[3]
 state['seam']=s.right;state['first_curves']={o.as_pointer() for o in (s.bottom,s.right,s.top,s.left,s.guide)}
 state['base']=inventory();state['snaps']={}
def setup_actions():
 seam,rows=g.f.p.fixture('curved');sides,guide=rows[1]
 actions=[];points_by_slot=dict(zip(('bottom','top','outer','guide'),(sides[0],sides[2],sides[1],guide)))
 for slot in ('bottom','top','outer','guide'):
  points=points_by_slot[slot];actions.append(('start',slot))
  for j,(px,py) in enumerate(points):
   if j in (0,len(points)-1):px-=.008;py+=.007
   actions.append(('click',(px,py)))
  actions.extend([('finish',slot),('verify',slot)])
 actions.extend([('preview',None),('export',None),('graph_preview',None),('commit',None),('verify_output',None)])
 return actions
ACTIONS=setup_actions()
def tick():
 try:
  if time.monotonic()-state['started']>90:raise RuntimeError('timer_budget')
  i=state['stage'];state['stage']+=1
  if i==0:setup();prepare_first();return .65
  task,arg=ACTIONS[i-1];scene=state['win'].scene;key=scene.as_pointer()
  if task=='start':
   scene.r49h.slot=arg;state['capture_base']=inventory();invoke()
  elif task=='click':click(arg)
  elif task=='finish':
   live=a.LIVE[key];assert len(live.stroke.points)==5,(arg,len(live.stroke.points),live.error)
   assert not live.error and inventory()==state['capture_base'];state['stroke']=live.stroke
   if arg=='guide':shot('next_guide_live.png')
   event('RET','PRESS')
  elif task=='verify':
   assert not a.LIVE and not z.ACTIVE
   obj=getattr(scene.r49g,arg);assert obj and len(obj.data.splines[0].points)==5
   distances=state['stroke'].snapped;assert len(distances)==({'bottom':1,'top':1,'outer':2,'guide':2}[arg])
   assert all(v<=c.SNAP for v in distances.values())
   state['snaps'][arg]=distances;state['checks']['capture_'+arg]=True
  elif task=='preview':
   with bpy.context.temp_override(window=state['win'],area=state['area'],region=state['region']):
    assert bpy.ops.gl_pair.preview()=={'FINISHED'},scene.r49g.status
   st=g.ACTIVE[key];assert len(st['overlay'].data.polygons)==128
   report=json.loads(st['payload'].report_json);assert report['shared_edges']==8 and not report['exact']['hits']
   state['checks']['preview']=True;state['pair_payload']=st['payload'];shot('pair_preview.png')
  elif task=='export':
   before=inventory();texts=set(bpy.data.texts.keys())
   assert bpy.ops.gl_graph.from_drawn_pair()=={'FINISHED'},scene.r49l.status
   doc=scene.r49l.document;assert doc and len(set(bpy.data.texts.keys())-texts)==1
   assert inventory()==before
   req=u.parse(doc.as_string());assert len(req['graph']['edges'])==7 and req['policies']==['auto','auto']
   original=doc.as_string()
   assert bpy.ops.gl_graph.from_drawn_pair()=={'CANCELLED'}
   assert doc.as_string()==original and len(set(bpy.data.texts.keys())-texts)==1
   state['checks']['document_created_no_overwrite']=True
  elif task=='graph_preview':
   g.clear(scene)
   assert bpy.ops.gl_graph.preview()=={'FINISHED'},scene.r49l.status
   payload=u.ACTIVE[key]['payload'];report=json.loads(payload.report_json)
   assert len(payload.faces)==128 and len(payload.vertices)==153 and not report['exact']['hits']
   def mesh_signature(p):
    coords=[k.key(pt) for pt in p.vertices]
    return sorted(tuple(sorted(coords[i] for i in face)) for face in p.faces)
   assert mesh_signature(payload)==mesh_signature(state['pair_payload'])
   state['checks']['graph_matches_pair']=True;shot('graph_preview.png')
  elif task=='commit':
   with bpy.context.temp_override(window=state['win'],area=state['area'],region=state['region']):
    assert bpy.ops.gl_graph.commit()=={'FINISHED'},scene.r49l.status
  elif task=='verify_output':
   assert not a.LIVE and not z.ACTIVE and not g.ACTIVE and not u.ACTIVE
   out=[obj for obj in scene.objects if obj.name.startswith('GL_graph_committed')];assert len(out)==1 and len(out[0].data.polygons)==128 and len(out[0].data.vertices)==153
   s=scene.r48y
   assert s.right==state['seam'] and {o.as_pointer() for o in (s.bottom,s.right,s.top,s.left,s.guide)}==state['first_curves']
   assert y.read(bpy.context)[3]==state['first_sig'] and x.signature(state['src'],state['corners'],{'test':True})==state['before']
   assert state['gpu_draws']>0
   state['checks']['commit']=True;state['checks']['first_patch_unchanged']=True;shot('pair_committed.png');finish();return None
  return .45
 except Exception:finish(traceback.format_exc());return None
if __name__=='__main__':bpy.app.timers.register(tick,first_interval=1.5)
