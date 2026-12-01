"""R49G registered pair panel and atomic output acceptance, background only."""
import bpy,pathlib,sys,json,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49g_sidebar',R/'sidebar.py')
g=importlib.util.module_from_spec(spec);sys.modules[spec.name]=g;spec.loader.exec_module(g)
f=g.f;x=g.x;k=g.k;m=g.m
def curve(name,points,frame):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
 sp=data.splines.new('POLY');sp.points.add(len(points)-1)
 for pt,(a,b) in zip(sp.points,points):pt.co=(*frame.world((a,b,k.surface(a,b))),1)
 obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);return obj
def run(name,dims):
 ctx=bpy.context;scene=ctx.scene;s=scene.r48y;t=scene.r49g
 src,_,corners=f.n.fixture(name,.8,.6,(.4,.3),(1,-.4,.6));frame=f.n.Frame(corners)
 s.source=src;s.mode='patch';s.nx=str(dims[0][0]);s.ny=str(dims[0][1]);t.nx=str(dims[1][0])
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new(name+'_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 seam,rows=f.p.fixture(name);sides,guide=rows[0]
 for slot,points in zip(('bottom','right','top','left','guide'),(*sides,guide)):
  setattr(s,slot,curve(name+'_first_'+slot,points,frame))
 sides,guide=rows[1]
 for slot,points in zip(('bottom','top','outer','guide'),(sides[0],sides[2],sides[1],guide)):
  setattr(t,slot,curve(name+'_next_'+slot,points,frame))
 ctx.view_layer.update();base=f.inventory();sig=g.read(ctx)[3];checks={}
 expected=sum(d[0] for d in dims)*dims[0][1]
 def preview():
  assert bpy.ops.gl_pair.preview()=={'FINISHED'},t.status
  st=g.ACTIVE[scene.as_pointer()];assert len(st['overlay'].data.polygons)==expected
  assert st['overlay'].display_type=='WIRE' and st['overlay'].hide_render
  assert g.read(ctx)[3]==sig
  return st
 def clean():
  assert not g.ACTIVE and f.inventory()==base
 st=preview();report=json.loads(st['payload'].report_json)
 assert bpy.ops.gl_pair.commit()=={'FINISHED'},t.status
 fresh=set(bpy.data.objects.keys())-base[0];assert len(fresh)==1
 out=bpy.data.objects[next(iter(fresh))];assert len(out.data.polygons)==expected
 assert g.read(ctx)[3]==sig;checks['commit']=True;m.delete_owned(out);clean()
 assert bpy.ops.gl_pair.commit()=={'CANCELLED'};checks['replay']=True
 preview();assert bpy.ops.gl_pair.cancel()=={'FINISHED'};clean();checks['cancel']=True
 st=preview();st['overlay'].location.x+=.01;ctx.view_layer.update()
 assert bpy.ops.gl_pair.commit()=={'CANCELLED'} and t.status=='preview_changed',t.status
 clean();checks['overlay_edit']=True
 preview();old=t.nx;t.nx='6'
 assert bpy.ops.gl_pair.commit()=={'CANCELLED'} and t.status=='input_changed',t.status
 clean();t.nx=old;checks['division_edit']=True
 preview();loc=t.guide.location.copy();t.guide.location.z+=.1;ctx.view_layer.update()
 assert bpy.ops.gl_pair.commit()=={'CANCELLED'},t.status
 clean();t.guide.location=loc;ctx.view_layer.update();checks['next_curve_edit']=True
 preview();loc=s.right.location.copy();s.right.location.z+=.1;ctx.view_layer.update()
 assert bpy.ops.gl_pair.commit()=={'CANCELLED'},t.status
 clean();s.right.location=loc;ctx.view_layer.update();checks['shared_curve_edit']=True
 assert g.read(ctx)[3]==sig;checks['originals_unchanged']=True
 return {'topology':report['topology'],'shared_edges':report['shared_edges'],'methods':report['methods'],'checks':checks}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 g.register()
 try:
  for name,dims in [('straight',((4,8),(8,8))),('curved',((8,8),(8,8)))]:
   try:report['cases'][name]=run(name,dims)
   except Exception:report['cases'][name]={'error':traceback.format_exc()}
   print('R49G_CASE',name,json.dumps(report['cases'][name]),flush=True)
 finally:g.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r49g') and not g.ACTIVE
 report['complete']=report['unregistered'] and all('error' not in a for a in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
