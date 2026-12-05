import numpy as np
def hull(points):
    pts=sorted(set(map(tuple,points)))
    def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if len(pts)<3:return np.asarray(pts)
    lo=[];hi=[]
    for stack,seq in ((lo,pts),(hi,reversed(pts))):
        for a in seq:
            while len(stack)>=2 and cross(stack[-2],stack[-1],a)<=0:stack.pop()
            stack.append(a)
    return np.asarray(lo[:-1]+hi[:-1])
def margin(poly,p):
    if len(poly)<3:return None
    e=np.roll(poly,-1,axis=0)-poly;w=p-poly
    return float(np.min((e[:,0]*w[:,1]-e[:,1]*w[:,0])/np.linalg.norm(e,axis=1)))
def centroid(a,f):
    tri=np.concatenate((f[:,[0,1,2]],f[:,[0,2,3]]))
    origin=a.mean(axis=0);x,y,z=np.moveaxis(a[tri]-origin,1,0)
    vol=np.einsum('ij,ij->i',x,np.cross(y,z))/6
    total=vol.sum()
    if abs(total)<1e-10:raise ValueError('zero volume')
    return origin+np.sum((x+y+z)*vol[:,None],axis=0)/(4*total),float(total)
