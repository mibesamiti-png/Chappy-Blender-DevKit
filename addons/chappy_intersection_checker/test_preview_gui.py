"""Real Blender UI smoke under Xvfb. Verify draw callback executes in POST_VIEW.
Not a screenshot-based readability assessment or manual mouse interaction test.
"""
import bpy,os,sys,pathlib,time,traceback,json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import chappy_intersection_checker as cic
from chappy_intersection_checker import mold_blender as mb
state={"draws":0,"callbacks":0,"error":None,"stage":0,"start":time.monotonic()}
bpy.context.preferences.view.show_splash=False
handle=None

def draw():
    try:
        state["callbacks"]+=1
        if state["callbacks"]<=2:
            print("CIC_DRAW_CONTEXT",str(bpy.context.scene),str(bpy.context.view_layer),mb.preview_valid(bpy.context),list(mb._preview),flush=True)
        if mb.draw_preview()==2:state["draws"]+=1
    except Exception:
        state["error"]=traceback.format_exc()

def fail(message):
    print("CIC_PREVIEW_GUI_FAILURE "+str(message),flush=True)
    os._exit(1)

def tick():
    global handle
    try:
        if state["error"]:return fail(state["error"])
        if time.monotonic()-state["start"]>45:return fail("GUI draw timeout: "+str(state)+" cache="+str(list(mb._preview)))
        wm=bpy.context.window_manager
        if not wm.windows:return .2
        win=wm.windows[0]
        area=next((a for a in win.screen.areas if a.type=="VIEW_3D"),None)
        if not area:return .2
        region=next(r for r in area.regions if r.type=="WINDOW")
        with bpy.context.temp_override(window=win,area=area,region=region):
            ctx=bpy.context
            if state["stage"]==0:
                cic.register()
                cube=bpy.data.objects.get("Cube")
                assert cube is not None
                ctx.view_layer.objects.active=cube
                s=ctx.scene.cic_mold;s.mode="TWO";s.axis="Z";s.margin=.5
                assert bpy.ops.cic.mold(make=True)=={"FINISHED"},s.summary
                ctx.window_manager.cic_mold_preview_factor=.5
                area.spaces.active.shading.type="SOLID"
                ctx.view_layer.update()
                state["stage"]=-1
                print("CIC_GUI_FIXTURE_READY",flush=True)
            elif state["stage"]==-1:
                # Let creation/depsgraph/UI updates settle before capturing.
                ctx.view_layer.update()
                assert bpy.ops.cic.mold_preview()=={"FINISHED"}
                assert mb.preview_valid(ctx)
                # Replace the normal handler with an instrumented wrapper for
                # the test only, exercising the same GPU draw function.
                bpy.types.SpaceView3D.draw_handler_remove(mb._preview_handle,"WINDOW")
                mb._preview_handle=None
                handle=bpy.types.SpaceView3D.draw_handler_add(draw,(),"WINDOW","POST_VIEW")
                state["stage"]=1
                print("CIC_GUI_CAPTURE_READY",flush=True)
            elif state["stage"]==1 and not mb.preview_valid(ctx):
                return fail("preview invalidated before first draw: "+str(state))
            elif state["stage"]==1 and state["draws"]>0:
                state["half_draws"]=state["draws"]
                ctx.window_manager.cic_mold_preview_factor=1.
                state["stage"]=2
            elif state["stage"]==2 and not mb.preview_valid(ctx):
                return fail("slider invalidated preview: "+str(state))
            elif state["stage"]==2 and state["draws"]>state["half_draws"]:
                assert bpy.ops.cic.mold_preview(stop=True)=={"FINISHED"}
                assert not mb.preview_valid(ctx)
                bpy.types.SpaceView3D.draw_handler_remove(handle,"WINDOW")
                handle=None
                cic.unregister()
                print("CIC_PREVIEW_GUI_ACCEPTANCE "+json.dumps({"version":bpy.app.version_string,
                      "draw_callbacks":state["draws"],"slider_positions":[.5,1.],"gpu_draw":True}),flush=True)
                bpy.ops.wm.quit_blender()
                return None
            area.tag_redraw()
        return .2
    except Exception:return fail(traceback.format_exc())

bpy.app.timers.register(tick,first_interval=.5)
