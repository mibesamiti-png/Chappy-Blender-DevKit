"""R47V: reproduce six frozen edge-ring selection fixtures; use prior native gate."""
import math, pathlib, hashlib, sys, json, traceback
R=pathlib.Path(__file__).resolve().parent
CASES={'saddle':(.15,.09,.10),'shear':(-.16,.18,-.08),'arch':(.22,-.15,.12)}
EXPECTED={
'saddle_local':([2,0,0,0,0,2],'ebbb15da1cb943a197069ace72c16e296930c5a5659636f1a6c2eed8c5b72cf1'),
'saddle_global':([0,0,0,0,0,0],'4a3b27d15fbcea878b4fd91b8d0d484dd16101df9b5643e62fa1f0fc4dacc8b0'),
'shear_local':([2,2,0,0,1,0],'3e4df102800507188686509b988cbdabacaabf1e253b3bb994646fcc39a05d28'),
'shear_global':([0,0,0,0,0,0],'511b96940be4ba0108ad5bc0b77c0bf87193a5ec1d7b14bbdc0ff4c582076920'),
'arch_local':([2,0,0,0,0,2],'0c7830cf21c454795a2941a9ced32390710456f2d9348cb94e8365d1f852a787'),
'arch_global':([0,0,0,0,0,2],'76f70e8583861d83c11f897741d59d0a67767e9d32f09b1567fd488059c5ef7a')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
 import numpy as np
 pts=[];ix={};cells=[]
 for q in range(3):
  for r in range(2):
   cell=[]
   for i in range(6):
    t=math.pi*i/3;p=(round(1.5*q+math.cos(t),10),round(math.sqrt(3)*(r+q/2)+math.sin(t),10))
    if p not in ix:ix[p]=len(pts);pts.append(p)
    cell.append(ix[p])
   cells.append(cell)
 x,y=np.array(pts).T
 for key,(choice,h) in EXPECTED.items():
  a,b,c=CASES[key.split('_')[0]]
  X=x+a*np.sin(1.6*y+.3*x);Y=y+b*np.sin(1.3*x-.4*y);Z=c*(x-2)*(y-1.5)+.15*np.sin(x+1.1*y)
  f=[face for cell,k in zip(cells,choice) for face in [[cell[(k+i)%6] for i in range(4)],[cell[(k+i)%6] for i in (3,4,5,0)]]]
  p=R/(key+'.obj')
  p.write_text('o '+key+'\ns 1\n'+''.join('v %.12g %.12g %.12g\n'%tuple(v) for v in np.column_stack([X,Y,Z]))+''.join('f '+' '.join(str(i+1) for i in row)+'\n' for row in f))
  assert sha(p)==h,(key,sha(p),h);print('MATCH',key,h)
def native():
 import bpy
 sys.path.insert(0,str(R.parent/'organic_r47p_native'))
 import native_acceptance as prior
 report={'blender':bpy.app.version_string,'probe_sha256':sha(pathlib.Path(__file__)),'reused_probe_sha256':sha(pathlib.Path(prior.__file__)),'cases':{}}
 for key,(choice,h) in EXPECTED.items():
  p=R/(key+'.obj');row={'sha256':sha(p)};report['cases'][key]=row
  try:
   assert row['sha256']==h;prior.run(p,row)
   s=row['source'];assert s['vertices']==22 and s['quads']==s['faces']==12
   row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':
 if '--generate' in sys.argv:generate()
 else:native()
