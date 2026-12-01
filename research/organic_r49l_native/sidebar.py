"""R49L persistent graph sidebar: Text + source/frame object references."""
import bpy,pathlib,sys,importlib.util
from bpy.props import PointerProperty,EnumProperty,StringProperty
from bpy.app.handlers import persistent
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49l_k',R.parent/'organic_r49k_native'/'experiment.py')
k=importlib.util.module_from_spec(spec);sys.modules[spec.name]=k;spec.loader.exec_module(k)
j=k.j;x=k.x;m=k.m
ACTIVE={}
def read(ctx):
 s=ctx.scene.r49l
 if not s.document or not s.source or s.source.type!='MESH':raise ValueError('document_and_source_required')
 markers=[getattr(s,'corner'+str(i)) for i in range(4)]
 if any(not obj or obj.type!='EMPTY' for obj in markers) or len({obj.as_pointer() for obj in markers})!=4:raise ValueError('distinct_markers_required')
 corners=tuple(tuple(obj.matrix_world.translation) for obj in markers)
 req=k.parse(s.document.as_string());doc=k.Document(s.source,corners,req)
 sig=x.l.digest([x.signature(s.source,corners,req),s.document.as_pointer(),s.document.as_string(),[obj.as_pointer() for obj in markers]])
 return doc,sig
def clear(scene):
 st=ACTIVE.pop(scene.as_pointer(),None)
 if st:
  st['doc'].cancel()
  try:m.delete_owned(st['overlay'])
  except ReferenceError:pass
@persistent
def clear_all(*args):
 for scene in bpy.data.scenes:clear(scene)
def edit(ctx):
 s=ctx.scene.r49l;doc,sig=read(ctx);original=s.document.as_string()
 group=doc.set_divisions(s.edge,int(s.count));new=doc.export()
 if new!=original:
  s.document.clear()
  try:s.document.write(new)
  except Exception:
   s.document.clear();s.document.write(original);raise
  clear(ctx.scene)
 s.status='Updated '+str(len(group))+' related edges'
 return group
def overlay_sig(obj):
 return x.l.digest([x.l.target_hash(obj),[tuple(row) for row in obj.matrix_world],obj.display_type,obj.hide_render])
def preview(ctx):
 scene=ctx.scene;clear(scene);doc,sig=read(ctx);overlay=mesh=None
 try:
  payload=doc.preview();frame=j.n.Frame(doc.session.corners)
  mesh=j.k.make_mesh('GL_graph_preview',tuple(frame.world(pt) for pt in payload.vertices),[],payload.faces)
  overlay=bpy.data.objects.new('GL_graph_preview',mesh);scene.collection.objects.link(overlay)
  overlay.display_type='WIRE';overlay.show_in_front=True;overlay.hide_render=True
  ctx.view_layer.update()
  if read(ctx)[1]!=sig:raise ValueError('input_changed')
  ACTIVE[scene.as_pointer()]={'doc':doc,'payload':payload,'overlay':overlay,'sig':sig,'overlay_sig':overlay_sig(overlay)}
  scene.r49l.status=str(len(payload.faces))+' quads'
  return payload
 except Exception:
  doc.cancel()
  if overlay:m.delete_owned(overlay)
  elif mesh and mesh.users==0:bpy.data.meshes.remove(mesh)
  raise
def commit(ctx):
 scene=ctx.scene;st=ACTIVE.get(scene.as_pointer())
 if not st:raise ValueError('no_preview')
 try:
  if read(ctx)[1]!=st['sig']:raise ValueError('input_changed')
  if overlay_sig(st['overlay'])!=st['overlay_sig']:raise ValueError('preview_changed')
  out=st['doc'].commit(st['payload']);out.name='GL_graph_committed';scene.r49l.status='Committed: '+out.name
  return out
 finally:clear(scene)
def ptr(kind,name):return PointerProperty(name=name,type=bpy.types.Object,poll=lambda self,obj:obj.type==kind)
class Settings(bpy.types.PropertyGroup):
 source:ptr('MESH','Source')
 corner0:ptr('EMPTY','Frame bottom-left')
 corner1:ptr('EMPTY','Frame bottom-right')
 corner2:ptr('EMPTY','Frame top-right')
 corner3:ptr('EMPTY','Frame top-left')
 document:PointerProperty(name='Graph JSON',type=bpy.types.Text)
 edge:StringProperty(name='Edge ID')
 count:EnumProperty(name='Divisions',items=[(str(i),str(i),'') for i in (4,6,8)],default='6')
 status:StringProperty(default='Select graph JSON and source frame')
class Edit(bpy.types.Operator):
 bl_idname='gl_graph.edit';bl_label='Apply related divisions'
 def execute(self,ctx):
  try:edit(ctx);return {'FINISHED'}
  except Exception as e:ctx.scene.r49l.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Preview(bpy.types.Operator):
 bl_idname='gl_graph.preview';bl_label='Preview graph'
 def execute(self,ctx):
  try:preview(ctx);return {'FINISHED'}
  except Exception as e:ctx.scene.r49l.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Commit(bpy.types.Operator):
 bl_idname='gl_graph.commit';bl_label='Commit graph mesh'
 def execute(self,ctx):
  try:commit(ctx);return {'FINISHED'}
  except Exception as e:ctx.scene.r49l.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Cancel(bpy.types.Operator):
 bl_idname='gl_graph.cancel';bl_label='Cancel graph preview'
 def execute(self,ctx):clear(ctx.scene);return {'FINISHED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_graph_document';bl_label='Geometry Lab - Graph Document'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,ctx):
  layout=self.layout;s=ctx.scene.r49l
  layout.prop(s,'document');layout.prop(s,'source')
  for i in range(4):layout.prop(s,'corner'+str(i))
  layout.prop(s,'edge');layout.prop(s,'count');layout.operator('gl_graph.edit')
  layout.operator('gl_graph.preview')
  row=layout.row();row.enabled=ctx.scene.as_pointer() in ACTIVE;row.operator('gl_graph.commit');row.operator('gl_graph.cancel')
  layout.label(text=s.status)
CLASSES=(Settings,Edit,Preview,Commit,Cancel,Panel)
def register():
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r49l=PointerProperty(type=Settings)
 bpy.app.handlers.load_pre.append(clear_all)
 bpy.app.handlers.save_pre.append(clear_all)
def unregister():
 clear_all()
 for handlers in (bpy.app.handlers.load_pre,bpy.app.handlers.save_pre):
  if clear_all in handlers:handlers.remove(clear_all)
 del bpy.types.Scene.r49l
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
if __name__=='__main__':register()
