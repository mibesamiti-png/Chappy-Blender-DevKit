"""Research-only normal transform and explicit-edge depth visibility helpers."""
import numpy as np

def unit(a):
 a=np.asarray(a,dtype=float); lengths=np.linalg.norm(a,axis=-1,keepdims=True)
 if not np.isfinite(a).all() or not np.isfinite(lengths).all() or np.any(lengths<=1e-12):raise ValueError('invalid normal')
 return a/lengths

def transform_normals(v,f,n,L):
 v=np.asarray(v,float);f=np.asarray(f,int);L=np.asarray(L,float)
 if L.shape!=(3,3) or not np.isfinite(L).all() or np.linalg.cond(L)>1e8:raise ValueError('invalid transform')
 world=v@L.T; faces=f.copy()
 if np.linalg.det(L)<0:faces=faces[:,[0,2,1]]
 if n is None:
  acc=np.zeros_like(world);fn=np.cross(world[faces[:,1]]-world[faces[:,0]],world[faces[:,2]]-world[faces[:,0]])
  for j in range(3):np.add.at(acc,faces[:,j],fn)
  return world,faces,unit(acc),'recomputed_missing'
 n=np.asarray(n,float)
 if n.shape!=v.shape:raise ValueError('normal shape mismatch')
 return world,faces,unit(unit(n)@np.linalg.inv(L)),'provided'

def wire_segments(edges,depth,tol=1e-6):
 mask=np.zeros(depth.shape,bool);tested=0
 for a,b in edges:
  a=np.asarray(a,float);b=np.asarray(b,float);delta=b[:2]-a[:2];l2=delta@delta
  if l2<=1e-12:continue
  x0=max(0,int(np.floor(min(a[0],b[0])-.75)));x1=min(depth.shape[1],int(np.ceil(max(a[0],b[0])+.75))+1)
  y0=max(0,int(np.floor(min(a[1],b[1])-.75)));y1=min(depth.shape[0],int(np.ceil(max(a[1],b[1])+.75))+1)
  yy,xx=np.mgrid[y0:y1,x0:x1];p=np.stack([xx+.5,yy+.5],-1);t=np.clip(((p-a[:2])*delta).sum(-1)/l2,0,1)
  close=np.linalg.norm(p-(a[:2]+t[...,None]*delta),axis=-1)<=.51
  z=a[2]+t*(b[2]-a[2]);vis=close&(z>=depth[y0:y1,x0:x1]-tol)
  mask[y0:y1,x0:x1]|=vis;tested+=int(close.sum())
 return mask,tested
