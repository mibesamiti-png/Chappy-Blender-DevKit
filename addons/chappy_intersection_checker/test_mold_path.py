"""Continuous path tests: analytical box intervals and sloped fixtures."""
import pathlib,sys,types,json
import numpy as np
pkg=types.ModuleType("chappy_intersection_checker")
pkg.__path__=[str(pathlib.Path(__file__).resolve().parent)]
sys.modules[pkg.__name__]=pkg
from chappy_intersection_checker.mold_path import inspect_path
from test_mold import rings

def box(lo,hi):
    x,y,z=lo;X,Y,Z=hi
    v=np.array([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],float)
    f=np.array([(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)])
    return v,f

def main():
    v,f=box((0,0,0),(1,1,1))
    cases=[
        ("initial_touch",(0,0,-1),(1,1,0),"LOWER","clear_path"),
        ("gap_below",(0,0,-3),(1,1,-2),"LOWER","clear_path"),
        ("initial_penetration",(0,0,-.5),(1,1,.5),"LOWER","blocked"),
        ("future_penetration",(0,0,3),(1,1,4),"LOWER","blocked"),
        ("fully_contained",(.2,.2,.2),(.8,.8,.8),"LOWER","blocked"),
        ("edge_sliding",(1,0,3),(2,1,4),"LOWER","clear_path"),
        ("point_sliding",(1,1,3),(2,2,4),"LOWER","clear_path"),
        ("transverse_gap",(1.1,0,3),(2,1,4),"LOWER","clear_path"),
        ("upper_touch",(0,0,1),(1,1,2),"UPPER","clear_path"),
        ("upper_future",(0,0,-4),(1,1,-3),"UPPER","blocked"),
        ("upper_overlap",(0,0,.5),(1,1,2),"UPPER","blocked"),
        ("identical",(0,0,0),(1,1,1),"LOWER","blocked"),
    ]
    count=0
    for name,lo,hi,side,expect in cases:
        w,g=box(lo,hi)
        for axis,perm in (("Z",[0,1,2]),("X",[2,0,1]),("Y",[1,2,0])):
            for scale in (1e-6,1.,1e6):
                q=inspect_path(v[:,perm]*scale,f,w[:,perm]*scale,g,axis,side)
                assert q["status"]==expect,(name,axis,scale,q)
                count+=1
    # Sloped faces: height bounds overlap but shared affine surface touches
    # exactly. Shear both solid boxes by same function x + 2y.
    w,g=box((0,0,-1),(1,1,0))
    v[:,2]+=v[:,0]+2*v[:,1];w[:,2]+=w[:,0]+2*w[:,1]
    q=inspect_path(v,f,w,g)
    assert q["status"]=="clear_path",q
    w[:,2]+=.125
    q=inspect_path(v,f,w,g)
    assert q["status"]=="blocked" and abs(q["axial_overlap_bound"]-.125)<1e-12,q
    # Projection overlap of AABBs alone is insufficient: two wedge
    # projections sharing only the diagonal are safe.
    def prism(points,z):
        vv=np.array([(x,y,z+k) for k in (0,1) for x,y in points],float)
        ff=[(0,2,1),(3,4,5)]
        for i in range(3):
            j=(i+1)%3;ff.extend(((i,j,j+3),(i,j+3,i+3)))
        return vv,np.array(ff)
    v,f=prism([(0,0),(1,0),(0,1)],0)
    w,g=prism([(1,1),(0,1),(1,0)],2)
    assert inspect_path(v,f,w,g)["status"]=="clear_path"
    w[:,:2]-=.125
    assert inspect_path(v,f,w,g)["status"]=="blocked"
    v,f=box((0,0,0),(1,1,1));w,g=box((0,0,2),(1,1,3))
    q=inspect_path(v,f,w,g[:-1])
    assert q["status"]=="unknown" and q["reason"].startswith("mold_"),q
    q=inspect_path(v,f,w,g,seconds=0)
    assert q["status"]=="unknown",q
    q=inspect_path(v,f,w,g,pair_budget=0)
    assert q["status"]=="unknown",q
    print("CIC_PATH_ACCEPTANCE "+json.dumps({"analytic":count,"sloped":2,"projected_wedges":2,"guards":3}))
if __name__=="__main__":main()
