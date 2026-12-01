"""R49D native negative snap checks and cue geometry lifecycle.
GPU cue rendering tested via injected callback, not foreground screenshot.
"""
import bpy,pathlib,sys,importlib.util,json,traceback,math
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49d_sidebar',R/'sidebar.py')
d=importlib.util.module_from_spec(spec);sys.modules[spec.name]=d;spec.loader.exec_module(d)
c=d.c;x=d.x;k=x.k;z=d.z;y=d.y;a=d.a
def inventory():return tuple(set(i.keys()) for i in (bpy.data.objects,bpy.data.meshes,bpy.data.curves))
def reject(fn,reason):
 try:fn()
 except ValueError as e:assert str(e)==reason,(str(e),reason);return True
 raise AssertionError('unexpected acceptance '+reason)
def run():
 ctx=bpy.context;scene=ctx.scene;s=scene.r48y
 src,old,corners=x.n.fixture('snap',.8,.6,(.4,.3),(1,-.4,.6));frame=x.n.Frame(corners)
 s.source=src;s.mode='patch';s.guide=old
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('snap_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 ctx.view_layer.update();before=x.signature(src,corners,{'test':True});checks={}
 def ray(st,px,py):
  origin=frame.world((px,py,1.7));direction=Vector(frame.world((px,py,-1.7)))-Vector(origin)
  return st.add_ray(origin,direction)
 def draw(slot,points):
  st=c.Stroke(scene,slot)
  for px,py in points:assert ray(st,px,py)=='added'
  obj=st.finish();ctx.view_layer.update();return obj
 sides,g=x.o.fixture('curved');bottom,right,top,left=sides
 base=inventory();checks['missing_dependency']=reject(lambda:c.Stroke(scene,'top'),'required_curve');assert inventory()==base
 draw('bottom',bottom);draw('right',right);draw('left',left)
 base=inventory();st=c.Stroke(scene,'guide')
 assert len(d.cues(st))==2 and all(len(pos)==64 and not near for _,pos,near in d.cues(st))
 for index,positions,near in d.cues(st):
  p=frame.local(st.targets[index])
  assert all(abs(math.hypot(frame.local(q)[0]-p[0],frame.local(q)[1]-p[1])-c.SNAP)<2e-6 for q in positions)
 checks['cue_radius']=True
 assert ray(st,-.86,.008)=='added';assert ray(st,0,-.22)=='added';assert ray(st,.86,.007)=='added'
 assert all(near for _,_,near in d.cues(st));checks['near_color_state']=True
 st.cancel();assert inventory()==base
 st=c.Stroke(scene,'guide')
 for px,py in ((-.70,0),(0,-.22),(.86,0)):assert ray(st,px,py)=='added'
 assert any(not near for _,_,near in d.cues(st));checks['distant_endpoint']=reject(st.finish,'snap_endpoint_too_far')
 assert inventory()==base and s.guide==old
 st=c.Stroke(scene,'guide')
 for px,py in g:assert ray(st,px,py)=='added'
 loc=s.left.location.copy();s.left.location.z+=.01;ctx.view_layer.update()
 checks['changed_dependency']=reject(st.finish,'snap_dependency_changed');s.left.location=loc;ctx.view_layer.update()
 assert inventory()==base and s.guide==old
 st=c.Stroke(scene,'guide')
 for px,py in ((-.84,0),(-.86,0),(.86,0)):assert ray(st,px,py)=='added'
 checks['collapsed_segment']=reject(st.finish,'snap_collapsed_segment');assert inventory()==base and s.guide==old
 st=c.Stroke(scene,'guide');groups=[];lines=[];removed=[];owner=(1,2,3,4);current=[owner]
 overlay=d.Overlay(st,owner,add=lambda *args:7,remove=lambda h,r:removed.append(h),get_scope=lambda:current[0],render=lines.append,cue_render=groups.append)
 overlay.install();overlay.draw();assert len(groups)==1 and not lines
 assert ray(st,-.86,.008)=='added';overlay.draw();assert len(lines)==1 and groups[-1][1][2]
 current[0]=(0,0,0,0);overlay.draw();assert len(groups)==2
 overlay.close();overlay.close();assert removed==[7];st.cancel()
 checks['cue_lifecycle']=True
 assert inventory()==base and s.guide==old and x.signature(src,corners,{'test':True})==before
 checks['originals_unchanged']=True
 return {'checks':checks,'snap_radius':c.SNAP,'cue_segments_per_target':32}
def main():
 report={'blender':bpy.app.version_string,'backend':'mocked_cue_draw'}
 d.register()
 try:
  try:report['case']=run()
  except Exception:report['error']=traceback.format_exc()
 finally:d.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r48z') and not hasattr(bpy.types.Scene,'r48y')
 report['complete']='error' not in report and report['unregistered']
 print('R49D_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
