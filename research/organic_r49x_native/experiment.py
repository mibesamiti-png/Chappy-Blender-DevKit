"""R49X native edit selection -> isolated source -> existing graph engine."""
import bpy,bmesh,pathlib,sys,json,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49x_sidebar',R/'sidebar.py')
a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
v=a.v;e=a.e;x=a.x
def run():
 ctx=bpy.context;closed,corners=v.source('shoulder_cap',back=True);front,fc=v.source('shoulder_cap')
 req={'graph':v.j.fixture('grid'),'policies':['auto']*4}
 before=x.signature(closed,corners,req)
 ref=e.PolicySession(front,fc);expected=ref.preview(req);ref.cancel()
 for obj in ctx.selected_objects:obj.select_set(False)
 closed.select_set(True);ctx.view_layer.objects.active=closed
 ctx.tool_settings.mesh_select_mode=(False,False,True)
 bpy.ops.object.mode_set(mode='EDIT')
 bm=bmesh.from_edit_mesh(closed.data);bm.faces.ensure_lookup_table()
 def choose(ids):
  bm=bmesh.from_edit_mesh(closed.data)
  for face in bm.faces:face.select_set(False)
  for edge in bm.edges:edge.select_set(False)
  for vert in bm.verts:vert.select_set(False)
  bm.faces.ensure_lookup_table()
  for i in ids:bm.faces[i].select_set(True)
  bm.select_flush_mode();bmesh.update_edit_mesh(closed.data,loop_triangles=False,destructive=False)
 checks={};settings=ctx.scene.r49x_region
 for label,ids,reason in [('empty',[],'face_selection'),('disconnected',[0,2304],'selection_disconnected'),('hole',[i for i in range(2304) if i!=24*48+24],'selection_not_disk')]:
  choose(ids);sig=a.capture(closed)[3];base=e.f.inventory()
  assert bpy.ops.gl_region.extract_selected()=={'CANCELLED'} and settings.status==reason
  assert e.f.inventory()==base and a.capture(closed)[3]==sig and settings.surface is None and ctx.edit_object==closed
  checks[label]=True
 choose(range(2304));sig=a.capture(closed)[3];base=e.f.inventory()
 assert bpy.ops.gl_region.extract_selected()=={'FINISHED'},settings.status
 copy=settings.surface
 assert copy and copy!=closed and len(copy.data.polygons)==2304
 assert a.capture(closed)[3]==sig and ctx.edit_object==closed and ctx.mode=='EDIT_MESH'
 assert e.f.inventory()[0]==base[0]|{copy.name}
 checks['edit_selection_preserved']=True
 assert copy['GL_selection_digest']==sig and copy['GL_face_count']==2304
 checks['provenance']=True
 choose([]);sig2=a.capture(closed)[3]
 assert bpy.ops.gl_region.extract_selected()=={'CANCELLED'} and settings.surface==copy and a.capture(closed)[3]==sig2
 checks['failed_replacement_preserves_working_surface']=True
 bpy.ops.object.mode_set(mode='OBJECT')
 assert x.signature(closed,corners,req)==before
 session=e.PolicySession(copy,corners);p=session.preview(req)
 assert p.vertices==expected.vertices and p.faces==expected.faces and p.report_json==expected.report_json
 checks['equivalent_to_open_cap']=True
 out=session.commit(req,p);assert len(out.data.polygons)==168 and len(out.data.vertices)==195 and not json.loads(p.report_json)['exact']['hits']
 assert x.signature(closed,corners,req)==before
 checks['commit_original_protected']=True
 return {'checks':checks,'selected_faces':2304,'quads':168,'vertices':195}
def main():
 report={'blender':bpy.app.version_string}
 a.register()
 try:
  try:report['case']=run()
  except Exception:report['error']=traceback.format_exc()
 finally:
  if bpy.context.mode=='EDIT_MESH':bpy.ops.object.mode_set(mode='OBJECT')
  a.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r49x_region')
 report['complete']='error' not in report and report['unregistered']
 print('R49X_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
