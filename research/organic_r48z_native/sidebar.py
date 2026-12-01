"""R48Z: surface stroke acquisition for R48Y.
Bounded open polyline capture, explicit commit/cancel. No free-form patch graph.
"""
import bpy,pathlib,sys,importlib.util,math
from mathutils import Vector
from bpy_extras import view3d_utils
from bpy.props import EnumProperty,StringProperty,PointerProperty
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48z_y',R.parent/'organic_r48y_native'/'sidebar.py')
y=importlib.util.module_from_spec(spec);sys.modules[spec.name]=y;spec.loader.exec_module(y)
x=y.x;k=y.k;l=y.l;m=y.m
SLOTS=('bottom','right','top','left','guide')
ACTIVE={}
def inputs(scene,slot):
 s=scene.r48y
 if slot not in (SLOTS if s.mode=='patch' else ('left','right')):raise ValueError('slot_not_available')
 src=y.required(s.source,'MESH')
 markers=[y.required(getattr(s,'corner'+str(i)),'EMPTY') for i in range(4)]
 if len({obj.as_pointer() for obj in markers})!=4:raise ValueError('distinct_markers_required')
 corners=tuple(tuple(obj.matrix_world.translation) for obj in markers)
 old=getattr(s,slot)
 sig=l.digest([x.signature(src,corners,{'mode':s.mode,'slot':slot}),[obj.as_pointer() for obj in markers],old.as_pointer() if old else None])
 return src,corners,sig
class Stroke:
 def __init__(self,scene,slot):
  self.scene=scene;self.slot=slot;self.source,corners,self.before=inputs(scene,slot)
  self.frame,self.tree=x.chart(self.source,corners);self.points=[];self.closed=False
  self.cap=65 if slot=='guide' else 33
 def add_ray(self,origin,direction):
  if self.closed:raise ValueError('stroke_closed')
  origin,direction=Vector(origin),Vector(direction)
  if not all(math.isfinite(t) for t in (*origin,*direction)) or direction.length<1e-9:raise ValueError('invalid_ray')
  inv=self.source.matrix_world.inverted()
  local_direction=inv.to_3x3()@direction.normalized()
  hit,location,_,_=self.source.ray_cast(inv@origin,local_direction.normalized())
  if not hit:return 'miss'
  a,b,z=self.frame.local(self.source.matrix_world@location)
  a=math.copysign(1,a) if abs(abs(a)-1)<2e-5 else a
  b=math.copysign(1,b) if abs(abs(b)-1)<2e-5 else b
  if abs(a)>1 or abs(b)>1:return 'outside'
  projected=k.project(self.tree,a,b)
  if abs(projected[2]-z)>.035:raise ValueError('ambiguous_surface_hit')
  pt=tuple(self.frame.world(projected))
  if self.points and math.dist(pt,self.points[-1])<.005*self.frame.sz:return 'near'
  if len(self.points)>=self.cap:return 'full'
  self.points.append(pt);return 'added'
 def cancel(self):
  self.points.clear();self.closed=True
 def finish(self):
  if self.closed:raise ValueError('stroke_closed')
  self.closed=True
  if len(self.points)<2:raise ValueError('stroke_too_short')
  if inputs(self.scene,self.slot)[2]!=self.before:raise ValueError('stroke_input_changed')
  data=obj=None
  try:
   data=bpy.data.curves.new('GL_stroke_'+self.slot,'CURVE');data.dimensions='3D'
   sp=data.splines.new('POLY');sp.points.add(len(self.points)-1)
   for pt,co in zip(sp.points,self.points):pt.co=(*co,1)
   obj=bpy.data.objects.new('GL_stroke_'+self.slot,data);self.scene.collection.objects.link(obj)
   if inputs(self.scene,self.slot)[2]!=self.before:raise ValueError('stroke_input_changed')
   # Existing user curves are never deleted. Clear only the owned old preview.
   y.clear(self.scene);setattr(self.scene.r48y,self.slot,obj)
   return obj
  except Exception:
   if obj:bpy.data.objects.remove(obj,do_unlink=True)
   if data and data.users==0:bpy.data.curves.remove(data)
   raise
class Settings(bpy.types.PropertyGroup):
 slot:EnumProperty(name='Curve slot',items=[(s,s.title(),'') for s in SLOTS],default='guide')
 status:StringProperty(default='Choose a curve slot, then draw')
class Draw(bpy.types.Operator):
 bl_idname='gl_stroke.draw';bl_label='Draw surface stroke'
 def cleanup(self,context):
  ACTIVE.pop(self.scene_key,None)
  if self.area:self.area.header_text_set(None);self.area.tag_redraw()
 def invoke(self,context,event):
  if context.area is None or context.area.type!='VIEW_3D' or context.mode!='OBJECT':return {'CANCELLED'}
  self.area=context.area;self.scene_key=context.scene.as_pointer()
  if self.scene_key in ACTIVE:return {'CANCELLED'}
  region=next((r for r in self.area.regions if r.type=='WINDOW'),None)
  if region is None or context.space_data.region_3d is None:return {'CANCELLED'}
  try:self.stroke=Stroke(context.scene,context.scene.r48z.slot)
  except Exception as e:self.report({'WARNING'},str(e));return {'CANCELLED'}
  self.region=region;self.rv3d=context.space_data.region_3d;self.dragging=False
  ACTIVE[self.scene_key]=self.stroke;context.window_manager.modal_handler_add(self)
  self.area.header_text_set('Draw with left mouse; Enter finish; Esc cancel');return {'RUNNING_MODAL'}
 def modal(self,context,event):
  try:
   if context.scene.as_pointer()!=self.scene_key or context.mode!='OBJECT' or ACTIVE.get(self.scene_key) is not self.stroke:raise ValueError('stroke_context_changed')
   if event.type in ('ESC','RIGHTMOUSE') and event.value=='PRESS':
    self.stroke.cancel();self.cleanup(context);return {'CANCELLED'}
   if event.type in ('RET','NUMPAD_ENTER') and event.value=='PRESS':
    obj=self.stroke.finish();context.scene.r48z.status='Captured '+str(len(self.stroke.points))+' points';self.cleanup(context);return {'FINISHED'}
   if event.type=='LEFTMOUSE':
    self.dragging=event.value=='PRESS'
    if not self.dragging:return {'RUNNING_MODAL'}
   elif not (event.type=='MOUSEMOVE' and self.dragging):return {'RUNNING_MODAL'}
   co=(event.mouse_x-self.region.x,event.mouse_y-self.region.y)
   if not (0<=co[0]<self.region.width and 0<=co[1]<self.region.height):raise ValueError('stroke_outside_view')
   origin=view3d_utils.region_2d_to_origin_3d(self.region,self.rv3d,co,clamp=1000)
   direction=view3d_utils.region_2d_to_vector_3d(self.region,self.rv3d,co)
   result=self.stroke.add_ray(origin,direction)
   if result in ('miss','outside'):raise ValueError('stroke_'+result)
   self.area.header_text_set(str(len(self.stroke.points))+'/'+str(self.stroke.cap)+' points | Enter finish | Esc cancel')
   return {'RUNNING_MODAL'}
  except Exception as e:
   self.stroke.cancel();self.cleanup(context);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_stroke_research';bl_label='Geometry Lab - Draw Curve'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,context):
  layout=self.layout;layout.prop(context.scene.r48z,'slot');layout.operator('gl_stroke.draw');layout.label(text=context.scene.r48z.status)
  layout.label(text='Use shared patch source and frame')
CLASSES=(Settings,Draw,Panel)
def register():
 y.register()
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r48z=PointerProperty(type=Settings)
def unregister():
 for state in ACTIVE.values():state.cancel()
 ACTIVE.clear()
 del bpy.types.Scene.r48z
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
 y.unregister()
if __name__=='__main__':register()
