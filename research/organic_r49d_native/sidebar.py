"""R49D: endpoint target cues over frozen R49C snapping.
Separate overlay, same declared targets and snap radius; no geometry edits.
"""
import bpy,pathlib,sys,importlib.util,math
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49d_c',R.parent/'organic_r49c_native'/'sidebar.py')
c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
a=c.a;z=c.z;y=c.y;x=c.x
def cues(stroke):
 result=[]
 for index,pt in sorted(stroke.targets.items()):
  p=Vector(pt);frame=stroke.frame
  u=frame.u*(c.SNAP*frame.sx);v=frame.v*(c.SNAP*frame.sy)
  positions=[]
  for i in range(32):
   for t in (i,i+1):
    angle=t*math.tau/32
    positions.append(tuple(p+u*math.cos(angle)+v*math.sin(angle)))
  current=None
  if stroke.points:current=stroke.points[0 if index==0 else -1]
  near=False
  if current is not None:
   q=frame.local(current);target=frame.local(pt);near=math.hypot(q[0]-target[0],q[1]-target[1])<=c.SNAP
  result.append((index,tuple(positions),near))
 return tuple(result)
def render_cues(groups):
 import gpu
 from gpu_extras.batch import batch_for_shader
 shader=gpu.shader.from_builtin('POLYLINE_UNIFORM_COLOR')
 for index,positions,near in groups:
  batch=batch_for_shader(shader,'LINES',{'pos':positions})
  shader.bind();shader.uniform_float('viewportSize',gpu.state.viewport_get()[2:])
  shader.uniform_float('lineWidth',2.5);shader.uniform_float('color',(.2,1.,.55,1.) if near else (1.,.65,.12,1.))
  batch.draw(shader)
class Overlay(a.Overlay):
 def __init__(self,*args,cue_render=None,**kwargs):
  super().__init__(*args,**kwargs);self.cue_render=cue_render or render_cues
 def draw(self):
  if self.closed or self.error or self.get_scope()!=self.owner:return
  super().draw()
  if self.error:return
  try:
   groups=cues(self.stroke)
   if groups:self.cue_render(groups)
  except Exception as e:self.error=type(e).__name__+': '+str(e)
class Draw(bpy.types.Operator):
 bl_idname='gl_stroke.draw';bl_label='Draw surface stroke (snap targets)'
 cleanup=a.Draw.cleanup;modal=a.Draw.modal;cancel=a.Draw.cancel
 def invoke(self,context,event):
  if context.area is None or context.area.type!='VIEW_3D' or context.mode!='OBJECT':return {'CANCELLED'}
  self.area=context.area;self.scene_key=context.scene.as_pointer()
  if self.scene_key in z.ACTIVE:return {'CANCELLED'}
  self.region=next((r for r in self.area.regions if r.type=='WINDOW'),None);self.rv3d=context.space_data.region_3d
  if self.region is None or self.rv3d is None:return {'CANCELLED'}
  try:
   self.stroke=c.Stroke(context.scene,context.scene.r48z.slot);self.dragging=False
   z.ACTIVE[self.scene_key]=self.stroke
   owner=tuple(obj.as_pointer() for obj in (context.window,self.area,self.region,context.scene))
   live=Overlay(self.stroke,owner);a.LIVE[self.scene_key]=live;live.install();a.AREAS[self.scene_key]=self.area
   context.window_manager.modal_handler_add(self)
   self.area.header_text_set('Amber: snap target | Green: within range | Enter finish');self.area.tag_redraw()
   return {'RUNNING_MODAL'}
  except Exception as e:
   if hasattr(self,'stroke'):self.stroke.cancel()
   self.cleanup(context);self.report({'WARNING'},str(e));return {'CANCELLED'}
CLASSES=(z.Settings,Draw,c.Panel)
def register():
 y.register()
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r48z=bpy.props.PointerProperty(type=z.Settings)
 bpy.app.handlers.load_pre.append(a.clear_all)
def unregister():
 a.clear_all()
 if a.clear_all in bpy.app.handlers.load_pre:bpy.app.handlers.load_pre.remove(a.clear_all)
 del bpy.types.Scene.r48z
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
 y.unregister()
if __name__=='__main__':register()
