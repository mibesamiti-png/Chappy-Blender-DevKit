"""R49P native guide replacement, old preview and originals protected."""
import bpy,pathlib,sys,json,importlib.util,traceback,math
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49p_sidebar',R/'sidebar.py')
u=importlib.util.module_from_spec(spec);sys.modules[spec.name]=u;spec.loader.exec_module(u)
j=u.j;k=u.k;x=u.x;m=u.m
def curve(name,points,frame,dz=0):
 data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
 sp=data.splines.new('POLY');sp.points.add(len(points)-1)
 for pt,(a,b) in zip(sp.points,points):pt.co=(*frame.world((a,b,j.k.surface(a,b)+dz)),1)
 obj=bpy.data.objects.new(name,data);bpy.context.scene.collection.objects.link(obj);return obj
def inventory():return tuple(set(i.keys()) for i in (bpy.data.objects,bpy.data.meshes,bpy.data.curves))
def run():
 ctx=bpy.context;scene=ctx.scene;s=scene.r49l;t=scene.r49m
 src,_,corners=j.n.fixture('guide_edit',.8,.6,(.4,.3),(1,-.4,.6));req=j.fixture('grid');frame=j.n.Frame(corners)
 s.source=src
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('guide_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 text=bpy.data.texts.new('GL_guide_graph.json');text.write(k.serialize(req));s.document=text
 original=text.as_string();original_req=k.parse(original);t.patch_index=0
 s.patch_index=0;s.policy='guided'
 points=[tuple(p) for p in req['patches'][0]['guide']]
 edited=[(a,b+(-.018 if 0<i<len(points)-1 else 0)) for i,(a,b) in enumerate(points)]
 bad=list(edited);bad[0]=(bad[0][0]+.08,bad[0][1])
 valid=curve('valid_guide',edited,frame);wrong=curve('bad_endpoint',bad,frame);off=curve('off_surface',edited,frame,.1)
 ctx.view_layer.update();base=inventory();source_sig=x.signature(src,corners,req)
 curve_sig=[m.curve_points(obj) for obj in (valid,wrong,off)]
 checks={}
 assert bpy.ops.gl_graph.edit_policy()=={'FINISHED'},s.status
 original=text.as_string();assert u.u.parse(original)['policies']==['guided','auto','auto','auto']
 checks['policy_enabled']=True
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 st=u.u.ACTIVE[scene.as_pointer()];initial=st['payload'];assert len(initial.faces)==168
 t.curve=wrong
 assert bpy.ops.gl_graph.edit_guide()=={'CANCELLED'} and s.status=='guide_endpoint_mismatch',s.status
 assert u.u.ACTIVE[scene.as_pointer()] is st and text.as_string()==original
 checks['endpoint_rejected']=True
 t.curve=off
 assert bpy.ops.gl_graph.edit_guide()=={'CANCELLED'} and s.status=='curve_off_surface',s.status
 assert u.u.ACTIVE[scene.as_pointer()] is st and text.as_string()==original
 checks['off_surface_rejected']=True
 t.patch_index=3;t.curve=valid
 assert bpy.ops.gl_graph.edit_guide()=={'CANCELLED'}
 assert u.u.ACTIVE[scene.as_pointer()] is st and text.as_string()==original
 checks['wrong_patch_rejected']=True
 t.patch_index=0
 assert bpy.ops.gl_graph.edit_guide()=={'FINISHED'},s.status
 assert not u.u.ACTIVE and inventory()==base
 policy_req=u.u.parse(text.as_string());assert policy_req['policies']==['guided','auto','auto','auto']
 updated=policy_req['graph'];assert updated['corners']==original_req['corners'] and updated['edges']==original_req['edges']
 assert updated['patches'][1:]==original_req['patches'][1:] and updated['patches'][0]['guide']!=original_req['patches'][0]['guide']
 checks['only_selected_guide_changed']=True
 assert bpy.ops.gl_graph.commit()=={'CANCELLED'} and s.status=='no_preview'
 checks['stale_preview_rejected']=True
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},s.status
 st=u.u.ACTIVE[scene.as_pointer()];payload=st['payload'];report=json.loads(payload.report_json)
 assert len(payload.faces)==168 and not report['exact']['hits']
 assert report['methods']==['guided_coons']+['native_grid_fill']*3
 assert initial.faces==payload.faces
 changed=[i for i,(a,b) in enumerate(zip(initial.vertices,payload.vertices)) if math.dist(a,b)>1e-6]
 assert changed
 for index in (1,2,3):assert u.u.n.region(initial,index,req)==u.u.n.region(payload,index,req)
 checks['guided_response_neighbors_unchanged']=True
 assert bpy.ops.gl_graph.commit()=={'FINISHED'},s.status
 new=set(bpy.data.objects.keys())-base[0];assert len(new)==1
 out=bpy.data.objects[next(iter(new))];assert len(out.data.polygons)==168;m.delete_owned(out)
 checks['edited_commit']=True
 assert inventory()==base and x.signature(src,corners,req)==source_sig
 assert [m.curve_points(obj) for obj in (valid,wrong,off)]==curve_sig
 checks['originals_unchanged']=True
 return {'checks':checks,'quads':168,'guide_errors':report['guide_errors'],'changed_vertices':len(changed)}
def main():
 report={'blender':bpy.app.version_string};u.register()
 try:
  try:report['case']=run()
  except Exception:report['error']=traceback.format_exc()
 finally:u.unregister()
 report['unregistered']=not hasattr(bpy.types.Scene,'r49m') and not u.u.ACTIVE
 report['complete']='error' not in report and report['unregistered']
 print('R49P_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
