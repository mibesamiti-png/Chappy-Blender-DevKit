"""R47P fixed synthetic fixture reproduction. No private addon input."""
import hashlib, pathlib
import numpy as np
from scipy.ndimage import distance_transform_edt
R=pathlib.Path(__file__).resolve().parent
A,B,S=12,10,8
x=np.linspace(-2.2,2.2,A+1);y=np.linspace(-1.8,1.8,B+1)
zx=.23*np.cos(1.2*x);zy=.13*np.cos(1.4*y)
def rest(k):
 i,j=k
 return np.array([np.interp(i/S,np.arange(A+1),x),np.interp(j/S,np.arange(B+1),y),np.interp(i/S,np.arange(A+1),zx)+np.interp(j/S,np.arange(B+1),zy)])
def corners(i,j):return [(i*S,j*S),((i+1)*S,j*S),((i+1)*S,(j+1)*S),(i*S,(j+1)*S)]
def chain(a,b):return [(a[0]+(b[0]-a[0])*t//S,a[1]+(b[1]-a[1])*t//S) for t in range(S)]
def edge(a,b):return tuple(sorted((a,b)))
def cross(a,b,c):
 u=np.subtract(b,a);v=np.subtract(c,a);return int(u[0]*v[1]-u[1]*v[0])
def triangulate(poly):
 q=list(poly);out=[]
 while len(q)>3:
  for i,b in enumerate(q):
   a,c=q[i-1],q[(i+1)%len(q)]
   if cross(a,b,c)<=0:continue
   if any(min(cross(a,b,d),cross(b,c,d),cross(c,a,d))>=0 for d in q if d not in (a,b,c)):continue
   out.append([a,b,c]);q.pop(i);break
  else:raise ValueError('no ear')
 assert cross(*q)>0
 return out+[q]
def build(mask,mode):
 selected=set(map(tuple,np.argwhere(mask)))
 edges={edge(a,b) for i,j in selected for a,b in zip(corners(i,j),corners(i,j)[1:]+corners(i,j)[:1])}
 dense=np.repeat(np.repeat(mask,S,0),S,1);sv=np.zeros((A*S+1,B*S+1),bool);uv=sv.copy()
 for di,dj in [(0,0),(1,0),(1,1),(0,1)]:
  sv[di:di+A*S,dj:dj+B*S]|=dense;uv[di:di+A*S,dj:dj+B*S]|=~dense
 d=distance_transform_edt(sv&~uv);q=np.clip(d/(.75*S),0,1);w=q*q*(3-2*q)
 def displacement(k):
  i,j=k;return float(w[i,j]*(.055+.09*np.sin(np.pi*i/S)**2*np.sin(np.pi*j/S)**2*(.7+.6*(j%S)/S)))
 polys=[]
 for i in range(A):
  for j in range(B):
   c=corners(i,j)
   if mode=='uniform' or (i,j) in selected:
    local=[[(a,b),(a+1,b),(a+1,b+1),(a,b+1)] for a in range(i*S,(i+1)*S) for b in range(j*S,(j+1)*S)]
   else:
    p=[]
    for a,b in zip(c,c[1:]+c[:1]):p.extend(chain(a,b) if edge(a,b) in edges and mode!='naive' else [a])
    local=triangulate(p) if mode=='transition_tri' and len(p)>4 else [p]
   polys.extend(local)
 keys=sorted({k for p in polys for k in p});ix={k:i for i,k in enumerate(keys)}
 v=np.array([rest(k) for k in keys]);v[:,2]+=[displacement(k) for k in keys]
 return v,[[ix[k] for k in p] for p in polys]
EXPECTED={
'L_shape_edge_chain':'5fbe08108de19297e83e50c0b889258493257edd35d7be72fff74ce387f6f279',
'L_shape_naive':'3e4155ebd8a467eee70b287242b6c28184d369436800b847dfadeb6778bc69c0',
'L_shape_transition_tri':'665ab9e0d4d055ba3b24e9aecf8fa0eb3f87ae4c40b703b00129d101f606e026',
'L_shape_uniform':'9d1976ce50e599b46f52eb52329990902c4ece7c3027b3aac1da47f27c4b489d',
'rectangle_edge_chain':'d90bd0be2726ff28897bbe2d0b59105d0de95b341800cd6134894e869bc2a803',
'rectangle_naive':'f401e2709d007b403ba9426d3ee8a538aea45f634bdf4faa39969660ebe6f553',
'rectangle_transition_tri':'c238ece29a2e3f6be23bc7f666224275403d7f8860b7f7d160840aaa936a98e8',
'rectangle_uniform':'bfb9cdaf417e74b3b36c8deec54c88de2276a8cafd65dfd0facf73f26c4125b4'}
def main():
 out=R/'fixtures';out.mkdir(exist_ok=True)
 rect=np.zeros((A,B),bool);rect[3:9,2:8]=True;ell=rect.copy();ell[6:9,5:8]=False
 for name,mask in [('rectangle',rect),('L_shape',ell)]:
  for mode in ['uniform','naive','edge_chain','transition_tri']:
   key=name+'_'+mode;v,faces=build(mask,mode)
   p=out/(key+'.obj')
   with p.open('w',newline='\n') as o:
    o.write('o '+key+'\ns 1\n');o.writelines('v %.12g %.12g %.12g\n'%tuple(p) for p in v);o.writelines('f '+' '.join(str(i+1) for i in f)+'\n' for f in faces)
   h=hashlib.sha256(p.read_bytes()).hexdigest()
   if h!=EXPECTED[key]:raise RuntimeError((key,h,EXPECTED[key]))
   print('MATCH',key,h)
if __name__=='__main__':main()
