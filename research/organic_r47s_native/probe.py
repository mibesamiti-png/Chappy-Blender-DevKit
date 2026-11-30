"""R47S frozen selected candidates, native acceptance reuses R47P gate."""
import pathlib,sys,hashlib,json,traceback
R=pathlib.Path(__file__).resolve().parent
CASES={'saddle7':(7,1.,.05,.24,.08,.17),'sheared9':(9,.76,.26,-.19,.12,-.14),'arch11':(11,1.22,-.16,.13,.28,.22)}
EXPECTED={
'saddle7_fixed':(0,'aaf35a1b3a80275474232361a3c60260ed39380ef040c2255c2c0a681f68271a'),
'saddle7_geometry':(6,'677103feee8acf62c663c900dfb18c4681baf4d63c96810db60ed15ef8942304'),
'saddle7_protected_b':(2,'ad24b2585053fa9878401d79b0c57edae5e1a717fda045fabfd14b23159167d9'),
'sheared9_fixed':(0,'ae19c05be2dbc72308db0f995d3ea48642473cad7b43a3cb880ce79efd445bfd'),
'sheared9_geometry':(2,'b73a2c2fe6de38dcc4f68686bdef942d94d831feadb8cb9938bef774651a082f'),
'sheared9_protected':(7,'aad6391f18df31ea5289d0ffe7cf23300cb22408851fc74b2d0280cb21aa54c8'),
'arch11_fixed':(0,'f65bd1264254c3fc38fa0efafb0aba8b7d5e5952f1cde36833973b91de1c28e4'),
'arch11_protected':(9,'0840a426cb0bd03cb8f989c0fb1b55904b57149d46fe9959f55b54df1d98feeb')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
 import numpy as np
 for key,(j,h) in EXPECTED.items():
  n,sy,sh,a,b,shift=CASES[key.split('_')[0]]
  k=np.arange(n);t=2*np.pi*k/n+.12*np.sin(2*np.pi*k/n*2+.3)
  uv=np.vstack((np.column_stack((np.cos(t),np.sin(t))),[shift,-.06]))
  x=uv[:,0]+sh*uv[:,1];y=sy*uv[:,1];z=a*x*y+b*(x*x-.3*y*y)+.08*np.sin(2*x+1.5*y)
  faces=[[n,j,(j+1)%n]]+[[n,(j+i)%n,(j+i+1)%n,(j+i+2)%n] for i in range(1,n,2)]
  p=R/(key+'.obj')
  with p.open('w',newline='\n') as f:
   f.write('o '+key+'\ns 1\n');f.writelines('v %.12g %.12g %.12g\n'%tuple(v) for v in np.column_stack((x,y,z)));f.writelines('f '+' '.join(str(i+1) for i in row)+'\n' for row in faces)
  assert sha(p)==h,(key,sha(p),h);print('MATCH',key,sha(p))
def native():
 import bpy
 sys.path.insert(0,str(R.parent/'organic_r47p_native'))
 import native_acceptance as prior
 report={'blender':bpy.app.version_string,'probe_sha256':sha(pathlib.Path(__file__)),'reused_probe_sha256':sha(pathlib.Path(prior.__file__)),'cases':{}}
 for key,(j,h) in EXPECTED.items():
  p=R/(key+'.obj');row={'sha256':sha(p)};report['cases'][key]=row
  try:
   assert row['sha256']==h
   prior.run(p,row)
   n=CASES[key.split('_')[0]][0];s=row['source'];assert s['boundary']==n and s['quads']==(n-1)//2 and s['faces']==s['quads']+1
   row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':
 if '--generate' in sys.argv:generate()
 else:native()
