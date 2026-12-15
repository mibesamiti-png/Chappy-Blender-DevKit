"""Blender adapter: ideal directional diagnostics and explicit mold previews."""
import bpy
import numpy as np
from bpy.props import EnumProperty, BoolProperty, FloatProperty, StringProperty, PointerProperty
from .mold import inspect_master, AXES, recommend_split
from .mold_path import inspect_path
from .mold_insert import search_insert, verify_order
from .mold_keys import generate_keys, verify_key_order
from .mold_thickness import inspect_thickness
from .mold_multi import solve_order, search_two_inserts, generate_four_keys
import json
from time import monotonic
from bpy.app.handlers import persistent

_preview={}
_preview_handle=None
PREVIEW_EDGE_LIMIT=16000

def clear_preview(*args):
    _preview.clear()

@persistent
def preview_invalidate(scene,depsgraph):
    if _preview and any(u.is_updated_geometry or u.is_updated_transform for u in depsgraph.updates):
        clear_preview()

@persistent
def preview_reset(*args):
    clear_preview()

def preview_valid(context):
    s=context.scene
    return bool(s and _preview and _preview.get('scene')==s.as_pointer() and
                _preview.get('layer')==context.view_layer.as_pointer() and
                _preview.get('frame')==(s.frame_current,s.frame_subframe))

def preview_update(self,context):
    from . import redraw
    redraw(context)

def capture_preview(context,settings):
    """World-space snapshots only: never transform, hide or duplicate live objects."""
    clear_preview()
    master=settings.master
    if master is None:raise ValueError('原型を指定してください')
    mv,mf=snapshot(context,master)
    if not mf:raise ValueError('原型に面がありません')
    m=np.asarray(mv,dtype=np.float64)
    if not np.isfinite(m).all():raise ValueError('原型座標が無効')
    a=AXES[settings.axis];extent=float(np.ptp(m[:,a]))
    if extent<=0:raise ValueError('原型の軸方向寸法がありません')
    shapes=[]
    sides=[(side,obj) for side,obj in (('LOWER',settings.lower),('UPPER',settings.upper)) if settings.mode in ('TWO',side)]
    if any(o is None or o==master for _,o in sides) or len({o for _,o in sides})!=len(sides):
        raise ValueError('異なる型オブジェクトを指定してください')
    for side,o in sides:
        v,f=snapshot(context,o)
        b=np.asarray(v,dtype=np.float64)
        if not f or not np.isfinite(b).all():raise ValueError('型の座標または面が無効')
        # End position has a visible gap along the extraction axis.
        if side=='LOWER':distance=-(max(0.,float(b[:,a].max()-m[:,a].min()))+extent*.1)
        else:distance=max(0.,float(m[:,a].max()-b[:,a].min()))+extent*.1
        edges=sorted({tuple(sorted((int(i),int(j)))) for face in f for i,j in zip(face,face[1:]+face[:1])})
        count=len(edges)
        if count>PREVIEW_EDGE_LIMIT:
            edges=[edges[int(i)] for i in np.linspace(0,count-1,PREVIEW_EDGE_LIMIT,dtype=int)]
        lines=np.asarray([b[i] for edge in edges for i in edge],dtype=np.float64)
        shapes.append(dict(side=side,lines=lines,distance=distance,total_edges=count,shown_edges=len(edges)))
    scene=context.scene
    _preview.update(scene=scene.as_pointer(),layer=context.view_layer.as_pointer(),
                    frame=(scene.frame_current,scene.frame_subframe),axis=a,shapes=shapes)
    return shapes

def capture_insert_preview(context,settings,key_mode=False):
    """Three staged ghost motions; no mesh or object mutation."""
    clear_preview()
    if key_mode:
        objs=[settings.key_master,settings.key_female,settings.key_body]
        if settings.key_insert:objs.append(settings.key_insert)
        main_axis,first=settings.key_axis,settings.key_first_side
        ia,isd=settings.key_insert_axis,settings.key_insert_side
    else:
        objs=[settings.insert_master,settings.insert_other,settings.insert_body,settings.insert_piece]
        main_axis=settings.insert_main_axis
        first="UPPER" if settings.insert_main_side=="LOWER" else "LOWER"
        ia,isd=settings.insert_axis,settings.insert_side
    if any(o is None for o in objs) or len(set(objs))!=len(objs):
        raise ValueError("候補を生成してください")
    if main_axis not in AXES or first not in ("LOWER","UPPER") or (len(objs)==4 and (ia not in AXES or isd not in ("LOWER","UPPER"))):
        raise ValueError("抜き軸が未設定です")
    shapes=[snapshot(context,o) for o in objs]
    if any(not f or not len(v) or not np.isfinite(v).all() for v,f in shapes):
        raise ValueError("パーツの形状が無効")
    master,other,body=shapes[:3]
    tail=shapes[3:]
    opposite="LOWER" if first=="UPPER" else "UPPER"
    moves=[("OTHER",other,main_axis,first,[master,body,*tail]),
           ("BODY",body,main_axis,opposite,[master,*tail])]
    if tail:moves.append(("INSERT",tail[0],ia,isd,[master]))
    return capture_staged(context,moves,main_axis,"KEYS" if key_mode else "INSERT")

def capture_staged(context,moves,main_axis,kind):
    rows=[]
    for phase,(role,shape,axis,side,remaining) in enumerate(moves):
        v,f=shape;b=np.asarray(v,dtype=np.float64);a=AXES[axis]
        rest=np.concatenate([np.asarray(x[0],dtype=np.float64) for x in remaining])
        gap=max(float(np.ptp(rest[:,a]))*.1,1e-6)
        if side=="LOWER":distance=-(max(0.,float(b[:,a].max()-rest[:,a].min()))+gap)
        else:distance=max(0.,float(rest[:,a].max()-b[:,a].min()))+gap
        edges=sorted({tuple(sorted((int(i),int(j)))) for face in f for i,j in zip(face,face[1:]+face[:1])})
        count=len(edges)
        if count>PREVIEW_EDGE_LIMIT:
            edges=[edges[int(i)] for i in np.linspace(0,count-1,PREVIEW_EDGE_LIMIT,dtype=int)]
        lines=np.asarray([b[i] for edge in edges for i in edge],dtype=np.float64)
        rows.append(dict(side=role,lines=lines,distance=distance,axis=a,phase=phase,
                         total_edges=count,shown_edges=len(edges)))
    scene=context.scene
    _preview.update(scene=scene.as_pointer(),layer=context.view_layer.as_pointer(),
                    frame=(scene.frame_current,scene.frame_subframe),axis=AXES[main_axis],
                    shapes=rows,kind=kind,stages=len(rows))
    return rows

def preview_lines(context):
    if not preview_valid(context):return []
    factor=context.window_manager.cic_mold_preview_factor
    rows=[]
    for row in _preview['shapes']:
        lines=row['lines'].copy()
        phase_factor=max(0.,min(1.,_preview.get('stages',3)*factor-row['phase'])) if 'phase' in row else factor
        lines[:,row.get('axis',_preview['axis'])]+=row['distance']*phase_factor
        rows.append((row['side'],lines))
    return rows

def draw_preview():
    import gpu
    from gpu_extras.batch import batch_for_shader
    rows=preview_lines(bpy.context)
    if not rows:return
    shader=gpu.shader.from_builtin('UNIFORM_COLOR')
    previous=gpu.state.depth_test_get()
    gpu.state.depth_test_set('NONE')
    try:
        shader.bind()
        for side,lines in rows:
            color=(1.,.85,.1,1.) if side in ('INSERT','LI','UI') else ((0.15,0.8,1.,1.) if side in ('LOWER','BODY','LB') else (1.,0.65,0.15,1.))
            shader.uniform_float('color',color)
            batch_for_shader(shader,'LINES',{'pos':lines.astype(np.float32)}).draw(shader)
    finally:gpu.state.depth_test_set(previous)
    return len(rows)


def snapshot(context, obj):
    if obj is None or obj.type!="MESH" or obj.mode!="OBJECT":
        raise ValueError("Object Mode の原型メッシュを選択してください")
    dg=context.evaluated_depsgraph_get()
    e=obj.evaluated_get(dg); m=e.to_mesh()
    try:
        m.calc_loop_triangles()
        v=[tuple(e.matrix_world @ x.co) for x in m.vertices]
        f=[tuple(x.vertices) for x in m.loop_triangles]
    finally: e.to_mesh_clear()
    return v,f

def diagnose(context, obj, settings):
    v,f=snapshot(context,obj)
    result=inspect_master(v,f,axis=settings.axis,
                          plane=None if settings.auto_plane else settings.plane,
                          mode=settings.mode,seconds=context.scene.cic.seconds,
                          pair_budget=context.scene.cic.budget)
    return result,v,f

def create_mesh(context,name,v,f,created):
    mesh=bpy.data.meshes.new(name)
    try:
        mesh.from_pydata(v,[],f); mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        created.append(obj)
        context.scene.collection.objects.link(obj)
        return obj
    except Exception:
        if mesh.users==0:bpy.data.meshes.remove(mesh)
        raise

def remove_obj(obj):
    mesh=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    if mesh and mesh.users==0:bpy.data.meshes.remove(mesh)

def generate(context,v,f,result,margin):
    """Create complementary Boolean preview(s), not certified actual solids.

    All coordinates world-space; do not modify original master. Failed
    creation rolls back every temporary/output object from this call.
    """
    if result["status"] not in ("clear_ideal","blocked"):
        raise ValueError("原型の健全性を確認できないため型を生成しません")
    if not np.isfinite(margin) or margin<=0:raise ValueError("外周余白は正の値")
    a=AXES[result["axis"]]; p=result["plane"]
    lo=np.min(v,axis=0)-margin; hi=np.max(v,axis=0)+margin
    created=[]; outputs=[]
    try:
        master=create_mesh(context,"CIC_temp_master",v,f,created)
        for side in ("LOWER","UPPER"):
            if result["mode"] not in ("TWO",side):continue
            l=lo.copy(); h=hi.copy()
            if side=="LOWER":h[a]=p
            else:l[a]=p
            if any(h<=l):raise ValueError("型の寸法が無効")
            points=[(l[0],l[1],l[2]),(h[0],l[1],l[2]),(h[0],h[1],l[2]),(l[0],h[1],l[2]),
                    (l[0],l[1],h[2]),(h[0],l[1],h[2]),(h[0],h[1],h[2]),(l[0],h[1],h[2])]
            faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
            block=create_mesh(context,"CIC_temp_block",points,faces,created)
            mod=block.modifiers.new("Cavity","BOOLEAN");mod.operation="DIFFERENCE";mod.solver="EXACT";mod.object=master
            context.view_layer.update()
            dg=context.evaluated_depsgraph_get()
            mesh=bpy.data.meshes.new_from_object(block.evaluated_get(dg),depsgraph=dg)
            if not len(mesh.polygons):
                bpy.data.meshes.remove(mesh);raise ValueError("Boolean が空の型を返しました")
            out=bpy.data.objects.new("Mold_"+side+"_PREVIEW",mesh);created.append(out)
            context.scene.collection.objects.link(out)
            out.display_type="WIRE"
            out["cic_mold_preview"]=True
            out["cic_ideal_diagnosis"]=result["status"]
            out["cic_actual_solid_verified"]=False
            outputs.append(out)
            created.remove(block);remove_obj(block)
        created.remove(master);remove_obj(master)
        return outputs
    except Exception:
        for obj in reversed(created):remove_obj(obj)
        raise

def changed(self,context):
    from . import clear_overlay
    clear_overlay()
    self.summary="未検査"
    self.path_summary="未検査"
    self.recommend_summary=""
    self.insert_summary="設定変更：候補を再検査してください"
    self.multi_summary="設定変更：候補を再検査してください"
    self.key_summary="設定変更：キー付き候補を再検査してください"
    self.thickness_summary="未検査"
    self.thickness_detail=""
    clear_preview()

def thickness_changed(self,context):
    from . import clear_overlay,redraw
    self.thickness_summary="閾値変更：再検査してください"
    self.thickness_detail=""
    clear_overlay();redraw(context)

def thickness_target_changed(self,context):
    thickness_changed(self,context)
    self.thickness_summary="検査対象変更：再検査してください"

class CIC_MoldSettings(bpy.types.PropertyGroup):
    thickness_target: EnumProperty(name="検査対象",items=[("SELECTED","選択中","選択中のメッシュ"),("BASE","通常型","登録した通常型"),("INSERT","補助型付き","最後の3部品構成"),("MULTI","両側補助型","最後の4部品構成"),("KEYS","キー付き","最後のキー付き構成")],default="SELECTED",update=thickness_target_changed)
    axis: EnumProperty(name="抜き軸",items=[(x,x,x) for x in ("X","Y","Z")],default="Z",update=changed)
    mode: EnumProperty(name="型",items=[("TWO","二分割","両側を外向きに移動"),("LOWER","下側一体型","原型を正方向へ抜く"),("UPPER","上側一体型","原型を負方向へ抜く")],default="TWO",update=changed)
    auto_plane: BoolProperty(name="分割位置を自動設定",default=True,update=changed)
    plane: FloatProperty(name="分割位置（世界座標）",default=0,update=changed)
    margin: FloatProperty(name="外周余白（Blender単位）",default=.1,min=.000001,update=changed)
    summary: StringProperty(default="未検査")
    master: PointerProperty(type=bpy.types.Object,update=changed)
    lower: PointerProperty(type=bpy.types.Object,update=changed)
    upper: PointerProperty(type=bpy.types.Object,update=changed)
    path_summary: StringProperty(default="未検査")
    recommend_summary: StringProperty(default="")
    multi_master: PointerProperty(type=bpy.types.Object)
    multi_lower: PointerProperty(type=bpy.types.Object)
    multi_upper: PointerProperty(type=bpy.types.Object)
    multi_lb: PointerProperty(type=bpy.types.Object)
    multi_li: PointerProperty(type=bpy.types.Object)
    multi_ub: PointerProperty(type=bpy.types.Object)
    multi_ui: PointerProperty(type=bpy.types.Object)
    multi_directions: StringProperty(default="")
    multi_order: StringProperty(default="")
    multi_summary: StringProperty(default="未探索")
    multi_raw_lb: PointerProperty(type=bpy.types.Object)
    multi_raw_li: PointerProperty(type=bpy.types.Object)
    multi_raw_ub: PointerProperty(type=bpy.types.Object)
    multi_raw_ui: PointerProperty(type=bpy.types.Object)
    multi_key_summary: StringProperty(default="未生成")
    multi_key_detail: StringProperty(default="")
    insert_localize: BoolProperty(name="補助型を小型化",default=True)
    insert_min_width: FloatProperty(name="補助型の最小幅（Blender単位）",default=.05,min=.000001)
    insert_summary: StringProperty(default="未探索")
    insert_master: PointerProperty(type=bpy.types.Object)
    insert_source: PointerProperty(type=bpy.types.Object)
    insert_other: PointerProperty(type=bpy.types.Object)
    insert_body: PointerProperty(type=bpy.types.Object)
    insert_piece: PointerProperty(type=bpy.types.Object)
    insert_axis: StringProperty(default="")
    insert_side: StringProperty(default="")
    insert_main_axis: StringProperty(default="")
    insert_main_side: StringProperty(default="")
    key_style: EnumProperty(name="キー形状",items=[("SQUARE","角型","直壁の角型"),("TAPER","テーパー角型","先端が細い角型"),("ROUND","丸テーパー型","16角形の丸形・先端が細い")],default="ROUND")
    thickness_min: FloatProperty(name="警告する厚み",default=.1,min=.000001,update=thickness_changed)
    thickness_summary: StringProperty(default="未検査")
    thickness_detail: StringProperty(default="")
    key_width: FloatProperty(name="キー幅",default=.125,min=.000001)
    key_depth: FloatProperty(name="キー深さ",default=.125,min=.000001)
    key_clearance: FloatProperty(name="片側の隙間",default=.01,min=0.)
    key_summary: StringProperty(default="未生成")
    key_master: PointerProperty(type=bpy.types.Object)
    key_old_female: PointerProperty(type=bpy.types.Object)
    key_old_body: PointerProperty(type=bpy.types.Object)
    key_old_insert: PointerProperty(type=bpy.types.Object)
    key_female: PointerProperty(type=bpy.types.Object)
    key_body: PointerProperty(type=bpy.types.Object)
    key_insert: PointerProperty(type=bpy.types.Object)
    key_axis: StringProperty(default="")
    key_first_side: StringProperty(default="")
    key_insert_axis: StringProperty(default="")
    key_insert_side: StringProperty(default="")

class CIC_OT_mold(bpy.types.Operator):
    bl_idname="cic.mold";bl_label="型抜き方向を検査"
    make: BoolProperty(default=False)
    @classmethod
    def poll(cls,context):
        from . import _running
        return not _running and context.active_object is not None and context.active_object.type=="MESH"
    def execute(self,context):
        from . import clear_overlay,set_overlay,redraw
        s=context.scene.cic_mold
        clear_overlay()
        try:
            result,v,f=diagnose(context,context.active_object,s)
            if result["status"]=="unknown":
                s.summary="判定不能: "+result["reason"]
                self.report({"WARNING"},s.summary);return {"CANCELLED"}
            ids=sorted(set(result["lower"]+result["upper"]))
            s.summary=("引っかかりあり" if ids else "理想形状では干渉なし")+f" | 下側 {len(result['lower'])} / 上側 {len(result['upper'])} 面"
            if self.make:
                outputs=generate(context,v,f,result,s.margin)
                summary=s.summary
                s.master=context.active_object
                s.lower=next((o for o in outputs if o.name.startswith("Mold_LOWER")),None)
                s.upper=next((o for o in outputs if o.name.startswith("Mold_UPPER")),None)
                s.summary=summary+f" | 未検証の型 {len(outputs)} 個生成"
            set_overlay(context.scene,{"hits":[(i,i) for i in ids]},v,f)
            redraw(context)
            self.report({"INFO"},s.summary)
            return {"FINISHED"}
        except Exception as e:
            s.summary="失敗: "+str(e)
            self.report({"WARNING"},s.summary);return {"CANCELLED"}

class CIC_OT_mold_recommend(bpy.types.Operator):
    bl_idname="cic.mold_recommend";bl_label="抜き軸・分割位置を自動提案"
    @classmethod
    def poll(cls,context):
        from . import _running
        return not _running and context.active_object is not None and context.active_object.type=="MESH"
    def execute(self,context):
        from . import clear_overlay,redraw
        s=context.scene.cic_mold;clear_overlay()
        try:
            v,f=snapshot(context,context.active_object)
            q=recommend_split(v,f,s.mode,s.axis,context.scene.cic.seconds,context.scene.cic.budget)
            if q["status"]=="unknown":
                s.recommend_summary="判定不能: "+q["reason"]
                return {"FINISHED"}
            labels=" / ".join(r["axis"]+(":可" if r["feasible"] else ":不可") for r in q["candidates"])
            if not q["best"]:
                s.recommend_summary="XYZ軸では適切な分割なし | "+labels
                return {"FINISHED"}
            # Blender FloatProperty may round to binary32. Select a
            # representable split within the exact interval, never silently
            # apply a position outside the recommended bounds.
            best=q["best"]
            if s.mode=="TWO":
                chosen=None
                for row in sorted((r for r in q["candidates"] if r["feasible"]),
                                  key=lambda r:(-r["relative_width"],r["axis"]!=s.axis,r["axis"])):
                    lo,hi=row["interval"];mn,mx=row["bounds"]
                    for raw in (row["plane"],lo,hi):
                        p=float(np.float32(raw))
                        if mn<p<mx and lo<=p<=hi:
                            chosen=(row,p);break
                    if chosen:break
                if chosen is None:
                    s.recommend_summary="理論上の候補あり・UI座標精度で設定不可 | "+labels
                    return {"FINISHED"}
                best,p=chosen
                s.axis=best["axis"];s.auto_plane=False;s.plane=p
                if not (best["bounds"][0]<s.plane<best["bounds"][1] and
                        best["interval"][0]<=s.plane<=best["interval"][1]):
                    s.recommend_summary="設定位置の丸め誤差・再検査が必要"
                    return {"FINISHED"}
            else:
                s.axis=best["axis"];s.auto_plane=True;p=best["plane"]
            s.recommend_summary=f"提案適用: {best['axis']} / {p:.8g} | "+labels
            redraw(context)
            return {"FINISHED"}
        except Exception as e:
            s.recommend_summary="判定不能: "+str(e)
            return {"CANCELLED"}

class CIC_OT_mold_path(bpy.types.Operator):
    bl_idname="cic.mold_path";bl_label="実際の型の抜き経路を検査"
    @classmethod
    def poll(cls,context):
        from . import _running
        return not _running and context.scene is not None
    def execute(self,context):
        from . import clear_overlay,set_overlay,redraw
        scene=context.scene;s=scene.cic_mold
        clear_overlay();start=monotonic()
        try:
            if s.master is None:raise ValueError("原型を指定してください")
            mv,mf=snapshot(context,s.master)
            sides=[(side,obj) for side,obj in (("LOWER",s.lower),("UPPER",s.upper)) if s.mode in ("TWO",side)]
            if any(o is None or o==s.master for _,o in sides) or len({o for _,o in sides})!=len(sides):
                raise ValueError("異なる型オブジェクトを指定してください")
            shapes=[(side,*snapshot(context,o)) for side,o in sides]
            a=AXES[s.axis]
            # For a split mold, separation along axis guarantees that its
            # independently outward-moving parts cannot hit each other.
            if len(shapes)==2 and max(v[a] for v in shapes[0][1])>min(v[a] for v in shapes[1][1]):
                raise ValueError("型同士の軸方向分離を確認できません")
            results=[];ids=[]
            for side,v,f in shapes:
                q=inspect_path(mv,mf,v,f,s.axis,side,
                               seconds=scene.cic.seconds-(monotonic()-start),pair_budget=scene.cic.budget)
                results.append((side,q))
                if q["status"]=="blocked":ids.append(q["master_face"])
            status="blocked" if ids else ("unknown" if any(q["status"]=="unknown" for _,q in results) else "clear_path")
            s.path_summary={"blocked":"経路に干渉あり","unknown":"判定不能","clear_path":"直線経路に内部干渉なし"}[status]
            for side,q in results:
                s.path_summary+=" | "+side+": "+q["status"]
                if q["status"]=="unknown":s.path_summary+=" ("+q["reason"]+")"
            if ids:set_overlay(scene,{"hits":[(i,i) for i in ids]},mv,mf)
            redraw(context)
            self.report({"INFO"} if status=="clear_path" else {"WARNING"},s.path_summary)
            return {"FINISHED"}
        except Exception as e:
            s.path_summary="判定不能: "+str(e)
            self.report({"WARNING"},s.path_summary);return {"CANCELLED"}

def format_insert_order(s):
    def direction(ax,side):return ax+("−" if side=="LOWER" else "+")
    opposite="UPPER" if s.insert_main_side=="LOWER" else "LOWER"
    return ("1. 反対側型 "+direction(s.insert_main_axis,opposite),
            "2. 型本体 "+direction(s.insert_main_axis,s.insert_main_side),
            "3. 補助型 "+direction(s.insert_axis,s.insert_side))

class CIC_OT_mold_insert(bpy.types.Operator):
    bl_idname="cic.mold_insert";bl_label="補助型を自動提案・生成"
    bl_options={"REGISTER","UNDO"}
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and s.mode=="TWO" and all((s.master,s.lower,s.upper))
    def execute(self,context):
        from . import redraw,clear_overlay
        s=context.scene.cic_mold;clear_overlay();clear_preview()
        try:
            q=search_insert(context,s.master,s.lower,s.upper,s.axis,s.insert_min_width,
                            context.scene.cic.seconds,context.scene.cic.budget,localize=s.insert_localize)
            if q["status"]!="clear_path":
                msg={"not_needed":"補助型は不要：二分割で抜けます",
                     "no_candidate":"探索範囲に候補なし（抜けないとは限りません）",
                     "unknown":"判定不能：探索上限または形状の問題"}[q["status"]]
                s.insert_summary=msg+" / "+q["reason"]
                self.report({"INFO"},s.insert_summary);return {"FINISHED"}
            s.insert_master=s.master;s.insert_source=q["source"];s.insert_other=q["other"]
            s.insert_body=q["body"];s.insert_piece=q["insert"]
            s.insert_main_axis=q["axis"];s.insert_main_side=q["side"]
            s.insert_axis=q["insert_axis"];s.insert_side=q["insert_side"]
            s.thickness_summary="新しい補助型：未検査";s.thickness_detail=""
            s.insert_summary=f"補助型候補：3工程の経路合格（{q['trials']}候補試行）"
            if q["localized"]:
                s.insert_summary+=f" / 体積 {100*q['insert_volume']/q['baseline_volume']:.1f}%"
            elif s.insert_localize:s.insert_summary+=" / 小型化候補なし・元の候補を保持"
            redraw(context)
            self.report({"INFO"},s.insert_summary);return {"FINISHED"}
        except Exception as e:
            s.insert_summary="判定不能: "+str(e)
            self.report({"WARNING"},s.insert_summary);return {"CANCELLED"}

class CIC_OT_mold_insert_recheck(bpy.types.Operator):
    bl_idname="cic.mold_insert_recheck";bl_label="補助型の取り外し順を再検査"
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and all((s.insert_master,s.insert_other,s.insert_body,s.insert_piece))
    def execute(self,context):
        s=context.scene.cic_mold
        try:
            objs=(s.insert_master,s.insert_other,s.insert_body,s.insert_piece)
            if len(set(objs))!=4:raise ValueError("各パーツを別オブジェクトにしてください")
            q=verify_order(*(snapshot(context,o) for o in objs),
                s.insert_main_axis,s.insert_main_side,s.insert_axis,s.insert_side,
                seconds=context.scene.cic.seconds,pair_budget=context.scene.cic.budget)
            s.insert_summary={"clear_path":"再検査：3工程の経路合格",
                              "blocked":"再検査：干渉あり",
                              "unknown":"再検査：判定不能"}[q["status"]]+" / "+q["reason"]
            return {"FINISHED"}
        except Exception as e:
            s.insert_summary="再検査不能: "+str(e);return {"CANCELLED"}

class CIC_OT_mold_insert_visibility(bpy.types.Operator):
    bl_idname="cic.mold_insert_visibility";bl_label="元の型の表示切替"
    show_original: BoolProperty(default=False)
    @classmethod
    def poll(cls,context):
        s=context.scene.cic_mold
        return all((s.insert_source,s.insert_body,s.insert_piece))
    def execute(self,context):
        s=context.scene.cic_mold
        try:
            for o in (s.insert_source,s.insert_body,s.insert_piece):
                if o.name not in context.view_layer.objects:raise ValueError("パーツが現在のビュー層にありません")
            s.insert_source.hide_set(not self.show_original)
            s.insert_body.hide_set(self.show_original)
            s.insert_piece.hide_set(self.show_original)
            return {"FINISHED"}
        except Exception as e:
            self.report({"WARNING"},str(e));return {"CANCELLED"}

class CIC_OT_mold_keys(bpy.types.Operator):
    bl_idname="cic.mold_keys";bl_label="位置決めキーを生成"
    bl_options={"REGISTER","UNDO"}
    insert_mode: BoolProperty(default=False)
    @classmethod
    def poll(cls,context):
        from . import _running
        return not _running and context.scene is not None
    def execute(self,context):
        from . import redraw,clear_overlay
        scene=context.scene;s=scene.cic_mold;clear_overlay();clear_preview()
        try:
            if self.insert_mode:
                master,female,males=s.insert_master,s.insert_other,[s.insert_body,s.insert_piece]
                axis=s.insert_main_axis;first="UPPER" if s.insert_main_side=="LOWER" else "LOWER"
                ia,isd=s.insert_axis,s.insert_side
            else:
                if s.mode!="TWO":raise ValueError("二分割型を生成してください")
                master,female,males=s.master,s.upper,[s.lower]
                axis,first=s.axis,"UPPER";ia=isd=None
            q=generate_keys(context,master,female,males,axis,first,s.key_width,s.key_depth,s.key_clearance,
                            ia,isd,seconds=scene.cic.seconds,pair_budget=scene.cic.budget,style=s.key_style)
            if q["status"]!="clear_path":
                s.key_summary={"blocked":"干渉あり","unknown":"判定不能","no_candidate":"候補なし"}[q["status"]]+" / "+q["reason"]
                if self.insert_mode and q["status"]=="no_candidate":
                    s.key_summary+=" / 補助型のサイズとキー寸法を確認"
                self.report({"WARNING"},s.key_summary);return {"FINISHED"}
            s.key_master=master;s.key_old_female=female;s.key_old_body=males[0]
            s.key_old_insert=males[1] if len(males)==2 else None
            s.key_female=q["female"];s.key_body=q["males"][0]
            s.key_insert=q["males"][1] if len(q["males"])==2 else None
            s.key_axis=axis;s.key_first_side=first;s.key_insert_axis=ia or "";s.key_insert_side=isd or ""
            s.thickness_summary="新しいキー付き型：未検査";s.thickness_detail=""
            s.key_summary=f"キー {len(q['positions'])} 個生成：全取り外し経路合格"
            redraw(context);self.report({"INFO"},s.key_summary);return {"FINISHED"}
        except Exception as e:
            s.key_summary="判定不能: "+str(e);self.report({"WARNING"},s.key_summary);return {"CANCELLED"}

class CIC_OT_mold_keys_recheck(bpy.types.Operator):
    bl_idname="cic.mold_keys_recheck";bl_label="キー付き型の経路を再検査"
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and all((s.key_master,s.key_female,s.key_body))
    def execute(self,context):
        scene=context.scene;s=scene.cic_mold
        try:
            males=[s.key_body]+([s.key_insert] if s.key_insert else [])
            objs=[s.key_master,s.key_female,*males]
            if len(set(objs))!=len(objs):raise ValueError("別オブジェクトを指定してください")
            q=verify_key_order(snapshot(context,s.key_master),snapshot(context,s.key_female),
                [snapshot(context,o) for o in males],s.key_axis,s.key_first_side,
                s.key_insert_axis or None,s.key_insert_side or None,
                seconds=scene.cic.seconds,pair_budget=scene.cic.budget)
            s.key_summary={"clear_path":"再検査：全取り外し経路合格","blocked":"再検査：干渉あり",
                           "unknown":"再検査：判定不能"}[q["status"]]+" / "+q["reason"]
            return {"FINISHED"}
        except Exception as e:
            s.key_summary="再検査不能: "+str(e);return {"CANCELLED"}

class CIC_OT_mold_keys_visibility(bpy.types.Operator):
    bl_idname="cic.mold_keys_visibility";bl_label="キー付き型の表示切替"
    show_original: BoolProperty(default=False)
    @classmethod
    def poll(cls,context):
        s=context.scene.cic_mold
        return all((s.key_old_female,s.key_old_body,s.key_female,s.key_body))
    def execute(self,context):
        s=context.scene.cic_mold
        old=[s.key_old_female,s.key_old_body]+([s.key_old_insert] if s.key_old_insert else [])
        new=[s.key_female,s.key_body]+([s.key_insert] if s.key_insert else [])
        try:
            if any(o.name not in context.view_layer.objects for o in old+new):raise ValueError("パーツが現在のビュー層にありません")
            for o in old:o.hide_set(not self.show_original)
            for o in new:o.hide_set(self.show_original)
            return {"FINISHED"}
        except Exception as e:
            self.report({"WARNING"},str(e));return {"CANCELLED"}

class CIC_OT_mold_thickness(bpy.types.Operator):
    bl_idname="cic.mold_thickness";bl_label="選択した型の薄い部分を調べる"
    assembly: BoolProperty(default=False)
    target: EnumProperty(items=[(k,k,k) for k in ("SELECTED","BASE","INSERT","MULTI","KEYS")],default="SELECTED")
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and ((context.active_object is not None and context.active_object.type=="MESH") or
            all((s.key_female,s.key_body)) or any((s.lower,s.upper)) or all(multi_objects(s)) or all((s.insert_other,s.insert_body,s.insert_piece)))
    def execute(self,context):
        from . import clear_overlay,set_overlay,redraw
        scene=context.scene;s=scene.cic_mold
        clear_overlay();clear_preview();s.thickness_detail=""
        try:
            start=monotonic()
            target="KEYS" if self.assembly else self.target
            if target=="KEYS":
                if not all((s.key_female,s.key_body)) or (s.key_insert_axis and not s.key_insert):
                    raise ValueError("キー付き型の部品が不足しています")
                parts=[("反対側",s.key_female),("本体",s.key_body)]
                if s.key_insert:parts.append(("補助型",s.key_insert))
            elif target=="BASE":
                parts=[(name,o) for name,o,side in (("下側",s.lower,"LOWER"),("上側",s.upper,"UPPER")) if s.mode in ("TWO",side)]
            elif target=="INSERT":
                parts=[("反対側",s.insert_other),("本体",s.insert_body),("補助型",s.insert_piece)]
            elif target=="MULTI":
                parts=list(zip(MULTI_LABELS,multi_objects(s)))
            else:
                obj=context.active_object
                if obj is None:raise ValueError("検査する型を選択してください")
                parts=[(obj.name,obj)]
            if not parts or any(o is None for _,o in parts):raise ValueError("対象の型部品が不足しています")
            if len({o for _,o in parts})!=len(parts):raise ValueError("型の部品が重複しています")
            rows=[];vertices=[];faces=[];ids=[];incomplete=0;ambiguous=0;minimums=[]
            checked=total=0;thin=0
            for name,obj in parts:
                v,f=snapshot(context,obj)
                q=inspect_thickness(v,f,s.thickness_min,seconds=scene.cic.seconds-(monotonic()-start),
                    pair_budget=scene.cic.budget)
                hits=[h["face"] for h in q["hits"]]
                label={"sampled":"サンプル検査","incomplete":"未完了","unknown":"判定不能"}[q["status"]]
                row=f"{name}: {label} / 薄い面 {len(hits)} / {q['checked']}/{q['faces']} 面 / 曖昧 {q['ambiguous']}"
                if q["minimum_sample"] is not None:
                    minimums.append(q["minimum_sample"]);row+=f" / 最小測定値 {q['minimum_sample']:.6g}"
                if q["status"]!="sampled":incomplete+=1;row+=" / "+q["reason"]
                ids.extend(len(faces)+k for k in hits)
                faces.extend(tuple(len(vertices)+k for k in face) for face in f);vertices.extend(v)
                rows.append(row if target=="SELECTED" else f"{obj.name} | "+row);checked+=q["checked"];total+=q["faces"];ambiguous+=q["ambiguous"];thin+=len(hits)
            if target!="SELECTED":
                s.thickness_summary=f"{len(parts)} 部品 / 薄い面 {thin} / {checked}/{total} 面 / 曖昧 {ambiguous} / 未完了 {incomplete}"
                if minimums:s.thickness_summary+=f" / 最小測定値 {min(minimums):.6g}"
                s.thickness_detail="\n".join(rows)
            else:s.thickness_summary=rows[0]
            if ids:set_overlay(scene,{"hits":[(k,k) for k in ids]},vertices,faces)
            redraw(context);self.report({"INFO"},s.thickness_summary);return {"FINISHED"}
        except Exception as e:
            s.thickness_summary="判定不能: "+str(e);return {"CANCELLED"}


MULTI_ROLES=("LB","LI","UB","UI")
MULTI_LABELS=("下側本体","下側補助型","上側本体","上側補助型")
def multi_objects(s):
    return [s.multi_lb,s.multi_li,s.multi_ub,s.multi_ui]

def multi_shapes(context,s):
    objs=multi_objects(s)
    if any(o is None for o in [s.multi_master,*objs]) or len(set([s.multi_master,*objs]))!=5:
        raise ValueError("4部品と原型を指定してください")
    dirs=json.loads(s.multi_directions)
    if len(dirs)!=4 or any(len(d)!=2 or d[0] not in AXES or d[1] not in ("LOWER","UPPER") for d in dirs):
        raise ValueError("取り外し方向が無効")
    return snapshot(context,s.multi_master),[(name,snapshot(context,o),*d) for name,o,d in zip(MULTI_ROLES,objs,dirs)]

def multi_order_text(s):
    try:
        dirs=json.loads(s.multi_directions);order=json.loads(s.multi_order)
        if sorted(order)!=list(range(4)):return []
        return [f"{j+1}. {MULTI_LABELS[i]} {dirs[i][0]}"+("−" if dirs[i][1]=="LOWER" else "+") for j,i in enumerate(order)]
    except (ValueError,TypeError,IndexError):return []

def capture_multi_preview(context,s):
    clear_preview()
    master,parts=multi_shapes(context,s)
    order=json.loads(s.multi_order)
    if sorted(order)!=list(range(4)):raise ValueError("取り外し順を再検査してください")
    moves=[]
    for j,i in enumerate(order):
        name,shape,axis,side=parts[i]
        moves.append((name,shape,axis,side,[master,*[parts[k][1] for k in order[j+1:]]]))
    return capture_staged(context,moves,parts[0][2],"MULTI")

class CIC_OT_mold_multi(bpy.types.Operator):
    bl_idname="cic.mold_multi";bl_label="両側の補助型を探索"
    bl_options={"REGISTER","UNDO"}
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and s.mode=="TWO" and all((s.master,s.lower,s.upper))
    def execute(self,context):
        from . import clear_overlay,redraw
        scene=context.scene;s=scene.cic_mold;clear_overlay();clear_preview()
        try:
            q=search_two_inserts(context,s.master,s.lower,s.upper,s.axis,s.insert_min_width,
                                 seconds=scene.cic.seconds,pair_budget=scene.cic.budget,localize=s.insert_localize)
            if q["status"]!="clear_path":
                s.multi_summary={"not_needed":"片側補助型または通常二分割を使用","unknown":"判定不能",
                                 "no_candidate":"探索範囲内に合格候補なし"}[q["status"]]+" / "+q["reason"]
                self.report({"INFO"},s.multi_summary);return {"FINISHED"}
            s.multi_master=s.master;s.multi_lower=s.lower;s.multi_upper=s.upper
            s.multi_lb,s.multi_li,s.multi_ub,s.multi_ui=q["objects"]
            s.multi_raw_lb=s.multi_raw_li=s.multi_raw_ub=s.multi_raw_ui=None
            s.multi_key_summary="未生成";s.multi_key_detail=""
            s.multi_directions=json.dumps(q["directions"]);s.multi_order=json.dumps(q["order"])
            s.thickness_summary="新しい4部品：未検査";s.thickness_detail=""
            s.multi_summary=f"4部品：取り外し順合格 / {q['trials']}候補試行"
            if q["localized"]:s.multi_summary+=f" / 補助型体積 {100*q['insert_volume']/q['baseline_volume']:.1f}%"
            elif s.insert_localize:s.multi_summary+=" / 小型化候補なし・合格構成を保持"
            redraw(context);self.report({"INFO"},s.multi_summary);return {"FINISHED"}
        except Exception as e:
            s.multi_summary="判定不能: "+str(e);self.report({"WARNING"},s.multi_summary);return {"CANCELLED"}

def multi_raw_objects(s):
    return [s.multi_raw_lb,s.multi_raw_li,s.multi_raw_ub,s.multi_raw_ui]

class CIC_OT_mold_multi_keys(bpy.types.Operator):
    bl_idname="cic.mold_multi_keys";bl_label="4部品の位置決めキーを生成"
    bl_options={"REGISTER","UNDO"}
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and all([s.multi_master,*multi_objects(s)])
    def execute(self,context):
        from . import clear_overlay,redraw
        scene=context.scene;s=scene.cic_mold;clear_overlay();clear_preview();s.multi_key_detail=""
        try:
            raw=multi_raw_objects(s)
            if any(raw) and not all(raw):raise ValueError("元の4部品が不足しています")
            objs=raw if all(raw) else multi_objects(s)
            q=generate_four_keys(context,s.multi_master,objs,json.loads(s.multi_directions),
                s.key_width,s.key_depth,s.key_clearance,s.key_style,seconds=scene.cic.seconds,pair_budget=scene.cic.budget)
            if q["status"]!="clear_path":
                s.multi_key_summary={"blocked":"干渉あり","unknown":"判定不能","no_candidate":"候補なし"}[q["status"]]+" / "+q["reason"]
                if q.get("failed_link"):
                    labels=dict(zip(("lower_body","lower_insert","upper_body","upper_insert"),MULTI_LABELS))
                    link=" → ".join(labels.get(n,n) for n in q["failed_link"].split(" -> "))
                    counts=q.get("rejected",{})
                    s.multi_key_detail=f"対象: {link}\n支持不足 {counts.get('support',0)} / 間隔 {counts.get('spacing',0)} / 干渉 {counts.get('blocked',0)}"
                    s.multi_key_detail+=f"\n形状不整合 {counts.get('volume',0)} / 判定不能 {counts.get('unknown',0)+counts.get('boolean',0)}"
                    if q.get("grid_sites")==0:s.multi_key_detail+="\n指定寸法で候補位置なし"
                    s.multi_key_detail+="\nキー幅・深さ・型の余白を確認"
                self.report({"WARNING"},s.multi_key_summary);return {"FINISHED"}
            s.multi_raw_lb,s.multi_raw_li,s.multi_raw_ub,s.multi_raw_ui=objs
            s.multi_lb,s.multi_li,s.multi_ub,s.multi_ui=q["objects"]
            s.multi_order=json.dumps(q["order"])
            s.multi_summary="キー付き4部品：取り外し順合格"
            s.multi_key_summary=f"キー {len(q['positions'])} 個生成：全取り外し経路合格"
            s.thickness_summary="新しいキー付き4部品：未検査";s.thickness_detail=""
            redraw(context);self.report({"INFO"},s.multi_key_summary);return {"FINISHED"}
        except Exception as e:
            s.multi_key_summary="判定不能: "+str(e);return {"CANCELLED"}

class CIC_OT_mold_multi_recheck(bpy.types.Operator):
    bl_idname="cic.mold_multi_recheck";bl_label="4部品の取り外し順を再探索"
    @classmethod
    def poll(cls,context):
        from . import _running
        s=context.scene.cic_mold
        return not _running and all([s.multi_master,*multi_objects(s)])
    def execute(self,context):
        from . import redraw
        scene=context.scene;s=scene.cic_mold;clear_preview()
        try:
            master,parts=multi_shapes(context,s)
            q=solve_order(master,parts,seconds=scene.cic.seconds,pair_budget=scene.cic.budget)
            s.multi_order=json.dumps(q.get("order",[]))
            s.multi_summary={"clear_path":"再探索：4部品の取り外し順合格","blocked":"再探索：固定方向の順序なし",
                             "unknown":"再探索：判定不能"}[q["status"]]
            redraw(context);return {"FINISHED"}
        except Exception as e:
            s.multi_order="";s.multi_summary="判定不能: "+str(e);return {"CANCELLED"}

class CIC_OT_mold_multi_visibility(bpy.types.Operator):
    bl_idname="cic.mold_multi_visibility";bl_label="4部品の表示切替"
    show_original: BoolProperty(default=False)
    show_keyless: BoolProperty(default=False)
    @classmethod
    def poll(cls,context):
        s=context.scene.cic_mold
        return all([s.multi_lower,s.multi_upper,*multi_objects(s)])
    def execute(self,context):
        s=context.scene.cic_mold
        old=[s.multi_lower,s.multi_upper];new=multi_objects(s);raw=multi_raw_objects(s)
        try:
            if self.show_keyless and not all(raw):raise ValueError("キーなし4部品がありません")
            extra=raw if all(raw) else []
            if any(o.name not in context.view_layer.objects for o in old+new+extra):raise ValueError("部品が現在のビュー層にありません")
            for o in old:o.hide_set(not self.show_original)
            for o in new:o.hide_set(self.show_original or self.show_keyless)
            for o in extra:o.hide_set(not self.show_keyless or self.show_original)
            return {"FINISHED"}
        except Exception as e:
            self.report({"WARNING"},str(e));return {"CANCELLED"}

class CIC_OT_mold_preview(bpy.types.Operator):
    bl_idname="cic.mold_preview";bl_label="型を外す動きを表示"
    stop: BoolProperty(default=False)
    insert_mode: BoolProperty(default=False)
    key_mode: BoolProperty(default=False)
    multi_mode: BoolProperty(default=False)
    @classmethod
    def poll(cls,context):
        from . import _running
        return not _running and context.scene is not None
    def execute(self,context):
        from . import redraw
        if self.stop:
            clear_preview();redraw(context);return {"FINISHED"}
        try:
            if self.multi_mode:capture_multi_preview(context,context.scene.cic_mold)
            elif self.key_mode:capture_insert_preview(context,context.scene.cic_mold,key_mode=True)
            elif self.insert_mode:capture_insert_preview(context,context.scene.cic_mold)
            else:capture_preview(context,context.scene.cic_mold)
            redraw(context)
            return {"FINISHED"}
        except Exception as e:
            clear_preview()
            self.report({"WARNING"},str(e));return {"CANCELLED"}

class CIC_PT_mold(bpy.types.Panel):
    bl_label="Mold Checker (Preview)";bl_idname="CIC_PT_mold"
    bl_space_type="VIEW_3D";bl_region_type="UI";bl_category="Chappy"
    def draw(self,context):
        s=context.scene.cic_mold;l=self.layout
        wm=context.window_manager;stage=wm.cic_mold_ui_stage
        l.prop(wm,"cic_mold_ui_stage",expand=True)
        l.label(text="登録原型: "+(s.master.name if s.master else "未登録"))
        if stage=="DESIGN":self.draw_design(context,l,s)
        elif stage=="PARTS":self.draw_parts(context,l,s)
        else:self.draw_check(context,l,s)
        if preview_valid(context) and stage!="CHECK":
            l.prop(context.window_manager,"cic_mold_preview_factor",slider=True)
            l.operator("cic.mold_preview",text="プレビューを終了",icon="X").stop=True
    def draw_design(self,context,l,s):
        l.label(text="1. 原型を選択（Object Mode）")
        l.label(text="原型: "+(context.active_object.name if context.active_object else "未選択"))
        l.label(text="2. 型の分割方法を決める")
        l.prop(s,"mode");l.prop(s,"axis",expand=True);l.prop(s,"auto_plane")
        if not s.auto_plane:l.prop(s,"plane")
        l.operator("cic.mold_recommend",icon="VIEWZOOM")
        if s.recommend_summary:l.label(text=s.recommend_summary)
        l.operator("cic.mold",text="型抜き方向を検査",icon="VIEWZOOM").make=False
        l.label(text="3. 型を生成する")
        l.prop(s,"margin")
        l.operator("cic.mold",text="石膏型プレビューを生成",icon="MOD_BOOLEAN").make=True
        l.label(text=s.summary)
        l.label(text="理想直線型抜きのみ・実物保証なし",icon="INFO")
        b=l.box();b.label(text="4. 生成した型が抜けるか検査")
        b.prop(s,"master",text="原型")
        if s.mode in ("TWO","LOWER"):b.prop(s,"lower",text="下側型")
        if s.mode in ("TWO","UPPER"):b.prop(s,"upper",text="上側型")
        b.operator("cic.mold_path",icon="VIEWZOOM")
        b.label(text=s.path_summary)
        b.label(text="検査時点の結果。編集後は再検査",icon="INFO")
        l.label(text="引っかかる場合は「2. 部品調整」へ")
        l.label(text="問題がなければ「3. 確認」へ")
    def draw_parts(self,context,l,s):
        l.label(text="通常型の経路: "+s.path_summary)
        b=l.box();b.label(text="片側が引っかかる場合")
        b.label(text="二分割・片側に補助型1個")
        b.prop(s,"insert_localize")
        b.prop(s,"insert_min_width")
        b.operator("cic.mold_insert",icon="MOD_BOOLEAN")
        b.label(text=s.insert_summary)
        if all((s.insert_source,s.insert_body,s.insert_piece,s.insert_other)):
            b.label(text="最後に生成した候補の取り外し順")
            for line in format_insert_order(s):b.label(text=line)
            b.label(text="再組立ては逆順")
            b.label(text="本体: "+s.insert_body.name)
            b.label(text="補助型: "+s.insert_piece.name)
            b.operator("cic.mold_insert_recheck",icon="VIEWZOOM")
            b.operator("cic.mold_preview",text="補助型の順次取り外しを表示",icon="PLAY").insert_mode=True
            row=b.row(align=True)
            row.operator("cic.mold_insert_visibility",text="候補を表示").show_original=False
            row.operator("cic.mold_insert_visibility",text="元の型を表示").show_original=True
            b.label(text="経路検査時点の結果・編集後は再検査")
        b=l.box();b.label(text="両側が引っかかる場合（試験版）")
        b.operator("cic.mold_multi",icon="MOD_BOOLEAN")
        b.label(text=s.multi_summary)
        if all(multi_objects(s)):
            for line in multi_order_text(s):b.label(text=line)
            b.operator("cic.mold_multi_recheck")
            if multi_order_text(s):b.operator("cic.mold_preview",text="4部品の順次取り外し",icon="PLAY").multi_mode=True
            row=b.row(align=True)
            row.operator("cic.mold_multi_visibility",text="4部品を表示").show_original=False
            row.operator("cic.mold_multi_visibility",text="元の型").show_original=True
            b.label(text="組立ては逆順・編集後は再探索")
        b.label(text="両側各1個・上の小型化設定を共用")
        b=l.box();b.label(text="組み立て時の位置決め（試験版）")
        b.label(text="合わせ面に凸凹キーを作る")
        b.prop(s,"key_style")
        b.prop(s,"key_width");b.prop(s,"key_depth");b.prop(s,"key_clearance")
        b.label(text="Blender単位・丸型は半径方向の隙間")
        b.operator("cic.mold_keys",text="二分割型にキーを追加").insert_mode=False
        if all((s.insert_master,s.insert_other,s.insert_body,s.insert_piece)):
            b.label(text="対象: "+s.insert_piece.name)
            b.operator("cic.mold_keys",text="補助型にもキーを追加").insert_mode=True
        b.label(text=s.key_summary)
        if all(multi_objects(s)):
            b.operator("cic.mold_multi_keys",icon="MOD_BOOLEAN")
            b.label(text=s.multi_key_summary)
            for line in s.multi_key_detail.splitlines():b.label(text=line)
            if all(multi_raw_objects(s)):
                row=b.row(align=True)
                row.operator("cic.mold_multi_visibility",text="キー付き4部品")
                row.operator("cic.mold_multi_visibility",text="キーなし4部品").show_keyless=True
        if all((s.key_female,s.key_body)):
            b.operator("cic.mold_keys_recheck")
            b.operator("cic.mold_preview",text="キー付き型の順次取り外しを表示",icon="PLAY").key_mode=True
            row=b.row(align=True)
            row.operator("cic.mold_keys_visibility",text="キー付き型").show_original=False
            row.operator("cic.mold_keys_visibility",text="キーなし型").show_original=True
            b.label(text="キー付き型を逆順で組み立て")
        b.label(text="小型補助型はキーの支持幅・深さを確認")
        b.label(text="保持力・肉厚・実際の公差は未保証")
        l.label(text="生成後は「3. 確認」へ")
    def draw_check(self,context,l,s):
        b=l.box();b.label(text="石膏の薄い箇所を調べる")
        b.prop(s,"thickness_target")
        b.label(text="登録済みの各構成（最後の生成結果）を検査")
        b.prop(s,"thickness_min")
        b.operator("cic.mold_thickness",text="薄肉を検査",icon="VIEWZOOM").target=s.thickness_target
        b.label(text=s.thickness_summary)
        for line in s.thickness_detail.splitlines():b.label(text=line)
        b.label(text="赤線: 閾値未満の測定面")
        b.label(text="測定時点の結果・編集後は再検査")
        b.label(text="面中心の軸方向測定・全域の最小厚みは未保証")
        b=l.box();b.label(text="取り外しプレビュー")
        if preview_valid(context):
            b.prop(context.window_manager,"cic_mold_preview_factor",slider=True)
            if _preview.get("kind")=="MULTI":
                b.label(text="水色: 下側本体 / 橙: 上側本体 / 黄: 補助型")
                for line in multi_order_text(s):b.label(text=line)
                b.label(text="25%ずつ移動・逆順で組立て")
            elif _preview.get("kind") in ("INSERT","KEYS"):
                b.label(text="橙: 反対側 / 水色: 本体 / 黄: 補助型")
                b.label(text="0〜33% / 33〜67% / 67〜100%" if _preview.get("stages")==3 else "0〜50% / 50〜100%")
                b.label(text="逆方向に動かすと組立ての順序")
                b.label(text="取り外した部品は作業域外へ移す前提")
            else:b.label(text="水色: 下側 / オレンジ: 上側")
            if any(r["total_edges"]>r["shown_edges"] for r in _preview["shapes"]):b.label(text="高密度のため線を間引き表示")
            b.operator("cic.mold_preview",text="プレビューを終了",icon="X").stop=True
        else:
            b.operator("cic.mold_preview",text="通常型の取り外し",icon="PLAY")
            if all((s.insert_master,s.insert_other,s.insert_body,s.insert_piece)):
                b.operator("cic.mold_preview",text="補助型付きの取り外し",icon="PLAY").insert_mode=True
            if multi_order_text(s) and all(multi_objects(s)):
                b.operator("cic.mold_preview",text="4部品の取り外し",icon="PLAY").multi_mode=True
            if all((s.key_female,s.key_body)):
                b.operator("cic.mold_preview",text="キー付き型の取り外し",icon="PLAY").key_mode=True
        b.label(text="表示専用。原型・型は移動しません",icon="INFO")
        b.label(text="干渉判定は上の経路検査で確認")

classes=(CIC_MoldSettings,CIC_OT_mold,CIC_OT_mold_recommend,CIC_OT_mold_path,CIC_OT_mold_insert,CIC_OT_mold_insert_recheck,CIC_OT_mold_insert_visibility,CIC_OT_mold_keys,CIC_OT_mold_keys_recheck,CIC_OT_mold_keys_visibility,CIC_OT_mold_thickness,CIC_OT_mold_multi,CIC_OT_mold_multi_keys,CIC_OT_mold_multi_recheck,CIC_OT_mold_multi_visibility,CIC_OT_mold_preview,CIC_PT_mold)
def register():
    global _preview_handle
    for cls in classes:bpy.utils.register_class(cls)
    bpy.types.Scene.cic_mold=PointerProperty(type=CIC_MoldSettings)
    # UI-only property on WindowManager: Scene RNA changes can invalidate
    # the depsgraph and discard otherwise valid preview snapshots.
    bpy.types.WindowManager.cic_mold_ui_stage=EnumProperty(name="作業工程",items=[("DESIGN","1. 型設計","原型・分割・型生成"),("PARTS","2. 部品調整","補助型と位置決め"),("CHECK","3. 確認","薄肉診断と取り外し表示")],default="DESIGN",options={"SKIP_SAVE"},update=preview_update)
    bpy.types.WindowManager.cic_mold_preview_factor=FloatProperty(name="取り外し位置",default=.5,min=0,max=1,subtype="FACTOR",options={"SKIP_SAVE"},update=preview_update)
    bpy.app.handlers.depsgraph_update_post.append(preview_invalidate)
    for handlers in (bpy.app.handlers.load_pre,bpy.app.handlers.undo_post,bpy.app.handlers.redo_post,bpy.app.handlers.frame_change_pre):
        handlers.append(preview_reset)
    if not bpy.app.background:
        _preview_handle=bpy.types.SpaceView3D.draw_handler_add(draw_preview,(),"WINDOW","POST_VIEW")
def unregister():
    global _preview_handle
    clear_preview()
    if _preview_handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_preview_handle,"WINDOW");_preview_handle=None
    if preview_invalidate in bpy.app.handlers.depsgraph_update_post:bpy.app.handlers.depsgraph_update_post.remove(preview_invalidate)
    for handlers in (bpy.app.handlers.load_pre,bpy.app.handlers.undo_post,bpy.app.handlers.redo_post,bpy.app.handlers.frame_change_pre):
        if preview_reset in handlers:handlers.remove(preview_reset)
    del bpy.types.WindowManager.cic_mold_ui_stage
    del bpy.types.WindowManager.cic_mold_preview_factor
    del bpy.types.Scene.cic_mold
    for cls in reversed(classes):bpy.utils.unregister_class(cls)
