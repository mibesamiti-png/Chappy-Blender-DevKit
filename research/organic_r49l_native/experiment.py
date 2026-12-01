"""R49L: persistent Text graph + source and marker references, two Blender processes."""
import bpy,pathlib,sys,importlib.util,json,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49l_sidebar',R/'sidebar.py')
u=importlib.util.module_from_spec(spec);sys.modules[spec.name]=u;spec.loader.exec_module(u)
k=u.k;j=u.j;x=u.x;m=u.m
def inventory():return set(bpy.data.objects.keys()),set(bpy.data.meshes.keys())
def prepare():
 ctx=bpy.context;s=ctx.scene.r49l
 src,_,corners=j.n.fixture('persistent',.8,.6,(.4,.3),(1,-.4,.6));req=j.fixture('grid')
 s.source=src
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('persist_corner'+str(i),None);ctx.scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 text=bpy.data.texts.new('GL_graph_document.json');text.write(k.serialize(req));text.use_fake_user=True;s.document=text
 s.edge=req['patches'][0]['edges'][0];s.count='6';ctx.view_layer.update()
 base=inventory();original=text.as_string();checks={}
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 assert len(u.ACTIVE[ctx.scene.as_pointer()]['payload'].faces)==168
 old=s.edge;s.edge='missing'
 assert bpy.ops.gl_graph.edit()=={'CANCELLED'} and text.as_string()==original and u.ACTIVE
 s.edge=old;checks['invalid_edit_preserves_preview']=True
 assert bpy.ops.gl_graph.edit()=={'FINISHED'},s.status
 assert not u.ACTIVE and inventory()==base
 checks['edit_clears_preview']=True
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 assert len(u.ACTIVE[ctx.scene.as_pointer()]['payload'].faces)==196
 # External edit changes raw Text while leaving structurally valid JSON.
 canonical=text.as_string();text.write(' ')
 assert bpy.ops.gl_graph.commit()=={'CANCELLED'} and s.status=='input_changed'
 assert not u.ACTIVE and inventory()==base
 checks['external_text_edit_rejected']=True
 text.clear();text.write(canonical)
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 assert bpy.ops.wm.save_as_mainfile(filepath=str(R/'graph_roundtrip.blend'))=={'FINISHED'}
 assert not u.ACTIVE and inventory()==base
 checks['save_cleans_preview']=True
 (R/'prepare.json').write_text(json.dumps({'checks':checks,'text':canonical,'source':src.name,'markers':[getattr(s,'corner'+str(i)).name for i in range(4)],'geometry':j.k.audit.snapshot(src.data),'objects':sorted(base[0]),'meshes':sorted(base[1])},indent=2))
 return {'checks':checks}
def resume():
 ctx=bpy.context;s=ctx.scene.r49l;old=json.loads((R/'prepare.json').read_text());checks={}
 assert s.document and s.document.as_string()==old['text']
 assert s.source.name==old['source'] and [getattr(s,'corner'+str(i)).name for i in range(4)]==old['markers']
 assert x.canonical(j.k.audit.snapshot(s.source.data))==x.canonical(old['geometry'])
 assert inventory()==(set(old['objects']),set(old['meshes'])) and not u.ACTIVE
 checks['reopened_references_and_document']=True
 base=inventory();doc,sig=u.read(ctx)
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 assert len(u.ACTIVE[ctx.scene.as_pointer()]['payload'].faces)==196
 assert bpy.ops.gl_graph.commit()=={'FINISHED'},s.status
 new=set(bpy.data.objects.keys())-base[0];assert len(new)==1
 out=bpy.data.objects[next(iter(new))];assert len(out.data.polygons)==196
 assert u.read(ctx)[1]==sig and not u.ACTIVE
 checks['reopened_commit']=True
 assert bpy.ops.gl_graph.commit()=={'CANCELLED'};checks['replay']=True
 m.delete_owned(out);assert inventory()==base
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 assert bpy.ops.gl_graph.cancel()=={'FINISHED'} and inventory()==base and not u.ACTIVE
 checks['cancel']=True
 return {'checks':checks,'quads':196}
def main():
 phase=sys.argv[sys.argv.index('--')+1];report={'phase':phase,'blender':bpy.app.version_string}
 u.register()
 try:
  try:report['case']=prepare() if phase=='prepare' else resume()
  except Exception:report['error']=traceback.format_exc()
 finally:u.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r49l') and not u.ACTIVE
 report['complete']='error' not in report and report['unregistered']
 print('R49L_RESULT',json.dumps(report),flush=True)
 (R/(phase+'_result.json')).write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
