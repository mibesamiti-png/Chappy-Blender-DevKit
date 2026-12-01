"""R49H: foreground next-patch stroke capture, declared inherited seam."""
import bpy,pathlib,sys,importlib.util,math
from bpy.props import EnumProperty,PointerProperty
R=pathlib.Path(__file__).resolve().parent
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
g=load('r49h_g',R.parent/'organic_r49g_native'/'sidebar.py')
d=load('r49h_d',R.parent/'organic_r49d_native'/'sidebar.py')
c=d.c;a=d.a;z=d.z;y=d.y;x=g.x;k=g.k;l=g.l;m=g.m
# One owner for single-patch preview state and registered settings.
g.y=y
SLOTS=('bottom','top','outer','guide')
def inputs(scene,slot):
 if bpy.context.scene!=scene or slot not in SLOTS:raise ValueError('next_stroke_context')
 src,corners,first,sig=y.read(bpy.context)
 if first['mode']!='patch':raise ValueError('first_patch_required')
 frame,tree=x.chart(src,corners);seam=first['sides'][1];settings=scene.r49g
 names={'bottom':(), 'top':(), 'outer':('bottom','top'), 'guide':('outer',)}[slot]
 data=[];records=[]
 for name in names:
  obj=y.required(getattr(settings,name),'CURVE');pts=m.curve_points(obj)
  if not 2<=len(pts)<=33:raise ValueError('dependency_curve_count')
  data.append([frame.local(p)[:2] for p in pts]);records.append([obj.as_pointer(),pts])
 if slot=='bottom':targets={0:seam[0]}
 elif slot=='top':targets={0:seam[-1]}
 elif slot=='outer':targets={0:data[0][-1],-1:data[1][-1]}
 else:targets={0:g.f.o.interpolate(seam,.5),-1:g.f.o.interpolate(data[0],.5)}
 old=getattr(settings,slot);old_state=[old.as_pointer(),m.curve_points(old)] if old else None
 signature=l.digest([sig,slot,settings.nx,records,old_state])
 return src,frame,tree,signature,{i:tuple(frame.world(k.project(tree,*pt))) for i,pt in targets.items()}
class Stroke(z.Stroke):
 def __init__(self,scene,slot):
  self.scene=scene;self.slot=slot
  self.source,self.frame,self.tree,self.before,self.targets=inputs(scene,slot)
  self.points=[];self.closed=False;self.snapped={};self.cap=65 if slot=='guide' else 33
 def finish(self):
  if self.closed:raise ValueError('stroke_closed')
  self.closed=True
  if len(self.points)<2:raise ValueError('stroke_too_short')
  if inputs(self.scene,self.slot)[3]!=self.before:raise ValueError('stroke_input_changed')
  points=list(self.points);snapped={}
  for i,target in self.targets.items():
   p=self.frame.local(points[i]);q=self.frame.local(target);dist=math.hypot(p[0]-q[0],p[1]-q[1])
   if dist>c.SNAP:raise ValueError('snap_endpoint_too_far')
   points[i]=target;snapped[str(i)]=dist
  if any(math.dist(p,q)<.005*self.frame.sz for p,q in zip(points,points[1:])):raise ValueError('snap_collapsed_segment')
  data=obj=None
  try:
   data=bpy.data.curves.new('GL_next_'+self.slot,'CURVE');data.dimensions='3D'
   sp=data.splines.new('POLY');sp.points.add(len(points)-1)
   for pt,co in zip(sp.points,points):pt.co=(*co,1)
   obj=bpy.data.objects.new('GL_next_'+self.slot,data);self.scene.collection.objects.link(obj)
   if inputs(self.scene,self.slot)[3]!=self.before:raise ValueError('stroke_input_changed')
   g.clear(self.scene);y.clear(self.scene);setattr(self.scene.r49g,self.slot,obj)
   self.points=points;self.snapped=snapped
   return obj
  except Exception:
   if obj:bpy.data.objects.remove(obj,do_unlink=True)
   if data and data.users==0:bpy.data.curves.remove(data)
   raise
class Settings(bpy.types.PropertyGroup):
 slot:EnumProperty(name='Next curve',items=[(s,s.title(),'') for s in SLOTS],default='bottom')
class Draw(bpy.types.Operator):
 bl_idname='gl_next.draw';bl_label='Draw next patch curve'
 cleanup=a.Draw.cleanup;modal=a.Draw.modal;cancel=a.Draw.cancel
 def invoke(self,context,event):
  if context.area is None or context.area.type!='VIEW_3D' or context.mode!='OBJECT':return {'CANCELLED'}
  self.area=context.area;self.scene_key=context.scene.as_pointer()
  if self.scene_key in z.ACTIVE:return {'CANCELLED'}
  self.region=next((r for r in self.area.regions if r.type=='WINDOW'),None);self.rv3d=context.space_data.region_3d
  if self.region is None or self.rv3d is None:return {'CANCELLED'}
  try:
   self.stroke=Stroke(context.scene,context.scene.r49h.slot);self.dragging=False
   z.ACTIVE[self.scene_key]=self.stroke
   owner=tuple(obj.as_pointer() for obj in (context.window,self.area,self.region,context.scene))
   live=d.Overlay(self.stroke,owner);a.LIVE[self.scene_key]=live;live.install();a.AREAS[self.scene_key]=self.area
   context.window_manager.modal_handler_add(self);self.area.header_text_set('Next patch: draw near inherited seam');self.area.tag_redraw()
   return {'RUNNING_MODAL'}
  except Exception as e:
   if hasattr(self,'stroke'):self.stroke.cancel()
   self.cleanup(context);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_next_stroke';bl_label='Geometry Lab - Draw Adjacent'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,context):
  layout=self.layout;layout.prop(context.scene.r49h,'slot')
  row=layout.row();row.enabled=context.scene.as_pointer() not in a.LIVE;row.operator('gl_next.draw')
  layout.label(text='Bottom / Top > Outer > Guide')
  layout.label(text=context.scene.r48z.status)
CLASSES=(z.Settings,d.Draw,c.Panel,Settings,Draw,Panel)
def register():
 g.register()
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r48z=PointerProperty(type=z.Settings);bpy.types.Scene.r49h=PointerProperty(type=Settings)
 bpy.app.handlers.load_pre.append(a.clear_all)
def unregister():
 a.clear_all()
 if a.clear_all in bpy.app.handlers.load_pre:bpy.app.handlers.load_pre.remove(a.clear_all)
 del bpy.types.Scene.r49h;del bpy.types.Scene.r48z
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
 g.unregister()
if __name__=='__main__':register()
