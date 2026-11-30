"""R47W frozen larger graph-search outputs: native acceptance via prior gate."""
import math,pathlib,hashlib,sys,json,traceback
R=pathlib.Path(__file__).resolve().parent
CASES={'saddle':(4,4,.13,-.10,.07),'shear':(6,5,-.15,.14,.09),'arch':(8,6,.10,.12,-.07)}
EXPECTED={
'large_saddle_local':([2,1,0,2,0,0,0,1,0,0,2,0,0,2,0,2],'0f3b0b88ee725b6f082d55173053ab07c0f378bf25bed8fe9fde70030614d7e4'),
'large_saddle_graph':([2,1,1,2,0,0,0,0,0,2,1,0,0,0,0,2],'97a0edca57ca6c99bda36fbedcb397b2806a8ef612ff0955b5fe84a1965f29ff'),
'large_shear_local':([2,2,0,0,1,2,2,0,0,2,2,1,0,2,2,0,1,1,1,1,0,0,2,1,1,0,2,2,2,2],'771cfb6858bba265ff3daa676cfa9fe8476a7836cd36f44b67163232fa352439'),
'large_shear_graph':([2,1,1,1,1,0,2,0,0,2,2,2,1,2,2,0,1,1,1,1,0,0,2,1,0,0,2,2,2,2],'bca96c289d43329b438734c91a5077e51a73e14e3562027afc81609ec971b23a'),
'large_arch_local':([2,0,0,0,0,1,0,0,2,0,1,1,1,0,0,1,2,2,1,0,1,1,2,1,2,0,1,2,1,1,2,2,2,2,1,2,1,2,2,2,2,2,0,2,0,2,2,2],'397de0c760e8d5eb50a3accf7920e2f0b8953b67c11158c8a88a5516c34ff830'),
'large_arch_graph':([2,2,0,1,0,1,0,0,2,0,1,1,0,0,0,1,1,2,0,0,1,0,2,0,2,0,1,2,1,0,2,2,2,1,1,2,1,2,2,0,2,0,0,1,0,2,1,2],'d5f727e6e907823eff293c208227199fe502039351a906fedd14a5c4478f8e45')}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def generate():
 import numpy as np
 for key,(choice,h) in EXPECTED.items():
  nx,ny,a,b,c=CASES[key.split('_')[1]]
  pts=[];ix={};cells=[]
  for q in range(nx):
   for r in range(ny):
    cell=[]
    for i in range(6):
     t=math.pi*i/3;p=(round(1.5*q+math.cos(t),10),round(math.sqrt(3)*(r+q/2)+math.sin(t),10))
     if p not in ix:ix[p]=len(pts);pts.append(p)
     cell.append(ix[p])
    cells.append(cell)
  x,y=np.array(pts).T;X=x+a*np.sin(1.3*y+.2*x);Y=y+b*np.sin(1.1*x-.35*y)
  Z=c*(X-nx*.75)*(Y-ny*.8)+.12*np.sin(.8*X+1.1*Y)+.035*np.cos(1.4*X-.6*Y)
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
   s=row['source'];assert s['quads']==s['faces']==2*len(choice)
   row['status']='PASS'
  except Exception:row['status']='FAIL';row['error']=traceback.format_exc()
 report['status']='PASS' if all(r['status']=='PASS' for r in report['cases'].values()) else 'FAIL'
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2));assert report['status']=='PASS'
if __name__=='__main__':
 if '--generate' in sys.argv:generate()
 else:native()
