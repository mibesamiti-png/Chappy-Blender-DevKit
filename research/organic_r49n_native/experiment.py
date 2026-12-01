"""R49N: explicit per-patch guide-following policy, native-first default.
Assembly and session implementation carried forward verbatim from R49J
except candidate dispatch; no runtime monkeypatch and no frozen-file edits.
"""
import bpy,pathlib,sys,json,math,collections,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49n_j',R.parent/'organic_r49j_native'/'experiment.py')
graph_engine=importlib.util.module_from_spec(spec);sys.modules[spec.name]=graph_engine;spec.loader.exec_module(graph_engine)
f=graph_engine.f;x=graph_engine.x;p=graph_engine.p;r=graph_engine.r;o=graph_engine.o;k=graph_engine.k;l=graph_engine.l;m=graph_engine.m;n=graph_engine.n
def validate(req):
 if set(req)!=set(('graph','policies')):raise ValueError('policy_schema')
 graph=req['graph'];graph_engine.validate(graph)
 policies=req['policies']
 if type(policies) is not list or len(policies)!=len(graph['patches']) or any(mode not in ('auto','guided') for mode in policies):raise ValueError('patch_policy')
 return graph,policies
def candidate(tree,patch,nx,ny,policy):
 if policy=='auto':return r.candidate(tree,patch,nx,ny)
 outline=o.Outline(*patch[1:]);bound=r.boundary(tree,outline,nx,ny)
 guide=[k.project(tree,*o.interpolate(outline.guide,i/96)) for i in range(97)]
 v,faces=r.guided(tree,outline,nx,ny)
 report=r.measure(tree,v,faces,bound,guide,nx,ny,outline)
 if report['reasons']:raise ValueError('guided_policy_rejected:'+json.dumps(report))
 return v,faces,guide,'guided_coons',{'guided_coons':report}
def solve(tree,req):
 graph,policies=validate(req)
 corners,edges,rows,inc=graph_engine.validate(graph)
 candidates=[candidate(tree,patch,nx,ny,policy) for (patch,nx,ny),policy in zip(rows,policies)]
 v=[];faces=[];registry={};regions=[]
 for (patch,nx,ny),c in zip(rows,candidates):
  keys=patch[0];cv,cf=c[:2];local={}
  for key in keys:
   e=edges[key];count=e['n'];expected=[k.project(tree,*o.interpolate(e['points'],j/count)) for j in range(count+1)]
   ids=p.boundary_ids(cv,cf,expected)
   for j,idx in enumerate(ids):
    ident=('corner',e['start']) if j==0 else ('corner',e['end']) if j==count else ('edge',key,j)
    if ident not in registry:registry[ident]=len(v);v.append(expected[j])
    gid=registry[ident]
    if k.key(v[gid])!=k.key(expected[j]):raise ValueError('registry_position_conflict')
    if idx in local and local[idx]!=gid:raise ValueError('corner_conflict')
    local[idx]=gid
  if len(set(local.values()))!=len(local):raise ValueError('local_identity_overlap')
  for j,pt in enumerate(cv):
   if j not in local:local[j]=len(v);v.append(pt)
  regions.append((len(faces),len(cf)));faces.extend(tuple(local[j] for j in face) for face in cf)
 a=k.audit.audit(v,faces)
 expected_faces=sum(nx*ny for _,nx,ny in rows)
 expected_v=len(corners)+sum(e['n']-1 for e in edges.values())+sum((nx-1)*(ny-1) for _,nx,ny in rows)
 expected_boundary=sum(edges[key]['n'] for key,count in inc.items() if count==1)
 if not(a['vertices']==expected_v and a['faces']==a['quads']==expected_faces and a['boundary']==expected_boundary and a['components']==a['euler']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('graph_topology')
 owners=collections.Counter(tuple(sorted((u,w))) for face in faces for u,w in zip(face,face[1:]+face[:1]))
 for key,e in edges.items():
  ids=[registry['corner',e['start']]]+[registry['edge',key,j] for j in range(1,e['n'])]+[registry['corner',e['end']]]
  if any(owners[tuple(sorted((u,w)))]!=inc[key] for u,w in zip(ids,ids[1:])):raise ValueError('edge_incidence_actual')
 errors=[]
 for (patch,nx,ny),c,(off,count) in zip(rows,candidates,regions):
  region=faces[off:off+count];used=sorted({j for face in region for j in face});remap={j:z for z,j in enumerate(used)}
  rv=[v[j] for j in used];rf=[tuple(remap[j] for j in face) for face in region]
  outline=o.Outline(*patch[1:]);measured=r.measure(tree,rv,rf,r.boundary(tree,outline,nx,ny),c[2],nx,ny,outline)
  if measured['reasons']:raise ValueError('merged_quality:'+json.dumps(measured))
  errors.append(measured['guide_error'])
 ex=p.exact_check(v,faces)
 if ex['hits']:raise ValueError('exact_contact')
 valences={key:sum(1 for edge in owners if registry['corner',key] in edge) for key in corners}
 return v,faces,'policy_graph',{'policies':policies,'topology':a,'methods':[c[3] for c in candidates],'guide_errors':errors,'internal_edges':sum(edges[key]['n'] for key,count in inc.items() if count==2),'corner_valences':valences,'exact':ex}

class Session(x.Session):
 def preview(self,req):
  self.cancel();ctx=bpy.context
  if ctx.mode!='OBJECT':raise ValueError('object_mode_required')
  active=ctx.view_layer.objects.active;selected={obj.name for obj in ctx.selected_objects}
  try:
   before=x.signature(self.source,self.corners,req);frame,tree=x.chart(self.source,self.corners)
   v,faces,method,report=solve(tree,json.loads(x.canonical(req)))
   if x.signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
   vv=tuple(tuple(pt) for pt in v);ff=tuple(tuple(face) for face in faces);data=x.canonical(report)
   token=l.digest([self.rev,before,vv,ff,method,data]);payload=x.Payload(vv,ff,method,data,token)
   self.pending=(payload,before,frame,self.rev);return payload
  finally:m.restore(ctx,active,selected)

def region(payload,index,graph):
 counts=[graph['edges'][row['edges'][0]]['n']*graph['edges'][row['edges'][1]]['n'] for row in graph['patches']]
 off=sum(counts[:index]);faces=payload.faces[off:off+counts[index]]
 used={v for face in faces for v in face}
 return {k.key(payload.vertices[i]) for i in used}
def run():
 src,_,corners=n.fixture('policy',.8,.6,(.4,.3),(1,-.4,.6))
 graph=graph_engine.fixture('grid');req={'graph':graph,'policies':['auto']*4};base=f.inventory();before=x.signature(src,corners,req)
 session=Session(src,corners)
 automatic=session.preview(req);auto_report=json.loads(automatic.report_json)
 assert auto_report['methods']==['native_grid_fill']*4
 guided=json.loads(x.canonical(req));guided['policies'][0]='guided'
 first=session.preview(guided);report=json.loads(first.report_json)
 assert report['methods']==['guided_coons']+auto_report['methods'][1:]
 edited=json.loads(x.canonical(guided))
 points=edited['graph']['patches'][0]['guide']
 for index in range(1,len(points)-1):points[index][1]-=.018
 second=session.preview(edited);result=json.loads(second.report_json)
 assert result['methods']==report['methods'] and not result['exact']['hits']
 assert len(first.faces)==len(second.faces)==168 and len(first.vertices)==len(second.vertices)==195
 assert first.faces==second.faces
 changed=[i for i,(a,b) in enumerate(zip(first.vertices,second.vertices)) if math.dist(a,b)>1e-6]
 assert changed
 others=set()
 for index in (1,2,3):
  assert region(automatic,index,graph)==region(first,index,graph)==region(second,index,graph)
  others|=region(first,index,graph)
 assert all(k.key(first.vertices[i]) not in others for i in changed)
 # Every declared edge sample must remain in the same global coordinate set.
 frame,tree=x.chart(src,corners)
 original={k.key(pt) for pt in first.vertices};new={k.key(pt) for pt in second.vertices}
 expected={k.key(k.project(tree,*o.interpolate(e['points'],t/e['n']))) for e in graph['edges'].values() for t in range(e['n']+1)}
 assert expected<=original and expected<=new
 out=session.commit(edited,second);assert len(out.data.polygons)==168;m.delete_owned(out)
 wrong=json.loads(x.canonical(req));wrong['policies'][0]='unknown'
 controls={'invalid_policy':n.reject(lambda:session.preview(wrong),'patch_policy')}
 payload=session.preview(guided)
 controls['policy_edit']=n.reject(lambda:session.commit(req,payload),'input_changed')
 assert f.inventory()==base and x.signature(src,corners,req)==before
 return {'methods_auto':auto_report['methods'],'methods_guided':result['methods'],'guide_errors_auto':auto_report['guide_errors'],'guide_errors_before':report['guide_errors'],'guide_errors_after':result['guide_errors'],'changed_vertices':len(changed),'max_displacement':max(math.dist(first.vertices[i],second.vertices[i]) for i in changed),'boundary_samples_preserved':len(expected),'other_regions_unchanged':True,'topology':result['topology'],'exact':result['exact'],'controls':controls,'source_unchanged':True}
def main():
 report={'blender':bpy.app.version_string}
 try:report['case']=run()
 except Exception:report['error']=traceback.format_exc()
 report['complete']='error' not in report
 print('R49N_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
