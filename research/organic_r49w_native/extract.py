"""R49W explicit face selection extraction; source remains untouched."""
import bpy,pathlib,sys,importlib.util,collections
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49w_proxy',R.parent/'organic_r49v_native'/'experiment.py')
v=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v;spec.loader.exec_module(v)
e=v.e;x=v.x;k=v.k
def extract(source,indices,corners,req):
 if source is None or source.type!='MESH' or source.mode!='OBJECT' or source.modifiers:raise ValueError('source_object_mode_no_modifiers')
 ids=tuple(indices)
 if not ids or len(ids)>6000 or any(type(i) is not int or not 0<=i<len(source.data.polygons) for i in ids) or len(set(ids))!=len(ids):raise ValueError('face_selection')
 if len(ids)==len(source.data.polygons):raise ValueError('select_local_surface')
 before=x.signature(source,corners,req)
 points,faces=e.m.mesh_points(source)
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
 mesh=obj=None
 try:
  mesh=k.make_mesh('GL_selected_surface',verts,[],polys);obj=bpy.data.objects.new('GL_selected_surface',mesh);bpy.context.scene.collection.objects.link(obj)
  bpy.context.view_layer.update()
  session=e.PolicySession(obj,corners);payload=session.preview(req);session.cancel()
  if x.signature(source,corners,req)!=before:raise ValueError('input_changed')
  obj['GL_source_name']=source.name;obj['GL_face_count']=len(ids);obj['GL_source_digest']=before
  return obj,payload
 except Exception:
  if obj:e.m.delete_owned(obj)
  elif mesh and mesh.users==0:bpy.data.meshes.remove(mesh)
  raise
