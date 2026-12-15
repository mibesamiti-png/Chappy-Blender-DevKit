"""Bounded two-insert prototype: one insert per blocked mold half.
Search all removal orders for fixed axial directions. Removed pieces leave
the workspace; all remaining pair paths are checked on actual mesh solids.
"""
from time import monotonic
import numpy as np
from .mold import AXES
from .mold_path import inspect_path
from .mold_insert import candidate_cuts,create_partition,volume,separated

def solve_order(master,parts,seconds=30,pair_budget=10000000):
    """parts: (name, (vertices,faces), axis, side), at most six.
    Memoize directed pair checks and failed subsets. Unknown is not blocked.
    """
    start=monotonic();cache={};dead={};calls=0
    if not 1<=len(parts)<=6 or len({p[0] for p in parts})!=len(parts):
        return dict(status="unknown",reason="invalid_parts")
    if any(p[2] not in AXES or p[3] not in ("LOWER","UPPER") for p in parts):
        return dict(status="unknown",reason="invalid_directions")
    def check(i,j):
        nonlocal calls
        key=(i,j)
        if key not in cache:
            if monotonic()-start>=seconds:return "unknown"
            _,shape,ax,side=parts[i]
            obstacle=master if j<0 else parts[j][1]
            q=inspect_path(*obstacle,*shape,axis=ax,side=side,
                seconds=seconds-(monotonic()-start),pair_budget=pair_budget)
            cache[key]=q["status"];calls+=1
        return cache[key]
    def visit(mask):
        if not mask:return "clear_path",[]
        if mask in dead:return dead[mask],[]
        if monotonic()-start>=seconds:return "unknown",[]
        uncertain=False
        for i in range(len(parts)):
            if not mask&(1<<i):continue
            states=[check(i,-1)]
            if states[0]=="clear_path":
                for j in range(len(parts)):
                    if i!=j and mask&(1<<j):
                        states.append(check(i,j))
                        if states[-1]=="blocked":break
            if "blocked" in states:continue
            if "unknown" in states:uncertain=True;continue
            status,tail=visit(mask^(1<<i))
            if status=="clear_path":return status,[i,*tail]
            if status=="unknown":uncertain=True
        status="unknown" if uncertain else "blocked"
        dead[mask]=status
        return status,[]
    status,order=visit((1<<len(parts))-1)
    return dict(status=status,reason="fixed_direction_order" if order else "no_verified_order",
                order=order,names=[parts[i][0] for i in order],path_checks=calls)

def search_two_inserts(context,master_obj,lower_obj,upper_obj,axis,min_width,
                       seconds=30,pair_budget=10000000,max_trials=24):
    """Only both-blocked halves; up to 3 valid splits per half, 9 layouts.
    One-side or already-clear cases use the existing simpler workflow.
    """
    from .mold_blender import snapshot,create_mesh,remove_obj
    start=monotonic()
    if axis not in AXES or not np.isfinite(min_width) or min_width<=0:
        raise ValueError("invalid split settings")
    if any(o is None for o in (master_obj,lower_obj,upper_obj)) or len({master_obj,lower_obj,upper_obj})!=3:
        raise ValueError("distinct master and halves required")
    master=snapshot(context,master_obj);halves=[snapshot(context,o) for o in (lower_obj,upper_obj)]
    if not all(len(v) and len(f) for v,f in [master,*halves]):
        return dict(status="unknown",reason="empty_part")
    if not separated(halves[0][0],halves[1][0],axis):
        return dict(status="unknown",reason="halves_not_separated")
    def remaining():return seconds-(monotonic()-start)
    qs=[inspect_path(*master,*h,axis=axis,side=s,seconds=remaining(),pair_budget=pair_budget)
        for h,s in zip(halves,("LOWER","UPPER"))]
    if any(q["status"]=="unknown" for q in qs):return dict(status="unknown",reason="initial_path_unknown")
    if not all(q["status"]=="blocked" for q in qs):return dict(status="not_needed",reason="use_single_insert_workflow")
    created=[];keep=[];trials=0;uncertain=False
    try:
        options=[]
        for shape,side,q in zip(halves,("LOWER","UPPER"),qs):
            source=create_mesh(context,"CIC_multi_source",*shape,created)
            base=volume(source);rows=[]
            if not np.isfinite(base) or base<=0:return dict(status="unknown",reason="invalid_source_volume")
            for _,ax,direction,p in candidate_cuts(master,shape,axis,q["mold_face"],min_width)[:max_trials]:
                if remaining()<=0:break
                local=[];retained=[];trials+=1
                try:
                    body,insert=create_partition(context,source,ax,direction,p,local)
                    bv,iv=volume(body),volume(insert)
                    if not (bv>0 and iv>0 and abs(bv+iv-base)<=base*1e-5):continue
                    bs,ins=snapshot(context,body),snapshot(context,insert)
                    a=inspect_path(*master,*bs,axis=axis,side=side,seconds=remaining(),pair_budget=pair_budget)
                    b=inspect_path(*master,*ins,axis=ax,side=direction,seconds=remaining(),pair_budget=pair_budget)
                    if any(z["status"]=="unknown" for z in (a,b)):uncertain=True
                    if a["status"]!= "clear_path" or b["status"]!="clear_path":continue
                    rows.append((iv,body,insert,bs,ins,ax,direction,side))
                    retained=[body,insert];created.extend(retained)
                except (ValueError,RuntimeError):uncertain=True
                finally:
                    for o in reversed(local):
                        if o not in retained:remove_obj(o)
                if len(rows)>=3:break
            if not rows:return dict(status="unknown" if uncertain or remaining()<=0 else "no_candidate",reason="no_valid_half_split",trials=trials)
            options.append(rows)
        layouts=sorted(((a[0]+b[0],a,b) for a in options[0] for b in options[1]),key=lambda x:x[0])
        for _,l,u in layouts:
            if remaining()<=0:break
            parts=[]
            for label,row in (("lower",l),("upper",u)):
                _,body,insert,bs,ins,ax,direction,side=row
                parts.extend(((label+"_body",bs,axis,side),(label+"_insert",ins,ax,direction)))
            q=solve_order(master,parts,seconds=remaining(),pair_budget=pair_budget)
            if q["status"]=="unknown":uncertain=True
            if q["status"]!="clear_path":continue
            objs=[l[1],l[2],u[1],u[2]]
            for o,(name,_,ax,direction) in zip(objs,parts):
                o.name="Mold_Multi_"+name;o["cic_multi_role"]=name
                o.color=(1.,.7,.1,1.) if name.endswith("insert") else (.25,.65,1.,1.)
                o.display_type="WIRE"
            keep=objs
            return dict(status="clear_path",reason="verified_two_insert_layout",objects=objs,
                        directions=[(p[2],p[3]) for p in parts],order=q["order"],
                        path_checks=q["path_checks"],trials=trials,insert_volume=l[0]+u[0])
        return dict(status="unknown" if uncertain or remaining()<=0 else "no_candidate",
                    reason="bounded_layout_search",trials=trials)
    finally:
        for o in reversed(created):
            if o not in keep:remove_obj(o)
