"""Experimental single removable insert, derived by splitting one mold half.

The original master and mold halves are never modified. The other half
withdraws first, the split main body second, and the insert last in a
transverse direction. Removed pieces are taken out of the workspace.
This is a bounded candidate search, NOT a general multipart optimizer.
"""
from time import monotonic
import numpy as np
import bpy
import bmesh
from .mold import AXES
from .mold_path import inspect_path

MAX_TRIALS=24

def separated(a,b,axis):
    """a below b on axis; boundary contact permitted."""
    k=AXES[axis]
    return max(p[k] for p in a)<=min(p[k] for p in b)

def verify_order(master,other,body,insert,axis,side,insert_axis,insert_side,
                 seconds=30,pair_budget=10000000):
    """Check actual meshes for each step; no persistent certificate.
    Each mesh is (vertices, triangulated faces). Side denotes movement sign.
    AABB separation transverse to the body motion guarantees no body/insert
    penetration at any displacement. The first half is separated axially
    from both remaining parts and moves away. Its path against master, then
    body's path against master, then insert's path against master are exact.
    """
    start=monotonic()
    if axis==insert_axis or side not in ("LOWER","UPPER") or insert_side not in ("LOWER","UPPER"):
        return {"status":"unknown","reason":"invalid_directions"}
    if not all(len(v) and len(f) for v,f in (master,other,body,insert)):
        return {"status":"unknown","reason":"empty_part"}
    if side=="LOWER":
        apart=all(separated(p[0],other[0],axis) for p in (body,insert))
    else:
        apart=all(separated(other[0],p[0],axis) for p in (body,insert))
    if not apart:return {"status":"unknown","reason":"halves_not_axially_separated"}
    apart=separated(insert[0],body[0],insert_axis) if insert_side=="LOWER" else separated(body[0],insert[0],insert_axis)
    # Local inserts can overlap the body AABB. In that case check the
    # actual continuous relative motion instead of assuming separation.
    transverse_separated=apart
    opposite="UPPER" if side=="LOWER" else "LOWER"
    steps=[]
    for name,shape,ax,sign in (("other",other,axis,opposite),
                               ("body",body,axis,side),
                               ("insert",insert,insert_axis,insert_side)):
        q=inspect_path(*master,*shape,axis=ax,side=sign,
                       seconds=seconds-(monotonic()-start),pair_budget=pair_budget)
        steps.append({"part":name,"axis":ax,"side":sign,"status":q["status"],
                      "reason":q["reason"]})
        if q["status"]!="clear_path":
            return {"status":q["status"],"reason":name+"_"+q["reason"],"steps":steps}
    if not transverse_separated:
        q=inspect_path(*insert,*body,axis=axis,side=side,
                       seconds=seconds-(monotonic()-start),pair_budget=pair_budget)
        steps.append(dict(part="body",obstacle="insert",axis=axis,side=side,status=q["status"],reason=q["reason"]))
        if q["status"]!="clear_path":return dict(status=q["status"],reason="body_vs_insert_"+q["reason"],steps=steps)
    return {"status":"clear_path","reason":"three_step_order","steps":steps}

def volume(obj):
    bm=bmesh.new()
    try:
        bm.from_mesh(obj.data)
        return bm.calc_volume(signed=True)
    finally:bm.free()

def boolean_piece(context,source,cutter,operation,name,created):
    # source is a temporary world-coordinate triangulated mesh. Keep all
    # intermediates tracked so a failed candidate leaves no objects.
    from .mold_blender import snapshot,create_mesh
    v,f=snapshot(context,source)
    work=create_mesh(context,"CIC_insert_work",v,f,created)
    mod=work.modifiers.new("Partition","BOOLEAN")
    mod.operation=operation;mod.solver="EXACT";mod.object=cutter
    context.view_layer.update()
    dg=context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(work.evaluated_get(dg),depsgraph=dg)
    if not len(mesh.polygons):
        bpy.data.meshes.remove(mesh)
        raise ValueError("empty Boolean partition")
    out=bpy.data.objects.new(name,mesh);created.append(out)
    context.scene.collection.objects.link(out)
    return out

def candidate_cuts(master,source,axis,witness,min_width):
    """Full side slabs through vertex coordinates, not local optimal inserts.
    Prefer small inserts, using the first obstruction face to prioritize cuts.
    """
    v=np.asarray(master[0]);b=np.asarray(source[0])
    ids=source[1][witness];face=b[list(ids)]
    rows=[]
    for ax,k in AXES.items():
        if ax==axis:continue
        lo=float(b[:,k].min());hi=float(b[:,k].max())
        values=set(float(x) for x in v[:,k])
        values.update(float(x) for x in face[:,k])
        values.add(float((lo+hi)/2))
        for raw in values:
            p=float(np.float32(raw))
            if p-lo<min_width or hi-p<min_width or not lo<p<hi:continue
            for side in ("LOWER","UPPER"):
                # Candidate must include a positive extent of the witness
                # on that side, or its boundary (a vertical witness).
                if side=="LOWER" and min(face[:,k])>p:continue
                if side=="UPPER" and max(face[:,k])<p:continue
                width=(p-lo if side=="LOWER" else hi-p)/(hi-lo)
                rows.append((width,ax,side,p))
    rows.sort()
    return rows

def create_partition(context,source,axis,side,p,created,limits=None):
    from .mold_blender import create_mesh,snapshot
    v,f=snapshot(context,source)
    lo=np.min(v,axis=0);hi=np.max(v,axis=0)
    pad=max(float(np.max(hi-lo)),1e-4)
    lo=lo-pad;hi=hi+pad;k=AXES[axis]
    if side=="LOWER":hi[k]=p
    else:lo[k]=p
    if limits:
        for j,(low,high) in limits.items():
            if low is not None:lo[j]=low
            if high is not None:hi[j]=high
    if np.any(hi<=lo):raise ValueError("empty local cutter")
    x,y,z=lo;X,Y,Z=hi
    points=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    cutter=create_mesh(context,"CIC_insert_cutter",points,faces,created)
    body=boolean_piece(context,source,cutter,"DIFFERENCE","Mold_Body",created)
    insert=boolean_piece(context,source,cutter,"INTERSECT","Mold_Insert",created)
    return body,insert

def search_insert(context,master_obj,lower_obj,upper_obj,axis,min_width,
                  seconds=30,pair_budget=10000000,max_trials=MAX_TRIALS,localize=False):
    from .mold_blender import snapshot,create_mesh,remove_obj
    start=monotonic()
    if axis not in AXES or not np.isfinite(min_width) or min_width<=0:
        raise ValueError("補助型の最小幅を正の値にしてください")
    if any(o is None for o in (master_obj,lower_obj,upper_obj)) or len({master_obj,lower_obj,upper_obj})!=3:
        raise ValueError("原型と異なる二つの型を指定してください")
    master=snapshot(context,master_obj);lower=snapshot(context,lower_obj);upper=snapshot(context,upper_obj)
    if not all(len(v) and len(f) for v,f in (master,lower,upper)):
        return {"status":"unknown","reason":"empty_part","trials":0}
    if not separated(lower[0],upper[0],axis):
        return {"status":"unknown","reason":"halves_not_axially_separated","trials":0}
    def remaining():return seconds-(monotonic()-start)
    def check(shape,side):
        return inspect_path(*master,*shape,axis=axis,side=side,seconds=remaining(),pair_budget=pair_budget)
    l=check(lower,"LOWER");u=check(upper,"UPPER")
    if any(q["status"]=="unknown" for q in (l,u)):
        return {"status":"unknown","reason":"initial_path_unknown","trials":0}
    if l["status"]==u["status"]=="clear_path":
        return {"status":"not_needed","reason":"both_halves_clear","trials":0}
    if l["status"]==u["status"]=="blocked":
        return {"status":"no_candidate","reason":"both_halves_blocked_single_insert_scope","trials":0}
    side="LOWER" if l["status"]=="blocked" else "UPPER"
    source,other,other_obj,q=(lower,upper,upper_obj,l) if side=="LOWER" else (upper,lower,lower_obj,u)
    cuts=candidate_cuts(master,source,axis,q["mold_face"],min_width)
    trials=0;unknown=0;created=[];best=None;best_parts=[]
    try:
        temp=create_mesh(context,"CIC_insert_source",*source,created)
        base_volume=volume(temp)
        if not np.isfinite(base_volume) or base_volume<=0:
            return {"status":"unknown","reason":"invalid_source_volume","trials":0}
        for _,ax,direction,p in cuts[:max_trials]:
            if remaining()<=0:break
            trials+=1;local=[]
            keep=[]
            try:
                body,insert=create_partition(context,temp,ax,direction,p,local)
                # Numerical consistency guard for complementary native Boolean
                # operations; not an exact equality proof of the original solid.
                bv,iv=volume(body),volume(insert)
                if not (bv>0 and iv>0 and abs(bv+iv-base_volume)<=base_volume*1e-5):
                    unknown+=1;continue
                bs,ins=snapshot(context,body),snapshot(context,insert)
                order=verify_order(master,other,bs,ins,axis,side,ax,direction,
                                   seconds=remaining(),pair_budget=pair_budget)
                if order["status"]=="unknown":unknown+=1
                if order["status"]!="clear_path":continue
                for obj,role,color in ((body,"body",(.25,.65,1.,1.)),(insert,"insert",(1.,.7,.1,1.))):
                    obj["cic_insert_role"]=role;obj["cic_insert_candidate"]=True
                    obj.color=color;obj.display_type="WIRE"
                keep=[body,insert];best_parts=keep.copy()
                best=dict(status="clear_path",reason="verified_candidate",body=body,insert=insert,
                            other=other_obj,source=lower_obj if side=="LOWER" else upper_obj,
                            side=side,axis=axis,insert_axis=ax,insert_side=direction,plane=p,
                            trials=trials,steps=order["steps"],volume_error=abs(bv+iv-base_volume),
                            insert_volume=iv,baseline_volume=iv,localized=False)
                break
            except (ValueError,RuntimeError):
                unknown+=1
            finally:
                for obj in reversed(local):
                    if obj not in keep:remove_obj(obj)
        if best is not None:
            if not localize:return best
            # Refine a proven slab; this deliberately does not claim globally
            # optimal volume. Bounds extend toward the parting plane and
            # outside of the transverse pull side, so an insert stays accessible.
            a=AXES[axis];k=AXES[best["insert_axis"]];j=3-a-k
            src=np.asarray(source[0]);mv=np.asarray(master[0])
            witness=mv[list(master[1][q["master_face"]])]
            lo=src.min(0);hi=src.max(0)
            pad=max(min_width,float(np.ptp(src[:,j]))/64)
            candidates=[]
            # Trim the far end along the body extraction axis, and/or the
            # remaining transverse axis around the obstruction witness.
            # Include actual master vertex levels plus padded witness ranges.
            axial=[]
            for raw in sorted(set(float(x) for x in mv[:,a])):
                p=float(np.float32(raw))
                if lo[a]+min_width<=p<=hi[a]-min_width:
                    axial.append((p,None) if side=="LOWER" else (None,p))
            lateral=[]
            for padding in (pad,2*pad,4*pad):
                l=float(np.float32(max(lo[j],float(witness[:,j].min())-padding)))
                h=float(np.float32(min(hi[j],float(witness[:,j].max())+padding)))
                if h-l>=min_width and (l>lo[j] or h<hi[j]):
                    lateral.append((l if l>lo[j] else None,h if h<hi[j] else None))
            for av in [None,*axial]:
                for lv in [None,*lateral]:
                    if av is None and lv is None:continue
                    limits={}
                    if av:limits[a]=av
                    if lv:limits[j]=lv
                    fraction=1.
                    for d,(l,h) in limits.items():
                        fraction*=((hi[d] if h is None else h)-(lo[d] if l is None else l))/(hi[d]-lo[d])
                    candidates.append((fraction,limits))
            candidates.sort(key=lambda x:x[0])
            for _,limits in candidates[:max_trials]:
                if remaining()<=0:break
                trials+=1;local=[];keep=[]
                try:
                    body,insert=create_partition(context,temp,best["insert_axis"],best["insert_side"],best["plane"],local,limits)
                    bv,iv=volume(body),volume(insert)
                    if not (bv>0 and iv>0 and iv<best["insert_volume"]*(1-1e-6) and abs(bv+iv-base_volume)<=base_volume*1e-5):continue
                    order=verify_order(master,other,snapshot(context,body),snapshot(context,insert),axis,side,
                                       best["insert_axis"],best["insert_side"],seconds=remaining(),pair_budget=pair_budget)
                    if order["status"]!="clear_path":continue
                    for obj,role,color in ((body,"body",(.25,.65,1.,1.)),(insert,"insert",(1.,.7,.1,1.))):
                        obj["cic_insert_role"]=role;obj["cic_insert_candidate"]=True
                        obj.color=color;obj.display_type="WIRE"
                    for obj in reversed(best_parts):remove_obj(obj)
                    keep=[body,insert];best_parts=keep.copy()
                    best.update(body=body,insert=insert,localized=True,insert_volume=iv,
                                steps=order["steps"],volume_error=abs(bv+iv-base_volume))
                except (ValueError,RuntimeError):
                    unknown+=1
                finally:
                    for obj in reversed(local):
                        if obj not in keep:remove_obj(obj)
            best["trials"]=trials
            best["refinement_candidates"]=len(candidates)
            return best
        return {"status":"unknown" if unknown or remaining()<=0 else "no_candidate",
                "reason":"bounded_search_no_verified_candidate","trials":trials,
                "total_candidates":len(cuts),"unknown_trials":unknown}
    finally:
        for obj in reversed(created):remove_obj(obj)
