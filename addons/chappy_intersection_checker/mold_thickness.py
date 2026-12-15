"""Sampled axial material thickness of a validated rigid closed mold.

Each triangle centroid is tested along its dominant normal world axis.
Exact dyadic/rational crossings determine the interior chord adjacent to
that face. A short chord is evidence of nearby boundary along that axis;
no short chord is NOT a global minimum wall-thickness certificate.
"""
from fractions import Fraction
from time import monotonic
import numpy as np
from .mold import inspect_master
from .kernel import _icross,_isub
from .mold_path import projected,orient,height

def inspect_thickness(vertices,faces,minimum,seconds=30,pair_budget=10000000):
    start=monotonic()
    if not np.isfinite(minimum) or minimum<=0:raise ValueError("minimum thickness must be positive")
    v=np.asarray(vertices,dtype=np.float64);f=np.asarray(faces)
    q=inspect_master(v,f,mode="LOWER",seconds=seconds,pair_budget=pair_budget)
    scanned=0;checked=0;ambiguous=0;hits=[];smallest=None
    def result(status,reason):
        return dict(status=status,reason=reason,faces=len(f),checked=checked,
                    ambiguous=ambiguous,scanned=scanned,hits=hits,
                    minimum_sample=float(smallest) if smallest is not None else None,
                    seconds=monotonic()-start)
    if q["status"]=="unknown":return result("unknown",q["reason"])
    # Common integer grid. Each physical length = integer-grid length/2**exp.
    ratios=[];exp=0
    for i,p in enumerate(v):
        if i%256==0 and monotonic()-start>=seconds:return result("incomplete","time_limit")
        row=[float(x).as_integer_ratio() for x in p]
        row=[(n,d.bit_length()-1) for n,d in row]
        exp=max(exp,*(e for n,e in row));ratios.append(row)
    iv=[tuple(n<<(exp-e) for n,e in row) for row in ratios]
    scale=1<<exp;limit=Fraction(float(minimum))*scale
    samples=[[],[],[]]
    for i,face in enumerate(f):
        if i%256==0 and monotonic()-start>=seconds:return result("incomplete","time_limit")
        xyz=[iv[int(j)] for j in face]
        n=_icross(_isub(xyz[1],xyz[0]),_isub(xyz[2],xyz[0]))
        a=max(range(3),key=lambda k:abs(n[k]))
        u,w=(a+1)%3,(a+2)%3
        p=tuple(Fraction(sum(x[k] for x in xyz),3) for k in (u,w,a))
        samples[a].append((p[0],p[1],p[2],i,1 if n[a]>0 else -1))
    for a in range(3):
        if not samples[a]:continue
        # Exact projected triangles, oriented CCW independent of sign.
        rows=[(r,sign) for sign in (-1,1) for r in projected(iv,f,a,sign)]
        # A ray lying on a face parallel to its direction is ambiguous.
        # Include collapsed projected triangles in the same broad phase.
        u,w=(a+1)%3,(a+2)%3
        for i,face in enumerate(f):
            xyz=[iv[int(j)] for j in face]
            n=_icross(_isub(xyz[1],xyz[0]),_isub(xyz[2],xyz[0]))
            if n[a]:continue
            pts=[(p[u],p[w]) for p in xyz]
            rows.append(((i,pts,None,None,None,None,
                          (min(p[0] for p in pts),min(p[1] for p in pts)),
                          (max(p[0] for p in pts),max(p[1] for p in pts))),0))
        rows.sort(key=lambda x:x[0][6][0])
        active=[];cursor=0
        for x,y,z,i,source_sign in sorted(samples[a]):
            if monotonic()-start>=seconds:return result("incomplete","time_limit")
            while cursor<len(rows) and rows[cursor][0][6][0]<=x:
                active.append(rows[cursor]);cursor+=1
            active=[item for item in active if item[0][7][0]>=x]
            crossing={};parallel=False
            for row,sign in active:
                scanned+=1
                if scanned>pair_budget:return result("incomplete","pair_limit")
                if scanned%256==0 and monotonic()-start>=seconds:return result("incomplete","time_limit")
                if not row[6][1]<=y<=row[7][1]:continue
                pts=row[1];p=(x,y)
                if sign==0:
                    if orient(min(pts),max(pts),p)==0:parallel=True;break
                    continue
                if any(orient(b,c,p)<0 for b,c in zip(pts,pts[1:]+pts[:1])):continue
                h=height(row,p,a)
                crossing.setdefault(h,set()).add(sign)
            # Coplanar triangle seams duplicate a crossing of the same sign.
            # Tangencies/mixed signs and nonalternating events are ambiguous;
            # never label them safe, never invent a thickness.
            order=sorted(crossing)
            if (parallel or not order or len(order)%2 or z not in crossing or
                any(crossing[h]!={-1 if j%2==0 else 1} for j,h in enumerate(order)) or
                crossing[z]!={source_sign}):
                ambiguous+=1;continue
            k=order.index(z);other=order[k+1] if source_sign<0 else order[k-1]
            d=abs(other-z)
            if d<=0:ambiguous+=1;continue
            checked+=1
            physical=d/scale
            if smallest is None or physical<smallest:smallest=physical
            if d<limit:hits.append(dict(face=i,axis="XYZ"[a],thickness=float(physical)))
    return result("sampled","ambiguous_rays" if ambiguous else "all_face_centroids_sampled")
