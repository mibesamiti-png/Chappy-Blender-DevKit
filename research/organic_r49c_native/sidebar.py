"""R49C bounded endpoint snap for sequential patch stroke capture.
No proximity welding; only declared dependencies; unchanged final geometry gates.
"""
import bpy,pathlib,sys,importlib.util,math
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49c_a',R.parent/'organic_r49a_native'/'sidebar.py')
a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
z=a.z;y=z.y;x=z.x;k=z.k;l=z.l;m=z.m
SNAP=.04
def dependencies(scene,slot,frame,tree):
 s=scene.r48y
 if s.mode!='patch' or slot=='bottom':return {},l.digest([])
 names={'right':('bottom',),'left':('bottom',),'top':('left','right'),'guide':('left','right')}[slot]
 data=[];records=[]
 for name in names:
  obj=y.required(getattr(s,name),'CURVE');pts=m.curve_points(obj)
  if not 2<=len(pts)<=33:raise ValueError('dependency_curve_count')
  xy=[frame.local(pt)[:2] for pt in pts]
  data.append(xy);records.append([obj.as_pointer(),pts])
 if slot=='right':targets={0:data[0][-1]}
 elif slot=='left':targets={0:data[0][0]}
 elif slot=='top':targets={0:data[0][-1],-1:data[1][-1]}
 else:targets={0:x.o.interpolate(data[0],.5),-1:x.o.interpolate(data[1],.5)}
 return {i:tuple(frame.world(k.project(tree,*xy))) for i,xy in targets.items()},l.digest(records)
class Stroke(z.Stroke):
 def __init__(self,scene,slot):
  super().__init__(scene,slot)
  self.targets,self.dependency_signature=dependencies(scene,slot,self.frame,self.tree)
  self.snapped={}
 def finish(self):
  if self.closed:raise ValueError('stroke_closed')
  if len(self.points)<2:return super().finish()
  try:
   if z.inputs(self.scene,self.slot)[2]!=self.before:raise ValueError('stroke_input_changed')
   _,sig=dependencies(self.scene,self.slot,self.frame,self.tree)
   if sig!=self.dependency_signature:raise ValueError('snap_dependency_changed')
   points=list(self.points);snapped={}
   for i,target in self.targets.items():
    p=self.frame.local(points[i]);q=self.frame.local(target);distance=math.hypot(p[0]-q[0],p[1]-q[1])
    if distance>SNAP:raise ValueError('snap_endpoint_too_far')
    points[i]=target;snapped[str(i)]=distance
   if any(math.dist(p,q)<.005*self.frame.sz for p,q in zip(points,points[1:])):raise ValueError('snap_collapsed_segment')
   self.points=points;self.snapped=snapped
   return super().finish()
  except Exception:self.closed=True;raise
class Draw(bpy.types.Operator):
 bl_idname='gl_stroke.draw';bl_label='Draw surface stroke (snap endpoints)'
 cleanup=a.Draw.cleanup
 modal=a.Draw.modal
 cancel=a.Draw.cancel
 def invoke(self,context,event):
  if context.area is None or context.area.type!='VIEW_3D' or context.mode!='OBJECT':return {'CANCELLED'}
  self.area=context.area;self.scene_key=context.scene.as_pointer()
  if self.scene_key in z.ACTIVE:return {'CANCELLED'}
  self.region=next((r for r in self.area.regions if r.type=='WINDOW'),None)
  self.rv3d=context.space_data.region_3d
  if self.region is None or self.rv3d is None:return {'CANCELLED'}
  try:
   self.stroke=Stroke(context.scene,context.scene.r48z.slot);self.dragging=False
   z.ACTIVE[self.scene_key]=self.stroke
   owner=tuple(obj.as_pointer() for obj in (context.window,self.area,self.region,context.scene))
   live=a.Overlay(self.stroke,owner);a.LIVE[self.scene_key]=live;live.install();a.AREAS[self.scene_key]=self.area
   context.window_manager.modal_handler_add(self)
   self.area.header_text_set('Draw near declared endpoints; Enter finish; Esc cancel');self.area.tag_redraw()
   return {'RUNNING_MODAL'}
  except Exception as e:
   if hasattr(self,'stroke'):self.stroke.cancel()
   self.cleanup(context);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_stroke_research';bl_label='Geometry Lab - Draw Curve'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,context):
  layout=self.layout;layout.prop(context.scene.r48z,'slot')
  row=layout.row();row.enabled=context.scene.as_pointer() not in a.LIVE;row.operator('gl_stroke.draw')
  layout.label(text='Patch: Bottom > Left/Right > Top > Guide')
  layout.label(text='Endpoints snap on Enter within 4% chart units')
  layout.label(text=context.scene.r48z.status)
CLASSES=(z.Settings,Draw,Panel)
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
