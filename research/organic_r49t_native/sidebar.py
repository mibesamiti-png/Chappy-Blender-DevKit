"""R49T: bridge accepted adjacent-pair curve capture to persistent graph document.
Explicit conversion, no mesh mutation, no implicit overwrite.
"""
import bpy,pathlib,sys,importlib.util
R=pathlib.Path(__file__).resolve().parent
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);sys.modules[name]=mod;spec.loader.exec_module(mod);return mod
h=load('r49t_h',R.parent/'organic_r49h_native'/'sidebar.py')
adapter=load('r49t_r',R.parent/'organic_r49r_native'/'sidebar.py')
u=adapter.u;g=h.g;y=h.y
def convert(pair):
 seam,rows=g.f.requests(pair)
 graph={'mode':'graph','corners':{},'edges':{},'patches':[]}
 for i,((_,sides,guide),nx,ny) in enumerate(rows):
  b,right,t,left=sides
  ids=[f'b{i}',f'v{i+1}',f't{i}',f'v{i}']
  ends=[(f'c{i}b',f'c{i+1}b'),(f'c{i+1}b',f'c{i+1}t'),(f'c{i}t',f'c{i+1}t'),(f'c{i}b',f'c{i}t')]
  for key,pts,count,(start,end) in zip(ids,sides,(nx,ny,nx,ny),ends):
   for cid,pt in ((start,pts[0]),(end,pts[-1])):
    point=tuple(pt)
    if cid in graph['corners'] and graph['corners'][cid]!=point:raise ValueError('corner_conflict')
    graph['corners'][cid]=point
   edge={'start':start,'end':end,'points':pts,'n':count}
   if key in graph['edges'] and graph['edges'][key]!=edge:raise ValueError('seam_conflict')
   graph['edges'][key]=edge
  graph['patches'].append({'edges':ids,'guide':guide})
 req={'graph':graph,'policies':['auto','auto']}
 u.n.validate(req);return req
def export(ctx):
 scene=ctx.scene;s=scene.r49l;first=scene.r48y
 if s.document:raise ValueError('document_already_assigned')
 src,corners,pair,sig=g.read(ctx);req=convert(pair)
 doc=u.Document(src,corners,req)
 # Full graph acceptance before persistent mutation.
 payload=doc.preview();doc.cancel()
 if g.read(ctx)[3]!=sig:raise ValueError('input_changed')
 old=(s.source,tuple(getattr(s,'corner'+str(i)) for i in range(4)),s.status)
 text=None
 try:
  text=bpy.data.texts.new('GL_drawn_graph.json');text.write(doc.export());text.use_fake_user=True
  s.source=src
  for i in range(4):setattr(s,'corner'+str(i),getattr(first,'corner'+str(i)))
  s.document=text
  if u.read(ctx)[0].export()!=doc.export():raise ValueError('document_roundtrip')
  s.status='Imported drawn pair: '+str(len(payload.faces))+' quads'
  return text
 except Exception:
  s.document=None;s.source=old[0]
  for i,obj in enumerate(old[1]):setattr(s,'corner'+str(i),obj)
  s.status=old[2]
  if text:bpy.data.texts.remove(text)
  raise
class Export(bpy.types.Operator):
 bl_idname='gl_graph.from_drawn_pair';bl_label='Create graph from drawn pair'
 def execute(self,ctx):
  try:export(ctx);return {'FINISHED'}
  except Exception as e:self.report({'WARNING'},str(e));ctx.scene.r49l.status=str(e);return {'CANCELLED'}
class Panel(bpy.types.Panel):
 bl_idname='GL_PT_graph_bridge';bl_label='Geometry Lab - Save Drawn Pair'
 bl_space_type='VIEW_3D';bl_region_type='UI';bl_category='Geometry Lab'
 def draw(self,ctx):
  self.layout.operator('gl_graph.from_drawn_pair')
  self.layout.label(text=ctx.scene.r49l.status)
def register():
 h.register()
 try:
  adapter.register()
 except Exception:
  h.unregister();raise
 bpy.utils.register_class(Export);bpy.utils.register_class(Panel)
def unregister():
 bpy.utils.unregister_class(Panel);bpy.utils.unregister_class(Export)
 adapter.unregister();h.unregister()
