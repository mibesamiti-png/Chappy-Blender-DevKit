"""R48S: bounded 4-to-8 all-quad transition strip.
Reuse R48R patch selection, R48P seam and exact contact audits.
Triangulate a 2-to-4 coarse strip, then split each triangle into three quads.
No general remesher or production UI.
"""
import bpy, pathlib, sys, math, json, collections, importlib.util, traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48r',R.parent/'organic_r48r_native'/'experiment.py')
r=importlib.util.module_from_spec(spec);sys.modules[spec.name]=r;spec.loader.exec_module(r)
p=r.p;o=r.o;k=r.k;l=r.l
def fixture(curved):
 left=[(-.24,-.8),(-.18 if curved else -.24,0),(-.24,.8)]
 right=[(.24,-.8),(.27 if curved else .24,-.4),(.30 if curved else .24,0),(.27 if curved else .24,.4),(.24,.8)]
 def line(a,b):return [tuple(Vector(a).lerp(Vector(b),i/4)) for i in range(5)]
 outer_l=[(-.9,y) for y in (-.8,-.4,0,.4,.8)]
 outer_r=[(.9,y) for y in (-.8,-.4,0,.4,.8)]
 a=(line(outer_l[0],left[0]),left,line(outer_l[-1],left[-1]),outer_l)
 b=(line(right[0],outer_r[0]),outer_r,line(right[-1],outer_r[-1]),right)
 ga=line(outer_l[2],left[1]);gb=line(right[2],outer_r[2])
 if curved:
  ga[2]=(ga[2][0],.07);gb[2]=(gb[2][0],-.07)
 return left,right,[(None,a,ga),(None,b,gb)]
def samples(tree,side,n):
 return [k.project(tree,*o.interpolate(side,i/n)) for i in range(n+1)]
def transition(tree,left,right,counts=(4,8)):
 if counts!=(4,8):raise ValueError('unsupported_transition')
 if len(left)!=3 or len(right)!=5:raise ValueError('coarse_sample_count')
 xy=list(left)+list(right)
 tri=[]
 for i in range(2):
  a,b=i,i+1;c,d,e=3+2*i,4+2*i,5+2*i
  tri.extend([(a,c,d),(a,d,b),(b,d,e)])
 def area(a,b,c):
  return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 if any(area(*[xy[i] for i in t])<=1e-8 for t in tri):raise ValueError('coarse_fold')
 v=[k.project(tree,*a) for a in xy];f=[];mids={}
 left_expected=samples(tree,left,4);right_expected=samples(tree,right,8)
 fixed={tuple(sorted((i,i+1))):left_expected[2*i+1] for i in range(2)}
 fixed.update({(3+i,4+i):right_expected[2*i+1] for i in range(4)})
 def midpoint(a,b):
  key=tuple(sorted((a,b)))
  if key not in mids:
   mids[key]=len(v)
   pt=fixed[key] if key in fixed else k.project(tree,*((xy[a][j]+xy[b][j])/2 for j in range(2)))
   v.append(pt)
  return mids[key]
 for a,b,c in tri:
  ab,bc,ca=midpoint(a,b),midpoint(b,c),midpoint(c,a);center=len(v)
  v.append(k.project(tree,*((xy[a][j]+xy[b][j]+xy[c][j])/3 for j in range(2))))
  f.extend([(a,ab,center,ca),(b,bc,center,ab),(c,ca,center,bc)])
 a=k.audit.audit(v,f)
 if not(a['vertices']==27 and a['faces']==a['quads']==18 and a['boundary']==16 and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('strip_topology')
 # Every native triangle must be positively oriented in the common chart.
 mesh=k.make_mesh('transition_check',v,[],f)
 try:
  mesh.calc_loop_triangles()
  ar=[area(*[tuple(mesh.vertices[i].co) for i in t.vertices]) for t in mesh.loop_triangles]
  if min(ar)<=1e-9:raise ValueError('strip_fold')
  pts=[Vector(pt) for pt in v]
  for t in mesh.loop_triangles:
   x,y,z=[Vector(v[i]) for i in t.vertices];pts.extend([(x+y)/2,(y+z)/2,(z+x)/2,(x+y+z)/3])
  err=max(tree.find_nearest(pt)[3] for pt in pts)
  if err>.025:raise ValueError('strip_surface_error')
 finally:bpy.data.meshes.remove(mesh)
 return v,f,a,left_expected,right_expected,err,min(ar)
def attach(v,f,c,expected):
 cv,cf=c[:2];a=p.boundary_ids(v,f,expected);b=p.boundary_ids(cv,cf,expected)
 mapping=dict(zip(b,a));v=list(v);f=list(f)
 for i,pt in enumerate(cv):
  if i not in mapping:mapping[i]=len(v);v.append(pt)
 start=len(f);f.extend(tuple(mapping[i] for i in q) for q in cf)
 return v,f,(start,len(cf)),a
def assemble(strip,cs):
 v,f=strip[:2];regions=[];seams=[]
 for c,e in zip(cs,strip[3:5]):
  v,f,reg,ids=attach(v,f,c,e);regions.append(reg);seams.append(ids)
 a=k.audit.audit(v,f)
 if not(a['vertices']==83 and a['faces']==a['quads']==66 and a['boundary']==32 and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('assembly_topology')
 owners=collections.Counter(tuple(sorted((i,j))) for face in f for i,j in zip(face,face[1:]+face[:1]))
 if any(owners[tuple(sorted((i,j)))]!=2 for seam in seams for i,j in zip(seam,seam[1:])):raise ValueError('seam_incidence')
 return v,f,regions,a
def run(name):
 left,right,patches=fixture(name=='curved');tree=k.reference();before=l.digest([left,right,patches])
 strip=transition(tree,left,right);dims=[(4,4),(4,8)]
 cs=[r.candidate(tree,patch,*dim) for patch,dim in zip(patches,dims)]
 v,f,regions,a=assemble(strip,cs);guide_errors=[]
 for patch,dim,c,(off,count) in zip(patches,dims,cs,regions):
  outline=o.Outline(*patch[1:]);faces=f[off:off+count];used=sorted({i for face in faces for i in face});mapping={i:j for j,i in enumerate(used)}
  rv=[v[i] for i in used];rf=[tuple(mapping[i] for i in face) for face in faces]
  m=r.measure(tree,rv,rf,r.boundary(tree,outline,*dim),c[2],*dim,outline)
  assert not m['reasons'],m;guide_errors.append(m['guide_error'])
 ex=p.exact_check(v,f);assert not ex['hits'],ex
 controls={'unsupported':r.q.reject(lambda:transition(tree,left,right,(4,6)),'unsupported_transition')}
 bad=list(cs);c=bad[1];bad[1]=(c[0],[face[::-1] for face in c[1]],*c[2:])
 controls['winding']=r.q.reject(lambda:assemble(strip,bad),'assembly_topology')
 assert before==l.digest([left,right,patches])
 out=R/(name+'_merged.obj');out.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in v)+''.join('f '+' '.join(str(i+1) for i in face)+'\n' for face in f))
 return {'topology':a,'strip':strip[2],'strip_surface_error':strip[5],'strip_min_projected_double_area':strip[6],'seam_edges':[4,8],'methods':[c[3] for c in cs],'guide_errors':guide_errors,'exact':ex,'controls':controls,'input_unchanged':True}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name in ('straight','curved'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48S_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
