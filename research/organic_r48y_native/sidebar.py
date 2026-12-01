"""R48Y: shared engine sidebar adapter, explicit frame markers and poly curves.
Research prototype, background operator acceptance only.
"""
import bpy,pathlib,sys,importlib.util,math,json
from mathutils import Vector
from bpy.props import PointerProperty,EnumProperty,StringProperty
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48x',R.parent/'organic_r48x_native'/'experiment.py')
x=importlib.util.module_from_spec(spec);sys.modules[spec.name]=x;spec.loader.exec_module(x)
m=x.m;k=x.k;l=x.l
ACTIVE={}
def required(obj,kind):
 if obj is None or obj.type!=kind:raise ValueError('required_'+kind.lower())
 return obj
def read(context):
 if context.mode!='OBJECT':raise ValueError('object_mode_required')
 s=context.scene.r48y;src=required(s.source,'MESH')
 markers=[required(getattr(s,'corner'+str(i)),'EMPTY') for i in range(4)]
 if len({obj.as_pointer() for obj in markers})!=4:raise ValueError('distinct_markers_required')
 corners=tuple(tuple(obj.matrix_world.translation) for obj in markers)
 frame,tree=x.chart(src,corners)
 names=('bottom','right','top','left','guide') if s.mode=='patch' else ('left','right')
 curves=[required(getattr(s,name),'CURVE') for name in names]
 if len({obj.as_pointer() for obj in curves})!=len(curves):raise ValueError('distinct_curves_required')
 world=[m.curve_points(obj) for obj in curves]
 local=[]
 for points in world:
  if len(points)<2 or len(points)>65:raise ValueError('curve_count')
  xy=[]
  for point in points:
   a,b,z=frame.local(point)
   if not all(math.isfinite(t) for t in (a,b,z)):raise ValueError('curve_domain')
   a=math.copysign(1,a) if abs(abs(a)-1)<2e-5 else a
   b=math.copysign(1,b) if abs(abs(b)-1)<2e-5 else b
   if abs(a)>1 or abs(b)>1:raise ValueError('curve_domain')
   if abs(k.project(tree,a,b)[2]-z)>.035:raise ValueError('curve_off_surface')
   xy.append((a,b))
  local.append(xy)
 if s.mode=='patch':
  b,r,t,a,g=local
  # Snap only numerically coincident endpoints to the declared common sample.
  def snap(points,i,expected):
   if math.dist(points[i],expected)>2e-5:raise ValueError('curve_endpoint_mismatch')
   points[i]=tuple(expected)
  snap(a,0,b[0]);snap(r,0,b[-1]);snap(t,0,a[-1]);snap(t,-1,r[-1])
  snap(g,0,x.o.interpolate(a,.5));snap(g,-1,x.o.interpolate(r,.5))
  req={'mode':'patch','sides':[b,r,t,a],'guide':g,'nx':int(s.nx),'ny':int(s.ny)}
 else:
  a,b=map(int,s.ratio.split(':'));req={'mode':'transition','left':local[0],'right':local[1],'a':a,'b':b}
 sig=l.digest([x.signature(src,corners,req),[obj.as_pointer() for obj in markers+curves],world])
 return src,corners,req,sig
def clear(scene):
 state=ACTIVE.pop(scene.as_pointer(),None)
 if state:
  state['session'].cancel();m.delete_owned(state['overlay'])
def overlay_signature(obj):
 return l.digest([l.target_hash(obj),[tuple(row) for row in obj.matrix_world],obj.display_type,obj.hide_render])
def preview(context):
 scene=context.scene;clear(scene);src,corners,req,sig=read(context)
 session=x.Session(src,corners);overlay=None
 try:
  payload=session.preview(req)
  frame=x.n.Frame(corners)
  mesh=k.make_mesh('GL_shared_preview',tuple(frame.world(pt) for pt in payload.vertices),[],payload.faces)
  overlay=bpy.data.objects.new('GL_shared_preview',mesh);scene.collection.objects.link(overlay)
  overlay.display_type='WIRE';overlay.show_in_front=True;overlay.hide_render=True
  context.view_layer.update()
  if read(context)[3]!=sig:raise ValueError('input_changed')
  ACTIVE[scene.as_pointer()]={'session':session,'payload':payload,'overlay':overlay,'signature':sig,'overlay_signature':overlay_signature(overlay)}
  scene.r48y.status=payload.method+' / '+str(len(payload.faces))+' quads'
  return payload
 except Exception:
  session.cancel();m.delete_owned(overlay);raise
def commit(context):
 scene=context.scene;state=ACTIVE.get(scene.as_pointer())
 if not state:raise ValueError('no_preview')
 try:
  src,corners,req,sig=read(context)
  if sig!=state['signature']:raise ValueError('input_changed')
  if overlay_signature(state['overlay'])!=state['overlay_signature']:raise ValueError('preview_changed')
  out=state['session'].commit(req,state['payload'])
  scene.r48y.status='Committed: '+out.name
  return out
 finally:clear(scene)
def pointer(kind,name):
 return PointerProperty(name=name,type=bpy.types.Object,poll=lambda self,obj:obj.type==kind)
class Settings(bpy.types.PropertyGroup):
 source:pointer('MESH','Source')
 corner0:pointer('EMPTY','Corner 1 (bottom-left)')
 corner1:pointer('EMPTY','Corner 2 (bottom-right)')
 corner2:pointer('EMPTY','Corner 3 (top-right)')
 corner3:pointer('EMPTY','Corner 4 (top-left)')
 bottom:pointer('CURVE','Bottom (L to R)')
 right:pointer('CURVE','Right (B to T)')
 top:pointer('CURVE','Top (L to R)')
 left:pointer('CURVE','Left (B to T)')
 guide:pointer('CURVE','Guide (L to R)')
 mode:EnumProperty(items=[('patch','Guided patch',''),('transition','Density transition','')],default='patch')
 nx:EnumProperty(name='Horizontal divisions',items=[(str(i),str(i),'') for i in (4,6,8,10,12)],default='8')
 ny:EnumProperty(name='Vertical divisions',items=[(str(i),str(i),'') for i in (4,6,8,10,12)],default='8')
 ratio:EnumProperty(name='Left : Right',items=[(a,a,'') for a in ('4:8','4:6','6:4')],default='4:6')
 status:StringProperty(default='Select mesh, four frame markers and curves')
class Preview(bpy.types.Operator):
 bl_idname='gl_shared.preview';bl_label='Generate preview'
 def execute(self,context):
  try:preview(context);return {'FINISHED'}
  except Exception as e:context.scene.r48y.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Commit(bpy.types.Operator):
 bl_idname='gl_shared.commit';bl_label='Commit separate mesh'
 def execute(self,context):
  try:commit(context);return {'FINISHED'}
  except Exception as e:context.scene.r48y.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Cancel(bpy.types.Operator):
 bl_idname='gl_shared.cancel';bl_label='Cancel preview'
 def execute(self,context):
  clear(context.scene);context.scene.r48y.status='Cancelled';return {'FINISHED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_shared_research';bl_label='Geometry Lab - Shared Patch'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,context):
  s=context.scene.r48y;layout=self.layout
  layout.prop(s,'source');layout.prop(s,'mode')
  for i in range(4):layout.prop(s,'corner'+str(i))
  for name in (('bottom','right','top','left','guide') if s.mode=='patch' else ('left','right')):layout.prop(s,name)
  if s.mode=='patch':layout.prop(s,'nx');layout.prop(s,'ny')
  else:layout.prop(s,'ratio')
  layout.operator('gl_shared.preview')
  row=layout.row();row.enabled=context.scene.as_pointer() in ACTIVE;row.operator('gl_shared.commit');row.operator('gl_shared.cancel')
  layout.label(text=s.status)
CLASSES=(Settings,Preview,Commit,Cancel,Panel)
def register():
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r48y=PointerProperty(type=Settings)
def unregister():
 for scene in bpy.data.scenes:clear(scene)
 del bpy.types.Scene.r48y
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
if __name__=='__main__':register()
