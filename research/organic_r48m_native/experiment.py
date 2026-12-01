import bpy, pathlib, sys, json, traceback
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R))
import sidebar as ui
def source():
 n=24;v=[(x,y,ui.k.surface(x,y)) for j in range(n+1) for i in range(n+1) for x,y in [(-1+2*i/n,-1+2*j/n)]]
 f=[]
 for j in range(n):
  for i in range(n):
   a=j*(n+1)+i;f.append((a,a+1,a+n+2,a+n+1))
 o=bpy.data.objects.new('Test_source',ui.k.make_mesh('Test_source_mesh',v,[],f));bpy.context.scene.collection.objects.link(o);return o
def curve(points):
 c=bpy.data.curves.new('Test_stroke','CURVE');c.dimensions='3D';s=c.splines.new('POLY');s.points.add(len(points)-1)
 for p,(x,y) in zip(s.points,points):p.co=(x,y,ui.k.surface(x,y),1)
 o=bpy.data.objects.new('Test_stroke',c);bpy.context.scene.collection.objects.link(o);return o
def check(ok,label,report):
 report[label]=bool(ok);assert ok,label
def main():
 ui.register();report={}
 try:
  scene=bpy.context.scene;s=scene.r48m;src=source();g=curve(ui.l.CASES['asymmetric_8'][1]);s.source=src;s.guide=g;s.divisions='8'
  bpy.context.view_layer.objects.active=src;src.select_set(True);bpy.context.view_layer.update()
  before=ui.fingerprint(src,g,8)
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'preview_operator',report)
  state=ui.current(scene);check(state is not None and state['preview'].display_type=='WIRE' and len(state['preview'].data.polygons)==64,'wire_preview',report)
  check(ui.fingerprint(src,g,8)==before,'source_guide_unchanged',report)
  check(bpy.context.view_layer.objects.active==src and src.select_get(),'selection_restored',report)
  g.data.splines[0].points[2].co.y+=.02
  check(bpy.ops.gl_patch.commit()=={'CANCELLED'} and ui.current(scene) is None,'guide_edit_rejected',report)
  g.data.splines[0].points[2].co.y-=.02
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'regenerate',report)
  src.data.vertices[300].co.z+=.005;src.data.update()
  check(bpy.ops.gl_patch.commit()=={'CANCELLED'} and ui.current(scene) is None,'source_edit_rejected',report)
  src.data.vertices[300].co.z-=.005;src.data.update()
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'preview_again',report)
  ui.current(scene)['preview'].data.vertices[10].co.z+=.01
  check(bpy.ops.gl_patch.commit()=={'CANCELLED'} and ui.current(scene) is None,'preview_edit_rejected',report)
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'preview_for_cancel',report)
  check(bpy.ops.gl_patch.cancel()=={'FINISHED'} and ui.current(scene) is None,'cancel',report)
  check(bpy.ops.gl_patch.commit()=={'CANCELLED'},'cancelled_commit_rejected',report)
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'preview_for_settings_change',report)
  s.divisions='10'
  check(bpy.ops.gl_patch.commit()=={'CANCELLED'},'division_change_rejected',report)
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'preview_new_divisions',report)
  before=ui.fingerprint(src,g,10);expected=ui.current(scene)['target'];payload=ui.current(scene)['payload']
  check(bpy.ops.gl_patch.commit()=={'FINISHED'},'commit_operator',report)
  check(expected.name.startswith('GL_guided_patch') and len(expected.data.polygons)==100 and not expected.hide_viewport,'visible_output',report)
  check(ui.fingerprint(src,g,10)==before and ui.current(scene) is None,'commit_source_unchanged',report)
  check(ui.l.target_hash(expected)==ui.l.digest([payload.vertices,payload.faces]),'committed_payload_match',report)
  check(bpy.ops.gl_patch.commit()=={'CANCELLED'},'replay_rejected',report)
  check(not any(o.name.startswith(('GL_pending_target','GL_patch_preview')) for o in scene.objects),'no_temporary_objects',report)
  check(bpy.ops.gl_patch.preview()=={'FINISHED'},'unregister_preview',report)
  ui.unregister()
  check(not hasattr(bpy.types.Scene,'r48m') and not ui.ACTIVE and not any(o.name.startswith(('GL_pending_target','GL_patch_preview')) for o in scene.objects),'unregister_cleanup',report)
  report['complete']=True
 except Exception:
  report['complete']=False;report['error']=traceback.format_exc()
 finally:
  (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R48M_RESULT',json.dumps(report),flush=True)
 assert report['complete']
if __name__=='__main__':main()
