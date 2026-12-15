"""Continuous axial extraction of two regular closed rigid mesh solids.

For a lower mold translating toward -axis, on each transverse line the
highest mold interval endpoint must be <= the lowest master interval
endpoint. Otherwise some positive translation creates interior overlap.
Upper case reverses the inequalities. Transverse overlap must have positive
area; touching at an edge/point and sliding contact are not penetration.
Projection clips and height comparisons are exact on represented binary64.
"""
from fractions import Fraction
from time import monotonic
import numpy as np
from .mold import inspect_master,AXES
from .kernel import _icross,_isub

def orient(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def area2(poly):
    return sum(p[0]*q[1]-p[1]*q[0] for p,q in zip(poly,poly[1:]+poly[:1]))

def clip(a,b):
    """Intersection of two projected CCW triangles, exact rational vertices."""
    poly=[tuple(map(Fraction,p)) for p in a]
    for u,w in zip(b,b[1:]+b[:1]):
        if not poly:break
        out=[]
        prev=poly[-1]; dp=orient(u,w,prev)
        for cur in poly:
            dc=orient(u,w,cur)
            if (dp<0)!=(dc<0):
                t=dp/(dp-dc)
                out.append(tuple(prev[k]+t*(cur[k]-prev[k]) for k in (0,1)))
            if dc>=0:out.append(cur)
            prev=cur;dp=dc
        poly=out
    return poly if len(poly)>=3 and area2(poly)>0 else []

def projected(v,f,axis,sign):
    rows=[]
    for i,face in enumerate(f):
        xyz=[v[int(j)] for j in face]
        n=_icross(_isub(xyz[1],xyz[0]),_isub(xyz[2],xyz[0]))
        if n[axis]*sign<=0:continue
        # cyclic transverse axes, preserving orientation.
        u,w=(axis+1)%3,(axis+2)%3
        pts=[(p[u],p[w]) for p in xyz]
        if sign<0:pts.reverse()
        z=[p[axis] for p in xyz]
        rows.append((i,pts,n,xyz[0],min(z),max(z),
                     (min(p[0] for p in pts),min(p[1] for p in pts)),
                     (max(p[0] for p in pts),max(p[1] for p in pts))))
    return rows

def height(row,p,axis):
    n,x=row[2:4];u,w=(axis+1)%3,(axis+2)%3
    return Fraction(x[axis])-(n[u]*(p[0]-x[u])+n[w]*(p[1]-x[w]))/n[axis]

def inspect_path(master_v,master_f,mold_v,mold_f,axis="Z",side="LOWER",
                 seconds=30,pair_budget=10000000):
    start=monotonic(); scanned=0; clipped=0
    if axis not in AXES or side not in ("LOWER","UPPER"):raise ValueError("invalid path settings")
    a=AXES[axis]
    def res(status,reason,**extra):
        return dict(status=status,reason=reason,scanned=scanned,clipped=clipped,
                    seconds=monotonic()-start,**extra)
    # Reuse the existing exact closed-solid/self-intersection precondition.
    # Directional undercut status does not determine this actual-mesh test.
    for name,v,f in (("master",master_v,master_f),("mold",mold_v,mold_f)):
        q=inspect_master(v,f,axis=axis,mode="LOWER",seconds=seconds-(monotonic()-start),pair_budget=pair_budget)
        if q["status"]=="unknown":return res("unknown",name+"_"+q["reason"])
    mv=np.asarray(master_v,dtype=np.float64);bv=np.asarray(mold_v,dtype=np.float64)
    rows=[];exp=0
    for i,pt in enumerate(np.concatenate((mv,bv))):
        if i%256==0 and monotonic()-start>=seconds:return res("unknown","time_limit")
        row=[float(x).as_integer_ratio() for x in pt]
        row=[(n,d.bit_length()-1) for n,d in row]
        exp=max(exp,*(e for n,e in row));rows.append(row)
    iv=[tuple(n<<(exp-e) for n,e in row) for row in rows]
    sign=1 if side=="LOWER" else -1
    aa=projected(iv[:len(mv)],master_f,a,-sign)
    bb=projected(iv[len(mv):],mold_f,a,sign)
    # Sweep both projected sets; expire strict/non-positive width overlaps.
    events=sorted([(q[6][0],0,i) for i,q in enumerate(aa)]+[(q[6][0],1,i) for i,q in enumerate(bb)])
    active=[[],[]];sets=[aa,bb]
    for x,k,i in events:
        if monotonic()-start>=seconds:return res("unknown","time_limit")
        q=sets[k][i]; other=1-k
        active[other]=[j for j in active[other] if sets[other][j][7][0]>x]
        active[k]=[j for j in active[k] if sets[k][j][7][0]>x]
        for j in active[other]:
            scanned+=1
            if scanned>pair_budget:return res("unknown","pair_limit")
            if monotonic()-start>=seconds:return res("unknown","time_limit")
            t=sets[other][j]
            if q[7][0]<=t[6][0] or t[7][0]<=q[6][0] or q[7][1]<=t[6][1] or t[7][1]<=q[6][1]:continue
            m,b=(q,t) if k==0 else (t,q)
            if (side=="LOWER" and b[5]<=m[4]) or (side=="UPPER" and m[5]<=b[4]):continue
            poly=clip(m[1],b[1]);clipped+=1
            if not poly:continue
            # Difference is affine on convex intersection. Positive maximum
            # at even a boundary vertex implies positive on an open subset.
            d=max(sign*(height(b,p,a)-height(m,p,a)) for p in poly)
            if d>0:
                return res("blocked","continuous_interior_overlap",
                           master_face=m[0],mold_face=b[0],
                           axial_overlap_bound=float(d/Fraction(1<<exp)))
        active[k].append(i)
    # Entire half-line checked; sufficient displacement to disjoint AABBs.
    distance=float(max(0,bv[:,a].max()-mv[:,a].min()) if side=="LOWER" else max(0,mv[:,a].max()-bv[:,a].min()))
    return res("clear_path","no_interior_overlap_along_axis",separation_distance=distance)
