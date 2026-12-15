"""Independent analytic thickness fixtures."""
import pathlib,sys,types,json
import numpy as np
pkg=types.ModuleType("chappy_intersection_checker")
pkg.__path__=[str(pathlib.Path(__file__).resolve().parent)]
sys.modules[pkg.__name__]=pkg
from chappy_intersection_checker.mold_thickness import inspect_thickness

def block(dims):
    x,y,z=dims
    v=np.array([(0,0,0),(x,0,0),(x,y,0),(0,y,0),(0,0,z),(x,0,z),(x,y,z),(0,y,z)],dtype=float)
    f=np.array([(a,b,c) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
                for a,b,c in ((q[0],q[1],q[2]),(q[0],q[2],q[3]))],dtype=int)
    return v,f

def u_solid():
    # U cross-section extruded in Y. Two separated material intervals on
    # horizontal rays above floor. Each side wall is 0.25 units thick.
    poly=[(0,0),(2,0),(2,2),(1.75,2),(1.75,.25),(.25,.25),(.25,2),(0,2)]
    # In X/Z plane, polygon CCW. Y=0 face outward -Y.
    v=np.array([(x,y,z) for y in (0.,3.) for x,z in poly],dtype=float)
    # Independent triangulation of floor and side pillars, no overlaps.
    cap=[(0,1,4),(0,4,5),(0,5,7),(7,5,6),(1,2,3),(1,3,4)]
    f=list(cap)+[(a+8,c+8,b+8) for a,b,c in cap]
    for j in range(8):
        k=(j+1)%8
        f.extend(((j,j+8,k+8),(j,k+8,k)))
    return v,np.array(f,dtype=int)

def main():
    cases=0
    for axis in range(3):
        dims=[2.,3.,4.];dims[axis]=.25
        for scale in (.125,1.,16.):
            v,f=block(np.array(dims)*scale)
            for offset in (0.,8.):
                q=inspect_thickness(v+offset,f,.5*scale)
                assert q["status"]=="sampled" and q["checked"]==12 and q["ambiguous"]==0,q
                assert q["minimum_sample"]==.25*scale and len(q["hits"])==4,q
                assert all(h["axis"]=="XYZ"[axis] and h["thickness"]==.25*scale for h in q["hits"]),q
                eq=inspect_thickness(v+offset,f,.25*scale)
                assert not eq["hits"] and eq["minimum_sample"]==.25*scale,eq
                cases+=2
    v,f=u_solid()
    q=inspect_thickness(v,f,.5)
    assert q["status"]=="sampled" and q["minimum_sample"]==.25 and q["hits"],q
    assert all(h["thickness"]==.25 for h in q["hits"]),q
    for vv,ff,opts in ((v,f[:-1],{}),(v,f[:,::-1],{}),(v,f,{"seconds":0}),(v,f,{"pair_budget":0})):
        assert inspect_thickness(vv,ff,.5,**opts)["status"]=="unknown"
    print("CIC_THICKNESS_ACCEPTANCE "+json.dumps(dict(box_cases=cases,u_faces=len(f),
        u_checked=q["checked"],u_ambiguous=q["ambiguous"],u_thin=len(q["hits"]),guards=4)))
if __name__=="__main__":main()
