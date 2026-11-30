"""Split sphere, coaxial pin and bore via explicit closed surfaces of revolution.
All clearances are internal units; pin_clearance is diametral, not radial.
No bpy dependency. A is negative local Z; B positive local Z.
"""
import math
from dataclasses import dataclass

@dataclass(frozen=True)
class Spec:
    radius:float=4.; gap:float=.4; split:float=0.; pin_diameter:float=2.; pin_clearance:float=.4
    wall:float=1.; tip_clearance:float=.4; pin_length:float=0.; mode:str='A'; bore:str='BLIND'; segments:int=48
    shoulder:bool=False; shoulder_diameter:float=3.; shoulder_thickness:float=.4


def plan(s):
    vals=(s.radius,s.gap,s.split,s.pin_diameter,s.pin_clearance,s.wall,s.tip_clearance,s.pin_length,s.shoulder_diameter,s.shoulder_thickness)
    if not all(math.isfinite(v) for v in vals):raise ValueError('有限の寸法を指定してください')
    if min(s.radius,s.pin_diameter,s.pin_clearance,s.wall,s.tip_clearance,s.gap)<=0 or s.pin_length<0:raise ValueError('寸法・隙間は正値が必要です')
    if s.mode not in ('A','B','FREE') or s.bore not in ('BLIND','THROUGH') or not 24<=s.segments<=128:raise ValueError('軸方式・解像度が不正です')
    if s.shoulder and (s.mode=='FREE' or s.bore!='BLIND' or s.shoulder_diameter<=s.pin_diameter or s.shoulder_thickness<=0):raise ValueError('肩付き軸は一体型・止まり穴のみ対応')
    r=s.pin_diameter/2;hole=r+s.pin_clearance/2
    head=s.shoulder_diameter/2 if s.shoulder else r
    outer_hole=head+s.pin_clearance/2
    if hole*math.cos(math.pi/s.segments)<=r or outer_hole*math.cos(math.pi/s.segments)<=head:raise ValueError('分割数に対して軸の隙間が小さすぎます')
    if outer_hole+s.wall>=s.radius:raise ValueError('軸受けの外周肉厚が不足しています')
    # Half coordinate t = sign * z, measured from original sphere centre.
    # Constrain bore depth by the sphere at its outer corner, plus wall.
    # Account for faceting of the regular polygon in angular directions.
    radial_limit=(outer_hole+s.wall)/math.cos(math.pi/s.segments)
    if radial_limit>=s.radius:raise ValueError('球面の肉厚が不足しています')
    end=math.sqrt(s.radius*s.radius-radial_limit**2)
    sides={}
    for name,sign in [('A',-1),('B',1)]:
        face=s.gap/2+sign*s.split
        # A negative face value is valid for an asymmetric split.
        if abs(face)>=end:raise ValueError('分割位置に必要な軸受け肉厚がありません')
        female=s.mode!=name
        far=end if female and s.bore=='THROUGH' else s.radius
        bore_end=end if s.bore=='THROUGH' else min(end,math.sqrt(s.radius*s.radius-outer_hole*outer_hole)-s.wall)
        # Explicit spherical distance clearance at the blind end; conservative box corner.
        if female and bore_end-face<=s.tip_clearance+.1:raise ValueError('受け穴の深さが不足しています')
        sides[name]=dict(sign=sign,face=face,far=far,bore_end=bore_end,female=female)
    if s.mode=='FREE':
        maxlen=2*min(v['bore_end']-v['face']-s.tip_clearance for v in sides.values())+s.gap
    else:
        rec=sides['B' if s.mode=='A' else 'A'];maxlen=s.gap+rec['bore_end']-rec['face']-s.tip_clearance
    length=s.pin_length or maxlen
    if length<=s.gap+.1 or length>maxlen+1e-9:raise ValueError('軸長が受け穴の有効深さを超えています')
    if s.shoulder and length-s.gap<=s.shoulder_thickness+s.tip_clearance:raise ValueError('返し頭の収納深さが不足しています')
    return dict(s=s,sides=sides,r=r,hole=hole,head=head,outer_hole=outer_hole,length=length)


def lathe(profile,n,sign=1):
    # Ordered profile travels up the outer wall, then back along the interior.
    vertices=[];rings=[];faces=[]
    for r,z in profile:
        ids=[]
        for i in range(n if r>1e-12 else 1):
            a=2*math.pi*i/n;ids.append(len(vertices));vertices.append((r*math.cos(a),r*math.sin(a),z*sign))
        rings.append(ids)
    for a,b in zip(rings,rings[1:]+rings[:1]):
        if len(a)==len(b)==1:continue
        for i in range(n):
            j=(i+1)%n
            f=([a[0],b[j],b[i]] if len(a)==1 else [a[i],a[j],b[0]] if len(b)==1 else [a[i],a[j],b[j],b[i]])
            faces.append(tuple(f if sign==1 else f[::-1]))
    return vertices,faces


def half_mesh(p,name):
    s=p['s'];q=p['sides'][name];face,far=q['face'],q['far'];r=s.radius
    a,b=math.asin(face/r),math.asin(far/r)
    # Keep exact face/through end rings; use angular latitude sampling.
    count=max(3,math.ceil((b-a)*s.segments/(2*math.pi)))
    profile=[(r*math.cos(a+(b-a)*i/count),r*math.sin(a+(b-a)*i/count)) for i in range(count+1)]
    profile[0]=(math.sqrt(r*r-face*face),face)
    profile[-1]=(math.sqrt(max(0,r*r-far*far)),far)
    if q['female']:
        h=p['hole'];end=q['bore_end']
        if s.bore=='THROUGH':profile += [(h,far),(h,face)]
        else:
            profile += [(0.,end)]
            if s.shoulder:
                tip=face+p['length']-s.gap
                start=tip-s.shoulder_thickness-s.tip_clearance
                ceiling=tip+s.tip_clearance
                profile[-1]=(0.,ceiling)
                profile += [(p['outer_hole'],ceiling),(p['outer_hole'],start),(h,start)]
            else:profile += [(h,end)]
            profile += [(h,face)]
    else:
        tip=face-p['length'];profile += [(0.,tip)]
        if s.shoulder:
            profile += [(p['head'],tip),(p['head'],tip+s.shoulder_thickness),(p['r'],tip+s.shoulder_thickness)]
        else:profile += [(p['r'],tip)]
        profile += [(p['r'],face)]
    return lathe(profile,s.segments,q['sign'])


def pin_mesh(p):
    s=p['s'];a=p['sides']['A']['face'];b=p['sides']['B']['face'];z=(b-a)/2;l=p['length']/2;r=p['r']
    return lathe([(r,z-l),(r,z+l),(0,z+l),(0,z-l)],s.segments)


def arm_plan(p,name,width,thickness,length):
    s=p['s'];q=p['sides'][name];face=q['face'];far=q['far'];z=face+width/2+.05
    if not all(math.isfinite(x) and x>0 for x in (width,thickness,length)):raise ValueError('腕の寸法が不正です')
    if z+width/2>=far:raise ValueError('腕の軸方向幅が球片に収まりません')
    surface=math.sqrt(s.radius**2-max(abs(z-width/2),abs(z+width/2))**2)*math.cos(math.pi/s.segments)**2
    # No beam crosses the axial split or reaches the pin/hole interior.
    inner=p['outer_hole']+.05 if q['female'] else p['r']+.05
    if math.hypot(inner,thickness/2)>=surface:raise ValueError('腕を接続する球面の余裕が不足しています')
    start=(inner+math.sqrt(surface**2-(thickness/2)**2))/2
    return start,s.radius+length,q['sign']*z


def centered_arm(p,name,width,thickness,length,offset=0.,transition_start=0.,smoothness=6,end_radius=None):
    """Closed radial beam with a straight root and shifted distal section.

    Coordinates are (radial, tangent, axial). Offset is absolute local Z
    relative to the original sphere center, not the split position.
    Transition begins beyond the true sphere radius, preserving the old
    protected root. No bpy or new external dependency.
    """
    r0,default_end,z0=arm_plan(p,name,width,thickness,length)
    radius=p['s'].radius;r1=default_end if end_radius is None else end_radius
    if not all(math.isfinite(x) for x in (offset,transition_start,r1)) or transition_start<0:
        raise ValueError('中央寄せの設定が不正です')
    if not isinstance(smoothness,int) or not 1<=smoothness<=16:
        raise ValueError('中央寄せの分割数が不正です')
    bend=radius+max(.05,transition_start)
    if r1<=bend+.05:raise ValueError('球面外側に中央寄せする長さが不足しています')
    sections=[(r0,z0),(bend,z0)]
    for i in range(1,smoothness+1):
        u=i/smoothness;weight=u*u*(3-2*u)
        sections.append((bend+(r1-bend)*u,z0+(offset-z0)*weight))
    vertices=[];faces=[(3,2,1,0)]
    for r,z in sections:
        vertices.extend([(r,-thickness/2,z-width/2),(r,thickness/2,z-width/2),
                         (r,thickness/2,z+width/2),(r,-thickness/2,z+width/2)])
    for k in range(len(sections)-1):
        for j in range(4):
            a=4*k+j;b=4*k+(j+1)%4
            faces.append((a,b,b+4,a+4))
    n=len(vertices)-4;faces.append(tuple(range(n,n+4)))
    return vertices,faces


def relief_mesh(radius, clearance, segments=48):
    """Circumscribed spherical relief. Clearance is radial, not diametral.

    Inflate the vertex radius to compensate both latitude and longitude
    tessellation. The convex faceted tool contains the requested ideal sphere.
    The extra stock removal is bounded by the inflated vertex radius.
    """
    if (not all(math.isfinite(x) for x in (radius,clearance)) or radius<=0 or clearance<0
            or not isinstance(segments,int) or not 24<=segments<=128):
        raise ValueError('球面逃げの寸法・分割数が不正です')
    rings=math.ceil(segments/2)
    outer=(radius+clearance)/(math.cos(math.pi/segments)*math.cos(math.pi/(2*rings)))
    profile=[(0.,-outer)]
    for i in range(1,rings):
        a=-math.pi/2+math.pi*i/rings
        profile.append((outer*math.cos(a),outer*math.sin(a)))
    profile.append((0.,outer))
    return lathe(profile,segments),outer
