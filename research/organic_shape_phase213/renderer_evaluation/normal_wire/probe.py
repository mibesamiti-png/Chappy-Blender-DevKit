"""Local research: reuse legacy raster with exposed depth, not a product implementation."""
import hashlib,json,os,sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
R=Path(__file__).resolve().parent
CORE=Path(os.environ['GL_LEGACY_DIR'])/'fast_renderer.py'
source=CORE.read_text();assert source.count(' return img\n')==1
# Exact legacy source except additional returned depth; separate local module.
(R/'depth_core.py').write_text(source.replace(' return img\n',' return img,depth\n',1))
sys.path.insert(0,str(R));from depth_core import raster

from candidate import unit, transform_normals, wire_segments

# Independently derived geometric normal from transformed triangle tangents.
v=np.array([[0,0,0],[1,0,1],[0,2,1.]],float);f=np.array([[0,1,2]]);n=unit(np.cross(v[1]-v[0],v[2]-v[0]));ns=np.tile(n,(3,1))
Lcases={'identity':np.eye(3),'nonuniform':np.diag([2,.5,3]),'shear':np.array([[1,.2,.3],[0,2,.4],[.1,0,.5]]),'mirror':np.diag([-1,2,.5])}
normal_results={}
for k,L in Lcases.items():
 for kind,src in [('provided',ns),('missing',None)]:
  w,ff,nn,mode=transform_normals(v,f,src,L);oracle=unit(np.cross(w[ff[0,1]]-w[ff[0,0]],w[ff[0,2]]-w[ff[0,0]]));err=float(np.max(np.abs(nn-oracle)))
  normal_results[k+'_'+kind]={'pass':err<1e-12,'max_abs_error':err,'mode':mode,'winding_reversed':bool(np.linalg.det(L)<0)}
# duplicated vertices at sharp seam; distinct normals must remain distinct.
vs=np.vstack([v,v]);fs=np.array([[0,1,2],[3,4,5]]);split=np.vstack([ns,np.tile([0,0,1.],(3,1))]);_,_,sn,_=transform_normals(vs,fs,split,np.eye(3));normal_results['split_seam']={'pass':bool(np.allclose(sn,split) and not np.allclose(sn[0],sn[3]))}
for k,src,L in [('nan',ns*np.nan,np.eye(3)),('zero',ns*0,np.eye(3)),('wrong_count',ns[:2],np.eye(3)),('singular',ns,np.diag([1,1,0])),('ill_conditioned',ns,np.diag([1,1,1e-10]))]:
 try:transform_normals(v,f,src,L);ok=False
 except ValueError:ok=True
 normal_results[k]={'pass':ok,'expected':'reject'}
assert all(x['pass'] for x in normal_results.values())

# Depth buffer is exposed from legacy raster, no reimplemented surface raster.
# Pixel-centre tests for horizontal explicit edge; use depth from same projection.
N=256
uv=np.array([[40,40],[216,40],[216,216],[40,216]],float);tris=np.array([[0,1,2],[0,2,3]],np.int64);norm=np.tile([0.,0.,1.],(4,1));light=np.array([0.,0.,1.]);d=np.full(4,1.)
img,depth=raster(uv,d,norm,tris,light,N,N)
# Independent expected answer: interior of the rectangle lies in front of d<1.
cases={'hidden':[(20,128.5,.5),(236,128.5,.5)],'front':[(20,90.5,1.5),(236,90.5,1.5)],'on_surface':[(20,165.5,1),(236,165.5,1)],'crossing':[(20,190.5,0),(236,190.5,2)]}
wire_results={};all_vis=np.zeros((N,N),bool);all_xray=all_vis.copy()
for name,(a,b) in cases.items():
 actual,_=wire_segments([(a,b)],depth);xray,_=wire_segments([(a,b)],np.full_like(depth,-np.inf));expected=xray.copy()
 # oracle samples exact horizontal pixel centres; no legacy depth read.
 for y,x in zip(*np.where(xray)):
  t=np.clip((x+.5-a[0])/(b[0]-a[0]),0,1);z=a[2]+t*(b[2]-a[2]);expected[y,x]=not (40<=x+.5<216 and 40<=y+.5<216 and z<1-1e-6)
 errors=int(np.count_nonzero(actual!=expected));wire_results[name]={'tested':int(xray.sum()),'visible':int(actual.sum()),'errors':errors};assert errors==0
 all_vis|=actual;all_xray|=xray
for label,mask in [('xray',all_xray),('hidden_line',all_vis)]:
 out=img.copy();out[mask]=[30,55,85];Image.fromarray(out).save(R/(label+'.png'))
canvas=Image.new('RGB',(N*2,N+26),'white');dr=ImageDraw.Draw(canvas)
for j,k in enumerate(['xray','hidden_line']):dr.text((j*N+8,6),k,fill='black');canvas.paste(Image.open(R/(k+'.png')),(j*N,26))
canvas.save(R/'comparison.png')
result={'legacy_core_sha256':hashlib.sha256(CORE.read_bytes()).hexdigest(),'normal':normal_results,'wire':wire_results,'wire_tested_total':sum(x['tested'] for x in wire_results.values()),'limits':'Explicit horizontal segments and flat rectangle only. No slope/boundary/tie-depth robustness, no original quad reconstruction. Provided normal source identification and GLB accessor validity separate. Missing normals use area-weighted fallback, invalid supplied data rejects; no physical shading claim.'}
(R/'report.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
