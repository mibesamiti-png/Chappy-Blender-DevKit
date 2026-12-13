"""Blender adapter: ideal directional diagnostics and explicit mold previews."""
import bpy
import numpy as np
from bpy.props import EnumProperty, BoolProperty, FloatProperty, StringProperty, PointerProperty
from .mold import inspect_master, AXES, recommend_split
from .mold_path import inspect_path
from time import monotonic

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

class CIC_MoldSettings(bpy.types.PropertyGroup):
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

class CIC_PT_mold(bpy.types.Panel):
    bl_label="Mold Checker (Preview)";bl_idname="CIC_PT_mold"
    bl_space_type="VIEW_3D";bl_region_type="UI";bl_category="Chappy"
    def draw(self,context):
        s=context.scene.cic_mold;l=self.layout
        l.label(text="原型: "+(context.active_object.name if context.active_object else "未選択"))
        l.prop(s,"mode");l.prop(s,"axis",expand=True);l.prop(s,"auto_plane")
        if not s.auto_plane:l.prop(s,"plane")
        l.operator("cic.mold_recommend",icon="VIEWZOOM")
        if s.recommend_summary:l.label(text=s.recommend_summary)
        l.operator("cic.mold",text="型抜き方向を検査",icon="VIEWZOOM").make=False
        l.prop(s,"margin")
        l.operator("cic.mold",text="石膏型プレビューを生成",icon="MOD_BOOLEAN").make=True
        l.label(text=s.summary)
        l.label(text="理想直線型抜きのみ・実物保証なし",icon="INFO")
        b=l.box();b.label(text="生成済みの型の経路検査")
        b.prop(s,"master",text="原型")
        if s.mode in ("TWO","LOWER"):b.prop(s,"lower",text="下側型")
        if s.mode in ("TWO","UPPER"):b.prop(s,"upper",text="上側型")
        b.operator("cic.mold_path",icon="VIEWZOOM")
        b.label(text=s.path_summary)
        b.label(text="検査時点の結果。編集後は再検査",icon="INFO")

classes=(CIC_MoldSettings,CIC_OT_mold,CIC_OT_mold_recommend,CIC_OT_mold_path,CIC_PT_mold)
def register():
    for cls in classes:bpy.utils.register_class(cls)
    bpy.types.Scene.cic_mold=PointerProperty(type=CIC_MoldSettings)
def unregister():
    del bpy.types.Scene.cic_mold
    for cls in reversed(classes):bpy.utils.unregister_class(cls)
