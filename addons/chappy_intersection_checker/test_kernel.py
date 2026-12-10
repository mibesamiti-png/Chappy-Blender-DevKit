"""Independent expectations, CGAL cross-object oracle, timed regression."""
import importlib.util
import json
import pathlib
import statistics
import sys
import time
import numpy as np
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("kernel",P/"kernel.py")
k=importlib.util.module_from_spec(spec); spec.loader.exec_module(k)

def check(v,f,owners,expected,**kwargs):
    r=k.scan(v,f,owners,**kwargs)
    assert r["status"]=="complete",r
    assert set(r["hits"])==set(expected),r
    return r

def main():
    a=[[0,0,0],[1,0,0],[0,1,0]]
    cases=[
        ("cross",a+[[.2,.2,-1],[.2,.2,1],[.8,.1,0]],[[0,1,2],[3,4,5]],True),
        ("touch",a+[[1,0,0],[2,0,0],[1,1,0]],[[0,1,2],[3,4,5]],True),
        ("coplanar",a+[[.1,.1,0],[.8,.1,0],[.1,.8,0]],[[0,1,2],[3,4,5]],True),
        ("gap",a+[[0,0,1e-10],[1,0,1e-10],[0,1,1e-10]],[[0,1,2],[3,4,5]],False),
        ("aabb_only",a+[[.8,.8,0],[1,.8,0],[.8,1,0]],[[0,1,2],[3,4,5]],False),
        ("edge",a+[[0,-1,0]],[[0,1,2],[1,0,3]],False),
        ("edge_fold",a+[[.5,1e-10,0]],[[0,1,2],[1,0,3]],True),
        ("vertex",a+[[0,0,1],[-1,0,1]],[[0,1,2],[0,3,4]],False),
        ("vertex_cross",a+[[1e-10,1e-10,-1],[1e-10,1e-10,1]],[[0,1,2],[0,3,4]],True),
        ("duplicate",a,[[0,1,2],[2,1,0]],True),
    ]
    count=0
    from CGAL.CGAL_Kernel import Point_3, Triangle_3, do_intersect
    def oracle(a,b):
        return bool(do_intersect(Triangle_3(*(Point_3(*map(float,p)) for p in a)),
                                 Triangle_3(*(Point_3(*map(float,p)) for p in b))))
    oracle_count=0
    for name,v,f,hit in cases:
        for scale in (1e-6,1.,1e6):
            for reverse in (False,True):
                vv=np.asarray(v)*scale
                ff=np.asarray(f)[:,::-1] if reverse else np.asarray(f)
                expected=[(0,1)] if hit else []
                check(vv,ff,[0,0],expected)
                count+=1
                if not set(f[0])&set(f[1]):
                    check(vv,ff,[0,1],expected,self_check=False)
                    assert oracle(vv[ff[0]],vv[ff[1]])==hit,(name,scale)
                    oracle_count+=1
    rng=np.random.default_rng(314159)
    for n in range(150):
        v=rng.uniform(-1,1,(6,3))
        f=[[0,1,2],[3,4,5]]
        expected=[(0,1)] if oracle(v[:3],v[3:]) else []
        check(v,f,[0,1],expected,self_check=False)
        oracle_count+=1
    v,f=cases[0][1:3]
    check(v,f,[0,1],[],cross_check=False)
    check(v,f,[0,0],[],self_check=False)
    r=check(v,f,[0,1],[],excluded=lambda i,j:True); assert r["excluded"]==1
    r=k.scan([[0,0,0],[1,0,0],[2,0,0]],[[0,1,2]],[0])
    assert r["status"]=="incomplete" and r["invalid"]==[0],r
    r=k.scan(v,f,[0,1],pair_budget=0); assert r["status"]=="incomplete",r
    r=k.scan(v,f,[0,1],seconds=0); assert r["status"]=="incomplete",r
    # Performance: same output, same geometry, end-to-end median vs frozen R2.
    from types import SimpleNamespace
    benchmarks=[]
    for side in (5,10,16):
        v=np.array([[x,y,0.] for y in range(side+1) for x in range(side+1)])
        f=[]
        for y in range(side):
            for x in range(side):
                a=y*(side+1)+x; b=a+1; c=a+side+1; d=c+1
                f.extend(((a,b,d),(a,d,c)))
        f=np.array(f)
        mesh=SimpleNamespace(vertices=v,faces=f)
        old=[]; new=[]
        for _ in range(3):
            t=time.perf_counter(); rr=k.detect_exact(mesh,pair_budget=2000000,seconds=120); old.append(time.perf_counter()-t)
            t=time.perf_counter(); rn=check(v,f,[0]*len(f),[],seconds=120); new.append(time.perf_counter()-t)
            assert rr["status"]=="measured" and not rr["pairs"]
        benchmarks.append(dict(triangles=len(f),r2_seconds=statistics.median(old),new_seconds=statistics.median(new),
                               candidates=rn["candidates"],scanned=rn["scanned"]))
    # Larger synthetic mesh: no oracle timing or claim of real character speed.
    side=30; v=np.array([[x,y,0.] for y in range(side+1) for x in range(side+1)])
    f=[]
    for y in range(side):
        for x in range(side):
            a=y*(side+1)+x; b=a+1; c=a+side+1; d=c+1
            f.extend(((a,b,d),(a,d,c)))
    r=check(v,f,[0]*len(f),[],seconds=120,pair_budget=10000000)
    print(json.dumps(dict(analytic=count,cgal=oracle_count,benchmark=benchmarks,large_grid=r),indent=2))
if __name__=="__main__": main()
