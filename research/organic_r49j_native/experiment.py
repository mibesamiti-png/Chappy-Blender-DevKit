"""R49J: bounded edge/corner registry for connected disk patch graphs.
Two to four patches, common real-source chart, no arbitrary surface atlas.
"""
import bpy,pathlib,sys,json,math,collections,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49j_i',R.parent/'organic_r49i_native'/'experiment.py')
i=importlib.util.module_from_spec(spec);sys.modules[spec.name]=i;spec.loader.exec_module(i)
f=i.f;x=i.x;p=i.p;r=i.r;o=i.o;k=i.k;l=i.l;m=i.m;n=i.n
def validate(req):
 if set(req)!=set(('mode','corners','edges','patches')) or req['mode']!='graph' or not 2<=len(req['patches'])<=4:raise ValueError('graph_scope')
 corners,edges,patches=req['corners'],req['edges'],req['patches']
 if not 4<=len(corners)<=16 or not 4<=len(edges)<=16:raise ValueError('graph_budget')
 for pt in corners.values():
  if len(pt)!=2 or not all(math.isfinite(a) and abs(a)<=1 for a in pt):raise ValueError('corner_domain')
 inc=collections.Counter();used_corners=set();rows=[]
 for key,e in edges.items():
  if set(e)!=set(('start','end','points','n')) or e['start'] not in corners or e['end'] not in corners or e['start']==e['end']:raise ValueError('edge_schema')
  pts=e['points']
  if not 2<=len(pts)<=33 or any(len(pt)!=2 or not all(math.isfinite(a) and abs(a)<=1 for a in pt) for pt in pts):raise ValueError('edge_domain')
  if math.dist(pts[0],corners[e['start']])>1e-7 or math.dist(pts[-1],corners[e['end']])>1e-7:raise ValueError('edge_corner_mismatch')
  if type(e['n']) is not int or e['n'] not in (4,6,8):raise ValueError('division_budget')
  used_corners.update((e['start'],e['end']))
 if used_corners!=set(corners):raise ValueError('unused_corner')
 for patch in patches:
  if set(patch)!=set(('edges','guide')) or len(patch['edges'])!=4 or len(set(patch['edges']))!=4:raise ValueError('patch_schema')
  keys=patch['edges']
  if any(key not in edges for key in keys):raise ValueError('unknown_edge')
  b,right,t,left=[edges[key] for key in keys]
  if not(b['start']==left['start'] and b['end']==right['start'] and t['start']==left['end'] and t['end']==right['end']):raise ValueError('corner_identity')
  if b['n']!=t['n'] or right['n']!=left['n']:raise ValueError('opposite_divisions')
  inc.update(keys);rows.append(((keys,tuple(e['points'] for e in (b,right,t,left)),patch['guide']),b['n'],right['n']))
 if set(inc)!=set(edges) or any(c not in (1,2) for c in inc.values()):raise ValueError('edge_incidence')
 reached={0}
 while True:
  more={j for j,row in enumerate(rows) if any(set(row[0][0])&set(rows[z][0][0]) for z in reached)}
  if more<=reached:break
  reached|=more
 if len(reached)!=len(rows):raise ValueError('disconnected_graph')
 return corners,edges,rows,inc
def solve(tree,req):
 corners,edges,rows,inc=validate(req)
 candidates=[r.candidate(tree,patch,nx,ny) for patch,nx,ny in rows]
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
 return v,faces,'shared_graph',{'topology':a,'methods':[c[3] for c in candidates],'guide_errors':errors,'internal_edges':sum(edges[key]['n'] for key,count in inc.items() if count==2),'corner_valences':valences,'exact':ex}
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
def fixture(name):
 raw,patches=r.q.fixture(True)
 patches=patches[:3] if name=='L' else patches
 edges={};corners={};rows=[]
 def cid(a,b):return str(a)+','+str(b)
 for keys,_,guide in patches:
  names=[]
  for key in keys:
   typ,u,v=key;namekey=','.join(map(str,key));names.append(namekey)
   start=cid(u,v);end=cid(u+(typ=='h'),v+(typ=='v'))
   pts=raw[key];corners[start]=pts[0];corners[end]=pts[-1]
   count=(4 if u==-1 else 8) if typ=='h' else (8 if v==-1 else 6)
   edges[namekey]={'start':start,'end':end,'points':pts,'n':count}
  rows.append({'edges':names,'guide':guide})
 return {'mode':'graph','corners':corners,'edges':edges,'patches':rows}
def run(name):
 src,_,corners=n.fixture(name,.8,.6,(.4,.3),(1.,-.4,.6));req=fixture(name)
 session=Session(src,corners);before=x.signature(src,corners,req);base=f.inventory()
 payload=session.preview(req);assert f.inventory()==base
 report=json.loads(payload.report_json);out=session.commit(req,payload)
 v,faces=k.audit.snapshot(out.data);frame=n.Frame(corners);err=max(math.dist(a,frame.world(b)) for a,b in zip(v,payload.vertices))
 assert err<2e-6 and len(v)==len(payload.vertices) and len(faces)==len(payload.faces)
 m.delete_owned(out);controls={'replay':n.reject(lambda:session.commit(req,payload),'no_preview')}
 wrong=json.loads(x.canonical(req));wrong['patches'][0]['edges'][0]='unknown'
 controls['unknown_edge']=n.reject(lambda:session.preview(wrong),'unknown_edge')
 wrong=json.loads(x.canonical(req));key=wrong['patches'][0]['edges'][0];wrong['edges'][key]['n']=6
 controls['opposite_count']=n.reject(lambda:session.preview(wrong),'opposite_divisions')
 wrong=json.loads(x.canonical(req));wrong['patches'].append(wrong['patches'][0])
 # Duplicate region can pass incidence on exterior edges but must fail on an existing internal edge.
 controls['duplicate_patch']=n.reject(lambda:session.preview(wrong),'edge_incidence' if name=='L' else 'graph_scope')
 payload=session.preview(req);edit=json.loads(x.canonical(req));key=edit['patches'][0]['edges'][1];edit['edges'][key]['points'][2][0]+=.01
 controls['shared_edge_edit']=n.reject(lambda:session.commit(edit,payload),'input_changed')
 assert f.inventory()==base and x.signature(src,corners,req)==before and session.pending is None
 report.update(controls=controls,world_roundtrip_error=err,input_unchanged=True,no_temporary_objects=True)
 return report
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name in ('L','grid'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R49J_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
