"""R47Q: fixed synthetic inputs, native probe reuses R47P acceptance unchanged."""
import pathlib, sys, hashlib, json, traceback
R=pathlib.Path(__file__).resolve().parent
CASES={'saddle':(1.,0.,.42,.14),'sheared':(.85,.27,-.35,.18),'arched':(1.15,-.20,.28,.35)}
BASE=[[0,1,10,9],[1,2,11,10],[2,3,12,11],[3,4,13,12],[4,5,14,13],[5,6,15,14],[6,7,16,15],[7,8,17,16],[21,20,13],[10,18,9],[11,20,18],[10,11,18],[15,19,21],[14,21,13],[14,15,21],[20,12,13],[11,12,20],[19,16,17],[16,19,15],[20,21,22],[21,23,22],[22,23,25,24]]
GRADE=[[0,1,10,9],[1,2,11,10],[2,3,12,11],[3,4,13,12],[4,5,14,13],[5,6,15,14],[6,7,16,15],[7,8,17,16],[9,10,18],[10,19,18],[10,11,19],[11,12,19],[12,20,19],[12,13,20],[13,14,20],[14,21,20],[14,15,21],[15,16,21],[16,22,21],[16,17,22],[18,19,23],[19,24,23],[19,20,24],[20,21,24],[21,25,24],[21,22,25],[23,24,26],[24,27,26],[24,25,27],[26,27,29,28]]
EXPECTED={'saddle_boundary_only':'109011f8d3c362241d86feba2ef362d164fcbf248ef774cb36f67fdab4a9068d','saddle_graded':'f98f846beed31f9d296b4e1048a2d86d0105406d99d62d6d55166ede7a851c97','sheared_boundary_only':'cf46b697bae2450260dd2b85983b4a4e9000c3f5f0fea0327245a82617cc7a34','sheared_graded':'a9919674b73f1687d041b546f59e7d10e50ade1b32ae16f4cc61aa6360990b6e','arched_boundary_only':'23f4054f727bbd8cb470c2228c670f8cc8954bb8765b861794bf0e50bacd9e3e','arched_graded':'3081f869ba70d4347d421b6a86a5db93f8e4b2e8d3a6cfa610bdeef2d5162ebc'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
 import numpy as np
 for name,(sy,sh,a,b) in CASES.items():
  for mode,faces in [('boundary_only',BASE),('graded',GRADE)]:
   points=[(i/n,y) for y,n in [(-.125,8),(0.,8),(.125,4),(.375,2),(.875,1),(1.25,1)] for i in range(n+1) if not(mode=='boundary_only' and y in (.125,.375) and i not in (0,n))]
   uv=np.array(points);x=uv[:,0]+sh*uv[:,1];y=sy*uv[:,1];z=a*x*y+b*(x*x-.3*y*y)+.08*np.sin(2*x+1.5*y)
   key=name+'_'+mode;p=R/(key+'.obj')
   with p.open('w',newline='\n') as f:
    f.write('o '+key+'\ns 1\n');f.writelines('v %.12g %.12g %.12g\n'%tuple(v) for v in np.column_stack((x,y,z)));f.writelines('f '+' '.join(str(i+1) for i in row)+'\n' for row in faces)
   assert sha(p)==EXPECTED[key],(key,sha(p));print('MATCH',key,sha(p))
def native():
 import bpy
 sys.path.insert(0,str(R.parent/'organic_r47p_native'))
 import native_acceptance as prior
 report={'blender':bpy.app.version_string,'probe_sha256':sha(pathlib.Path(__file__)),'reused_probe_sha256':sha(pathlib.Path(prior.__file__)),'cases':{}}
 for key,h in EXPECTED.items():
  p=R/(key+'.obj');row={'sha256':sha(p)};report['cases'][key]=row
  try:
   assert row['sha256']==h
   prior.run(p,row)
   row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':
 if '--generate' in sys.argv:generate()
 else:native()
