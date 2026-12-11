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
    return dict(analytic=count,cgal=oracle_count,benchmark=benchmarks,large_grid=r)

def compare(v,f,owners,**kwargs):
    old=k.scan_v01(v,f,owners,seconds=120,pair_budget=100000000,**kwargs)
    new=k.scan(v,f,owners,seconds=120,pair_budget=100000000,**kwargs)
    assert old["status"]==new["status"]=="complete",(old,new)
    assert sorted(old["hits"])==sorted(new["hits"]),(old,new)
    return old,new

def grid(side):
    v=np.array([[x,y,0.] for y in range(side+1) for x in range(side+1)])
    f=[]
    for y in range(side):
        for x in range(side):
            a=y*(side+1)+x; b=a+1; c=a+side+1; d=c+1
            f.extend(((a,b,d),(a,d,c)))
    return v,np.asarray(f)

def tube(n,m,bend):
    # Bent closed torus: smooth deformation with continuous shared topology.
    v=[]
    for i in range(n):
        u=2*np.pi*i/n
        for j in range(m):
            q=2*np.pi*j/m
            rr=3+np.cos(q)
            v.append([rr*np.cos(u),rr*np.sin(u),np.sin(q)+bend*np.sin(2*u)])
    f=[]
    for i in range(n):
        for j in range(m):
            a=i*m+j; b=((i+1)%n)*m+j
            c=i*m+(j+1)%m; d=((i+1)%n)*m+(j+1)%m
            f.extend(((a,b,d),(a,d,c)))
    return np.asarray(v),np.asarray(f)

def regression_v02():
    rng=np.random.default_rng(617241)
    # Frozen random dyadic coordinates, including shared-vertex and edge
    # cases, arbitrary orientations, coplanar overlaps and exact duplicates.
    trials=0
    for kind in (0,1,2,3):
        for flat in (False,True):
            for _ in range(100):
                v=rng.integers(-8,9,(6,3)).astype(float)/8
                if flat: v[:,2]=0
                f=np.array([[0,1,2],list(range(kind))+list(range(3,6-kind))])
                if any(not np.any(np.cross(v[t[1]]-v[t[0]],v[t[2]]-v[t[0]])) for t in f): continue
                v*=float(2.**int(rng.integers(-80,81)))
                compare(v,f,[0,0] if kind else [0,1])
                trials+=1
    # Extremely disparate dyadic denominators, near-zero gap and sliver.
    for tiny in (2.**-100,2.**-500,2.**-1000,2.**-1074):
        v=[[0,0,0],[1,0,0],[0,1,0],[0,0,tiny],[1,0,tiny],[0,1,tiny]]
        check(v,[[0,1,2],[3,4,5]],[0,1],[])
        check([[0,0,0],[1,0,0],[0,1,0],[.5,tiny,0]],[[0,1,2],[1,0,3]],[0,0],[(0,1)])
    # Unlike v0.1, validate all faces before filtering, including exclusions.
    rr=k.scan([[0,0,0],[1,1,1],[2,2,2]],[[0,1,2]],[0],excluded=lambda i,j:True)
    assert rr["status"]=="incomplete" and rr["invalid"]==[0],rr
    # Whole-mesh CGAL on bent connected topology. No reliance on our fallback.
    from CGAL.CGAL_Kernel import Point_3
    from CGAL.CGAL_Polyhedron_3 import Polyhedron_3
    from CGAL.CGAL_Polygon_mesh_processing import polygon_soup_to_polygon_mesh,self_intersections
    def mesh_oracle(v,f):
        poly=Polyhedron_3()
        polygon_soup_to_polygon_mesh([Point_3(*map(float,p)) for p in v],f.tolist(),poly)
        assert poly.is_valid() and poly.size_of_facets()==len(f)
        for i,face in enumerate(poly.facets()): face.set_id(i)
        out=[]; self_intersections(poly,out)
        return sorted(tuple(sorted((int(p.first.id()),int(p.second.id())))) for p in out)
    # Positive whole-mesh oracle: fold an open grid back through itself.
    vv,ff=grid(6)
    vv[:,0]=np.abs(vv[:,0]-3)
    oracle=mesh_oracle(vv,ff)
    assert oracle, "folded fixture must have intersections"
    old,new=compare(vv,ff,[0]*len(ff))
    assert sorted(old["hits"])==sorted(new["hits"])==oracle
    oracle_folded=oracle
    rows=[]
    for name,(v,f) in [("grid_512",grid(16)),("grid_1800",grid(30)),
                       ("torus_768",tube(24,16,0.35)),("torus_2048",tube(32,32,0.7))]:
        if name.startswith("torus"):
            oracle=mesh_oracle(v,f)
        else:
            oracle=[]
        oldtimes=[]; newtimes=[]
        for i in range(3):
            # Rotate ordering across repetitions.
            if i%2:
                new=k.scan(v,f,[0]*len(f),seconds=120,pair_budget=100000000)
                old=k.scan_v01(v,f,[0]*len(f),seconds=120,pair_budget=100000000)
            else:
                old,new=compare(v,f,[0]*len(f))
            assert old["status"]==new["status"]=="complete"
            assert sorted(old["hits"])==sorted(new["hits"])==oracle
            oldtimes.append(old["seconds"]);newtimes.append(new["seconds"])
        rows.append(dict(name=name,triangles=len(f),v01=statistics.median(oldtimes),
                         v02=statistics.median(newtimes),hits=len(oracle),
                         integer_decisions=new["integer_decisions"],rational_fallbacks=new["rational_fallbacks"],scanned=new["scanned"]))
    # Larger workloads: synthetic, one scan; exact oracle on closed torus.
    for name,(v,f) in [("grid_20000",grid(100)),("torus_24576",tube(128,96,0.4))]:
        oracle=mesh_oracle(v,f) if name.startswith("torus") else []
        new=k.scan(v,f,[0]*len(f),seconds=90,pair_budget=100000000)
        assert new["status"]=="complete" and sorted(new["hits"])==oracle,new
        rows.append(dict(name=name,triangles=len(f),v02=new["seconds"],hits=len(oracle),
                         integer_decisions=new["integer_decisions"],rational_fallbacks=new["rational_fallbacks"],scanned=new["scanned"]))
    return dict(v02_differential=trials,v02_extreme=8,v02_folded_hits=len(oracle_folded),v02_benchmarks=rows)

if __name__=="__main__":
    print(json.dumps({**main(),**regression_v02()},indent=2))

