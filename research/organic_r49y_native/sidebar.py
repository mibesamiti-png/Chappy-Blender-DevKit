"""R49Y: explicit activation of an extracted surface for a new drawing session."""
import bpy,pathlib,sys,importlib.util
R=pathlib.Path(__file__).resolve().parent
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod);return mod
region=load('r49y_region',R.parent/'organic_r49x_native'/'sidebar.py')
bridge=load('r49y_bridge',R.parent/'organic_r49t_native'/'sidebar.py')
h=bridge.h;y=bridge.y;g=bridge.g;u=bridge.u
FIRST=('bottom','right','top','left','guide')
NEXT=('bottom','top','outer','guide')
def activate(ctx):
 scene=ctx.scene;s=scene.r48y;t=scene.r49g;settings=scene.r49x_region
 if ctx.mode!='OBJECT':raise ValueError('object_mode_required')
 key=scene.as_pointer()
 if key in h.a.LIVE or key in h.z.ACTIVE:raise ValueError('stroke_active')
 src=settings.surface
 if not src or src.type!='MESH' or 'GL_selection_digest' not in src:raise ValueError('extracted_surface_required')
 if src==s.source:raise ValueError('surface_already_active')
 markers=[y.required(getattr(s,'corner'+str(i)),'EMPTY') for i in range(4)]
 if len({o.as_pointer() for o in markers})!=4:raise ValueError('distinct_markers_required')
 corners=tuple(tuple(o.matrix_world.translation) for o in markers)
 frame,tree=y.x.chart(src,corners)
 # Bounded chart preflight only; every subsequent projection still checked.
 for a in (-.9,-.45,0,.45,.9):
  for b in (-.9,-.45,0,.45,.9):y.k.project(tree,a,b)
 old=(s.source,s.mode,tuple(getattr(s,n) for n in FIRST),tuple(getattr(t,n) for n in NEXT))
 try:
  s.source=src;s.mode='patch'
  for n in FIRST:setattr(s,n,None)
  for n in NEXT:setattr(t,n,None)
 except Exception:
  s.source=old[0];s.mode=old[1]
  for n,o in zip(FIRST,old[2]):setattr(s,n,o)
  for n,o in zip(NEXT,old[3]):setattr(t,n,o)
  raise
 # Old graph document and its preview are independent of drawing source.
 g.clear(scene);y.clear(scene)
 settings.status='Working surface active; draw new curves'
 s.status='Draw first patch on working surface'
 return src
class Activate(bpy.types.Operator):
 bl_idname='gl_region.activate_surface';bl_label='Use extracted surface for drawing'
 @classmethod
 def poll(cls,ctx):return ctx.mode=='OBJECT'
 def execute(self,ctx):
  try:activate(ctx);return {'FINISHED'}
  except Exception as exc:ctx.scene.r49x_region.status=str(exc);self.report({'WARNING'},str(exc));return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_region_activate';bl_label='Geometry Lab - Use Working Surface'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,ctx):
  self.layout.label(text='Set four frame markers in Shared Patch')
  self.layout.operator('gl_region.activate_surface')
  self.layout.label(text=ctx.scene.r49x_region.status)
def register():
 bridge.register()
 try:region.register()
 except Exception:bridge.unregister();raise
 bpy.utils.register_class(Activate);bpy.utils.register_class(Panel)
def unregister():
 bpy.utils.unregister_class(Panel);bpy.utils.unregister_class(Activate)
 region.unregister();bridge.unregister()
