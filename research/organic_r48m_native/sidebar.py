"""R48M native sidebar adapter for the bounded R48L guide-patch engine.
Research prototype, run from this repo; not a packaged add-on.
"""
import bpy, pathlib, sys, importlib.util, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy.props import PointerProperty, EnumProperty, StringProperty
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48l',R.parent/'organic_r48l_native'/'experiment.py')
l=importlib.util.module_from_spec(spec);sys.modules[spec.name]=l;spec.loader.exec_module(l)
k=l.k
ACTIVE={}
def mesh_points(o):
 v,f=k.audit.snapshot(o.data)
 return [tuple(o.matrix_world@Vector(p)) for p in v],f
def curve_points(o):
 if o.type!='CURVE' or len(o.data.splines)!=1:raise ValueError('one_poly_spline_required')
 s=o.data.splines[0]
 if s.type!='POLY' or s.use_cyclic_u:raise ValueError('open_poly_spline_required')
 pts=[tuple(o.matrix_world@Vector(p.co[:3])) for p in s.points]
 return pts
def fingerprint(source,guide,n):
 if source is None or guide is None or source.type!='MESH':raise ValueError('source_and_guide_required')
 return l.digest([source.as_pointer(),guide.as_pointer(),mesh_points(source),curve_points(guide),n])
def source_tree(source):
 if source.mode!='OBJECT':raise ValueError('object_mode_required')
 if source.modifiers:raise ValueError('apply_source_modifiers_first')
 v,f=mesh_points(source)
 if not f or len(v)>20000:raise ValueError('source_budget')
 if any(not all(math.isfinite(c) for c in p) or abs(p[2])>=1.9 for p in v):raise ValueError('source_domain')
 source.data.calc_loop_triangles();tri=[tuple(t.vertices) for t in source.data.loop_triangles]
 return BVHTree.FromPolygons(v,tri,all_triangles=True)
def delete_owned(o):
 if o is None:return
 try:
  m=o.data;bpy.data.objects.remove(o,do_unlink=True)
  if m.users==0:bpy.data.meshes.remove(m)
 except ReferenceError:pass
def clear(scene):
 state=ACTIVE.pop(scene.as_pointer(),None)
 if state:
  state['session'].cancel();delete_owned(state['preview']);delete_owned(state['target'])
def current(scene):
 return ACTIVE.get(scene.as_pointer())
def restore(context,active,selected):
 for o in context.view_layer.objects:
  o.select_set(o.name in selected)
 if active and active.name in context.view_layer.objects:context.view_layer.objects.active=active
 else:context.view_layer.objects.active=None
def settings(context):return context.scene.r48m
def status(context,value):settings(context).status=value
def preview(context):
 scene=context.scene;s=settings(context);clear(scene)
 if context.mode!='OBJECT':raise ValueError('object_mode_required')
 source,guide,n=s.source,s.guide,int(s.divisions)
 if source is None or guide is None:raise ValueError('source_and_guide_required')
 active=context.view_layer.objects.active;selected={o.name for o in context.selected_objects}
 target=overlay=None
 try:
  before=fingerprint(source,guide,n);tree=source_tree(source)
  pts=curve_points(guide)
  req=l.validate(n,[(p[0],p[1]) for p in pts])
  target=bpy.data.objects.new('GL_pending_target',bpy.data.meshes.new('GL_empty'));scene.collection.objects.link(target)
  session=l.Session(target,tree);p,attempts=session.preview(req)
  if p is None:raise ValueError('quality_rejected')
  target.hide_viewport=True;target.hide_render=True
  overlay=bpy.data.objects.new('GL_patch_preview',k.make_mesh('GL_preview',p.vertices,[],p.faces));scene.collection.objects.link(overlay)
  overlay.display_type='WIRE';overlay.show_in_front=True;overlay.hide_render=True
  assert fingerprint(source,guide,n)==before
  ACTIVE[scene.as_pointer()]=dict(session=session,target=target,preview=overlay,payload=p,source=source,guide=guide,signature=before,overlay_hash=l.target_hash(overlay),attempts=attempts)
  status(context,'Preview: '+p.method+' / '+str(len(p.faces))+' quads')
  return p
 except Exception:
  delete_owned(overlay);delete_owned(target);raise
 finally:restore(context,active,selected)
def commit(context):
 scene=context.scene;s=settings(context);state=current(scene)
 if not state:raise ValueError('no_preview')
 try:
  if context.mode!='OBJECT':raise ValueError('object_mode_required')
  if s.source!=state['source'] or s.guide!=state['guide'] or fingerprint(s.source,s.guide,int(s.divisions))!=state['signature']:raise ValueError('input_changed')
  if l.target_hash(state['preview'])!=state['overlay_hash']:raise ValueError('preview_changed')
  # Transforms of the owned preview and target are part of the display contract.
  for o in (state['preview'],state['target']):
   if any(abs(o.matrix_world[i][j]-(1 if i==j else 0))>1e-7 for i in range(4) for j in range(4)):raise ValueError('preview_transform_changed')
  state['session'].commit(state['payload'])
  result=state['target'];result.name='GL_guided_patch';result.hide_viewport=False;result.hide_render=False
  delete_owned(state['preview']);ACTIVE.pop(scene.as_pointer(),None)
  status(context,'Committed: '+result.name)
  return result
 except Exception:
  clear(scene);raise
class R48MSettings(bpy.types.PropertyGroup):
 source:PointerProperty(name='Source mesh',type=bpy.types.Object,poll=lambda self,o:o.type=='MESH')
 guide:PointerProperty(name='Guide polyline',type=bpy.types.Object,poll=lambda self,o:o.type=='CURVE')
 divisions:EnumProperty(name='Divisions',items=[(str(n),str(n),'') for n in (4,6,8,10,12)],default='8')
 status:StringProperty(default='Choose source and guide')
class GL_OT_preview(bpy.types.Operator):
 bl_idname='gl_patch.preview';bl_label='Generate preview'
 def execute(self,context):
  try:preview(context);return {'FINISHED'}
  except Exception as e:status(context,str(e));self.report({'WARNING'},str(e));return {'CANCELLED'}
class GL_OT_commit(bpy.types.Operator):
 bl_idname='gl_patch.commit';bl_label='Commit patch'
 def execute(self,context):
  try:commit(context);return {'FINISHED'}
  except Exception as e:status(context,str(e));self.report({'WARNING'},str(e));return {'CANCELLED'}
class GL_OT_cancel(bpy.types.Operator):
 bl_idname='gl_patch.cancel';bl_label='Cancel preview'
 def execute(self,context):
  clear(context.scene);status(context,'Cancelled');return {'FINISHED'}
class GL_PT_patch(bpy.types.Panel):
 bl_idname='GL_PT_research_patch';bl_label='Geometry Lab - Guide Patch'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,context):
  s=settings(context);layout=self.layout
  layout.prop(s,'source');layout.prop(s,'guide');layout.prop(s,'divisions')
  layout.label(text='Fixed XY chart / research')
  layout.operator('gl_patch.preview')
  row=layout.row();row.enabled=current(context.scene) is not None
  row.operator('gl_patch.commit');row.operator('gl_patch.cancel')
  layout.label(text=s.status)
CLASSES=(R48MSettings,GL_OT_preview,GL_OT_commit,GL_OT_cancel,GL_PT_patch)
def register():
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r48m=PointerProperty(type=R48MSettings)
def unregister():
 for scene in bpy.data.scenes:clear(scene)
 del bpy.types.Scene.r48m
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
if __name__=='__main__':register()
