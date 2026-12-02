"""R49X topology-only extraction from explicit native Edit Mode selection."""
import bpy,bmesh,pathlib,sys,importlib.util,collections
from bpy.props import PointerProperty,StringProperty
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49x_proxy',R.parent/'organic_r49v_native'/'experiment.py')
v=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v;spec.loader.exec_module(v)
e=v.e;x=v.x;k=v.k
def subset_geometry(points,faces,indices):
 ids=tuple(indices)
 if not ids or len(ids)>6000 or any(type(i) is not int or not 0<=i<len(faces) for i in ids) or len(set(ids))!=len(ids):raise ValueError('face_selection')
 if len(ids)==len(faces):raise ValueError('select_local_surface')
 subset=[tuple(faces[i]) for i in sorted(ids)]
 owners=collections.defaultdict(list)
 for i,q in enumerate(subset):
  for a,b in zip(q,q[1:]+q[:1]):owners[tuple(sorted((a,b)))].append(i)
 if any(len(o)>2 for o in owners.values()):raise ValueError('selection_nonmanifold')
 adjacent=[set() for q in subset]
 for o in owners.values():
  if len(o)==2:adjacent[o[0]].add(o[1]);adjacent[o[1]].add(o[0])
 reached={0};queue=[0]
 while queue:
  for i in adjacent[queue.pop()]-reached:reached.add(i);queue.append(i)
 if len(reached)!=len(subset):raise ValueError('selection_disconnected')
 used=sorted({i for q in subset for i in q});mapping={i:j for j,i in enumerate(used)}
 verts=[points[i] for i in used];polys=[tuple(mapping[i] for i in q) for q in subset]
 audit=k.audit.audit(verts,polys)
 if audit['components']!=1 or audit['euler']!=1 or not audit['boundary'] or audit['invalid_links'] or audit['nonmanifold'] or not audit['winding']:raise ValueError('selection_not_disk')
 return verts,polys
def capture(source):
 if source is None or source.type!='MESH' or source.mode!='EDIT' or source.modifiers:raise ValueError('single_edit_mesh_no_modifiers')
 bm=bmesh.from_edit_mesh(source.data)
 # Enumerate live BMesh elements without modifying their indices or selection.
 vertices=list(bm.verts);index={vert:i for i,vert in enumerate(vertices)}
 points=[tuple(source.matrix_world@vert.co) for vert in vertices]
 live=list(bm.faces);faces=[tuple(index[vert] for vert in face.verts) for face in live]
 ids=[i for i,face in enumerate(live) if face.select and not face.hide]
 signature=e.l.digest([source.as_pointer(),points,faces,ids,[bool(vert.select) for vert in vertices],[bool(edge.select) for edge in bm.edges],[bool(face.select) for face in live],[bool(face.hide) for face in live]])
 return points,faces,ids,signature
def extract_edit(ctx):
 source=ctx.edit_object
 if ctx.mode!='EDIT_MESH' or len(ctx.objects_in_mode)!=1 or not ctx.tool_settings.mesh_select_mode[2]:raise ValueError('single_face_edit_mode_required')
 points,faces,ids,before=capture(source)
 verts,polys=subset_geometry(points,faces,ids)
 settings=ctx.scene.r49x_region
 old=settings.surface;mesh=obj=None
 try:
  mesh=k.make_mesh('GL_selected_surface',verts,[],polys)
  obj=bpy.data.objects.new('GL_selected_surface',mesh);ctx.scene.collection.objects.link(obj)
  if capture(source)[3]!=before or ctx.edit_object!=source:raise ValueError('input_changed')
  obj['GL_source_name']=source.name;obj['GL_face_count']=len(ids);obj['GL_selection_digest']=before
  settings.surface=obj;settings.status='Extracted '+str(len(ids))+' faces; validate chart before generation'
  return obj
 except Exception:
  settings.surface=old
  if obj:e.m.delete_owned(obj)
  elif mesh and mesh.users==0:bpy.data.meshes.remove(mesh)
  raise
class Settings(bpy.types.PropertyGroup):
 surface:PointerProperty(name='Working surface',type=bpy.types.Object,poll=lambda self,obj:obj.type=='MESH')
 status:StringProperty(default='Select connected faces in Edit Mode')
class Extract(bpy.types.Operator):
 bl_idname='gl_region.extract_selected';bl_label='Extract selected surface'
 @classmethod
 def poll(cls,ctx):return ctx.mode=='EDIT_MESH'
 def execute(self,ctx):
  try:extract_edit(ctx);return {'FINISHED'}
  except Exception as exc:ctx.scene.r49x_region.status=str(exc);self.report({'WARNING'},str(exc));return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_region_extract';bl_label='Geometry Lab - Extract Surface'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,ctx):
  self.layout.operator('gl_region.extract_selected')
  self.layout.prop(ctx.scene.r49x_region,'surface')
  self.layout.label(text=ctx.scene.r49x_region.status)
CLASSES=(Settings,Extract,Panel)
def register():
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r49x_region=PointerProperty(type=Settings)
def unregister():
 del bpy.types.Scene.r49x_region
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
