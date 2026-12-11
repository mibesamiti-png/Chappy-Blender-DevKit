"""Ideal rigid straight-pull diagnostic for a planar parting mold.

Not a Boolean-output collision certificate. Assumes a regular closed solid,
rectangular mold blocks surrounding the master, exact complementary cavities,
zero clearance, contact/sliding permitted, and independent outward pulls.
"""
from time import monotonic
import numpy as np
from .kernel import scan,_icross,_isub,_idot

AXES={"X":0,"Y":1,"Z":2}

def inspect_master(vertices,faces,axis="Z",plane=None,mode="TWO",
                   seconds=30,pair_budget=10000000):
    start=monotonic()
    v=np.asarray(vertices,dtype=np.float64).reshape(-1,3)
    raw=np.asarray(faces)
    f=np.asarray(raw,dtype=np.int64).reshape(-1,3)
    def result(status,reason,**extra):
        return dict(status=status,reason=reason,seconds=monotonic()-start,
                    triangles=len(f),lower=[],upper=[],**extra)
    if axis not in AXES or mode not in ("TWO","LOWER","UPPER"):
        raise ValueError("invalid mold settings")
    if (not len(v) or not len(f) or raw.dtype.kind not in "iu" or
        f.min()<0 or f.max()>=len(v) or not np.isfinite(v).all() or
        np.any(np.abs(v)>1e100)):
        return result("unknown","invalid_mesh")
    a=AXES[axis]; used=set(map(int,f.ravel()))
    if len(used)!=len(v): return result("unknown","loose_vertices")
    low=float(v[:,a].min()); high=float(v[:,a].max())
    if plane is None:
        plane=(low+high)/2 if mode=="TWO" else (high if mode=="LOWER" else low)
    plane=float(plane)
    if not np.isfinite(plane) or not low<=plane<=high or low==high:
        return result("unknown","invalid_parting_plane")
    if mode=="TWO" and not low<plane<high:
        return result("unknown","parting_plane_at_extreme")
    # Exact dyadic grid, including the parting coordinate.
    ratios=[]; exp=0
    for i,p in enumerate(v):
        if i%256==0 and monotonic()-start>=seconds:return result("unknown","time_limit")
        q=[float(x).as_integer_ratio() for x in p]
        q=[(n,d.bit_length()-1) for n,d in q]
        ratios.append(q); exp=max(exp,*(e for n,e in q))
    pn,pd=plane.as_integer_ratio(); pe=pd.bit_length()-1
    exp=max(exp,pe); p=pn<<(exp-pe)
    iv=[tuple(n<<(exp-e) for n,e in row) for row in ratios]
    edges={}; links=[{} for _ in iv]; adj=[set() for _ in iv]
    lower=[]; upper=[]; vertical=[]; volume=0
    for i,rf in enumerate(f):
        if i%256==0 and monotonic()-start>=seconds:return result("unknown","time_limit")
        ids=tuple(map(int,rf)); x,y,z=(iv[j] for j in ids)
        n=_icross(_isub(y,x),_isub(z,x))
        if not any(n):return result("unknown","degenerate_face")
        volume+=_idot(x,_icross(y,z))
        for j in range(3):
            u,w,t=ids[j],ids[(j+1)%3],ids[(j+2)%3]
            key=(min(u,w),max(u,w))
            edges.setdefault(key,[]).append(1 if u<w else -1)
            adj[u].add(w);adj[w].add(u)
            link=links[u];link.setdefault(w,set()).add(t);link.setdefault(t,set()).add(w)
        heights=(x[a],y[a],z[a])
        # Lower mold moves -axis relative to the fixed master; equivalently
        # the master moves +axis. A positive outward normal below the split
        # therefore enters mold material. Reverse sign for the upper mold.
        if mode in ("TWO","LOWER") and min(heights)<p and n[a]>0:lower.append(i)
        if mode in ("TWO","UPPER") and max(heights)>p and n[a]<0:upper.append(i)
        if n[a]==0:vertical.append(i)
    if any(len(d)!=2 or sum(d)!=0 for d in edges.values()):
        return result("unknown","open_or_inconsistent_winding")
    if volume<=0:return result("unknown","nonpositive_signed_volume")
    # A single connected manifold shell only; reject pinched vertices,
    # separate/nested shells and ambiguous solid semantics.
    seen={0}; stack=[0]
    while stack:
        for j in adj[stack.pop()]:
            if j not in seen:seen.add(j);stack.append(j)
    if len(seen)!=len(iv):return result("unknown","multiple_shells")
    for i,link in enumerate(links):
        if i%256==0 and monotonic()-start>=seconds:return result("unknown","time_limit")
        if not link or any(len(j)!=2 for j in link.values()):
            return result("unknown","nonmanifold_vertex")
        j=next(iter(link)); visited={j}; stack=[j]
        while stack:
            for w in link[stack.pop()]:
                if w not in visited:visited.add(w);stack.append(w)
        if len(visited)!=len(link):return result("unknown","nonmanifold_vertex")
    left=seconds-(monotonic()-start)
    if left<=0:return result("unknown","time_limit")
    check=scan(v,f,[0]*len(f),seconds=left,pair_budget=pair_budget)
    if check["status"]!="complete":
        return result("unknown","master_"+str(check["reason"]),master_scan=check["status"])
    if check["hits"]:return result("unknown","master_self_intersection",master_scan="complete")
    return dict(status="blocked" if lower or upper else "clear_ideal",
                reason="undercut" if lower or upper else "no_directional_undercut",
                lower=lower,upper=upper,vertical=vertical,axis=axis,plane=plane,mode=mode,
                bounds=(low,high),triangles=len(f),seconds=monotonic()-start,
                master_scan="complete")
