"""R49P: integrate guide editing with persistent per-patch generation policy."""
import bpy,pathlib,sys,importlib.util,math
from bpy.props import PointerProperty,IntProperty
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49p_o',R.parent/'organic_r49o_native'/'sidebar.py')
u=importlib.util.module_from_spec(spec);sys.modules[spec.name]=u;spec.loader.exec_module(u)
k=u.k;j=u.j;x=u.x;m=u.m
def edit(ctx):
 s=ctx.scene.r49l;t=ctx.scene.r49m
 doc,sig=u.read(ctx);req=doc.request()['graph'];index=t.patch_index
 if not 0<=index<len(req['patches']):raise ValueError('patch_index')
 obj=t.curve
 if not obj or obj.type!='CURVE':raise ValueError('guide_curve_required')
 points=m.curve_points(obj)
 if not 2<=len(points)<=65:raise ValueError('curve_count')
 frame,tree=x.chart(doc.session.source,doc.session.corners);xy=[]
 for point in points:
  a,b,z=frame.local(point)
  if not all(math.isfinite(v) for v in (a,b,z)) or abs(a)>1 or abs(b)>1:raise ValueError('curve_domain')
  if abs(j.k.project(tree,a,b)[2]-z)>.035:raise ValueError('curve_off_surface')
  xy.append((a,b))
 keys=req['patches'][index]['edges'];left=req['edges'][keys[3]]['points'];right=req['edges'][keys[1]]['points']
 for i,side in ((0,left),(-1,right)):
  target=tuple(j.o.interpolate(side,.5))
  if math.dist(xy[i],target)>2e-5:raise ValueError('guide_endpoint_mismatch')
  xy[i]=target
 original=s.document.as_string()
 changed=doc.set_guide(index,xy)
 if changed:
  # Verify all geometry gates before replacing a known-good design.
  doc.preview();doc.cancel()
  if u.read(ctx)[1]!=sig:raise ValueError('input_changed')
  s.document.clear()
  try:s.document.write(doc.export())
  except Exception:
   s.document.clear();s.document.write(original);raise
  u.clear(ctx.scene)
 s.status='Guide updated' if changed else 'Guide unchanged'
 return changed
class Settings(bpy.types.PropertyGroup):
 patch_index:IntProperty(name='Patch index (0 based)',min=0,max=3,default=0)
 curve:PointerProperty(name='Guide curve',type=bpy.types.Object,poll=lambda self,obj:obj.type=='CURVE')
class Edit(bpy.types.Operator):
 bl_idname='gl_graph.edit_guide';bl_label='Validate and replace guide'
 def execute(self,ctx):
  try:edit(ctx);return {'FINISHED'}
  except Exception as e:ctx.scene.r49l.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_graph_guide';bl_label='Geometry Lab - Graph Guide'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,ctx):
  layout=self.layout;t=ctx.scene.r49m
  layout.prop(t,'patch_index');layout.prop(t,'curve');layout.operator('gl_graph.edit_guide')
  layout.label(text=ctx.scene.r49l.status)
CLASSES=(Settings,Edit,Panel)
def register():
 u.register()
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r49m=PointerProperty(type=Settings)
def unregister():
 del bpy.types.Scene.r49m
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
 u.unregister()
