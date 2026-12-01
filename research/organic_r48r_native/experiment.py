"""R48R: compatible unequal patch divisions in a declared 2x2 graph.
R48Q geometry/registry direction reused; no T-junction transition or GUI.
"""
import bpy, pathlib, sys, json, collections, importlib.util, traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48q',R.parent/'organic_r48q_native'/'experiment.py')
q=importlib.util.module_from_spec(spec);sys.modules[spec.name]=q;spec.loader.exec_module(q)
p=q.p;o=q.o;k=q.k;l=q.l
COL={-1:4,0:8};ROW={-1:8,0:12}
def counts_for(keys,counts):
 a,b,c,d=[counts[e] for e in keys]
 if a!=c or b!=d:raise ValueError('opposite_divisions')
 if any(type(n) is not int or n not in (4,8,12) for n in (a,b)):raise ValueError('division_budget')
 return a,b
def validate_graph(edges,patches,counts,requests):
 if set(counts)!=set(edges) or len(patches)!=4 or len(requests)!=4:raise ValueError('graph_scope')
 for (keys,_,_),req in zip(patches,requests):
  if len(req)!=4 or any(type(n) is not int or n not in (4,8,12) for n in req):raise ValueError('division_budget')
  if any(counts[e]!=n for e,n in zip(keys,req)):raise ValueError('shared_division_mismatch')
  counts_for(keys,counts)
def perimeter(nx,ny):
 return [(i,0) for i in range(nx)]+[(nx,j) for j in range(ny)]+[(i,ny) for i in range(nx,0,-1)]+[(0,j) for j in range(ny,0,-1)]
def boundary(tree,outline,nx,ny):
 return [k.project(tree,*outline.coons(i/nx,j/ny)) for i,j in perimeter(nx,ny)]
def guided(tree,outline,nx,ny):
 v=[];f=[]
 for j in range(ny+1):
  for i in range(nx+1):
   pt=outline.guided(i/nx,j/ny)
   if not outline.inside(pt):raise ValueError('candidate_outside')
   v.append(k.project(tree,*pt))
 for j in range(ny):
  for i in range(nx):
   a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
 return v,f
def measure(tree,v,f,bound,guide,nx,ny,outline):
 a=k.gate(tree,v,f,bound,guide)
 a['reasons']=[x for x in a['reasons'] if x!='budget']
 if a['vertices']!=(nx+1)*(ny+1) or a['faces']!=nx*ny or a['quads']!=nx*ny:a['reasons'].append('budget')
 if any(not outline.inside(Vector(pt[:2])) for pt in v):a['reasons'].append('outside_outline')
 return a
def candidate(tree,patch,nx,ny):
 _,sides,g=patch;outline=o.Outline(sides,g)
 b=boundary(tree,outline,nx,ny);guide=[k.project(tree,*o.interpolate(outline.guide,i/96)) for i in range(97)]
 attempts={}
 for mode in ('native_grid_fill','guided_coons'):
  k.N=nx
  try:
   v,f=k.grid_native(tree,b) if mode=='native_grid_fill' else guided(tree,outline,nx,ny)
   a=measure(tree,v,f,b,guide,nx,ny,outline);attempts[mode]=a
   if not a['reasons']:return v,f,guide,mode,attempts
  except ValueError as e:attempts[mode]={'reasons':[str(e)]}
 raise ValueError('patch_quality_rejected:'+json.dumps(attempts))
def assemble(tree,edges,patches,counts,cs):
 v=[];f=[];registry={};inc=collections.Counter();regions=[]
 for (keys,_,_),c in zip(patches,cs):
  cv,cf=c[:2];local={}
  for key in keys:
   typ,i,j=key;n=counts[key];inc[key]+=1
   expected=[k.project(tree,*o.interpolate(edges[key],t/n)) for t in range(n+1)]
   ids=p.boundary_ids(cv,cf,expected)
   for t,idx in enumerate(ids):
    ident=('corner',i,j) if t==0 else ('corner',i+(typ=='h'),j+(typ=='v')) if t==n else ('edge',key,t)
    if ident not in registry:registry[ident]=len(v);v.append(expected[t])
    gid=registry[ident]
    if k.key(v[gid])!=k.key(expected[t]):raise ValueError('registry_position_conflict')
    if idx in local and local[idx]!=gid:raise ValueError('corner_conflict')
    local[idx]=gid
  for idx,xyz in enumerate(cv):
   if idx not in local:local[idx]=len(v);v.append(xyz)
  regions.append((len(f),len(cf)));f.extend(tuple(local[i] for i in face) for face in cf)
 if any(inc[e]!=(2 if(e[0]=='h' and e[2]==0) or(e[0]=='v' and e[1]==0) else 1) for e in edges):raise ValueError('edge_incidence')
 a=k.audit.audit(v,f)
 if not(a['vertices']==273 and a['quads']==a['faces']==240 and a['boundary']==64 and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('assembly_topology')
 owners=collections.Counter(tuple(sorted((i,j))) for face in f for i,j in zip(face,face[1:]+face[:1]))
 center=registry['corner',0,0];neighbors={b if a==center else a for a,b in owners if center in (a,b)}
 if len(neighbors)!=4 or any(owners[tuple(sorted((center,j)))]!=2 for j in neighbors):raise ValueError('junction_valence')
 return v,f,regions,a
def run(name):
 edges,patches=q.fixture(name=='curved');tree=k.reference()
 counts={e:COL[e[1]] if e[0]=='h' else ROW[e[2]] for e in edges}
 reqs=[tuple(counts[e] for e in patch[0]) for patch in patches]
 validate_graph(edges,patches,counts,reqs)
 before=l.digest([[str(e),edges[e],counts[e]] for e in edges]+[x[1:] for x in patches])
 cs=[candidate(tree,patch,*counts_for(patch[0],counts)) for patch in patches]
 v,f,regions,a=assemble(tree,edges,patches,counts,cs)
 errors=[]
 for patch,c,(off,count) in zip(patches,cs,regions):
  nx,ny=counts_for(patch[0],counts);outline=o.Outline(*patch[1:]);faces=f[off:off+count]
  used=sorted({i for face in faces for i in face});remap={i:j for j,i in enumerate(used)}
  rv=[v[i] for i in used];rf=[tuple(remap[i] for i in face) for face in faces]
  m=measure(tree,rv,rf,boundary(tree,outline,nx,ny),c[2],nx,ny,outline);assert not m['reasons'],m;errors.append(m['guide_error'])
 ex=p.exact_check(v,f);assert not ex['hits'],ex
 wrong=list(reqs);wrong[0]=tuple(4 if i==1 else n for i,n in enumerate(wrong[0]))
 controls={'shared_count':q.reject(lambda:validate_graph(edges,patches,counts,wrong),'shared_division_mismatch')}
 assert before==l.digest([[str(e),edges[e],counts[e]] for e in edges]+[x[1:] for x in patches])
 out=R/(name+'_merged.obj');out.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in v)+''.join('f '+' '.join(str(i+1) for i in face)+'\n' for face in f))
 return {'topology':a,'patch_divisions':[counts_for(x[0],counts) for x in patches],'methods':[c[3] for c in cs],'guide_errors':errors,'internal_shared_edges':32,'exact':ex,'controls':controls,'input_unchanged':True}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name in ('straight','curved'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48R_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
