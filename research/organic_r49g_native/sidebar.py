"""R49G: adjacent pair sidebar, reuse the existing first patch and its right seam."""
import bpy,pathlib,sys,importlib.util,math
from bpy.props import PointerProperty,EnumProperty,StringProperty
R=pathlib.Path(__file__).resolve().parent
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
f=load('r49g_f',R.parent/'organic_r49f_native'/'experiment.py')
y=load('r49g_y',R.parent/'organic_r48y_native'/'sidebar.py')
x=f.x;k=f.k;l=f.l;m=f.m
ACTIVE={}
def read(ctx):
 scene=ctx.scene;s=scene.r49g
 if scene.r48y.mode!='patch':raise ValueError('first_patch_required')
 src,corners,left,first_sig=y.read(ctx)
 frame,tree=x.chart(src,corners)
 curves=[y.required(getattr(s,name),'CURVE') for name in ('bottom','top','outer','guide')]
 existing=[getattr(scene.r48y,name) for name in ('bottom','right','top','left','guide')]
 if len({o.as_pointer() for o in existing+curves})!=9:raise ValueError('distinct_curves_required')
 world=[m.curve_points(o) for o in curves];local=[]
 for pts in world:
  if not 2<=len(pts)<=65:raise ValueError('curve_count')
  xy=[]
  for point in pts:
   a,b,z=frame.local(point)
   if not all(math.isfinite(t) for t in (a,b,z)):raise ValueError('curve_domain')
   a=math.copysign(1,a) if abs(abs(a)-1)<2e-5 else a
   b=math.copysign(1,b) if abs(abs(b)-1)<2e-5 else b
   if abs(a)>1 or abs(b)>1:raise ValueError('curve_domain')
   if abs(k.project(tree,a,b)[2]-z)>.035:raise ValueError('curve_off_surface')
   xy.append((a,b))
  local.append(xy)
 b,t,outer,g=local;lb,seam,lt,lo=left['sides']
 def snap(points,i,target):
  if math.dist(points[i],target)>2e-5:raise ValueError('curve_endpoint_mismatch')
  points[i]=tuple(target)
 snap(b,0,seam[0]);snap(t,0,seam[-1])
 snap(outer,0,b[-1]);snap(outer,-1,t[-1])
 snap(g,0,f.o.interpolate(seam,.5));snap(g,-1,f.o.interpolate(outer,.5))
 req={'mode':'pair','seam':seam,'patches':[
  {'bottom':lb,'top':lt,'outer':lo,'guide':left['guide'],'nx':left['nx'],'ny':left['ny']},
  {'bottom':b,'top':t,'outer':outer,'guide':g,'nx':int(s.nx),'ny':left['ny']}]}
 sig=l.digest([first_sig,x.signature(src,corners,req),[o.as_pointer() for o in curves],world])
 return src,corners,req,sig
def clear(scene):
 st=ACTIVE.pop(scene.as_pointer(),None)
 if st:st['session'].cancel();m.delete_owned(st['overlay'])
def preview(ctx):
 scene=ctx.scene;clear(scene);y.clear(scene)
 src,corners,req,sig=read(ctx);session=f.Session(src,corners);overlay=None;mesh=None
 try:
  payload=session.preview(req);frame=f.n.Frame(corners)
  mesh=k.make_mesh('GL_pair_preview',tuple(frame.world(pt) for pt in payload.vertices),[],payload.faces)
  overlay=bpy.data.objects.new('GL_pair_preview',mesh);scene.collection.objects.link(overlay)
  overlay.display_type='WIRE';overlay.show_in_front=True;overlay.hide_render=True
  ctx.view_layer.update()
  if read(ctx)[3]!=sig:raise ValueError('input_changed')
  ACTIVE[scene.as_pointer()]={'session':session,'payload':payload,'overlay':overlay,'signature':sig,'overlay_signature':y.overlay_signature(overlay)}
  scene.r49g.status=str(len(payload.faces))+' quads / shared seam'
  return payload
 except Exception:
  session.cancel()
  if overlay:m.delete_owned(overlay)
  elif mesh and mesh.users==0:bpy.data.meshes.remove(mesh)
  raise
def commit(ctx):
 scene=ctx.scene;st=ACTIVE.get(scene.as_pointer())
 if not st:raise ValueError('no_preview')
 try:
  _,_,req,sig=read(ctx)
  if sig!=st['signature']:raise ValueError('input_changed')
  if y.overlay_signature(st['overlay'])!=st['overlay_signature']:raise ValueError('preview_changed')
  out=st['session'].commit(req,st['payload']);out.name='GL_pair_committed';scene.r49g.status='Committed: '+out.name
  return out
 finally:clear(scene)
def ptr(name):return PointerProperty(name=name,type=bpy.types.Object,poll=lambda self,obj:obj.type=='CURVE')
class Settings(bpy.types.PropertyGroup):
 bottom:ptr('Next bottom (L to R)')
 top:ptr('Next top (L to R)')
 outer:ptr('Next right (B to T)')
 guide:ptr('Next guide (L to R)')
 nx:EnumProperty(name='Next horizontal divisions',items=[(str(i),str(i),'') for i in (4,6,8,10,12)],default='8')
 status:StringProperty(default='Use first patch right boundary as seam')
class Preview(bpy.types.Operator):
 bl_idname='gl_pair.preview';bl_label='Preview adjacent pair'
 def execute(self,ctx):
  try:preview(ctx);return {'FINISHED'}
  except Exception as e:ctx.scene.r49g.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Commit(bpy.types.Operator):
 bl_idname='gl_pair.commit';bl_label='Commit joined mesh'
 def execute(self,ctx):
  try:commit(ctx);return {'FINISHED'}
  except Exception as e:ctx.scene.r49g.status=str(e);self.report({'WARNING'},str(e));return {'CANCELLED'}
class Cancel(bpy.types.Operator):
 bl_idname='gl_pair.cancel';bl_label='Cancel pair preview'
 def execute(self,ctx):clear(ctx.scene);return {'FINISHED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_adjacent_pair';bl_label='Geometry Lab - Adjacent Pair'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,ctx):
  layout=self.layout;s=ctx.scene.r49g
  layout.label(text='First patch: Shared Patch panel')
  layout.prop(ctx.scene.r48y,'right',text='Shared seam')
  layout.label(text='Shared vertical divisions: '+ctx.scene.r48y.ny)
  for name in ('bottom','top','outer','guide','nx'):layout.prop(s,name)
  layout.operator('gl_pair.preview')
  row=layout.row();row.enabled=ctx.scene.as_pointer() in ACTIVE;row.operator('gl_pair.commit');row.operator('gl_pair.cancel')
  layout.label(text=s.status)
CLASSES=(Settings,Preview,Commit,Cancel,Panel)
def register():
 y.register()
 for cls in CLASSES:bpy.utils.register_class(cls)
 bpy.types.Scene.r49g=PointerProperty(type=Settings)
def unregister():
 for scene in bpy.data.scenes:clear(scene)
 del bpy.types.Scene.r49g
 for cls in reversed(CLASSES):bpy.utils.unregister_class(cls)
 y.unregister()
if __name__=='__main__':register()
