"""R49A: transient GPU stroke overlay over R48Z acquisition.
Research prototype. No persistent preview mesh; scope to initiating viewport.
"""
import bpy,pathlib,sys,importlib.util
from mathutils import Vector
from bpy.app.handlers import persistent
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49a_z',R.parent/'organic_r48z_native'/'sidebar.py')
z=importlib.util.module_from_spec(spec);sys.modules[spec.name]=z;spec.loader.exec_module(z)
LIVE={}
AREAS={}
def segments(points,frame):
 # A line strip and two small chart-plane ticks per sample. Independent pairs
 # keep the first point visible, without creating scene objects.
 out=[];u=frame.u*(.008*frame.sz);v=frame.v*(.008*frame.sz)
 for a,b in zip(points,points[1:]):out.extend((tuple(a),tuple(b)))
 for pt in points:
  p=Vector(pt);out.extend((tuple(p-u),tuple(p+u),tuple(p-v),tuple(p+v)))
 return tuple(out)
def scope(context):
 try:return tuple(obj.as_pointer() for obj in (context.window,context.area,context.region,context.scene))
 except (AttributeError,ReferenceError):return None
def gpu_render(positions):
 import gpu
 from gpu_extras.batch import batch_for_shader
 shader=gpu.shader.from_builtin('POLYLINE_UNIFORM_COLOR')
 batch=batch_for_shader(shader,'LINES',{'pos':positions})
 shader.bind();shader.uniform_float('viewportSize',gpu.state.viewport_get()[2:])
 shader.uniform_float('lineWidth',3.0);shader.uniform_float('color',(.12,1.,.50,1.))
 batch.draw(shader)
class Overlay:
 def __init__(self,stroke,owner,add=None,remove=None,get_scope=None,render=None):
  self.stroke=stroke;self.owner=owner;self.handle=None;self.error=None;self.closed=False
  self.add=add or bpy.types.SpaceView3D.draw_handler_add
  self.remove=remove or bpy.types.SpaceView3D.draw_handler_remove
  self.get_scope=get_scope or (lambda:scope(bpy.context));self.render=render or gpu_render
 def install(self):
  if self.closed or self.handle is not None:raise ValueError('overlay_already_installed')
  self.handle=self.add(self.draw,(),'WINDOW','POST_VIEW')
 def draw(self):
  if self.closed or self.error or self.get_scope()!=self.owner:return
  try:
   pts=segments(self.stroke.points,self.stroke.frame)
   if pts:self.render(pts)
  except Exception as e:
   self.error=type(e).__name__+': '+str(e)
 def close(self):
  if self.closed:return
  self.closed=True
  if self.handle is not None:
   handle=self.handle;self.handle=None;self.remove(handle,'WINDOW')
class Draw(bpy.types.Operator):
 bl_idname='gl_stroke.draw';bl_label='Draw surface stroke (live)'
 def cleanup(self,context):
  key=getattr(self,'scene_key',None);live=LIVE.pop(key,None);AREAS.pop(key,None)
  try:
   if live:live.close()
  finally:
   try:z.Draw.cleanup(self,context)
   except ReferenceError:pass
 def invoke(self,context,event):
  result=z.Draw.invoke(self,context,event)
  if result!={'RUNNING_MODAL'}:return result
  try:
   owner=tuple(obj.as_pointer() for obj in (context.window,self.area,self.region,context.scene))
   live=Overlay(self.stroke,owner);LIVE[self.scene_key]=live;live.install();AREAS[self.scene_key]=self.area;self.area.tag_redraw()
   return result
  except Exception as e:
   self.stroke.cancel();self.cleanup(context);self.report({'WARNING'},str(e));return {'CANCELLED'}
 def modal(self,context,event):
  live=LIVE.get(self.scene_key)
  try:
   if live is None or live.error:raise ValueError(live.error if live else 'overlay_removed')
   result=z.Draw.modal(self,context,event)
   if result=={'RUNNING_MODAL'}:self.area.tag_redraw()
   return result
  except Exception as e:
   self.stroke.cancel();self.cleanup(context);self.report({'WARNING'},str(e));return {'CANCELLED'}
 def cancel(self,context):
  if hasattr(self,'stroke'):self.stroke.cancel()
  if hasattr(self,'scene_key'):self.cleanup(context)
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_stroke_research';bl_label='Geometry Lab - Draw Curve'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,context):
  layout=self.layout;layout.prop(context.scene.r48z,'slot')
  row=layout.row();row.enabled=context.scene.as_pointer() not in LIVE;row.operator('gl_stroke.draw')
  layout.label(text=context.scene.r48z.status);layout.label(text='Live curve / Enter finish / Esc cancel')
@persistent
def clear_all(*args):
 for key,live in list(LIVE.items()):
  live.stroke.cancel();live.close();LIVE.pop(key,None)
 for stroke in z.ACTIVE.values():stroke.cancel()
 z.ACTIVE.clear()
 # Reset header text only in VIEW_3D areas that owned active strokes.
 for area in list(AREAS.values()):
  try:area.header_text_set(None);area.tag_redraw()
  except ReferenceError:pass
 AREAS.clear()
CLASSES=(z.Settings,Draw,Panel)
def register():
 z.y.register()
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r48z=bpy.props.PointerProperty(type=z.Settings)
 bpy.app.handlers.load_pre.append(clear_all)
def unregister():
 clear_all()
 if clear_all in bpy.app.handlers.load_pre:bpy.app.handlers.load_pre.remove(clear_all)
 del bpy.types.Scene.r48z
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
 z.y.unregister()
if __name__=='__main__':register()
