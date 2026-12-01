"""R49Q shared graph assembly and preview transaction.
Frozen R49J/R49N remain reference implementations; no monkeypatching.
"""
import bpy,pathlib,sys,json,collections,importlib.util
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49q_policy',R.parent/'organic_r49n_native'/'experiment.py')
policy_engine=importlib.util.module_from_spec(spec);sys.modules[spec.name]=policy_engine;spec.loader.exec_module(policy_engine)
graph_engine=policy_engine.graph_engine
f=policy_engine.f;x=policy_engine.x;p=policy_engine.p;r=policy_engine.r;o=policy_engine.o;k=policy_engine.k;l=policy_engine.l;m=policy_engine.m;n=policy_engine.n
def assemble(tree,graph,candidate_for):
 corners,edges,rows,inc=graph_engine.validate(graph)
 candidates=[candidate_for(index,tree,patch,nx,ny) for index,(patch,nx,ny) in enumerate(rows)]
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
 return v,faces,{'topology':a,'methods':[c[3] for c in candidates],'guide_errors':errors,'internal_edges':sum(edges[key]['n'] for key,count in inc.items() if count==2),'corner_valences':valences,'exact':ex}

def solve_auto(tree,req):
 v,faces,report=assemble(tree,req,lambda index,t,patch,nx,ny:r.candidate(t,patch,nx,ny))
 return v,faces,'shared_graph',report
def solve_policy(tree,req):
 graph,policies=policy_engine.validate(req)
 v,faces,report=assemble(tree,graph,lambda index,t,patch,nx,ny:policy_engine.candidate(t,patch,nx,ny,policies[index]))
 return v,faces,'policy_graph',{'policies':policies,**report}
class BaseSession(x.Session):
 def solve(self,tree,req):raise NotImplementedError
 def preview(self,req):
  self.cancel();ctx=bpy.context
  if ctx.mode!='OBJECT':raise ValueError('object_mode_required')
  active=ctx.view_layer.objects.active;selected={obj.name for obj in ctx.selected_objects}
  try:
   before=x.signature(self.source,self.corners,req);frame,tree=x.chart(self.source,self.corners)
   v,faces,method,report=self.solve(tree,json.loads(x.canonical(req)))
   if x.signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
   vv=tuple(tuple(pt) for pt in v);ff=tuple(tuple(face) for face in faces);data=x.canonical(report)
   token=l.digest([self.rev,before,vv,ff,method,data]);payload=x.Payload(vv,ff,method,data,token)
   self.pending=(payload,before,frame,self.rev);return payload
  finally:m.restore(ctx,active,selected)


class AutoSession(BaseSession):
 def solve(self,tree,req):return solve_auto(tree,req)
class PolicySession(BaseSession):
 def solve(self,tree,req):return solve_policy(tree,req)
