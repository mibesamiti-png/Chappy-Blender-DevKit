"""Bounded two-insert prototype: one insert per blocked mold half.
Search all removal orders for fixed axial directions. Removed pieces leave
the workspace; all remaining pair paths are checked on actual mesh solids.
"""
from time import monotonic
import numpy as np
from .mold import AXES
from .mold_path import inspect_path
from .mold_insert import candidate_cuts,create_partition,volume,separated,boolean_piece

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
                       seconds=30,pair_budget=10000000,max_trials=24,localize=False):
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
                    rows.append((iv,body,insert,bs,ins,ax,direction,side,p))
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
                _,body,insert,bs,ins,ax,direction,side,_=row
                parts.extend(((label+"_body",bs,axis,side),(label+"_insert",ins,ax,direction)))
            q=solve_order(master,parts,seconds=remaining(),pair_budget=pair_budget)
            if q["status"]=="unknown":uncertain=True
            if q["status"]!="clear_path":continue
            objs=[l[1],l[2],u[1],u[2]]
            baseline=l[0]+u[0];volumes=[l[0],u[0]];refinement_trials=0
            if localize:
                # Refine each half against the current complete assembly.
                # Never discard the verified layout if refinement runs out
                # of time, fails topology, or cannot improve the volume.
                for i,row in enumerate((l,u)):
                    if remaining()<=0:break
                    shape=halves[i];side=row[7];ax=row[5];direction=row[6];plane=row[8]
                    src=np.asarray(shape[0]);mv=np.asarray(master[0])
                    witness=mv[list(master[1][qs[i]["master_face"]])]
                    a=AXES[axis];k=AXES[ax];j=3-a-k
                    lo=src.min(0);hi=src.max(0)
                    pad=max(min_width,float(np.ptp(src[:,j]))/64)
                    axial=[]
                    for raw in sorted(set(float(x) for x in mv[:,a])):
                        p=float(np.float32(raw))
                        if lo[a]+min_width<=p<=hi[a]-min_width:
                            axial.append((p,None) if side=="LOWER" else (None,p))
                    lateral=[]
                    for padding in (pad,2*pad,4*pad):
                        low=float(np.float32(max(lo[j],float(witness[:,j].min())-padding)))
                        high=float(np.float32(min(hi[j],float(witness[:,j].max())+padding)))
                        if high-low>=min_width and (low>lo[j] or high<hi[j]):
                            lateral.append((low if low>lo[j] else None,high if high<hi[j] else None))
                    candidates=[]
                    for av in [None,*axial]:
                        for lv in [None,*lateral]:
                            if av is None and lv is None:continue
                            limits={}
                            if av:limits[a]=av
                            if lv:limits[j]=lv
                            fraction=1.
                            for d,(low,high) in limits.items():
                                fraction*=((hi[d] if high is None else high)-(lo[d] if low is None else low))/(hi[d]-lo[d])
                            candidates.append((fraction,limits))
                    candidates.sort(key=lambda x:x[0])
                    temp=create_mesh(context,"CIC_multi_refine_source",*shape,created)
                    base=volume(temp)
                    for _,limits in candidates[:max_trials]:
                        if remaining()<=0:break
                        local=[];retained=[];refinement_trials+=1
                        try:
                            body,insert=create_partition(context,temp,ax,direction,plane,local,limits)
                            bv,iv=volume(body),volume(insert)
                            if not (bv>0 and iv>0 and iv<volumes[i]*(1-1e-6) and abs(bv+iv-base)<=base*1e-5):continue
                            candidate=parts.copy()
                            for off,obj in enumerate((body,insert)):
                                name,_,da,ds=parts[2*i+off]
                                candidate[2*i+off]=(name,snapshot(context,obj),da,ds)
                            trial=solve_order(master,candidate,seconds=remaining(),pair_budget=pair_budget)
                            if trial["status"]!="clear_path":continue
                            objs[2*i:2*i+2]=[body,insert]
                            parts=candidate;q=trial;volumes[i]=iv
                            retained=[body,insert];created.extend(retained)
                        except (ValueError,RuntimeError):
                            pass
                        finally:
                            for obj in reversed(local):
                                if obj not in retained:remove_obj(obj)
            for o,(name,_,ax,direction) in zip(objs,parts):
                o.name="Mold_Multi_"+name;o["cic_multi_role"]=name
                o.color=(1.,.7,.1,1.) if name.endswith("insert") else (.25,.65,1.,1.)
                o.display_type="WIRE"
            keep=objs
            return dict(status="clear_path",reason="verified_two_insert_layout",objects=objs,
                        directions=[(p[2],p[3]) for p in parts],order=q["order"],
                        path_checks=q["path_checks"],trials=trials,insert_volume=sum(volumes),baseline_volume=baseline,
                        localized=sum(volumes)<baseline*(1-1e-6),refinement_trials=refinement_trials,insert_volumes=volumes)
        return dict(status="unknown" if uncertain or remaining()<=0 else "no_candidate",
                    reason="bounded_layout_search",trials=trials)
    finally:
        for o in reversed(created):
            if o not in keep:remove_obj(o)


def generate_four_keys(context,master_obj,objs,directions,width,depth,clearance,style="ROUND",
                       seconds=30,pair_budget=10000000,max_sites=80):
    """Four-part registration on the primary split plane.
    Two keys connect main bodies; one connects each insert to opposite body.
    Try supported sites and accept only layouts with an exact removal order.
    Greedy bounded search; never modify inputs or return a partial set.
    """
    from .mold_blender import snapshot,create_mesh,remove_obj
    from .mold_keys import key_tool,box
    start=monotonic()
    if len(objs)!=4 or len(directions)!=4 or any(o is None for o in [master_obj,*objs]) or len(set([master_obj,*objs]))!=5:
        raise ValueError("distinct master and four parts required")
    if not np.isfinite([width,depth,clearance]).all() or width<=0 or depth<=0 or not 0<=clearance<width/2:
        raise ValueError("invalid key dimensions")
    if style not in ("SQUARE","TAPER","ROUND"):raise ValueError("invalid key profile")
    axis=directions[0][0]
    if axis not in AXES or tuple(directions[0])!=(axis,"LOWER") or tuple(directions[2])!=(axis,"UPPER"):
        return dict(status="unknown",reason="invalid_main_directions")
    a=AXES[axis];uv=[k for k in range(3) if k!=a]
    master=snapshot(context,master_obj);shapes=[snapshot(context,o) for o in objs]
    names=("lower_body","lower_insert","upper_body","upper_insert")
    def remaining():return seconds-(monotonic()-start)
    def order(sh):
        return solve_order(master,[(n,v,*d) for n,v,d in zip(names,sh,directions)],
                           seconds=remaining(),pair_budget=pair_budget)
    initial=order(shapes)
    if initial["status"]!="clear_path":return dict(status=initial["status"],reason="before_keys_"+initial["reason"])
    bounds=[np.asarray(v) for v,_ in shapes]
    p=float(bounds[0][:,a].max())
    if any(float(bounds[i][:,a].max() if i<2 else bounds[i][:,a].min())!=p for i in range(4)):
        return dict(status="no_candidate",reason="no_common_parting_plane")
    created=[];keep=[];positions=[];attempts=0;uncertain=False
    try:
        current=[create_mesh(context,"CIC_multi_key_source",*sh,created) for sh in shapes]
        # Peg on each insert; sockets on axial-moving body. This makes the
        # opposite body leave before the transverse insert if necessary.
        # Main bodies get two spaced keys to constrain rotation.
        for peg_i,socket_i in ((0,2),(0,2),(1,2),(3,0)):
            link=names[peg_i]+" -> "+names[socket_i]
            rejected={"spacing":0,"support":0,"volume":0,"blocked":0,"unknown":0,"boolean":0}
            sign=1 if socket_i>=2 else -1
            lo=np.maximum(bounds[peg_i].min(0),bounds[socket_i].min(0))
            hi=np.minimum(bounds[peg_i].max(0),bounds[socket_i].max(0))
            edge=width+clearance
            grid=[np.linspace(lo[k]+edge,hi[k]-edge,5) if hi[k]-lo[k]>=2*edge else [] for k in uv]
            centers=[(float(np.float32(x)),float(np.float32(y))) for x in grid[0] for y in grid[1]]
            centers.sort(key=lambda c:(-min((sum((x-y)**2 for x,y in zip(c,d)) for d in positions),default=0.),c))
            accepted=False
            for center in centers:
                if remaining()<=0 or attempts>=max_sites:return dict(status="unknown",reason="key_search_limit",attempts=attempts,failed_link=link,rejected=rejected)
                if any(max(abs(x-y) for x,y in zip(center,d))<2*edge for d in positions):
                    rejected["spacing"]+=1;continue
                attempts+=1;local=[];retained=[]
                try:
                    male,receiver=current[peg_i],current[socket_i]
                    # Verify reserve material before cutting. The rectangular
                    # probe is deliberately wider and deeper than the key.
                    def support(obj,t0,t1):
                        l=np.zeros(3);h=np.zeros(3);r=width/2+clearance+width/4
                        for k,c in zip(uv,center):l[k]=c-r;h[k]=c+r
                        l[a]=min(p+sign*t0,p+sign*t1);h[a]=max(p+sign*t0,p+sign*t1)
                        probe=box(context,l,h,"CIC_multi_key_probe",local)
                        inter=boolean_piece(context,obj,probe,"INTERSECT","CIC_multi_key_support",local)
                        expected=volume(probe)
                        return expected>0 and abs(volume(inter)-expected)<=max(expected*1e-5,1e-12)
                    if not support(male,-depth,0) or not support(receiver,0,depth+clearance+depth/2):
                        rejected["support"]+=1;continue
                    peg,pe=key_tool(context,center,axis,sign,p,width,depth,clearance,style,False,local)
                    hole,se=key_tool(context,center,axis,sign,p,width,depth,clearance,style,True,local)
                    bv,rv=volume(male),volume(receiver)
                    nm=boolean_piece(context,male,peg,"UNION","Mold_Multi_Keyed",local)
                    nr=boolean_piece(context,receiver,hole,"DIFFERENCE","Mold_Multi_Keyed",local)
                    if abs(volume(nm)-bv-pe)>max(pe*1e-4,abs(bv)*1e-7) or abs(rv-volume(nr)-se)>max(se*1e-4,abs(rv)*1e-7):
                        rejected["volume"]+=1;continue
                    candidate=shapes.copy()
                    candidate[peg_i]=snapshot(context,nm);candidate[socket_i]=snapshot(context,nr)
                    q=order(candidate)
                    if q["status"]=="unknown":uncertain=True
                    if q["status"]!="clear_path":
                        rejected["unknown" if q["status"]=="unknown" else "blocked"]+=1;continue
                    shapes=candidate;current[peg_i]=nm;current[socket_i]=nr
                    retained=[nm,nr];created.extend(retained)
                    positions.append(center);accepted=True
                except (ValueError,RuntimeError):
                    uncertain=True;rejected["boolean"]+=1
                finally:
                    for o in reversed(local):
                        if o not in retained:remove_obj(o)
                if accepted:break
            if not accepted:return dict(status="unknown" if uncertain else "no_candidate",
                                         reason="no_supported_clear_key_site",attempts=attempts,failed_link=link,rejected=rejected,grid_sites=len(centers))
        final=order(shapes)
        if final["status"]!="clear_path":return dict(status=final["status"],reason="final_"+final["reason"],attempts=attempts)
        keep=current
        for o,name in zip(keep,names):
            o.name="Mold_Multi_Keyed_"+name;o["cic_multi_role"]=name;o["cic_key_style"]=style
            o.display_type="WIRE";o.color=(1.,.7,.1,1.) if name.endswith("insert") else (.25,.65,1.,1.)
        return dict(status="clear_path",reason="verified_four_key_layout",objects=keep,
                    order=final["order"],positions=positions,attempts=attempts,path_checks=final["path_checks"])
    finally:
        for o in reversed(created):
            if o not in keep:remove_obj(o)
