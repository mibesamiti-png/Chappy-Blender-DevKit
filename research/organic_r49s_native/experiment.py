"""R49S: persistent Text graph + source and marker references, two Blender processes."""
import bpy,pathlib,sys,importlib.util,json,traceback
R=pathlib.Path(__file__).resolve().parent
import os
PACKAGE='chappy_patch_lab'
phase=sys.argv[sys.argv.index('--')+1]
archive=pathlib.Path(sys.argv[sys.argv.index('--')+2]).resolve()
if phase=='prepare':
 assert bpy.ops.preferences.addon_install(filepath=str(archive),overwrite=True)=={'FINISHED'}
assert bpy.ops.preferences.addon_enable(module=PACKAGE)=={'FINISHED'}
pkg=sys.modules[PACKAGE];adapter=pkg.adapter;u=adapter.u;k=u.k;j=u.j;x=u.x;m=u.m
root=pathlib.Path(pkg.__file__).resolve().parent
assert root.is_relative_to(pathlib.Path(os.environ['BLENDER_USER_SCRIPTS']).resolve())
assert 'native_acceptance' not in sys.modules and 'cbdk_geometry' not in sys.modules
for name,mod in tuple(sys.modules.items()):
 if name.startswith(PACKAGE+'.') and getattr(mod,'__file__',None):
  assert pathlib.Path(mod.__file__).resolve().is_relative_to(root),(name,mod.__file__)
def inventory():return set(bpy.data.objects.keys()),set(bpy.data.meshes.keys())
def prepare():
 ctx=bpy.context;s=ctx.scene.r49l
 src,_,corners=j.n.fixture('policy_persistent',.8,.6,(.4,.3),(1,-.4,.6));graph=j.fixture('grid')
 s.source=src
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('policy_corner'+str(i),None);ctx.scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 text=bpy.data.texts.new('GL_policy_document.json');legacy=k.serialize(graph);text.write(legacy);text.use_fake_user=True;s.document=text
 s.edge=graph['patches'][0]['edges'][0];s.count='6';ctx.view_layer.update()
 base=inventory();checks={}
 assert u.parse(legacy)['policies']==['auto']*4
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 st=u.ACTIVE[ctx.scene.as_pointer()];assert json.loads(st['payload'].report_json)['methods']==['native_grid_fill']*4 and text.as_string()==legacy
 checks['legacy_read_only']=True
 doc,sig=u.read(ctx)
 assert k.reject(lambda:doc.set_policy(0,'invalid'),'patch_policy')
 assert text.as_string()==legacy and u.ACTIVE[ctx.scene.as_pointer()] is st
 checks['invalid_policy_preserves_preview']=True
 s.patch_index=0;s.policy='guided'
 assert bpy.ops.gl_graph.edit_policy()=={'FINISHED'},s.status
 assert not u.ACTIVE and inventory()==base
 current=u.parse(text.as_string());assert current['graph']==u.parse(legacy)['graph'] and current['policies']==['guided','auto','auto','auto']
 assert json.loads(text.as_string())['schema']==2
 checks['explicit_migration']=True
 assert bpy.ops.gl_graph.commit()=={'CANCELLED'};checks['stale_rejected']=True
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 report=json.loads(u.ACTIVE[ctx.scene.as_pointer()]['payload'].report_json)
 assert report['methods']==['guided_coons','native_grid_fill','native_grid_fill','native_grid_fill']
 checks['selected_policy_used']=True
 assert isinstance(u.read(ctx)[0].session,u.engine.PolicySession)
 checks['shared_engine_active']=True
 assert bpy.ops.gl_graph.cancel()=={'FINISHED'} and not u.ACTIVE and inventory()==base
 checks['initial_preview_cleanup']=True
 frame=j.n.Frame(corners);points=graph['patches'][0]['guide']
 data=bpy.data.curves.new('integrated_guide','CURVE');data.dimensions='3D'
 spline=data.splines.new('POLY');spline.points.add(len(points)-1)
 for i,(a,b) in enumerate(points):
  if 0<i<len(points)-1:b-=.018
  spline.points[i].co=(*frame.world((a,b,j.k.surface(a,b))),1)
 obj=bpy.data.objects.new('integrated_guide',data);ctx.scene.collection.objects.link(obj);ctx.view_layer.update()
 new_base=inventory()
 assert new_base[0]==base[0]|{obj.name} and new_base[1]==base[1]
 base=new_base
 t=ctx.scene.r49m;t.patch_index=0;t.curve=obj
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 previous=u.ACTIVE[ctx.scene.as_pointer()]['payload']
 assert bpy.ops.gl_graph.edit_guide()=={'FINISHED'},s.status
 assert not u.ACTIVE and inventory()==base
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 edited=u.ACTIVE[ctx.scene.as_pointer()]['payload']
 assert previous.faces==edited.faces and any(a!=b for a,b in zip(previous.vertices,edited.vertices))
 for index in (1,2,3):assert u.n.region(previous,index,graph)==u.n.region(edited,index,graph)
 assert u.parse(text.as_string())['policies']==current['policies']
 checks['guide_edit_shared_engine']=True
 assert bpy.ops.gl_graph.edit()=={'FINISHED'},s.status
 assert not u.ACTIVE and u.parse(text.as_string())['policies']==current['policies']
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 payload=u.ACTIVE[ctx.scene.as_pointer()]['payload'];assert len(payload.faces)==196
 checks['division_edit_keeps_policy']=True
 assert bpy.ops.wm.save_as_mainfile(filepath=str(R/'graph_roundtrip.blend'))=={'FINISHED'}
 assert not u.ACTIVE and inventory()==base;checks['save_cleanup']=True
 (R/'prepare.json').write_text(json.dumps({'text':text.as_string(),'source':src.name,'markers':[getattr(s,'corner'+str(i)).name for i in range(4)],'objects':sorted(base[0]),'meshes':sorted(base[1]),'geometry':j.k.audit.snapshot(src.data),'payload':x.l.digest([payload.vertices,payload.faces])}))
 return {'checks':checks,'methods':json.loads(payload.report_json)['methods']}
def resume():
 ctx=bpy.context;s=ctx.scene.r49l;old=json.loads((R/'prepare.json').read_text());checks={}
 assert s.document and s.document.as_string()==old['text']
 assert s.source.name==old['source'] and [getattr(s,'corner'+str(i)).name for i in range(4)]==old['markers']
 assert x.canonical(j.k.audit.snapshot(s.source.data))==x.canonical(old['geometry'])
 assert inventory()==(set(old['objects']),set(old['meshes'])) and not u.ACTIVE
 assert u.parse(s.document.as_string())['policies']==['guided','auto','auto','auto']
 assert ctx.scene.r49m.curve and ctx.scene.r49m.curve.name=='integrated_guide'
 assert isinstance(u.read(ctx)[0].session,u.engine.PolicySession)
 checks['references_policy_restored']=True
 base=inventory();doc,sig=u.read(ctx)
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 payload=u.ACTIVE[ctx.scene.as_pointer()]['payload'];assert len(payload.faces)==196
 assert x.l.digest([payload.vertices,payload.faces])==old['payload']
 checks['identical_regeneration']=True
 assert bpy.ops.gl_graph.commit()=={'FINISHED'},s.status
 new=set(bpy.data.objects.keys())-base[0];assert len(new)==1
 out=bpy.data.objects[next(iter(new))];assert len(out.data.polygons)==196
 m.delete_owned(out);assert inventory()==base and u.read(ctx)[1]==sig
 checks['reopened_commit']=True
 return {'checks':checks,'quads':196}
def main():
 phase=sys.argv[sys.argv.index('--')+1];report={'phase':phase,'blender':bpy.app.version_string}
 report['installed_root']=str(root)
 try:
  try:report['case']=prepare() if phase=='prepare' else resume()
  except Exception:report['error']=traceback.format_exc()
 finally:assert bpy.ops.preferences.addon_disable(module=PACKAGE)=={'FINISHED'}
 report['unregistered']=not hasattr(bpy.types.Scene,'r49l') and not hasattr(bpy.types.Scene,'r49m') and not u.ACTIVE
 report['complete']='error' not in report and report['unregistered']
 print('R49S_RESULT',json.dumps(report),flush=True)
 (R/(phase+'_result.json')).write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
