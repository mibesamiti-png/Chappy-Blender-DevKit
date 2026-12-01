"""R49Q: compare shared engine against frozen native references."""
import bpy,pathlib,sys,json,traceback,importlib.util
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49q_engine',R/'engine.py')
e=importlib.util.module_from_spec(spec);sys.modules[spec.name]=e;spec.loader.exec_module(e)
x=e.x;j=e.graph_engine;n=e.policy_engine
def clone(req):return json.loads(x.canonical(req))
def run(name,policy):
 src,_,corners=e.n.fixture(name,.8,.6,(.4,.3),(1,-.4,.6));graph=j.fixture(name)
 if policy:
  req={'graph':graph,'policies':['guided']+['auto']*(len(graph['patches'])-1)}
  ref=n.Session(src,corners);test=e.PolicySession(src,corners)
 else:
  req=graph;ref=j.Session(src,corners);test=e.AutoSession(src,corners)
 before=x.signature(src,corners,req);base=e.f.inventory()
 a=ref.preview(req);b=test.preview(req)
 assert a.vertices==b.vertices and a.faces==b.faces and a.method==b.method and a.report_json==b.report_json and a.token==b.token
 report=json.loads(b.report_json)
 assert not report['exact']['hits']
 assert e.f.inventory()==base
 out=test.commit(req,b);assert len(out.data.polygons)==report['topology']['quads']
 e.m.delete_owned(out);ref.cancel()
 checks={'exact_payload_equivalence':True,'commit':True}
 checks['replay']=e.n.reject(lambda:test.commit(req,b),'no_preview')
 bad=clone(req);target=bad['graph'] if policy else bad
 target['patches'][0]['edges'][0]='unknown'
 for label,session in [('reference',ref),('shared',test)]:
  checks[label+'_unknown_edge']=e.n.reject(lambda:session.preview(bad),'unknown_edge')
 old=test.preview(req);modified=clone(req)
 if policy:modified['policies'][0]='auto'
 else:
  key=modified['patches'][0]['edges'][0];modified['edges'][key]['points'][2][1]+=.01
 checks['stale']=e.n.reject(lambda:test.commit(modified,old),'input_changed')
 assert e.f.inventory()==base and x.signature(src,corners,req)==before
 return {'checks':checks,'quads':report['topology']['quads'],'methods':report['methods'],'digest':e.l.digest([a.vertices,a.faces,a.report_json]),'source_unchanged':True}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name,policy in [('L',False),('grid',False),('grid',True)]:
  label=name+('_guided' if policy else '_auto')
  try:report['cases'][label]=run(name,policy)
  except Exception:report['cases'][label]={'error':traceback.format_exc()}
  print('R49Q_CASE',label,json.dumps(report['cases'][label]),flush=True)
 report['complete']=all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
