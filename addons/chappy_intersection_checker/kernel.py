"""Exact rational intersection of represented binary64 triangle coordinates.

Research implementation, not a formal proof. No tolerance or vertex inset.
Uses edge/plane clipping, independently testable against CGAL's kernel.
"""
from fractions import Fraction
from itertools import combinations
import math
from time import monotonic


def sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def lerp(a, b, t):
    return tuple(x+t*(y-x) for x, y in zip(a, b))


def rational_triangle(values):
    if len(values) != 3 or any(len(p) != 3 for p in values):
        raise ValueError('triangle must be 3x3')
    points = []
    for p in values:
        floats = tuple(float(x) for x in p)
        if not all(math.isfinite(x) and abs(x) <= 1e100 for x in floats):
            raise ValueError('coordinates must be finite and bounded by 1e100')
        points.append(tuple(Fraction(x) for x in floats))
    if not any(cross(sub(points[1], points[0]), sub(points[2], points[0]))):
        raise ValueError('exactly degenerate triangle')
    return tuple(points)


def _segment_clip(p, q, triangle, normal):
    """Intersect a segment with a triangle using exact linear inequalities."""
    dp, dq = dot(normal, sub(p, triangle[0])), dot(normal, sub(q, triangle[0]))
    if dp and dq and (dp > 0) == (dq > 0):
        return []
    if dp != dq:
        t = dp/(dp-dq)
        if not 0 <= t <= 1:
            return []
        p = q = lerp(p, q, t)
    elif dp:  # parallel, off the plane
        return []
    lower, upper = Fraction(0), Fraction(1)
    for i in range(3):
        a, b = triangle[i], triangle[(i+1) % 3]
        edge = sub(b, a)
        u = dot(cross(edge, sub(p, a)), normal)
        v = dot(cross(edge, sub(q, a)), normal)
        if u < 0 and v < 0:
            return []
        if u < 0:
            lower = max(lower, u/(u-v))
        elif v < 0:
            upper = min(upper, u/(u-v))
    if lower > upper:
        return []
    return [lerp(p, q, lower), lerp(p, q, upper)]


def _intersection(a, b):
    na, nb = cross(sub(a[1], a[0]), sub(a[2], a[0])), cross(sub(b[1], b[0]), sub(b[2], b[0]))
    points = set()
    for first, second, normal in ((a, b, nb), (b, a, na)):
        for i in range(3):
            points.update(_segment_clip(first[i], first[(i+1) % 3], second, normal))
    return points


def _on_shared(p, shared):
    if len(shared) == 1:
        return p == shared[0]
    if len(shared) == 2:
        a, b = shared
        return not any(cross(sub(p, a), sub(b, a))) and dot(sub(p, a), sub(p, b)) <= 0
    return False


def classify_pair(a, b, ids_a=None, ids_b=None, prefilter=True):
    """Return disjoint/shared_boundary/intersection/duplicate.

    IDs express actual mesh connectivity, not coordinate welding. All contact
    outside the common simplex counts as intersection, including touching.
    """
    if (ids_a is None) != (ids_b is None):
        raise ValueError('provide both ID triples or neither')
    if ids_a is not None:
        if len(ids_a) != 3 or len(ids_b) != 3 or len(set(ids_a)) != 3 or len(set(ids_b)) != 3:
            raise ValueError('unique triangle ID triples required')
        for i, x in enumerate(ids_a):
            for j, y in enumerate(ids_b):
                if x == y and tuple(a[i]) != tuple(b[j]):
                    raise ValueError('shared ID coordinate mismatch')
    # Compare input coordinates directly: extrema only, no rounded arithmetic.
    # Validate before early rejection so invalid geometry is never "disjoint".
    a, b = rational_triangle(a), rational_triangle(b)
    if prefilter and any(max(p[k] for p in a) < min(p[k] for p in b) or
                        max(p[k] for p in b) < min(p[k] for p in a) for k in range(3)):
        return 'disjoint'
    points = _intersection(a, b)
    if not points:
        return 'disjoint'
    common = [] if ids_a is None else [a[i] for i,x in enumerate(ids_a) if x in ids_b]
    if len(common) == 3:
        return 'duplicate'
    if common and all(_on_shared(p, common) for p in points):
        return 'shared_boundary'
    return 'intersection'


def detect_exact(mesh, pair_budget=200000, seconds=30):
    """Bound ALL broad-phase scans; incomplete reports never claim a clean mesh.

    Returned pairs contain face indices only. A binary64-exact arithmetic model
    is not a formal software certificate or proof of the intended CAD surface.
    """
    if type(pair_budget) is not int or not 1 <= pair_budget <= 2000000:
        raise ValueError('pair_budget must be integer in 1..2000000')
    if isinstance(seconds, bool) or not math.isfinite(seconds) or not 0 < seconds <= 300:
        raise ValueError('seconds must be in (0,300]')
    if len(mesh.faces) > 2048:
        return dict(status='budget_exceeded', reason='face_limit', pairs=None,
                    scanned=0, narrow_tests=0, certified=False)
    deadline, scanned, narrow = monotonic()+seconds, 0, 0
    triangles = mesh.vertices[mesh.faces]
    lo, hi = triangles.min(1), triangles.max(1)
    hits = []
    for i, j in combinations(range(len(triangles)), 2):
        if scanned >= pair_budget or monotonic() >= deadline:
            return dict(status='budget_exceeded', reason='pair_or_time_limit', pairs=None,
                        scanned=scanned, narrow_tests=narrow, certified=False)
        scanned += 1
        if any(hi[i,k] < lo[j,k] or hi[j,k] < lo[i,k] for k in range(3)):
            continue
        narrow += 1
        result = classify_pair(triangles[i], triangles[j], mesh.faces[i], mesh.faces[j])
        if result in ('intersection', 'duplicate'):
            hits.append((i, j))
    return dict(status='measured', reason=None, pairs=hits, scanned=scanned,
                narrow_tests=narrow, certified=False, arithmetic='exact_binary64_rational')


# Geometry Lab R3 classifier, copied verbatim (blob ae8c25761e7e0a194279be99a01e938e89341825).
def _classify(a,b,ia,ib,na,nb,shortcuts):
    common=[a[k] for k,x in enumerate(ia) if x in ib]
    if len(common)==3:
        return True, 'duplicate'
    if shortcuts and len(common)==2:
        # Distinct planes intersect on the shared edge's supporting line;
        # nondegenerate triangles meet that line on precisely their shared edge.
        if any(cross(na,nb)):
            return False,'shared_edge_nonplanar'
        p,q=common
        oa=next(a[k] for k,x in enumerate(ia) if x not in ib)
        ob=next(b[k] for k,x in enumerate(ib) if x not in ia)
        side=dot(cross(sub(q,p),sub(oa,p)),cross(sub(q,p),sub(ob,p)))
        return side>0,'shared_edge_coplanar'
    if shortcuts and len(common)==1:
        # If both other vertices lie strictly on one side of the opposite
        # plane, its intersection with this triangle is the shared point only.
        for triangle,ids,other_ids,normal,origin in ((a,ia,ib,nb,b[0]),(b,ib,ia,na,a[0])):
            ds=[dot(normal,sub(p,origin)) for p,x in zip(triangle,ids) if x not in other_ids]
            if all(d>0 for d in ds) or all(d<0 for d in ds):
                return False,'shared_vertex_one_side'
    points=_intersection(a,b)
    hit=bool(points) and not (common and all(_on_shared(p,common) for p in points))
    return hit,'clip'



# New conservative bounding-box sweep; no native BVH triangle-overlap filter.
import numpy as np

def scan_v01(vertices, faces, objects, *, self_check=True, cross_check=True,
         excluded=None, seconds=30, pair_budget=2000000, hit_limit=20000):
    """Return complete or explicitly incomplete result; indices address triangles.
    objects: one integer owner per triangle; global vertex IDs are never welded.
    excluded(i,j) must be symmetric. Contact outside shared topology counts.
    """
    start = monotonic()
    deadline = start + seconds
    v = np.asarray(vertices, dtype=np.float64).reshape(-1, 3)
    f = np.asarray(faces, dtype=np.int64).reshape(-1, 3)
    owners = np.asarray(objects)
    if len(f) != len(owners) or (len(f) and (f.min()<0 or f.max()>=len(v))):
        raise ValueError("invalid triangle indices or owners")
    if not np.isfinite(v).all() or np.any(np.abs(v)>1e100):
        raise ValueError("invalid coordinates")
    hits, invalid = [], []
    scanned = candidates = skipped = 0
    def result(reason=None):
        return dict(status="complete" if reason is None and not invalid else "incomplete",
                    reason=reason or ("degenerate_triangles" if invalid else None),
                    hits=hits, invalid=invalid, scanned=scanned, candidates=candidates,
                    excluded=skipped, seconds=monotonic()-start, triangles=len(f))
    if not len(f):
        return result("empty_mesh")
    t=v[f]; lo=t.min(1); hi=t.max(1)
    # Exact zero tests for numerically zero area candidates; a nonzero floating
    # result is not itself a certificate, so narrow phase still validates.
    with np.errstate(over="ignore", invalid="ignore", under="ignore"):
        n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    suspect=np.flatnonzero(~np.isfinite(n).all(1) | ~np.any(n,axis=1))
    bad=set()
    for i in suspect:
        if monotonic()>=deadline: return result("time_limit")
        try: rational_triangle(t[i])
        except ValueError: bad.add(int(i)); invalid.append(int(i))
    # Prefer axis with largest spread relative to typical triangle extent.
    axis=int(np.argmax(np.ptp(v,axis=0)/(np.mean(hi-lo,axis=0)+1e-300)))
    order=np.argsort(lo[:,axis],kind="stable")
    active=[]; cache={}
    def cached(i):
        if i not in cache:
            a=rational_triangle(t[i])
            cache[i]=(a,tuple(map(int,f[i])),cross(sub(a[1],a[0]),sub(a[2],a[0])))
        return cache[i]
    for raw in order:
        i=int(raw)
        if monotonic()>=deadline: return result("time_limit")
        if i in bad: continue
        # Bound all active visits, including those rejected by AABB or scope.
        scanned+=len(active)
        if scanned>pair_budget: return result("pair_limit")
        if active:
            ids=np.asarray(active,dtype=np.int64)
            ids=ids[hi[ids,axis]>=lo[i,axis]]
            active=ids.tolist()
            mask=np.all(hi[ids]>=lo[i],axis=1)&np.all(lo[ids]<=hi[i],axis=1)
            mask &= np.where(owners[ids]==owners[i],self_check,cross_check)
            for raw_j in ids[mask]:
                j=int(raw_j)
                if monotonic()>=deadline: return result("time_limit")
                if excluded and excluded(i,j):
                    skipped+=1; continue
                if j in bad: continue
                candidates+=1
                try: a,ia,na=cached(i)
                except ValueError:
                    bad.add(i); invalid.append(i); break
                try: b,ib,nb=cached(j)
                except ValueError:
                    bad.add(j); invalid.append(j); continue
                hit,_=_classify(a,b,ia,ib,na,nb,True)
                if hit:
                    hits.append((min(i,j),max(i,j)))
                    if len(hits)>=hit_limit: return result("hit_limit")
        active.append(i)
    return result()


# v0.2: integer predicates on a common exact dyadic grid. No coordinate
# rounding, tolerance, or topology welding. The frozen v0.1 scan above is
# retained as a regression reference, not used by the production path.
def _isub(a,b):
    return (a[0]-b[0],a[1]-b[1],a[2]-b[2])

def _idot(a,b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]

def _icross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])

def _strict_side(ds):
    return min(ds)>0 or max(ds)<0

def _integer_filter(a,b,ia,ib,na,nb):
    """True/False only for proven outcomes, None for rational fallback.

    Common scaling of binary64 values preserves all incidences and signs.
    For one common vertex, an axis that separates closed projection
    intervals at that vertex, with unique support on either triangle,
    proves their intersection is just that vertex.
    """
    common=[(i,ib.index(x)) for i,x in enumerate(ia) if x in ib]
    if len(common)==3:
        return True
    if len(common)==2:
        if any(_icross(na,nb)):
            return False
        p,q=(a[i] for i,j in common)
        oa=next(a[i] for i,x in enumerate(ia) if x not in ib)
        ob=next(b[j] for j,x in enumerate(ib) if x not in ia)
        e=_isub(q,p)
        return _idot(_icross(e,_isub(oa,p)),_icross(e,_isub(ob,p)))>0
    if len(common)==1:
        i,j=common[0]
        p=a[i]
        ea=tuple(_isub(a[k],p) for k in range(3) if k!=i)
        eb=tuple(_isub(b[k],p) for k in range(3) if k!=j)
        if _strict_side(tuple(_idot(nb,e) for e in ea)) or _strict_side(tuple(_idot(na,e) for e in eb)):
            return False
        # Especially useful for planar triangulations. Test support at p
        # along incident-edge in-plane axes; never reject ambiguous contact.
        axes=(_icross(na,ea[0]),_icross(na,ea[1]),
              _icross(nb,eb[0]),_icross(nb,eb[1]))
        for axis in axes:
            da=tuple(_idot(axis,e) for e in ea)
            db=tuple(_idot(axis,e) for e in eb)
            if not any(axis): continue
            if (min(da)>=0 and max(db)<=0) or (min(db)>=0 and max(da)<=0):
                if all(da) or all(db):
                    return False
                # Both supports can be segments through p. If their
                # nonzero rays are collinear and opposite, or noncollinear,
                # they meet only at p. Two zero projections on either
                # triangle imply an entire face support: leave unresolved.
                za=[e for e,d in zip(ea,da) if d==0]
                zb=[e for e,d in zip(eb,db) if d==0]
                if len(za)==len(zb)==1:
                    if any(_icross(za[0],zb[0])) or _idot(za[0],zb[0])<0:
                        return False
        return None
    # Distinct topological vertices: strict plane separation is sufficient.
    if _strict_side(tuple(_idot(na,_isub(p,a[0])) for p in b)):
        return False
    if _strict_side(tuple(_idot(nb,_isub(p,b[0])) for p in a)):
        return False
    # Strict separation along in-plane edge axes / edge cross axes is safe
    # even in the coplanar case; equality is never treated as separation.
    ea=tuple(_isub(a[(i+1)%3],a[i]) for i in range(3))
    eb=tuple(_isub(b[(i+1)%3],b[i]) for i in range(3))
    axes=tuple(_icross(na,e) for e in ea)+tuple(_icross(nb,e) for e in eb)+tuple(_icross(e,f) for e in ea for f in eb)
    for axis in axes:
        if not any(axis): continue
        aa=tuple(_idot(axis,p) for p in a)
        bb=tuple(_idot(axis,p) for p in b)
        if max(aa)<min(bb) or max(bb)<min(aa):
            return False
    return None

def scan(vertices, faces, objects, *, self_check=True, cross_check=True,
         excluded=None, seconds=30, pair_budget=2000000, hit_limit=20000):
    """Exact integer fast paths + original rational fallback, bounded sweep."""
    start=monotonic()
    deadline=start+seconds
    v=np.asarray(vertices,dtype=np.float64).reshape(-1,3)
    raw=np.asarray(faces)
    if raw.dtype.kind not in "iu" and raw.size: raise ValueError("integer face indices required")
    f=np.asarray(raw,dtype=np.int64).reshape(-1,3)
    owners=np.asarray(objects)
    if owners.ndim!=1 or len(f)!=len(owners) or (len(f) and (f.min()<0 or f.max()>=len(v))):
        raise ValueError("invalid triangle indices or owners")
    if not np.isfinite(v).all() or np.any(np.abs(v)>1e100):
        raise ValueError("invalid coordinates")
    hits=[]; invalid=[]; scanned=candidates=skipped=fast=fallback=0
    def result(reason=None):
        return dict(status="complete" if reason is None and not invalid else "incomplete",
                    reason=reason or ("degenerate_triangles" if invalid else None),
                    hits=hits,invalid=invalid,scanned=scanned,candidates=candidates,
                    excluded=skipped,seconds=monotonic()-start,triangles=len(f),
                    integer_decisions=fast,rational_fallbacks=fallback)
    if not len(f): return result("empty_mesh")
    # Every represented binary64 value is an integer times a power of 2.
    # Convert each vertex once, then lift exactly to a common exponent.
    ratios=[]; max_exp=0
    for i,p in enumerate(v):
        if i%256==0 and monotonic()>=deadline: return result("time_limit")
        row=tuple(float(x).as_integer_ratio() for x in p)
        row=tuple((n,d.bit_length()-1) for n,d in row)
        ratios.append(row); max_exp=max(max_exp,*(e for n,e in row))
    iv=[]
    for i,row in enumerate(ratios):
        if i%256==0 and monotonic()>=deadline: return result("time_limit")
        iv.append(tuple(n<<(max_exp-e) for n,e in row))
    del ratios
    # Validate every triangle exactly, including isolated or excluded faces.
    ids=[]; normals=[]; it=[]; bad=set()
    for i,raw_face in enumerate(f):
        if i%256==0 and monotonic()>=deadline: return result("time_limit")
        face=tuple(map(int,raw_face)); a=tuple(iv[j] for j in face)
        n=_icross(_isub(a[1],a[0]),_isub(a[2],a[0]))
        ids.append(face); it.append(a); normals.append(n)
        if not any(n): bad.add(i); invalid.append(i)
    t=v[f]; lo=t.min(1); hi=t.max(1)
    axis=int(np.argmax(np.ptp(v,axis=0)/(np.mean(hi-lo,axis=0)+1e-300)))
    order=np.argsort(lo[:,axis],kind="stable")
    active=[]; cache={}
    def cached(i):
        if i not in cache:
            a=rational_triangle(t[i])
            cache[i]=(a,cross(sub(a[1],a[0]),sub(a[2],a[0])))
        return cache[i]
    for raw_i in order:
        i=int(raw_i)
        if monotonic()>=deadline: return result("time_limit")
        if i in bad: continue
        scanned+=len(active)
        if scanned>pair_budget: return result("pair_limit")
        if active:
            js=np.asarray(active,dtype=np.int64)
            js=js[hi[js,axis]>=lo[i,axis]]
            active=js.tolist()
            mask=np.all(hi[js]>=lo[i],axis=1)&np.all(lo[js]<=hi[i],axis=1)
            mask &= np.where(owners[js]==owners[i],self_check,cross_check)
            for raw_j in js[mask]:
                j=int(raw_j)
                if monotonic()>=deadline: return result("time_limit")
                if excluded and excluded(i,j): skipped+=1; continue
                candidates+=1
                hit=_integer_filter(it[i],it[j],ids[i],ids[j],normals[i],normals[j])
                if hit is None:
                    fallback+=1
                    a,na=cached(i); b,nb=cached(j)
                    hit,_=_classify(a,b,ids[i],ids[j],na,nb,True)
                else:
                    fast+=1
                if hit:
                    hits.append((min(i,j),max(i,j)))
                    if len(hits)>=hit_limit: return result("hit_limit")
        active.append(i)
    return result()
