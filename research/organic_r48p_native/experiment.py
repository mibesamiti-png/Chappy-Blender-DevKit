"""R48P: two guided patches with an explicitly shared sampled interface.
Reuse R48O candidate generation and independent exact pair classifier.
Research only: common height-field chart, equal divisions, no user mesh edits.
"""
import bpy, pathlib, sys, json, math, collections, importlib.util, traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path)
 m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
o=load('r48o',R.parent/'organic_r48o_native'/'experiment.py')
exact=load('r48i',R.parent/'organic_r48i_native'/'audit.py')
k=o.k;l=o.l;N=8
def fixture(name):
 # Common seam is a single immutable ordered polyline, shared by both requests.
 seam=[(0,-.8),(.08,-.4),(.12,0),(.06,.4),(0,.8)] if name=='curved' else [(0,y) for y in (-.8,-.4,0,.4,.8)]
 left=[(-.9,-.8),(-.9,-.4),(-.9,0),(-.9,.4),(-.9,.8)]
 right=[(.9,-.8),(.9,-.4),(.9,0),(.9,.4),(.9,.8)]
 def horizontal(a,b):return [tuple(Vector(a).lerp(Vector(b),i/4)) for i in range(5)]
 A=(horizontal(left[0],seam[0]),seam,horizontal(left[-1],seam[-1]),left)
 B=(horizontal(seam[0],right[0]),right,horizontal(seam[-1],right[-1]),seam)
 ga=[left[2],(-.65,.08),(-.42,.15),(-.15,.07),seam[2]]
 gb=[seam[2],(.31,-.07),(.52,-.13),(.73,-.06),right[2]]
 if name=='straight':ga=horizontal(left[2],seam[2]);gb=horizontal(seam[2],right[2])
 return seam,[(A,ga),(B,gb)]
def candidate(tree,sides,g):
 outline=o.Outline(sides,g);o.N=k.N=N
 bound=outline.boundary(tree);guide=[k.project(tree,*o.interpolate(outline.guide,i/96)) for i in range(97)]
 attempts={}
 for mode in ('native_grid_fill','guided_coons'):
  v,f=k.grid_native(tree,bound) if mode=='native_grid_fill' else o.guided_mesh(tree,outline)
  a=l.measure(tree,v,f,bound,guide,N)
  if any(not outline.inside(Vector(p[:2])) for p in v):a['reasons'].append('outside_outline')
  attempts[mode]=a
  if not a['reasons']:return v,f,guide,mode,attempts
 raise ValueError('patch_quality_rejected')
def boundary_ids(v,f,expected):
 owners=collections.Counter(tuple(sorted((i,j))) for q in f for i,j in zip(q,q[1:]+q[:1]))
 border={i for e,count in owners.items() if count==1 for i in e};ids=[]
 for p in expected:
  matches=[i for i in border if k.key(v[i])==k.key(p)]
  if len(matches)!=1:raise ValueError('seam_sample_mismatch')
  ids.append(matches[0])
 if len(set(ids))!=len(ids) or any(owners[tuple(sorted((a,b)))]!=1 for a,b in zip(ids,ids[1:])):raise ValueError('seam_not_boundary_path')
 return ids
def merge(A,B,expected):
 va,fa=A;vb,fb=B
 ia=boundary_ids(va,fa,expected);ib=boundary_ids(vb,fb,expected)
 mapping=dict(zip(ib,ia))
 # No global coordinate welding: only the declared seam may share identities.
 v=list(va)
 for i,p in enumerate(vb):
  if i not in mapping:mapping[i]=len(v);v.append(p)
 f=list(fa)+[tuple(mapping[i] for i in q) for q in fb]
 a=k.audit.audit(v,f)
 if not(a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('merged_topology')
 owners=collections.Counter(tuple(sorted((i,j))) for q in f for i,j in zip(q,q[1:]+q[:1]))
 if not all(owners[tuple(sorted((i,j)))]==2 for i,j in zip(ia,ia[1:])):raise ValueError('seam_incidence')
 if len(v)!=153 or len(f)!=128 or a['quads']!=128 or a['boundary']!=48:raise ValueError('merged_budget')
 return v,f,ia,a,mapping
def exact_check(v,f):
 mesh=k.make_mesh('R48P_audit',v,[],f)
 try:
  mesh.calc_loop_triangles();tri=[tuple(t.vertices) for t in mesh.loop_triangles];xyz=[tuple(tuple(mesh.vertices[i].co) for i in t) for t in tri]
  boxes=[tuple((min(p[d] for p in t),max(p[d] for p in t)) for d in range(3)) for t in xyz]
  counts=collections.Counter();hits=[]
  for i in range(len(tri)):
   for j in range(i+1,len(tri)):
    if any(a[1]<b[0] or b[1]<a[0] for a,b in zip(boxes[i],boxes[j])):continue
    c=exact.classify_pair(xyz[i],xyz[j],tri[i],tri[j],prefilter=False);counts[c]+=1
    if c in ('intersection','duplicate'):hits.append((i,j,c))
  return {'triangles':len(tri),'pair_counts':dict(counts),'hits':hits}
 finally:bpy.data.meshes.remove(mesh)
def reject(fn,reason):
 try:fn()
 except ValueError as e:
  assert str(e)==reason,(str(e),reason);return str(e)
 raise AssertionError('negative accepted')
def run(name):
 seam,requests=fixture(name);before=l.digest([seam,requests]);tree=k.reference()
 expected=[k.project(tree,*o.interpolate(seam,i/N)) for i in range(N+1)]
 A,B=[candidate(tree,*q) for q in requests]
 v,f,ids,a,mapping=merge(A[:2],B[:2],expected)
 # Re-evaluate each original region after shared-ID remap. Verify no guide path
 # is lost, and the sampled source/guide acceptance remains unchanged.
 merged_guides=[]
 for index,c in enumerate((A,B)):
  offset=0 if index==0 else len(A[1])
  faces=f[offset:offset+len(c[1])]
  # Compact the actual merged region without changing its shared coordinates.
  used=sorted({i for q in faces for i in q});remap={i:j for j,i in enumerate(used)}
  rv=[v[i] for i in used];rf=[tuple(remap[i] for i in q) for q in faces]
  outline=o.Outline(*requests[index]);bound=outline.boundary(tree)
  measured=l.measure(tree,rv,rf,bound,c[2],N)
  assert not measured['reasons'],measured
  merged_guides.append(measured['guide_error'])
 audit=exact_check(v,f)
 assert not audit['hits'],audit
 # Negative controls: move one seam sample, reverse second patch winding.
 vb=list(B[0]);ib=boundary_ids(*B[:2],expected);q=list(vb[ib[4]]);q[0]+=.01;vb[ib[4]]=tuple(q)
 controls={'mismatch':reject(lambda:merge(A[:2],(vb,B[1]),expected),'seam_sample_mismatch'),
 'winding':reject(lambda:merge(A[:2],(B[0],[q[::-1] for q in B[1]]),expected),'merged_topology')}
 assert l.digest([seam,requests])==before
 p=R/(name+'_merged.obj');p.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(q) for q in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
 return {'methods':[A[3],B[3]],'attempts':[A[4],B[4]],'topology':a,'shared_vertices':len(ids),'shared_edges':len(ids)-1,'merged_guide_errors':merged_guides,'exact':audit,'controls':controls,'input_unchanged':True}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name in ('straight','curved'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48P_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
