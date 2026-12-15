"""Registration keys on the primary parting plane (experimental).
The first-removed half carries sockets. Each retained piece carries
a straight or tapered peg (or two for the ordinary two-part mold). No transverse
body/insert key is added: it would obstruct their sliding separation.
"""
from time import monotonic
import numpy as np
from .mold import AXES,inspect_master
from .mold_path import inspect_path
from .mold_insert import volume,boolean_piece,separated

def box(context,lo,hi,name,created):
    from .mold_blender import create_mesh
    x,y,z=lo;X,Y,Z=hi
    v=[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return create_mesh(context,name,v,f,created)

# Dyadic 16-gon: near circular, deterministic, avoids trigonometric noise.
PROFILE_ROUND=((1,0),(15/16,6/16),(11/16,11/16),(6/16,15/16),
               (0,1),(-6/16,15/16),(-11/16,11/16),(-15/16,6/16),
               (-1,0),(-15/16,-6/16),(-11/16,-11/16),(-6/16,-15/16),
               (0,-1),(6/16,-15/16),(11/16,-11/16),(15/16,-6/16))
PROFILE_SQUARE=((-1,-1),(1,-1),(1,1),(-1,1))

def profile_geometry(center,axis,sign,plane,levels,style,quads=False):
    """Closed oriented polygonal loft with triangulated sides.
    Levels are (axial distance, transverse half-width).
    """
    a=AXES[axis];u,w=(a+1)%3,(a+2)%3
    # Center is in ascending transverse coordinate order.
    c=dict(zip([k for k in range(3) if k!=a],center))
    polygon=PROFILE_ROUND if style=="ROUND" else PROFILE_SQUARE
    if sign<0:polygon=polygon[::-1]
    n=len(polygon);v=[];f=[]
    for z,r in levels:
        for x,y in polygon:
            p=[0.,0.,0.];p[a]=plane+sign*z;p[u]=c[u]+r*x;p[w]=c[w]+r*y
            v.append(tuple(float(np.float32(t)) for t in p))
    if quads:f.append(tuple(reversed(range(n))))
    else:f.extend((0,j+1,j) for j in range(1,n-1))
    for i in range(len(levels)-1):
        for j in range(n):
            b=i*n+j;q=i*n+(j+1)%n
            if quads:f.append((b,q,q+n,b+n))
            else:f.extend(((b,q,q+n),(b,q+n,b+n)))
    k=(len(levels)-1)*n
    if quads:f.append(tuple(range(k,k+n)))
    else:f.extend((k,k+j,k+j+1) for j in range(1,n-1))
    return v,f

def profile_volume(v,f):
    # Translate before the signed tetrahedral sum for numerical stability.
    a=np.asarray(v,dtype=np.float64);a-=a[0].copy()
    return float(sum(np.dot(a[i],np.cross(a[j],a[k])) for i,j,k in f)/6)

def key_tool(context,center,axis,sign,plane,width,depth,clearance,style,socket,created):
    from .mold_blender import create_mesh
    r=width/2
    tip=r if style=="SQUARE" else r*.75
    gap=clearance if socket else 0.
    # Radial clearance for ROUND, transverse clearance for square profiles.
    # Extra axial depth makes the socket taper no steeper than the peg.
    root=depth/2
    a=AXES[axis]
    if style=="SQUARE":
        # Preserve the proven v0.9 box topology; a triangulated coplanar
        # ring at the parting plane produced degenerate Boolean output.
        lo=np.zeros(3);hi=np.zeros(3)
        for k,c in zip([k for k in range(3) if k!=a],center):
            lo[k]=c-r-gap;hi[k]=c+r+gap
        lo[a]=min(plane-sign*root,plane+sign*(depth+gap))
        hi[a]=max(plane-sign*root,plane+sign*(depth+gap))
        o=box(context,lo,hi,"CIC_key_socket" if socket else "CIC_key_peg",created)
        pts=np.asarray([tuple(x.co) for x in o.data.vertices])
        uv=[k for k in range(3) if k!=a];span=np.ptp(pts,axis=0)
        end=float(pts[:,a].max() if sign>0 else pts[:,a].min())
        return o,float(span[uv[0]]*span[uv[1]]*abs(end-plane))
    # Continue the taper into the root. No intermediate ring exactly at
    # the Boolean interface; preserve planar n-gons rather than coplanar
    # triangle seams. Root reserve accounts for the slight widening.
    axial_gap=min(gap,depth/2)
    slope=(r-tip)/depth
    base=r+gap+slope*root
    end_radius=tip+gap-slope*axial_gap
    levels=[(-root,base),(depth+axial_gap,end_radius)]
    v,f=profile_geometry(center,axis,sign,plane,levels,style,quads=True)
    ev,ef=profile_geometry(center,axis,sign,plane,[(0.,r+gap),(depth+axial_gap,end_radius)],style)
    expected=profile_volume(ev,ef)
    if expected<=0:raise ValueError("key coordinate precision insufficient")
    obj=create_mesh(context,"CIC_key_socket" if socket else "CIC_key_peg",v,f,created)
    return obj,expected

def verify_key_order(master,female,males,axis,first_side,insert_axis=None,insert_side=None,
                     seconds=30,pair_budget=10000000):
    """Every moving part against every still-present part, not only master.
    Previously removed parts must leave the workspace. All paths exact on
    represented geometry; no sampled frames.
    """
    start=monotonic()
    if axis not in AXES or first_side not in ("LOWER","UPPER") or len(males) not in (1,2):
        return {"status":"unknown","reason":"invalid_order"}
    if len(males)==2 and (insert_axis not in AXES or insert_axis==axis or insert_side not in ("LOWER","UPPER")):
        return {"status":"unknown","reason":"invalid_insert_order"}
    opposite="LOWER" if first_side=="UPPER" else "UPPER"
    order=[("socket_half",female,axis,first_side),("body",males[0],axis,opposite)]
    if len(males)==2:order.append(("insert",males[1],insert_axis,insert_side))
    steps=[]
    for i,(name,part,ax,side) in enumerate(order):
        fixed=[("master",master)]+[(n,p) for n,p,_,_ in order[i+1:]]
        for obstacle,shape in fixed:
            q=inspect_path(*shape,*part,axis=ax,side=side,
                           seconds=seconds-(monotonic()-start),pair_budget=pair_budget)
            steps.append(dict(part=name,obstacle=obstacle,status=q["status"],reason=q["reason"]))
            if q["status"]!="clear_path":
                return dict(status=q["status"],reason=name+"_vs_"+obstacle+"_"+q["reason"],steps=steps)
    return dict(status="clear_path",reason="all_remaining_parts_clear",steps=steps)

def generate_keys(context,master_obj,female_obj,male_objs,axis,first_side,width,depth,clearance,
                  insert_axis=None,insert_side=None,seconds=30,pair_budget=10000000,style="SQUARE"):
    from .mold_blender import snapshot,create_mesh,remove_obj
    start=monotonic()
    objs=[master_obj,female_obj,*male_objs]
    if any(o is None for o in objs) or len(set(objs))!=len(objs):
        raise ValueError("原型と型を別オブジェクトで指定してください")
    if axis not in AXES or first_side not in ("LOWER","UPPER") or len(male_objs) not in (1,2):
        raise ValueError("型の構成が無効")
    if not np.isfinite([width,depth,clearance]).all() or width<=0 or depth<=0 or clearance<0:
        raise ValueError("キーの幅・深さは正、隙間は0以上")
    if clearance>=width/2:raise ValueError("隙間はキー幅の半分未満")
    if style not in ("SQUARE","TAPER","ROUND"):raise ValueError("キー形状が無効")
    master=snapshot(context,master_obj);female=snapshot(context,female_obj)
    males=[snapshot(context,o) for o in male_objs]
    if not all(len(v) and len(f) for v,f in [master,female,*males]):
        return dict(status="unknown",reason="empty_part")
    def remaining():return seconds-(monotonic()-start)
    initial=verify_key_order(master,female,males,axis,first_side,insert_axis,insert_side,
                             seconds=remaining(),pair_budget=pair_budget)
    if initial["status"]!="clear_path":
        return dict(status=initial["status"],reason="before_keys_"+initial["reason"])
    a=AXES[axis];uv=[k for k in range(3) if k!=a];sign=1 if first_side=="UPPER" else -1
    fv=np.asarray(female[0]);p=float(fv[:,a].min() if sign>0 else fv[:,a].max())
    for mv,_ in males:
        b=np.asarray(mv)
        if float(b[:,a].max() if sign>0 else b[:,a].min())!=p:
            return dict(status="unknown",reason="not_common_planar_interface")
    created=[];keep=[];positions=[];attempts=0;invalid_sites=0;last_invalid=None
    def copy(shape,name):return create_mesh(context,name,*shape,created)
    def bounds(center,half,t0,t1):
        lo=np.zeros(3);hi=np.zeros(3)
        for k,c in zip(uv,center):lo[k]=c-half;hi[k]=c+half
        lo[a]=min(p+sign*t0,p+sign*t1);hi[a]=max(p+sign*t0,p+sign*t1)
        return lo,hi
    def cleanup_since(index,retained=()):
        for o in reversed(created[index:]):
            if o not in retained:remove_obj(o)
        created[index:]=list(retained)
    try:
        receiver=copy(female,"CIC_key_receiver")
        outputs=[]
        for i,shape in enumerate(males):
            male=copy(shape,"CIC_key_male")
            b=np.asarray(shape[0]);lo=np.maximum(b.min(0),fv.min(0));hi=np.minimum(b.max(0),fv.max(0))
            # Candidate grid strictly inside overlap AABB, with an extra
            # half-width reserve. Actual material occupancy checked below.
            edge=width+clearance
            ranges=[np.linspace(lo[k]+edge,hi[k]-edge,5) if hi[k]-lo[k]>=2*edge else [] for k in uv]
            centers=[(float(np.float32(x)),float(np.float32(y))) for x in ranges[0] for y in ranges[1]]
            # Prefer well-spaced keys; deterministic tie ordering.
            needed=2 if len(males)==1 else 1
            chosen=[]
            for _ in range(needed):
                centers.sort(key=lambda c:(-min((sum((x-y)**2 for x,y in zip(c,d)) for d in positions),default=0.),c))
                accepted=False
                for c in centers:
                    if remaining()<=0:return dict(status="unknown",reason="time_limit",attempts=attempts)
                    if any(max(abs(x-y) for x,y in zip(c,d))<2*(width+clearance) for d in positions):continue
                    attempts+=1;mark=len(created);retained=[]
                    try:
                        # The root penetrates into male material; the socket
                        # extends beyond the tip. Verify volumes against actual
                        # Float32 cutter bounds rather than nominal dimensions.
                        peg,pe=key_tool(context,c,axis,sign,p,width,depth,clearance,style,False,created)
                        socket,se=key_tool(context,c,axis,sign,p,width,depth,clearance,style,True,created)
                        bv=volume(male);rv=volume(receiver)
                        new_male=boolean_piece(context,male,peg,"UNION","Mold_Keyed_Peg",created)
                        new_receiver=boolean_piece(context,receiver,socket,"DIFFERENCE","Mold_Keyed_Socket",created)
                        # Check expected exposed peg and socket volumes.
                        # Additional reserve probes verify the region is
                        # supported by actual material on both sides.
                        def full_material(obj,t0,t1):
                            l,h=bounds(c,width/2+clearance+width/4,t0,t1)
                            probe=box(context,l,h,"CIC_key_support",created)
                            intersection=boolean_piece(context,obj,probe,"INTERSECT","CIC_key_support_check",created)
                            expected=volume(probe);actual=volume(intersection)
                            return expected>0 and abs(actual-expected)<=max(expected*1e-5,1e-12)
                        if not full_material(male,-depth,0) or not full_material(receiver,0,depth+clearance+depth/2):
                            continue
                        # Expected exposed volumes use actual rounded profile vertices.
                        if abs(volume(new_male)-bv-pe)>max(pe*1e-4,abs(bv)*1e-7):continue
                        if abs(rv-volume(new_receiver)-se)>max(se*1e-4,abs(rv)*1e-7):continue
                        # Boolean may create degenerate triangles at a particular
                        # site. Reject that actual output and try another site
                        # instead of accepting it and failing the whole layout.
                        if style!="SQUARE":
                            bad=None
                            for obj in (new_male,new_receiver):
                                sv,sf=snapshot(context,obj)
                                check=inspect_master(sv,sf,axis=axis,mode="LOWER",
                                    seconds=remaining(),pair_budget=pair_budget)
                                if check["status"]=="unknown":
                                    bad=check["reason"];break
                            if bad:
                                invalid_sites+=1;last_invalid=bad;continue
                        retained=[new_male,new_receiver]
                    except (ValueError,RuntimeError):
                        pass
                    finally:cleanup_since(mark,retained)
                    if retained:
                        male,receiver=retained
                        positions.append(c);chosen.append(c);accepted=True;break
                if not accepted:
                    return dict(status="unknown" if invalid_sites else "no_candidate",reason=("invalid_boolean_sites_"+str(last_invalid)) if invalid_sites else "no_supported_key_site",attempts=attempts,invalid_sites=invalid_sites)
            outputs.append(male)
        actual=verify_key_order(master,snapshot(context,receiver),[snapshot(context,o) for o in outputs],
                                axis,first_side,insert_axis,insert_side,seconds=remaining(),pair_budget=pair_budget)
        if actual["status"]!="clear_path":
            return dict(status=actual["status"],reason="after_keys_"+actual["reason"],attempts=attempts,steps=actual["steps"])
        keep=[receiver,*outputs]
        for j,o in enumerate(keep):
            o.name="Mold_Keyed_Socket" if j==0 else ("Mold_Keyed_Insert" if j==2 else "Mold_Keyed_Body")
            o["cic_key_candidate"]=True;o["cic_key_style"]=style;o.display_type="WIRE"
            o.color=(1.,.7,.1,1.) if j==2 else (.25,.65,1.,1.)
        return dict(status="clear_path",reason="verified_key_candidate",female=receiver,males=outputs,
                    positions=positions,attempts=attempts,steps=actual["steps"])
    finally:
        for o in reversed(created):
            if o not in keep:remove_obj(o)
