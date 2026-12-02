"""R49W: closed shell explicit face subset, positive equivalence and negative controls."""
import bpy,pathlib,sys,json,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49w_extract',R/'extract.py')
a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
v=a.v;e=a.e;x=a.x;k=a.k
def run():
 name='shoulder_cap';closed,corners=v.source(name,back=True);front,fc=v.source(name)
 req={'graph':v.j.fixture('grid'),'policies':['auto']*4}
 before=x.signature(closed,corners,req);base=e.f.inventory()
 n=48*48;total=len(closed.data.polygons);assert total==2*n+4*48
 ref=e.PolicySession(front,fc);expected=ref.preview(req);ref.cancel()
 checks={}
 def reject(label,ids,prefix):
  try:a.extract(closed,ids,corners,req)
  except ValueError as exc:
   assert str(exc).startswith(prefix),(label,str(exc),prefix)
   assert e.f.inventory()==base and x.signature(closed,corners,req)==before
   checks[label]=str(exc)
  else:raise AssertionError('unexpected acceptance: '+label)
 reject('empty',[],'face_selection')
 reject('duplicate',[0,0],'face_selection')
 reject('all',range(total),'select_local_surface')
 reject('disconnected',[0,n],'selection_disconnected')
 # Connected ring around a missing interior face is not a disk.
 reject('hole',[i for i in range(n) if i!=24*48+24],'selection_not_disk')
 # Both layers connected by a single side face are a disk but ambiguous.
 reject('two_layers',list(range(2*n))+[2*n],'ambiguous_projection')
 copy,payload=a.extract(closed,range(n),corners,req)
 assert copy!=closed and len(copy.data.polygons)==n and len(copy.data.vertices)==49*49
 assert payload.vertices==expected.vertices and payload.faces==expected.faces and payload.report_json==expected.report_json
 checks['front_equivalent']=True
 assert copy['GL_source_digest']==before and copy['GL_face_count']==n
 checks['provenance']=True
 session=e.PolicySession(copy,corners);p=session.preview(req);out=session.commit(req,p)
 assert len(out.data.polygons)==168 and len(out.data.vertices)==195
 assert not json.loads(p.report_json)['exact']['hits']
 assert x.signature(closed,corners,req)==before
 checks['commit_and_original_protected']=True
 out.name='GL_closed_shell_retopology';closed.hide_set(True);front.hide_set(True);copy.hide_set(True)
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'selected_surface_comparison.blend'))
 return {'checks':checks,'selected_faces':n,'closed_faces':total,'quads':168,'vertices':195}
def main():
 report={'blender':bpy.app.version_string}
 try:report['case']=run()
 except Exception:report['error']=traceback.format_exc()
 report['complete']='error' not in report
 print('R49W_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
