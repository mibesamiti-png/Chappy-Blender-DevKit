"""R48I: independent exact arithmetic audit of archived R48H outputs.
No rerun of R48H generation; exact on reimported represented coordinates only.
"""
import bpy,sys,pathlib,json,hashlib,time,traceback,collections
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r47p_native'))
import native_acceptance as native
sys.path.insert(0,str(R.parent/'geometry_lab'))
from cbdk_geometry.exact import classify_pair
INPUT=R/'archived'
NAMES=[f'{name}_{mode}_{a}_{b}.obj' for name in ('asymmetric','double_bulge') for mode in ('uniform','regional','quadriflow') for a,b in ((0,0),(-50,40))]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def controls():
 a=((0,0,0),(2,0,0),(0,2,0))
 cases=[
 ('disjoint',((3,0,0),(4,0,0),(3,1,0)),(3,4,5),'disjoint'),
 ('cross',((.5,.5,-1),(.5,.5,1),(1,.5,0)),(3,4,5),'intersection'),
 ('shared_edge',((0,0,0),(2,0,0),(0,-2,0)),(0,1,3),'shared_boundary'),
 ('incident_overlap',((0,0,0),(1,0,0),(0,1,0)),(0,3,4),'intersection'),
 ('duplicate',a,(0,1,2),'duplicate'),
 ('shared_vertex',((0,0,0),(-1,0,1),(0,-1,1)),(0,3,4),'shared_boundary')]
 out={}
 for name,b,ids,expected in cases:
  got=classify_pair(a,b,(0,1,2),ids);assert got==expected,(name,got,expected);out[name]=got
 return out
def audit_file(p):
 v,f=native.read_obj(p);m=bpy.data.meshes.new(p.stem);m.from_pydata(v,[],f);m.update()
 try:
  assert not m.validate();v,f=native.snapshot(m);a=native.audit(v,f);assert a['euler']==2 and a['components']==1 and a['boundary']==a['invalid_links']==a['nonmanifold']==0 and a['winding']
  m.calc_loop_triangles();tri=[tuple(t.vertices) for t in m.loop_triangles];assert all(t.area>1e-12 for t in m.loop_triangles)
  tess=native.audit(v,tri);assert all(tess[k]==a[k] for k in ('boundary','euler','components','invalid_links','nonmanifold','winding'))
  xyz=[tuple(v[i] for i in t) for t in tri]
  lo=[tuple(min(p[k] for p in t) for k in range(3)) for t in xyz];hi=[tuple(max(p[k] for p in t) for k in range(3)) for t in xyz]
  order=sorted(range(len(tri)),key=lambda i:(lo[i][0],i))
  counts=collections.Counter();hits=[];scan=0;start=time.monotonic()
  for pos,i in enumerate(order):
   for j in order[pos+1:]:
    if hi[i][0]<lo[j][0]:break
    scan+=1
    if scan>300000 or time.monotonic()-start>90:
     return {'status':'BUDGET_EXCEEDED','sha256':sha(p),'scan':scan,'partial_counts':dict(counts)}
    if any(hi[i][k]<lo[j][k] or hi[j][k]<lo[i][k] for k in (1,2)):continue
    incident=bool(set(tri[i])&set(tri[j]))
    result=classify_pair(xyz[i],xyz[j],tri[i],tri[j],prefilter=False)
    counts[('incident_' if incident else 'nonincident_')+result]+=1
    if result in ('intersection','duplicate'):hits.append((i,j,result,incident))
  return {'status':'COMPLETE','sha256':sha(p),'vertices':len(v),'triangles':len(tri),'scan':scan,'counts':dict(counts),'hit_count':len(hits),'first_hits':hits[:20],'seconds':time.monotonic()-start}
 finally:bpy.data.meshes.remove(m)
def main():
 files={p.name:p for p in INPUT.rglob('*.obj')};assert set(files)==set(NAMES),(sorted(files),NAMES)
 report={'blender':bpy.app.version_string,'source_run':46450147202,'classifier_sha256':sha(R.parent/'geometry_lab'/'cbdk_geometry'/'exact.py'),'controls':controls(),'models':{}}
 for name in NAMES:
  try:report['models'][name]=audit_file(files[name])
  except Exception:report['models'][name]={'status':'ERROR','error':traceback.format_exc()}
  print('R48I_ROW',name,json.dumps(report['models'][name]),flush=True)
 report['complete']=all(a['status']=='COMPLETE' for a in report['models'].values())
 report['clean']=report['complete'] and all(a['hit_count']==0 for a in report['models'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R48I_SUMMARY',json.dumps({'complete':report['complete'],'clean':report['clean'],'models':len(report['models'])}),flush=True);assert report['complete']
if __name__=='__main__':main()
