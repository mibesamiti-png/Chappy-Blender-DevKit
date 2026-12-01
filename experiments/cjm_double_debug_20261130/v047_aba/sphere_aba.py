"""Three-slice coaxial spherical fork hinge; no new runtime dependency."""
import math
from . import sphere_math as sm

def plan(radius,gap,band,prong,pin,clearance,wall,segments,thickness_a,width_b,thickness_b):
    if not all(math.isfinite(v) and v>0 for v in (radius,gap,band,prong,pin,clearance,wall,thickness_a,width_b,thickness_b)):
        raise ValueError('ABA: 寸法は有限の正値にしてください')
    if not isinstance(segments,int) or not 24<=segments<=128:
        raise ValueError('ABA: 円周分割は24～128')
    h=band/2; a=h+gap; r=pin/2; hole=r+clearance/2
    c=math.cos(math.pi/segments)
    if hole*c<=r or (hole+wall)/c>=radius:
        raise ValueError('ABA: 軸穴の隙間・肉厚不足')
    far=math.sqrt(radius**2-((hole+wall)/c)**2)
    inner=a+.05;outer=inner+prong
    if outer>=far or width_b/2>=h-.025:
        raise ValueError('ABA: 球片内に腕幅が収まりません')
    def root(z,t):
        bound=math.sqrt(radius**2-z*z)*c*c
        start=hole+.05
        if math.hypot(start,t/2)>=bound:
            raise ValueError('ABA: 腕根元の肉厚不足')
        return (start+math.sqrt(bound**2-(t/2)**2))/2
    return dict(radius=radius,h=h,a=a,far=far,r=r,hole=hole,n=segments,inner=inner,outer=outer,
                root_a=root(outer,thickness_a),root_b=root(width_b/2,thickness_b),
                ta=thickness_a,tb=thickness_b,wb=width_b)

def ring(p,z0,z1,sign=1):
    R=p['radius'];n=p['n'];a,b=math.asin(z0/R),math.asin(z1/R)
    count=max(3,math.ceil((b-a)*n/(2*math.pi)))
    profile=[(R*math.cos(a+(b-a)*i/count),R*math.sin(a+(b-a)*i/count)) for i in range(count+1)]
    profile[0]=(math.sqrt(R*R-z0*z0),z0)
    profile[-1]=(math.sqrt(R*R-z1*z1),z1)
    profile.extend([(p['hole'],z1),(p['hole'],z0)])
    return sm.lathe(profile,n,sign)

def pin_mesh(p):
    # Recessed straight through-pin. No retention claim; use a real fastener
    # or an assembly-specific retention solution if required.
    r=p['r'];f=p['far']-.05
    return sm.lathe([(r,-f),(r,f),(0,f),(0,-f)],p['n'])

def grid_beam(xs,zs,cells,t):
    """Boundary of rectangular cells in radial/axial plane, extruded in tangent.
    Shared internal faces cancel exactly; no T junction or Boolean for the fork."""
    vs=[];ids={};boundary={}
    def v(x,y,z):
        key=(x,y,z)
        if key not in ids:ids[key]=len(vs);vs.append(key)
        return ids[key]
    for i,j in cells:
        x,X=xs[i:i+2];z,Z=zs[j:j+2];y,Y=-t/2,t/2
        q=[v(x,y,z),v(X,y,z),v(X,Y,z),v(x,Y,z),v(x,y,Z),v(X,y,Z),v(X,Y,Z),v(x,Y,Z)]
        for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
            face=tuple(q[k] for k in f);key=tuple(sorted(face))
            if key in boundary:del boundary[key]
            else:boundary[key]=face
    fs=list(boundary.values());used=sorted(set(i for f in fs for i in f));remap={v:i for i,v in enumerate(used)}
    return [vs[i] for i in used],[tuple(remap[i] for i in f) for f in fs]

def fork_mesh(p,end,bridge):
    if not math.isfinite(end) or not math.isfinite(bridge) or bridge<=p['radius'] or end<=bridge+.05:
        raise ValueError('ABA: 球面外に二股を結合する長さが必要です')
    i,o=p['inner'],p['outer']
    return grid_beam([p['root_a'],bridge,end],[-o,-i,i,o],[(0,0),(0,2),(1,0),(1,1),(1,2)],p['ta'])

def center_arm(p,end):
    if not math.isfinite(end) or end<=p['radius']+.05:
        raise ValueError('ABA: B側の腕長不足')
    return grid_beam([p['root_b'],end],[-p['wb']/2,p['wb']/2],[(0,0)],p['tb'])

def settings_plan(s):
    return plan(s.radius,s.gap,s.aba_band,s.aba_prong,s.pin_diameter,s.pin_clearance,s.wall,s.segments,s.thickness_a,s.width_b,s.thickness_b)

def build(context,s,col,preview=False):
    from mathutils import Vector,Matrix
    from . import sphere_joint as sj
    from .hinge_maker import face_hinge as fh
    from .geometry_ops import solid,stage,union_checked,intersect_volume
    p=settings_plan(s);origin,rot=sj.basis(context,s)
    mat=Matrix.Translation(origin)@rot.to_4x4();axis=rot@Vector((0,0,1))
    if not s.minimum<=s.angle<=s.maximum:raise ValueError('可動角度の設定が不正です')
    if s.attach and (s.object_a is None or s.object_b is None or s.object_a==s.object_b):
        raise ValueError('A/B別々の面を登録してください')
    out=[]
    for name in ('A','B'):
        direction=Vector((0,1 if name=='A' else -1,0))
        end_radius=s.radius+(s.length_a if name=='A' else s.length_b)
        end=origin+rot@(direction*end_radius)
        if s.attach:
            center,normal,_=fh._face(s,name);end=center-normal*s.embed
            local=rot.transposed()@(end-origin)
            # First release: symmetric fork and centered attachment.
            if abs(local.z)>1e-4:raise ValueError('ABA: 登録面の埋め込み位置を球体中心の軸方向高さに合わせてください')
            direction=Vector((local.x,local.y,0));end_radius=direction.length
            if end_radius<1e-8:raise ValueError('ABA: 登録面が軸上です')
            direction.normalize()
        side=Vector((-direction.y,direction.x,0))
        if name=='A':
            bridge=s.radius+max(.25,s.relief_clearance+.1 if s.attach and s.relief else .25)
            geo=fork_mesh(p,end_radius,bridge)
        else:geo=center_arm(p,end_radius)
        vs,fs=geo
        vertices=[origin+rot@(direction*r+side*y+Vector((0,0,z))) for r,y,z in vs]
        core=fh._link_new_mesh('CJM_ABA_'+name,vertices,fs,col)
        context.view_layer.update();solid(core)
        shells=[ring(p,p['a'],p['far'],-1),ring(p,p['a'],p['far'])] if name=='A' else [ring(p,-p['h'],p['h'])]
        for i,geo in enumerate(shells):
            part=sj.mesh(col,'CJM_ABA_slice_'+name+str(i),geo,mat,name)
            context.view_layer.update();union_checked(core,part)
        if s.attach:
            body=stage(context,getattr(s,'object_'+name.lower()),col,'CJM_ABA_body_'+name)
            if s.relief:sj.relief_body(context,s,col,body,mat,end,origin)
            else:
                reserve=fh._make_cylinder('CJM_ABA_reserved',origin,axis,p['radius'],p['radius']*2,col,p['n'])
                try:
                    context.view_layer.update()
                    if intersect_volume(context,body,reserve,col)>max(1e-10,solid(body)*1e-8):
                        raise ValueError('ABA: 本体が球体保護範囲と重なります')
                finally:fh._remove(reserve)
            union_checked(body,core);core=body
        if fh._mesh_components(core.data)!=1:raise ValueError('ABA: 部品が分離しています')
        core['cjm_sphere_role']=name;core['cjm_mechanism']=sj.MODE
        core['cjm_sphere_neutral']=[v for row in core.matrix_world for v in row];out.append(core)
    out.append(sj.mesh(col,'CJM_ABA_Pin',pin_mesh(p),mat,'PIN'))
    for o in out:solid(o)
    col['cjm_sphere_center']=tuple(origin);col['cjm_sphere_axis']=tuple(axis)
    col['cjm_sphere_mode']='FREE';col['cjm_sphere_layout']='ABA'
    col['cjm_sphere_min']=s.minimum;col['cjm_sphere_max']=s.maximum
    if s.inspect:sj.check(context,col,out)
    sj.pose(context,col,out,s.angle)
    if preview:
        for o in out:o.display_type='WIRE';o.hide_render=True
    return out
