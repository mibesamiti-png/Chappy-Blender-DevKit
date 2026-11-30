"""R47T frozen six unique worst-angle holdout outputs, no private input."""
import pathlib,sys,hashlib,json,traceback
R=pathlib.Path(__file__).resolve().parent
CASES={'bend7':(7,1.05,.12,.11,.35),'bend9':(9,.84,-.19,-.12,1.15),'bend11':(11,1.18,.22,.09,2.1)}
EXPECTED={
'bend7_static':(3,-.95,'1884c357c448fbafdeecbd28a53b97a4507c99dc824043cc9f97732169e103a0'),
'bend7_robust':(0,-.35,'83fc0b1092ceb3df97756b70d59805ca95e6a119a1bca8ee0adfdf92ae236444'),
'bend9_static':(0,-.95,'1832ed3c169932db1b15d2e79693f07908fd588c33d70f588356cfb5da6da772'),
'bend9_robust':(1,-.95,'c0b245c44644a7d868620140bbb8486ce3aefcaa8d63eaac61341e77b7331358'),
'bend11_static':(9,-.95,'4052471890c0153bb2c203c3b63496e43d8e1fd51ede09b68a3d7cf3fb128a9e'),
'bend11_robust':(4,-.35,'55b36aaaccc1642c97abbf19201c31ed1eb8f017ba38d53f09afbf78a7b1bfce')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
 import numpy as np
 for key,(j,p,h) in EXPECTED.items():
  n,sy,sh,shift,axis=CASES[key.split('_')[0]]
  t=2*np.pi*np.arange(n)/n+.085*np.sin(3*2*np.pi*np.arange(n)/n+.4)
  x=np.cos(t);y=sy*np.sin(t);uv=np.vstack((np.column_stack((x+sh*y,y)),[shift,.04]))
  c,s=np.cos(axis),np.sin(axis);u=uv[:,0]*c+uv[:,1]*s;v=-uv[:,0]*s+uv[:,1]*c
  a=u*(1+.27*p)+.16*p*u*u;b=v*(1-.13*p)+.20*p*u*v+.10*p*u*u
  z=.12*u*v+.08*(u*u-v*v)+p*(.55*u*u+.12*u*v)
  vertices=np.column_stack((a*c-b*s,a*s+b*c,z))
  faces=[[n,j,(j+1)%n]]+[[n,(j+i)%n,(j+i+1)%n,(j+i+2)%n] for i in range(1,n,2)]
  path=R/(key+'.obj')
  with path.open('w',newline='\n') as f:
   f.write('o '+key+'\ns 1\n');f.writelines('v %.12g %.12g %.12g\n'%tuple(v) for v in vertices);f.writelines('f '+' '.join(str(i+1) for i in row)+'\n' for row in faces)
  assert sha(path)==h,(key,sha(path),h);print('MATCH',key,h)
def native():
 import bpy
 sys.path.insert(0,str(R.parent/'organic_r47p_native'))
 import native_acceptance as prior
 report={'blender':bpy.app.version_string,'probe_sha256':sha(pathlib.Path(__file__)),'reused_probe_sha256':sha(pathlib.Path(prior.__file__)),'cases':{}}
 for key,(j,p,h) in EXPECTED.items():
  path=R/(key+'.obj');row={'sha256':sha(path),'pose':p};report['cases'][key]=row
  try:
   assert row['sha256']==h;prior.run(path,row)
   n=CASES[key.split('_')[0]][0];s=row['source'];assert s['boundary']==n and s['quads']==(n-1)//2 and s['faces']==s['quads']+1
   row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':
 if '--generate' in sys.argv:generate()
 else:native()
