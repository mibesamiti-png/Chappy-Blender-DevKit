"""R49Z: extract -> activate -> capture -> persistent graph -> commit."""
import bpy,bmesh,pathlib,sys,json,importlib.util,traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
import os
PACKAGE='chappy_patch_lab'
archive=pathlib.Path(sys.argv[sys.argv.index('--')+1]).resolve()
assert bpy.ops.preferences.addon_install(filepath=str(archive),overwrite=True)=={'FINISHED'}
assert bpy.ops.preferences.addon_enable(module=PACKAGE)=={'FINISHED'}
pkg=sys.modules[PACKAGE];a=pkg.adapter
root=pathlib.Path(pkg.__file__).resolve().parent
assert root.is_relative_to(pathlib.Path(os.environ['BLENDER_USER_SCRIPTS']).resolve())
assert pkg.bl_info['version']==(0,3,0)
assert 'native_acceptance' not in sys.modules and 'cbdk_geometry' not in sys.modules
for name,mod in tuple(sys.modules.items()):
 if name.startswith(PACKAGE+'.') and getattr(mod,'__file__',None):
  assert pathlib.Path(mod.__file__).resolve().is_relative_to(root),(name,mod.__file__)
h=a.h;g=a.g;y=a.y;u=a.u;v=a.region.v;x=y.x
def run():
 ctx=bpy.context;scene=ctx.scene;s=scene.r48y;t=scene.r49g
 closed,corners=v.source('shoulder_cap',back=True);front,fc=v.source('shoulder_cap')
 before=x.signature(closed,corners,{'test':True});checks={'installed_package':True}
 # Preserve existing source, curve references and document through failed activation.
 s.source=front
 data=bpy.data.curves.new('old_curve','CURVE');data.dimensions='3D'
 sp=data.splines.new('POLY');sp.points.add(1);sp.points[0].co=(0,0,0,1);sp.points[1].co=(1,0,0,1)
 old=bpy.data.objects.new('old_curve',data);scene.collection.objects.link(old)
 for name in a.FIRST:setattr(s,name,old)
 for name in a.NEXT:setattr(t,name,old)
 text=bpy.data.texts.new('old_design');text.write(u.serialize({'graph':v.j.fixture('grid'),'policies':['auto']*4}));scene.r49l.document=text
 saved=text.as_string()
 for obj in ctx.selected_objects:obj.select_set(False)
 closed.select_set(True);ctx.view_layer.objects.active=closed;ctx.tool_settings.mesh_select_mode=(False,False,True)
 bpy.ops.object.mode_set(mode='EDIT')
 bm=bmesh.from_edit_mesh(closed.data);bm.faces.ensure_lookup_table()
 for face in bm.faces:face.select_set(False)
 for edge in bm.edges:edge.select_set(False)
 for vert in bm.verts:vert.select_set(False)
 for i in range(2304):bm.faces[i].select_set(True)
 bm.select_flush_mode();bmesh.update_edit_mesh(closed.data,loop_triangles=False,destructive=False)
 assert bpy.ops.gl_region.extract_selected()=={'FINISHED'},scene.r49x_region.status
 src=scene.r49x_region.surface;bpy.ops.object.mode_set(mode='OBJECT')
 checks['native_extraction']=True
 assert bpy.ops.gl_region.activate_surface()=={'CANCELLED'}
 assert s.source==front and all(getattr(s,n)==old for n in a.FIRST) and all(getattr(t,n)==old for n in a.NEXT)
 assert scene.r49l.document==text and text.as_string()==saved
 checks['failed_activation_preserves_inputs']=True
 for i,pt in enumerate(corners):
  obj=bpy.data.objects.new('region_corner'+str(i),None);scene.collection.objects.link(obj);obj.location=pt;setattr(s,'corner'+str(i),obj)
 ctx.view_layer.update()
 assert bpy.ops.gl_region.activate_surface()=={'FINISHED'},scene.r49x_region.status
 assert s.source==src and s.mode=='patch' and all(getattr(s,n) is None for n in a.FIRST) and all(getattr(t,n) is None for n in a.NEXT)
 assert bpy.data.objects.get(old.name)==old and scene.r49l.document==text and text.as_string()==saved
 checks['activation_detaches_only']=True
 assert bpy.ops.gl_region.activate_surface()=={'CANCELLED'} and s.source==src
 checks['same_surface_no_reset']=True
 # Explicitly detach the old document; the Text remains preserved.
 scene.r49l.document=None
 s.nx=s.ny=t.nx='8'
 frame,tree=x.chart(src,corners);seam,rows=g.f.p.fixture('curved')
 def draw(st,points):
  for px,py in points:
   origin=frame.world((px,py,1.7));direction=Vector(frame.world((px,py,-1.7)))-Vector(origin)
   assert st.add_ray(origin,direction)=='added'
  obj=st.finish();ctx.view_layer.update();return obj
 sides,guide=rows[0];points=dict(zip(a.FIRST,(*sides,guide)))
 for slot in ('bottom','right','left','top','guide'):draw(h.c.Stroke(scene,slot),points[slot])
 sides,guide=rows[1];points=dict(zip(a.NEXT,(sides[0],sides[2],sides[1],guide)))
 for slot in a.NEXT:draw(h.Stroke(scene,slot),points[slot])
 checks['nine_curves_captured']=True
 assert bpy.ops.gl_graph.from_drawn_pair()=={'FINISHED'},scene.r49l.status
 assert scene.r49l.source==src and text.as_string()==saved
 checks['document_created']=True
 assert bpy.ops.gl_graph.preview()=={'FINISHED'},scene.r49l.status
 p=u.ACTIVE[scene.as_pointer()]['payload'];r=json.loads(p.report_json)
 assert len(p.vertices)==153 and len(p.faces)==128 and not r['exact']['hits']
 assert bpy.ops.gl_graph.commit()=={'FINISHED'},scene.r49l.status
 assert x.signature(closed,corners,{'test':True})==before
 checks['commit_original_protected']=True
 return {'checks':checks,'quads':128,'vertices':153,'methods':r['methods']}
def main():
 report={'blender':bpy.app.version_string}
 report['installed_root']=str(root)
 try:
  try:report['case']=run()
  except Exception:report['error']=traceback.format_exc()
 finally:
  if bpy.context.mode=='EDIT_MESH':bpy.ops.object.mode_set(mode='OBJECT')
  assert bpy.ops.preferences.addon_disable(module=PACKAGE)=={'FINISHED'}
 report['unregistered']=not hasattr(bpy.types.Scene,'r49x_region') and not hasattr(bpy.types.Scene,'r48y') and not hasattr(bpy.types.Scene,'r49l')
 report['complete']='error' not in report and report['unregistered']
 print('R49Z_RESULT',json.dumps(report),flush=True);(R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
