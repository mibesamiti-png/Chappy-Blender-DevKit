"""CJM split sphere hinge: separate mode, staged generation, existing checked operations."""
import math
import bpy,bmesh
from bpy.types import Operator,Panel,PropertyGroup
from bpy.props import EnumProperty,FloatProperty,BoolProperty,IntProperty,StringProperty,PointerProperty,FloatVectorProperty
from mathutils import Vector,Matrix
from . import ui,sphere_math as sm
from .hinge_maker import face_hinge as fh
from .geometry_ops import solid,stage,union_checked,intersect_volume,cut_checked
from .common_tools import restore_selection
from .swap_joint import frame

MODE='SPHERE_SPLIT_HINGE'

def spec(s):
    return sm.Spec(s.radius,s.gap,s.split,s.pin_diameter,s.pin_clearance,s.wall,s.tip_clearance,0 if s.auto_length else s.pin_length,s.pin_mode,s.bore,s.segments,s.shoulder,s.shoulder_diameter,s.shoulder_thickness)

class CJM_SphereSettings(PropertyGroup):
    radius:FloatProperty(name='球体半径',default=4,min=.5,max=1000)
    gap:FloatProperty(name='分割面の隙間（総幅）',default=.4,min=.01,max=100)
    split:FloatProperty(name='分割位置',default=0,min=-1000,max=1000)
    pin_mode:EnumProperty(name='軸の取り付け',items=[('A','A側一体',''),('B','B側一体',''),('FREE','独立軸','')],default='A')
    pin_diameter:FloatProperty(name='軸直径',default=2,min=.1,max=100)
    pin_clearance:FloatProperty(name='軸穴の直径差',default=.4,min=.01,max=20)
    wall:FloatProperty(name='最低肉厚',default=1,min=.1,max=100)
    tip_clearance:FloatProperty(name='軸端の隙間',default=.4,min=.01,max=100)
    bore:EnumProperty(name='受け穴',items=[('BLIND','止まり穴',''),('THROUGH','貫通穴','球の外端に平面ができます')],default='BLIND')
    auto_length:BoolProperty(name='軸長自動',default=True)
    pin_length:FloatProperty(name='軸長（隙間を含む）',default=2,min=.1,max=1000)
    shoulder:BoolProperty(name='肩付き軸（挿入性未検証）',default=False)
    shoulder_diameter:FloatProperty(name='返し頭直径',default=3,min=.1,max=100)
    shoulder_thickness:FloatProperty(name='返し頭厚み',default=.4,min=.05,max=100)
    segments:IntProperty(name='円周分割',default=48,min=24,max=128)
    axis:EnumProperty(name='軸方向',items=[(x,x,'') for x in 'XYZ'],default='X')
    reverse:BoolProperty(name='軸方向反転',default=False)
    custom_axis:BoolProperty(name='任意軸ベクトル',default=False)
    axis_vector:FloatVectorProperty(name='軸ベクトル',size=3,default=(1,0,0))
    center:FloatVectorProperty(name='関節中心',size=3,subtype='XYZ')
    use_cursor:BoolProperty(name='3Dカーソルを中心に使用',default=True)
    arms:BoolProperty(name='接続腕',default=True)
    common:BoolProperty(name='A/B共通寸法',default=True)
    length_a:FloatProperty(name='A 腕長',default=3,min=.1,max=1000)
    width_a:FloatProperty(name='A 腕幅（回転軸方向）',default=2,min=.1,max=100)
    thickness_a:FloatProperty(name='A 腕厚',default=2,min=.1,max=100)
    length_b:FloatProperty(name='B 腕長',default=3,min=.1,max=1000)
    width_b:FloatProperty(name='B 腕幅（回転軸方向）',default=2,min=.1,max=100)
    thickness_b:FloatProperty(name='B 腕厚',default=2,min=.1,max=100)
    center_arms:BoolProperty(name='接続腕の中央寄せ',default=True)
    offset_a:FloatProperty(name='A 先端位置（軸方向）',default=0,min=-1000,max=1000)
    offset_b:FloatProperty(name='B 先端位置（軸方向）',default=0,min=-1000,max=1000)
    transition_start:FloatProperty(name='中央寄せ開始（球面からの距離）',default=0,min=0,max=1000)
    smoothness:IntProperty(name='中央寄せの滑らかさ',default=6,min=1,max=16)
    attach:BoolProperty(name='登録面の本体へ結合（複製）',default=False)
    relief:BoolProperty(name='球面逃げ加工（試作）',default=False)
    relief_clearance:FloatProperty(name='球面逃げクリアランス（半径方向）',default=.4,min=0,max=100)
    embed:FloatProperty(name='本体への埋め込み',default=.8,min=.05,max=100)
    object_a:PointerProperty(type=bpy.types.Object)
    object_b:PointerProperty(type=bpy.types.Object)
    face_a:IntProperty(default=-1);face_b:IntProperty(default=-1)
    signature_a:StringProperty(default='');signature_b:StringProperty(default='')
    minimum:FloatProperty(name='最小角度',default=0,min=-180,max=180)
    maximum:FloatProperty(name='最大角度',default=90,min=-180,max=180)
    angle:FloatProperty(name='表示角度',default=0,min=-180,max=180)
    inspect:BoolProperty(name='生成時の干渉検査',default=True)
    status:StringProperty(default='')
    result:PointerProperty(type=bpy.types.Collection)
    preview:PointerProperty(type=bpy.types.Collection)


def basis(context,s):
    origin=context.scene.cursor.location.copy() if s.use_cursor else Vector(s.center)
    if s.custom_axis:
        axis=Vector(s.axis_vector)
        if axis.length<1e-8 or not all(math.isfinite(x) for x in axis):raise ValueError('軸ベクトルが不正です')
        rot=axis.normalized().to_track_quat('Z','Y').to_matrix()
    else:rot=frame(s.axis)
    if s.reverse:rot=rot@Matrix.Rotation(math.pi,3,'X')
    return origin,rot


def mesh(col,name,geo,matrix,role):
    o=fh._link_new_mesh(name,*geo,col);o.matrix_world=matrix;o['cjm_mechanism']=MODE;o['cjm_sphere_role']=role;return o


def relief_body(context,s,col,body,mat,end,origin):
    """Cut only a staged body, never the source or the generated bearing.
    Refuse severed bodies, lost endpoint or uncertain residual overlap.
    """
    geo,outer=sm.relief_mesh(s.radius,s.relief_clearance,s.segments)
    if (end-origin).length<=outer+1e-5:
        raise ValueError('球面逃げが腕の埋め込み位置に達します。関節位置・埋め込みを調整してください')
    if fh._mesh_components(body.data)!=1:
        raise ValueError('逃げ加工対象の本体は一体のメッシュにしてください')
    before=solid(body);tol=max(1e-10,before*1e-8)
    def tool():
        o=fh._link_new_mesh('CJM_Sphere_relief_tool',*geo,col);o.matrix_world=mat
        context.view_layer.update();solid(o);return o
    reserve=tool()
    try:
        overlap=intersect_volume(context,body,reserve,col)
        if overlap>tol:
            cut_checked(body,reserve)
            if fh._mesh_components(body.data)!=1:
                raise ValueError('球面逃げ加工で本体が分離しました')
            removed=before-solid(body)
            if abs(removed-overlap)>max(1e-8,before*1e-6):
                raise ValueError('球面逃げの切削体積が一致しません')
        else:removed=0.
    finally:fh._remove(reserve)
    # Fresh tool: cut_checked consumes the first one.
    reserve=tool()
    try:
        if intersect_volume(context,body,reserve,col)>tol:
            raise ValueError('球面逃げ加工後に干渉が残っています')
    finally:fh._remove(reserve)
    body['cjm_sphere_relief_removed']=removed
    body['cjm_sphere_relief_radius']=outer
    return removed


def build(context,s,col,preview=False):
    p=sm.plan(spec(s));origin,rot=basis(context,s);mat=Matrix.Translation(origin)@rot.to_4x4();axis=rot@Vector((0,0,1))
    if not s.minimum<=s.maximum or not s.minimum<=s.angle<=s.maximum:raise ValueError('可動角度の設定が不正です')
    if s.attach and (not s.arms or s.object_a is None or s.object_b is None or s.object_a==s.object_b):raise ValueError('A/B別々の面を登録し接続腕を有効にしてください')
    out=[]
    for name in ('A','B'):
        core=mesh(col,'CJM_Sphere_'+name,sm.half_mesh(p,name),mat,name)
        context.view_layer.update();solid(core)
        if s.arms:
            k='a' if s.common else name.lower()
            w,t,L=(getattr(s,x+'_'+k) for x in ('width','thickness','length'))
            r0,r1,z=sm.arm_plan(p,name,w,t,L)
            direction=Vector((0,1 if name=='A' else -1,0))
            offset=getattr(s,'offset_'+name.lower());end_radius=r1
            if s.attach:
                center,normal,_=fh._face(s,name);end=center-normal*s.embed
                local=rot.transposed()@((end if s.center_arms else center)-origin)
                direction=Vector((local.x,local.y,0))
                if direction.length<1e-8:raise ValueError('登録面が軸上です')
                direction.normalize()
                if s.center_arms:
                    local=rot.transposed()@(end-origin);end_radius=local.dot(direction);offset=local.z
            else:end=origin+rot@(direction*r1+Vector((0,0,z)))
            if s.center_arms:
                vs,fs=sm.centered_arm(p,name,w,t,L,offset,s.transition_start,s.smoothness,end_radius)
                side=Vector((-direction.y,direction.x,0))
                vertices=[origin+rot@(direction*r+side*y+Vector((0,0,ax))) for r,y,ax in vs]
                arm=fh._link_new_mesh('CJM_Sphere_arm_centered',vertices,fs,col)
            else:
                start=origin+rot@(direction*r0+Vector((0,0,z)))
                if s.attach and abs((rot.transposed()@(end-origin)).z-z)>1e-4:raise ValueError('中央寄せOFF：登録面の埋め込み位置を球片の腕中心と同じ軸方向高さに合わせてください')
                if (end-start).dot(rot@direction)<=.05:raise ValueError('接続面が近すぎます')
                arm=fh._make_beam('CJM_Sphere_arm',start,end,axis,w,t,col)
            context.view_layer.update();union_checked(core,arm)
        if s.attach:
            body=stage(context,getattr(s,'object_'+name.lower()),col,'CJM_Sphere_body_'+name)
            if s.relief:
                relief_body(context,s,col,body,mat,end,origin)
            else:
                reserve=fh._make_cylinder('CJM_Sphere_reserved',origin,axis,p['s'].radius,p['s'].radius*2,col,p['s'].segments)
                try:
                    context.view_layer.update()
                    if intersect_volume(context,body,reserve,col)>max(1e-10,solid(body)*1e-8):raise ValueError('本体が球体・軸の保護範囲と重なります（球面逃げ加工を確認してください）')
                finally:fh._remove(reserve)
            union_checked(body,core);core=body;core['cjm_sphere_role']=name;core['cjm_mechanism']=MODE
        if fh._mesh_components(core.data)!=1:raise ValueError('球片が複数部品に分離しています')
        core['cjm_sphere_neutral']=[v for row in core.matrix_world for v in row];out.append(core)
    if s.pin_mode=='FREE':out.append(mesh(col,'CJM_Sphere_Pin',sm.pin_mesh(p),mat,'PIN'))
    for o in out:solid(o)
    col['cjm_sphere_center']=tuple(origin);col['cjm_sphere_axis']=tuple(axis);col['cjm_sphere_mode']=s.pin_mode
    col['cjm_sphere_min']=s.minimum;col['cjm_sphere_max']=s.maximum
    if s.inspect:check(context,col,out)
    pose(context,col,out,s.angle)
    if preview:
        for o in out:o.display_type='WIRE';o.hide_render=True
    return out


def neutral(o):
    q=list(o['cjm_sphere_neutral']);return Matrix([q[i:i+4] for i in range(0,16,4)])
def pose(context,col,objects,angle):
    origin=Vector(col['cjm_sphere_center']);axis=Vector(col['cjm_sphere_axis']);b=next(o for o in objects if o.get('cjm_sphere_role')=='B')
    b.matrix_world=Matrix.Translation(origin)@Matrix.Rotation(math.radians(angle),4,axis)@Matrix.Translation(-origin)@neutral(b);context.view_layer.update()

def check(context,col,objects):
    a,b=(next(o for o in objects if o.get('cjm_sphere_role')==k) for k in ('A','B'))
    old=b.matrix_world.copy();lo,hi=col['cjm_sphere_min'],col['cjm_sphere_max'];n=max(1,math.ceil((hi-lo)/15));peak=0.
    pairs=[(a,b)]
    if col['cjm_sphere_mode']=='FREE':
        pin=next(o for o in objects if o.get('cjm_sphere_role')=='PIN');pairs += [(a,pin),(b,pin)]
    try:
        for i in range(n+1):
            ang=lo+(hi-lo)*i/n;pose(context,col,objects,ang)
            for x,y in pairs:
                v=intersect_volume(context,x,y,col);peak=max(peak,v)
                if v>max(1e-10,min(solid(x),solid(y))*1e-8):raise ValueError(f'{ang:.1f}°: 部品干渉 {v:.6g}')
    finally:b.matrix_world=old;context.view_layer.update()
    col['cjm_sphere_checked_poses']=n+1;col['cjm_sphere_peak_overlap']=peak

class CJM_OT_sphere_capture(Operator):
    bl_idname='cjm.sphere_capture';bl_label='球体ヒンジの面を登録';bl_options={'REGISTER','UNDO'}
    side:EnumProperty(items=[(x,x,'') for x in ('A','B')])
    def execute(self,context):
        try:
            obj=context.edit_object
            if context.mode!='EDIT_MESH' or obj is None:raise ValueError('編集モードで1面を選択してください')
            bm=bmesh.from_edit_mesh(obj.data);bm.faces.index_update();bm.verts.index_update();faces=[f for f in bm.faces if f.select and not f.hide]
            if len(faces)!=1:raise ValueError('1面だけ選択してください')
            s=context.scene.cjm_sphere;k=self.side.lower();f=faces[0]
            setattr(s,'object_'+k,obj);setattr(s,'face_'+k,f.index);setattr(s,'signature_'+k,','.join(str(v.index) for v in f.verts));return {'FINISHED'}
        except Exception as e:self.report({'ERROR'},str(e));return {'CANCELLED'}

class CJM_OT_sphere_generate(Operator):
    bl_idname='cjm.sphere_generate';bl_label='球体分割ヒンジ生成';bl_options={'REGISTER','UNDO'}
    preview:BoolProperty(default=False)
    @classmethod
    def poll(cls,context):return context.mode=='OBJECT' and ui.visible(context,MODE)
    def execute(self,context):
        s=context.scene.cjm_sphere;col=None;selected=tuple(context.selected_objects);active=context.view_layer.objects.active
        try:
            col=fh._make_collection('CJM_Sphere_Preview' if self.preview else 'CJM_Sphere_Result',context.scene)
            out=build(context,s,col,self.preview)
            if self.preview:
                if s.preview:fh._destroy_collection(s.preview)
                s.preview=col
            else:
                if s.preview:fh._destroy_collection(s.preview)
                s.preview=None;s.result=col
            restore_selection(context,selected,active) if self.preview else restore_selection(context,out,out[0])
            s.status=f'生成成功：{len(out)}部品（印刷・抜け止め未検証）';self.report({'INFO'},s.status);return {'FINISHED'}
        except Exception as e:
            if col:fh._destroy_collection(col)
            restore_selection(context,selected,active);s.status=str(e);self.report({'ERROR'},str(e));return {'CANCELLED'}

class CJM_OT_sphere_pose(Operator):
    bl_idname='cjm.sphere_pose';bl_label='角度を適用';bl_options={'REGISTER','UNDO'}
    verify:BoolProperty(default=False)
    def execute(self,context):
        s=context.scene.cjm_sphere;col=s.preview or s.result;selected=tuple(context.selected_objects);active=context.view_layer.objects.active
        try:
            if col is None:raise ValueError('先に生成してください')
            if context.mode!='OBJECT':raise ValueError('オブジェクトモードで実行してください')
            if not col['cjm_sphere_min']<=s.angle<=col['cjm_sphere_max']:raise ValueError('生成時の角度範囲外です')
            out=[o for o in col.objects if o.get('cjm_sphere_role') in ('A','B','PIN')]
            if self.verify:check(context,col,out);s.status='サンプル角度で干渉なし'
            else:pose(context,col,out,s.angle);s.status=f'{s.angle:.1f}°'
            return {'FINISHED'}
        except Exception as e:s.status=str(e);self.report({'ERROR'},str(e));return {'CANCELLED'}
        finally:restore_selection(context,selected,active)

class CJM_OT_sphere_clear(Operator):
    bl_idname='cjm.sphere_clear';bl_label='プレビュー解除';bl_options={'REGISTER','UNDO'}
    def execute(self,context):
        s=context.scene.cjm_sphere
        if s.preview:fh._destroy_collection(s.preview);s.preview=None
        return {'FINISHED'}

class VIEW3D_PT_cjm_sphere(Panel):
    bl_idname='VIEW3D_PT_cjm_sphere';bl_label='球体分割ヒンジ（試作）';bl_space_type='VIEW_3D';bl_region_type='UI';bl_category=ui.CATEGORY;bl_parent_id=ui.ROOT
    @classmethod
    def poll(cls,context):return ui.visible(context,MODE)
    def draw(self,context):
        l=self.layout;s=context.scene.cjm_sphere
        for title,props in [('中心・回転軸',('use_cursor','center','custom_axis','axis_vector','axis','reverse')),('球体・軸',('radius','gap','split','pin_mode','pin_diameter','pin_clearance','wall','tip_clearance','bore','auto_length','pin_length','shoulder','shoulder_diameter','shoulder_thickness','segments')),('接続腕',('arms','common','length_a','width_a','thickness_a','length_b','width_b','thickness_b','center_arms','offset_a','offset_b','transition_start','smoothness','attach','embed','relief','relief_clearance')),('可動域',('minimum','maximum','angle','inspect'))]:
            b=l.box();b.label(text=title)
            for k in props:
                if k=='center' and s.use_cursor or k=='axis_vector' and not s.custom_axis or k=='axis' and s.custom_axis or k=='pin_length' and s.auto_length or k in ('shoulder_diameter','shoulder_thickness') and not s.shoulder or k in ('length_b','width_b','thickness_b') and s.common:continue
                if k in ('offset_a','offset_b','transition_start','smoothness') and (not s.center_arms or not s.arms):continue
                if k in ('offset_a','offset_b') and s.attach:continue
                if k in ('embed','relief','relief_clearance') and not s.attach:continue
                if k=='relief_clearance' and not s.relief:continue
                b.prop(s,k)
            if title=='接続腕' and s.attach:
                if s.center_arms:b.label(text='中央寄せ先は登録面の埋め込み位置',icon='INFO')
                for side in ('A','B'):
                    o=getattr(s,'object_'+side.lower());b.label(text=side+': '+(o.name if o else '未登録'));b.operator('cjm.sphere_capture',text=side+'面を登録').side=side
        try:p=sm.plan(spec(s));l.label(text=f'軸長 {p["length"]:.3f} / 寸法条件OK',icon='CHECKMARK');ok=True
        except ValueError as e:l.label(text=str(e),icon='ERROR');ok=False
        b=l.column();b.enabled=ok and context.mode=='OBJECT';b.operator('cjm.sphere_generate',text='プレビュー生成').preview=True;b.operator('cjm.sphere_generate',text='ジョイント生成').preview=False
        b.operator('cjm.sphere_pose',text='表示角度を適用').verify=False;b.operator('cjm.sphere_pose',text='可動域検査').verify=True;b.operator('cjm.sphere_clear')
        l.label(text='球面逃げは複製のみ / 角度検査は離散サンプル',icon='INFO')
        if s.status:l.label(text=s.status[:80])

CLASSES=(CJM_SphereSettings,CJM_OT_sphere_capture,CJM_OT_sphere_generate,CJM_OT_sphere_pose,CJM_OT_sphere_clear,VIEW3D_PT_cjm_sphere)
