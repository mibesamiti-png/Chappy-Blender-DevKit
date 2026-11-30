"""R47R: frozen even/odd quad-priority patch versus identical-vertex triangles."""
import pathlib,sys,hashlib,json,traceback
R=pathlib.Path(__file__).resolve().parent
CASES={'saddle':(1.,0.,.18,.06),'sheared':(.85,.22,-.15,.08),'arched':(1.15,-.18,.12,.18)}
P=[(0,0),(1,0),(2,0),(3,0),(3,1.25),(3,2),(0,2),(0,1.25),(1,.5),(2,.5)]
EVEN=[[0,1,8,7],[1,2,9,8],[2,3,4,9],[7,8,9,4],[7,4,5,6]]
ODD=[[0,2,9,8],[0,8,7],[2,3,4,9],[7,8,9,4],[7,4,5,6]]
EXPECTED={
"saddle_even_tri_same_vertices":"e01ef87d1a5eeba4c1ab28563cd37a0486da898798c7a574406d8a699a0efbda",
"saddle_even_quad_priority":"5529201379cc7ac03b6c40115a503c8c01a252f28a240b1f533823d46d3cf5e3",
"saddle_odd_tri_same_vertices":"3b9ecaec4c1baf733947a097fd1a12d3ef967ee83293a5e635e7a7059f9e71a0",
"saddle_odd_quad_priority":"8e4a319c6e7ba38a1bc1a2c33a6b01866c5c135b65799eec96b4fa6f5265da9e",
"sheared_even_tri_same_vertices":"739d55b3067036ed45543590d1df07fd21d47dec27765447cb24922c7719cb36",
"sheared_even_quad_priority":"5271605e4eb94eb1cf2bcfe4438fd520e3adea7c49dae2afb9b85a54ed3d88ec",
"sheared_odd_tri_same_vertices":"5f2e1d68a99f4077fdf5b72b7202f95fb0de3616f81a335e929e3319b242f2c2",
"sheared_odd_quad_priority":"bce3b42113301fb27eb582e5b860cefe1c4fe71d6d4d201d6f948d9ecc313035",
"arched_even_tri_same_vertices":"e20f348e8d3bffbc37fcddaeb49bed87b7b46895925da0387ada35a136d52b54",
"arched_even_quad_priority":"6210be57d5a37698c19c8dd19b28e7da5b84dd8563f1629a7fe55299dc407157",
"arched_odd_tri_same_vertices":"4113cdc52b697a67c4e1a4805a4e94c6fe7c54a3367addc3f32fbb49d541bf93",
"arched_odd_quad_priority":"35762620e2a7c72eefe62baed0121a25f576f270d338034615757448aa7c0119"}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
 import numpy as np
 for name,(sy,sh,a,b) in CASES.items():
  for parity,base in [('even',EVEN),('odd',ODD)]:
   ids=sorted({i for f in base for i in f});ix={v:i for i,v in enumerate(ids)}
   uv=np.array([P[i] for i in ids]);x=uv[:,0]+sh*uv[:,1];y=sy*uv[:,1];z=a*x*y+b*(x*x-.3*y*y)+.08*np.sin(2*x+1.5*y)
   q=[[ix[i] for i in f] for f in base]
   for mode in ('tri_same_vertices','quad_priority'):
    faces=q if mode=='quad_priority' else [t for p in q for t in ([p] if len(p)==3 else [p[:3],[p[0],p[2],p[3]]])]
    key=name+'_'+parity+'_'+mode;p=R/(key+'.obj')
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
   s=row['source'];assert s['boundary']==(8 if '_even_' in key else 7)
   assert s['quads']==(0 if key.endswith('tri_same_vertices') else (5 if '_even_' in key else 4))
   row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':
 if '--generate' in sys.argv:generate()
 else:native()
