"""R48Q: four-patch corner junction, explicit shared interface registry.
Fixed common height-field chart, equal 8 subdivisions per patch.
No global proximity welding and no partial output on failure.
"""
import bpy,math,pathlib,sys,json,collections,importlib.util,traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48p',R.parent/'organic_r48p_native'/'experiment.py')
p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;spec.loader.exec_module(p)
o=p.o;k=p.k;l=p.l;N=8
def fixture(curved):
 # 3x3 corner graph. The four internal edges are each declared exactly once.
 corners={(i,j):(i*.8,j*.8) for j in (-1,0,1) for i in (-1,0,1)}
 if curved:corners[0,0]=(.07,-.06)
 edges={}
 for j in (-1,0,1):
  for i in (-1,0):
   a,b=corners[i,j],corners[i+1,j]
   s=[list(Vector(a).lerp(Vector(b),t/4)) for t in range(5)]
   if curved and j==0:
    s[1][1]+=.025;s[2][1]+=.04;s[3][1]+=.025
   edges['h',i,j]=[tuple(v) for v in s]
 for i in (-1,0,1):
  for j in (-1,0):
   a,b=corners[i,j],corners[i,j+1]
   s=[list(Vector(a).lerp(Vector(b),t/4)) for t in range(5)]
   if curved and i==0:
    s[1][0]-=.025;s[2][0]-=.04;s[3][0]-=.025
   edges['v',i,j]=[tuple(v) for v in s]
 patches=[]
 for j in (-1,0):
  for i in (-1,0):
   keys=(('h',i,j),('v',i+1,j),('h',i,j+1),('v',i,j))
   b,r,t,a=[edges[q] for q in keys]
   g=[tuple(Vector(a[2]).lerp(Vector(r[2]),n/4)) for n in range(5)]
   if curved:
    g[1]=(g[1][0],g[1][1]+.025);g[2]=(g[2][0],g[2][1]+.04);g[3]=(g[3][0],g[3][1]+.025)
   patches.append((keys,(b,r,t,a),g))
 return edges,patches
def reject(fn,reason):
 try:fn()
 except ValueError as e:
  assert str(e)==reason,(str(e),reason);return str(e)
 raise AssertionError('negative accepted')
def assemble(tree,edges,patches,candidates):
 # Edge endpoints use declared corner identifiers; internal samples use edge
 # identifiers. This resolves four-way corner identity without global welding.
 v=[];f=[];registry={};inc=collections.Counter();regions=[]
 for (keys,sides,g),c in zip(patches,candidates):
  cv,cf=c[:2];local={}
  for key in keys:
   typ,i,j=key
   if key not in edges:raise ValueError('unknown_edge')
   expected=[k.project(tree,*o.interpolate(edges[key],t/N)) for t in range(N+1)]
   ids=p.boundary_ids(cv,cf,expected)
   inc[key]+=1
   for t,idx in enumerate(ids):
    if t==0:ident=('corner',i,j)
    elif t==N:ident=('corner',i+(typ=='h'),j+(typ=='v'))
    else:ident=('edge',key,t)
    if ident not in registry:
     registry[ident]=len(v);v.append(expected[t])
    gid=registry[ident]
    if idx in local and local[idx]!=gid:raise ValueError('corner_conflict')
    local[idx]=gid
  for idx,xyz in enumerate(cv):
   if idx not in local:local[idx]=len(v);v.append(xyz)
  regions.append((len(f),len(cf)));f.extend(tuple(local[i] for i in q) for q in cf)
 if len(patches)!=4 or len(candidates)!=4:raise ValueError('patch_count')
 if any(inc[key]!=(2 if (key[0]=='h' and key[2]==0) or (key[0]=='v' and key[1]==0) else 1) for key in edges):raise ValueError('edge_incidence')
 a=k.audit.audit(v,f)
 if not(a['vertices']==289 and a['quads']==a['faces']==256 and a['boundary']==64 and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('assembly_topology')
 owners=collections.Counter(tuple(sorted((i,j))) for q in f for i,j in zip(q,q[1:]+q[:1]))
 center=registry['corner',0,0];neighbors={b if a==center else a for a,b in owners if center in (a,b)}
 if len(neighbors)!=4 or any(owners[tuple(sorted((center,j)))]!=2 for j in neighbors):raise ValueError('junction_valence')
 return v,f,regions,registry,a
def run(name):
 edges,patches=fixture(name=='curved');tree=k.reference();before=l.digest([[str(q),v] for q,v in edges.items()]+[x[1:] for x in patches])
 cs=[p.candidate(tree,sides,g) for _,sides,g in patches]
 v,f,regions,registry,a=assemble(tree,edges,patches,cs)
 errs=[]
 for (_,sides,g),c,(off,count) in zip(patches,cs,regions):
  faces=f[off:off+count];used=sorted({i for q in faces for i in q});remap={i:j for j,i in enumerate(used)}
  rv=[v[i] for i in used];rf=[tuple(remap[i] for i in q) for q in faces]
  bound=o.Outline(sides,g).boundary(tree);measured=l.measure(tree,rv,rf,bound,c[2],N)
  assert not measured['reasons'],measured;errs.append(measured['guide_error'])
 ex=p.exact_check(v,f);assert not ex['hits'],ex
 # Test a broken declared interface and reversed patch; no output written yet.
 broken=dict(edges);broken['h',-1,0]=list(edges['h',-1,0]);a0,b0=broken['h',-1,0][2];broken['h',-1,0][2]=(a0,b0+.01)
 controls={'mismatch':reject(lambda:assemble(tree,broken,patches,cs),'seam_sample_mismatch')}
 bad=list(cs);c=bad[2];bad[2]=(c[0],[q[::-1] for q in c[1]],*c[2:])
 controls['winding']=reject(lambda:assemble(tree,edges,patches,bad),'assembly_topology')
 assert before==l.digest([[str(q),v] for q,v in edges.items()]+[x[1:] for x in patches])
 out=R/(name+'_merged.obj');out.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(q) for q in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
 return {'topology':a,'methods':[c[3] for c in cs],'guide_errors':errs,'center_valence':4,'internal_shared_edges':32,'exact':ex,'controls':controls,'input_unchanged':True}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name in ('straight','curved'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48Q_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
