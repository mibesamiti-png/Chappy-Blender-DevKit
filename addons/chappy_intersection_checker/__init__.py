bl_info = {
    "name": "Chappy Intersection Checker", "author": "Chappy / CBDK",
    "version": (0, 12, 0), "blender": (4, 4, 0),
    "location": "View3D > Sidebar > Chappy", "category": "Mesh",
    "description": "Mold extraction, removable insert design and evaluated mesh intersection diagnostics",
}
import bpy
import numpy as np
from time import monotonic
from bpy.props import (BoolProperty, CollectionProperty, FloatProperty, IntProperty,
                       PointerProperty, StringProperty)
from bpy.app.handlers import persistent
from .kernel import scan
from . import mold_blender

_overlay = {}
_handle = None
_running = False
_modal_operator = None

def clear_overlay(*args):
    _overlay.clear()

def setting_changed(self, context):
    clear_overlay()

@persistent
def invalidate(scene, depsgraph):
    if not _running and _overlay:
        # An evaluated shape may depend on a rig, constraint or another object.
        # Conservatively discard rather than display stale world coordinates.
        if any(u.is_updated_geometry or u.is_updated_transform for u in depsgraph.updates):
            clear_overlay()

@persistent
def stop_on_load(*args):
    if _modal_operator is not None:
        _modal_operator.cancel(bpy.context)

@persistent
def clear_on_load(*args):
    clear_overlay()

def redraw(context):
    if context.screen:
        for a in context.screen.areas:
            if a.type == 'VIEW_3D': a.tag_redraw()

def draw_overlay():
    import gpu
    from gpu_extras.batch import batch_for_shader
    c=bpy.context
    s=c.scene
    if not s or _overlay.get("scene")!=s.as_pointer() or _overlay.get("frame")!=(s.frame_current,s.frame_subframe):
        return
    if not hasattr(s,"cic") or not s.cic.show_overlay: return
    lines=_overlay.get("lines")
    if not lines: return
    shader=gpu.shader.from_builtin('UNIFORM_COLOR')
    batch=batch_for_shader(shader,'LINES',{"pos":lines})
    previous=gpu.state.depth_test_get()
    gpu.state.depth_test_set('NONE')
    try:
        shader.bind()
        shader.uniform_float("color",(1.0,0.12,0.04,1.0))
        batch.draw(shader)
    finally:
        gpu.state.depth_test_set(previous)

class CIC_Target(bpy.types.PropertyGroup):
    obj: PointerProperty(type=bpy.types.Object,update=setting_changed)

class CIC_Rule(bpy.types.PropertyGroup):
    a: PointerProperty(type=bpy.types.Object,update=setting_changed)
    b: PointerProperty(type=bpy.types.Object,update=setting_changed)
    ga: StringProperty(name="Group A",update=setting_changed)
    gb: StringProperty(name="Group B",update=setting_changed)
    enabled: BoolProperty(default=True,update=setting_changed)

class CIC_Result(bpy.types.PropertyGroup):
    frame: IntProperty()
    subframe: FloatProperty()
    hits: IntProperty()
    status: StringProperty()
    reason: StringProperty()
    elapsed: FloatProperty()
    triangles: IntProperty()
    candidates: IntProperty()
    excluded: IntProperty()
    invalid: IntProperty()
    scanned: IntProperty()

class CIC_Settings(bpy.types.PropertyGroup):
    targets: CollectionProperty(type=CIC_Target)
    rules: CollectionProperty(type=CIC_Rule)
    results: CollectionProperty(type=CIC_Result)
    self_check: BoolProperty(name="自己交差",default=True,update=setting_changed)
    cross_check: BoolProperty(name="オブジェクト間",default=True,update=setting_changed)
    show_overlay: BoolProperty(name="赤い交差面を表示",default=True)
    first: IntProperty(name="開始",default=1)
    last: IntProperty(name="終了",default=30)
    step: IntProperty(name="間隔",default=1,min=1)
    seconds: FloatProperty(name="全体の制限秒",default=30,min=1,max=300)
    budget: IntProperty(name="候補走査上限/フレーム",default=10000000,min=1000,max=100000000)
    summary: StringProperty(default="未検査")
    result_index: IntProperty(default=0)
    progress: FloatProperty(default=0.0,min=0.0,max=1.0,subtype="FACTOR",options={"SKIP_SAVE"})

def targets(settings, context):
    objs=[]
    for t in settings.targets:
        o=t.obj
        if o is None or o.type!="MESH" or context.view_layer.objects.get(o.name)!=o:
            raise ValueError("検査対象が削除済み、または現在のビューレイヤーに存在しません")
        if o not in objs: objs.append(o)
    if not objs: raise ValueError("先に検査対象を登録してください")
    if not settings.self_check and not settings.cross_check: raise ValueError("検査方式を選択してください")
    if not settings.self_check and len(objs)<2: raise ValueError("オブジェクト間検査には2個以上必要です")
    if any(o.mode=='EDIT' for o in objs): raise ValueError("編集モードを終了してください")
    return objs

def evaluate(context, objs, settings, seconds):
    """One fresh viewport depsgraph; evaluated coordinates and global vertex IDs."""
    start=monotonic()
    deps=context.evaluated_depsgraph_get()
    vertices=[]; faces=[]; owners=[]; labels=[]; groups={}
    enabled=[r for r in settings.rules if r.enabled]
    wanted={o: set() for o in objs}
    rules=[]
    for rule in enabled:
        if rule.a not in wanted or rule.b not in wanted:
            raise ValueError("除外ルールの対象が登録されていません")
        for o,g in ((rule.a,rule.ga),(rule.b,rule.gb)):
            if g:
                if o.vertex_groups.get(g) is None: raise ValueError("除外頂点グループが見つかりません: "+g)
                wanted[o].add(g)
        rules.append((objs.index(rule.a),rule.ga,objs.index(rule.b),rule.gb))
    for owner,o in enumerate(objs):
        if monotonic()-start>=seconds: raise TimeoutError("形状取得中に時間制限")
        e=o.evaluated_get(deps)
        m=e.to_mesh(preserve_all_data_layers=bool(wanted[o]),depsgraph=deps)
        try:
            if m is None: raise ValueError("評価済みメッシュ取得失敗")
            m.calc_loop_triangles()
            offset=len(vertices)
            tri_offset=len(faces)
            coords=[tuple(e.matrix_world @ v.co) for v in m.vertices]
            tri=[tuple(t.vertices) for t in m.loop_triangles]
            if not tri: raise ValueError("三角形が存在しません: "+o.name)
            vertices.extend(coords)
            faces.extend(tuple(offset+i for i in t) for t in tri)
            owners.extend([owner]*len(tri))
            labels.extend((o.name,int(t.polygon_index)) for t in m.loop_triangles)
            for name in wanted[o]:
                group=e.vertex_groups.get(name)
                if group is None: raise ValueError("評価済み頂点グループ消失: "+name)
                members={v.index for v in m.vertices if any(g.group==group.index and g.weight>=0.5 for g in v.groups)}
                matched={tri_offset+i for i,t in enumerate(tri) if all(v in members for v in t)}
                if not matched: raise ValueError("除外グループに対象面がありません: "+name)
                groups[(owner,name)]=matched
        finally:
            e.to_mesh_clear()
    def matches(i, owner, group):
        return owners[i]==owner and (not group or i in groups[(owner,group)])
    def excluded(i,j):
        return any((matches(i,a,ga) and matches(j,b,gb)) or
                   (matches(j,a,ga) and matches(i,b,gb)) for a,ga,b,gb in rules)
    left=seconds-(monotonic()-start)
    if left<=0: raise TimeoutError("形状取得中に時間制限")
    result=scan(vertices,faces,owners,self_check=settings.self_check,
                cross_check=settings.cross_check,excluded=excluded if rules else None,
                seconds=left,pair_budget=settings.budget)
    result["seconds"]=monotonic()-start
    return result,vertices,faces,labels

def store(settings, scene, result):
    row=settings.results.add()
    row.frame=scene.frame_current; row.subframe=scene.frame_subframe
    row.status=result["status"]; row.reason=result.get("reason") or ""
    row.hits=len(result.get("hits",[])); row.elapsed=result.get("seconds",0)
    row.triangles=result.get("triangles",0); row.candidates=result.get("candidates",0)
    row.excluded=result.get("excluded",0); row.invalid=len(result.get("invalid",[]))
    row.scanned=result.get("scanned",0)

def set_overlay(scene, result, vertices, faces):
    ids=sorted({i for pair in result["hits"] for i in pair})
    lines=[]
    for i in ids[:3000]:
        a,b,c=(vertices[j] for j in faces[i])
        lines.extend((a,b,b,c,c,a))
    _overlay.update(scene=scene.as_pointer(),frame=(scene.frame_current,scene.frame_subframe),
                    lines=lines,shown=min(len(ids),3000),total=len(ids))

class CIC_OT_capture(bpy.types.Operator):
    bl_idname="cic.capture"; bl_label="選択を検査対象に登録"
    def execute(self,context):
        if _running: return {"CANCELLED"}
        s=context.scene.cic; meshes=[]
        for o in context.selected_objects:
            items=[o] if o.type=="MESH" else (list(o.children_recursive) if o.type=="ARMATURE" else [])
            for item in items:
                if item.type=="MESH" and context.view_layer.objects.get(item.name)==item and item not in meshes:
                    meshes.append(item)
        if not meshes:
            self.report({'WARNING'},"メッシュまたはアーマチュアを選択してください"); return {'CANCELLED'}
        s.targets.clear()
        for o in meshes: s.targets.add().obj=o
        s.results.clear(); s.summary="対象を登録しました"; clear_overlay(); redraw(context)
        return {'FINISHED'}

class CIC_OT_rule_add(bpy.types.Operator):
    bl_idname="cic.rule_add"; bl_label="除外ルールを追加"
    def execute(self,context):
        if _running: return {"CANCELLED"}
        s=context.scene.cic
        r=s.rules.add()
        if s.targets:
            r.a=s.targets[0].obj; r.b=s.targets[min(1,len(s.targets)-1)].obj
        # Disabled until explicitly configured and enabled.
        r.enabled=False
        clear_overlay(); redraw(context)
        return {'FINISHED'}

class CIC_OT_rule_remove(bpy.types.Operator):
    bl_idname="cic.rule_remove"; bl_label="除外ルールを削除"
    index: IntProperty()
    def execute(self,context):
        if _running: return {"CANCELLED"}
        s=context.scene.cic
        if 0<=self.index<len(s.rules): s.rules.remove(self.index)
        clear_overlay(); redraw(context)
        return {'FINISHED'}

class RangeJob:
    """Frame-granular cooperative job; shared by GUI modal and background tests.
    No Blender API calls off the main thread. A single frame is synchronous.
    """
    def __init__(self, context, range_mode):
        global _running
        if _running: raise ValueError("別の検査が実行中です")
        self.scene=context.scene; self.layer=context.view_layer
        self.s=self.scene.cic; self.range_mode=range_mode
        s=self.s
        self.objs=targets(s,context)
        if range_mode and s.first>s.last: raise ValueError("開始は終了以下にしてください")
        self.frames=range(s.first,s.last+1,s.step) if range_mode else [self.scene.frame_current]
        if len(self.frames)>1000: raise ValueError("一度に1000サンプルまで")
        self.old=(self.scene.frame_current,self.scene.frame_subframe)
        self.start=monotonic(); self.limit=s.seconds
        self.config=self.signature()
        self.done=0; self.incomplete=0; self.hits=0; self.error=None
        self.stopped=False; self.finished=False
        clear_overlay(); s.results.clear(); s.result_index=0
        _running=True
        self.progress()

    def signature(self):
        s=self.s
        return (s.self_check,s.cross_check,s.budget,s.seconds,s.first,s.last,s.step,
                tuple(t.obj.as_pointer() if t.obj else 0 for t in s.targets),
                tuple((r.a.as_pointer() if r.a else 0,r.ga,r.b.as_pointer() if r.b else 0,r.gb,r.enabled) for r in s.rules))

    def progress(self):
        self.s.summary=f"検査中 | {self.done}/{len(self.frames)} | {self.hits} 交差ペア"
        self.s.progress=self.done/len(self.frames)

    def advance(self,context):
        """Return True when no further frame can be processed."""
        if self.stopped or self.done>=len(self.frames): return True
        try:
            if context.scene!=self.scene or context.view_layer!=self.layer or self.signature()!=self.config:
                raise ValueError("検査中に対象・設定が変更されました")
            left=self.limit-(monotonic()-self.start)
            if left<=0: raise TimeoutError("全体時間制限")
            frame=self.frames[self.done]
            if self.range_mode: self.scene.frame_set(frame)
            left=self.limit-(monotonic()-self.start)
            if left<=0: raise TimeoutError("全体時間制限")
            try:
                result,v,f,_=evaluate(context,self.objs,self.s,left)
            except Exception as e:
                store(self.s,self.scene,dict(status="incomplete",reason=str(e)))
                self.incomplete+=1
                raise
            store(self.s,self.scene,result); self.done+=1
            self.hits+=len(result["hits"])
            if result["status"]!="complete": self.incomplete+=1
            if not self.range_mode: set_overlay(self.scene,result,v,f)
            if result.get("reason") in ("time_limit","pair_limit","hit_limit"):
                self.error=result["reason"]; self.stopped=True
        except Exception as e:
            self.error=type(e).__name__+": "+str(e); self.stopped=True
        self.progress()
        return self.stopped or self.done==len(self.frames)

    def finish(self, cancelled=False):
        global _running
        if self.finished: return self.s.summary
        self.finished=True
        if cancelled:
            self.error="ユーザー中断"; self.stopped=True
        try:
            if self.range_mode: self.scene.frame_set(self.old[0],subframe=self.old[1])
        except Exception as e:
            self.error="フレーム復元失敗: "+str(e)
        finally:
            _running=False
        complete=self.done==len(self.frames) and not self.incomplete and not self.error
        s=self.s
        s.progress=self.done/len(self.frames)
        s.summary=("完了" if complete else "未完了")+f" | {self.done}/{len(self.frames)} サンプル | {self.hits} 交差ペア"
        if self.error: s.summary+=" | "+self.error
        if not self.range_mode and _overlay.get("total",0)>3000: s.summary+=" | 表示は3000面まで"
        return s.summary


class CIC_OT_check(bpy.types.Operator):
    bl_idname="cic.check"; bl_label="現在のポーズを検査"
    range_mode: BoolProperty(default=False)

    @classmethod
    def poll(cls,context):
        return not _running and context.scene is not None

    def _new(self,context):
        try: return RangeJob(context,self.range_mode)
        except ValueError as e:
            context.scene.cic.summary=str(e); self.report({'WARNING'},str(e))
            return None

    def execute(self,context):
        job=self._new(context)
        if job is None: return {'CANCELLED'}
        try:
            while not job.advance(context): pass
        finally:
            summary=job.finish(); redraw(context)
        self.report({'INFO'} if summary.startswith("完了") else {'WARNING'},summary)
        return {'FINISHED'}

    def invoke(self,context,event):
        global _modal_operator
        if not self.range_mode or not context.window or bpy.app.background:
            return self.execute(context)
        self._job=self._new(context)
        if self._job is None: return {'CANCELLED'}
        self._timer=None; self._wm=context.window_manager
        try:
            self._timer=self._wm.event_timer_add(0.05,window=context.window)
            self._wm.modal_handler_add(self)
            _modal_operator=self
            redraw(context)
            return {'RUNNING_MODAL'}
        except Exception as e:
            self._job.error=str(e)
            return self._finish(context)

    def _finish(self,context,cancelled=False):
        global _modal_operator
        try:
            if self._timer is not None:
                self._wm.event_timer_remove(self._timer); self._timer=None
        finally:
            try:
                summary=self._job.finish(cancelled=cancelled)
                self.report({'INFO'} if summary.startswith("完了") else {'WARNING'},summary)
            finally:
                _modal_operator=None
                redraw(context)
        return {'FINISHED'}

    def modal(self,context,event):
        if self._job.finished: return {'FINISHED'}
        if event.type=='ESC': return self._finish(context,cancelled=True)
        if event.type=='TIMER':
            if self._job.advance(context): return self._finish(context)
            redraw(context)
        # Consume editing and playback events to keep the sampled scene stable.
        return {'RUNNING_MODAL'}

    def cancel(self,context):
        if hasattr(self,"_job") and not self._job.finished:
            self._finish(context,cancelled=True)

class CIC_OT_jump(bpy.types.Operator):
    bl_idname="cic.jump"; bl_label="移動して再検査"
    index: IntProperty()
    def execute(self,context):
        global _running
        if _running: return {"CANCELLED"}
        s=context.scene.cic
        if not 0<=self.index<len(s.results): return {'CANCELLED'}
        row=s.results[self.index]
        frame,sub=row.frame,row.subframe
        context.scene.frame_set(frame,subframe=sub)
        # Keep range history visible; only refresh overlay.
        clear_overlay()
        _running=True
        try:
            result,v,f,_=evaluate(context,targets(s,context),s,s.seconds)
            set_overlay(context.scene,result,v,f)
            self.report({'INFO'} if result["status"]=="complete" else {'WARNING'},
                        result["status"]+" | "+str(len(result["hits"]))+" ペア")
        except Exception as e:
            self.report({'WARNING'},str(e))
        finally:
            _running=False; redraw(context)
        return {'FINISHED'}

class CIC_OT_clear(bpy.types.Operator):
    bl_idname="cic.clear"; bl_label="結果をクリア"
    def execute(self,context):
        if _running: return {"CANCELLED"}
        s=context.scene.cic; s.results.clear(); s.summary="未検査"; s.progress=0
        clear_overlay(); redraw(context)
        return {'FINISHED'}

class CIC_UL_results(bpy.types.UIList):
    def draw_item(self,context,layout,data,item,icon,active_data,active_propname,index=0):
        row=layout.row(align=True)
        row.label(text=f"{item.frame}: {item.hits} pairs / {item.elapsed:.2f}s",
                  icon='ERROR' if item.status!="complete" else ('ERROR' if item.hits else 'CHECKMARK'))
        row.operator("cic.jump",text="",icon='FRAME_NEXT').index=index


class CIC_PT_panel(bpy.types.Panel):
    bl_label="Intersection Checker"; bl_idname="CIC_PT_panel"
    bl_space_type='VIEW_3D'; bl_region_type='UI'; bl_category='Chappy'
    def draw(self,context):
        s=context.scene.cic; l=self.layout
        if _running:
            l.label(text=s.summary,icon="TIME")
            l.progress(factor=s.progress,type="BAR",text=f"{s.progress*100:.0f}%")
            l.label(text="Esc: フレーム完了後に中断")
            return
        l.operator_context="INVOKE_DEFAULT"
        l.operator("cic.capture",icon='RESTRICT_SELECT_OFF')
        box=l.box(); box.label(text=f"検査対象: {len(s.targets)}")
        for t in s.targets: box.label(text=t.obj.name if t.obj else "削除済み",icon='MESH_DATA')
        row=l.row(align=True); row.prop(s,"self_check"); row.prop(s,"cross_check")
        l.operator("cic.check",text="現在のポーズを検査",icon='VIEWZOOM').range_mode=False
        box=l.box(); box.label(text="モーション検査")
        row=box.row(align=True); row.prop(s,"first"); row.prop(s,"last")
        box.prop(s,"step")
        box.operator("cic.check",text="範囲を検査",icon='PLAY').range_mode=True
        l.prop(s,"show_overlay")
        box=l.box(); box.label(text="意図的な交差の除外")
        box.operator("cic.rule_add",icon='ADD')
        for i,r in enumerate(s.rules):
            b=box.box(); row=b.row(align=True); row.prop(r,"enabled",text="有効")
            row.operator("cic.rule_remove",text="",icon='X').index=i
            for key,gkey in (("a","ga"),("b","gb")):
                b.prop(r,key,text=key.upper())
                obj=getattr(r,key)
                if obj: b.prop_search(r,gkey,obj,"vertex_groups",text="部位")
                else: b.prop(r,gkey,text="部位")
            if not r.ga or not r.gb: b.label(text="空欄 = 対象全体",icon='INFO')
        box=l.box(); box.prop(s,"seconds"); box.prop(s,"budget")
        l.label(text=s.summary)
        l.label(text="履歴: 検査時の結果（再検査で更新）",icon='INFO')
        l.template_list("CIC_UL_results","",s,"results",s,"result_index",rows=4)
        if 0<=s.result_index<len(s.results):
            item=s.results[s.result_index]
            l.label(text=f"{item.status} / {item.reason}")
            l.label(text=f"三角形 {item.triangles} / 候補 {item.candidates}")
            l.label(text=f"除外 {item.excluded} / 退化 {item.invalid}")
        l.operator("cic.clear",icon='TRASH')

_classes=(CIC_Target,CIC_Rule,CIC_Result,CIC_Settings,CIC_OT_capture,CIC_OT_rule_add,
          CIC_OT_rule_remove,CIC_OT_check,CIC_OT_jump,CIC_OT_clear,CIC_UL_results,CIC_PT_panel)

def register():
    global _handle
    for cls in _classes: bpy.utils.register_class(cls)
    bpy.types.Scene.cic=PointerProperty(type=CIC_Settings)
    mold_blender.register()
    bpy.app.handlers.depsgraph_update_post.append(invalidate)
    bpy.app.handlers.load_pre.append(stop_on_load)
    bpy.app.handlers.load_post.append(clear_on_load)
    bpy.app.handlers.undo_post.append(clear_on_load)
    bpy.app.handlers.redo_post.append(clear_on_load)
    if not bpy.app.background:
        _handle=bpy.types.SpaceView3D.draw_handler_add(draw_overlay,(),'WINDOW','POST_VIEW')

def unregister():
    global _handle
    stop_on_load()
    if stop_on_load in bpy.app.handlers.load_pre: bpy.app.handlers.load_pre.remove(stop_on_load)
    if _handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_handle,'WINDOW'); _handle=None
    if invalidate in bpy.app.handlers.depsgraph_update_post: bpy.app.handlers.depsgraph_update_post.remove(invalidate)
    if clear_on_load in bpy.app.handlers.load_post: bpy.app.handlers.load_post.remove(clear_on_load)
    for handlers in (bpy.app.handlers.undo_post,bpy.app.handlers.redo_post):
        if clear_on_load in handlers: handlers.remove(clear_on_load)
    clear_overlay()
    mold_blender.unregister()
    del bpy.types.Scene.cic
    for cls in reversed(_classes): bpy.utils.unregister_class(cls)
