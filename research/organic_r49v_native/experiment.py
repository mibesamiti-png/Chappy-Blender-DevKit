"""R49V: finite anatomical-style local cap evaluation, no generator modifications."""
import bpy,pathlib,sys,json,math,importlib.util,traceback
from mathutils import Matrix,Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49v_shared',R.parent/'organic_r49q_native'/'engine.py')
e=importlib.util.module_from_spec(spec);sys.modules[spec.name]=e;spec.loader.exec_module(e)
x=e.x;k=e.k;j=e.graph_engine
# Analytic proxy surfaces, not measured human anatomy. Local chart extents normalized.
PROFILES={
 'shoulder_cap':(.48,1.55,1.75,.10,.07,.8,.65),
 'hip_cap':(.68,1.65,1.42,-.10,.11,.85,.75),
 'steep_cap':(.95,1.24,1.24,0.,0.,.8,.8),
}
def source(name,back=False):
 height,rx,ry,shift,twist,sx,sy=PROFILES[name]
 M=Matrix.Rotation(.31,4,'X')@Matrix.Rotation(.27,4,'Z')
 M.translation=Vector((0,0,0))
 def world(a,b,z):return tuple(M@Vector((sx*a,sy*b,min(sx,sy)*z)))
 def surf(a,b):
  # Ellipsoidal bulge plus asymmetric slope; finite analytic domain.
  return height*math.sqrt(max(.06,1-((a-shift)/rx)**2*.55-(b/ry)**2*.55))+twist*a*b
 n=48;v=[];f=[]
 for iy in range(n+1):
  for ix in range(n+1):
   a,b=-1.1+2.2*ix/n,-1.1+2.2*iy/n;v.append(world(a,b,surf(a,b)))
 for iy in range(n):
  for ix in range(n):
   a=iy*(n+1)+ix;f.append((a,a+1,a+n+2,a+n+1))
 if back:
  offset=len(v);v += [tuple(Vector(p)-M.to_3x3()@Vector((0,0,.35*min(sx,sy)))) for p in v]
  f += [tuple(i+offset for i in reversed(q)) for q in f]
  # Connect peripheral layers outside the chart to form closed shell.
  ring=[i for i in range(n+1)]+[i*(n+1)+n for i in range(1,n+1)]+[n*(n+1)+i for i in range(n-1,-1,-1)]+[i*(n+1) for i in range(n-1,0,-1)]
  f += [(b,a,a+offset,b+offset) for a,b in zip(ring,ring[1:]+ring[:1])]
 src=bpy.data.objects.new(name+('_closed' if back else '_source'),k.make_mesh(name+'_mesh',v,[],f));bpy.context.scene.collection.objects.link(src)
 corners=[world(a,b,0) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
 bpy.context.view_layer.update()
 return src,corners
def evaluate(src,corners,req):
 session=e.PolicySession(src,corners);before=x.signature(src,corners,req);base=e.f.inventory()
 try:payload=session.preview(req)
 except ValueError as exc:
  reason=str(exc)
  if not reason.startswith(('patch_quality_rejected:','guided_policy_rejected:','merged_quality:','exact_contact','missing_projection','ambiguous_projection','degenerate_projection','height_budget')):raise
  assert e.f.inventory()==base and x.signature(src,corners,req)==before and session.pending is None
  return {'accepted':False,'reason':reason,'source_unchanged':True},None
 report=json.loads(payload.report_json)
 assert report['topology']['quads']==168 and report['topology']['vertices']==195 and not report['exact']['hits']
 frame,tree=x.chart(src,corners);v=payload.vertices;f=payload.faces
 _,edges,rows,_=j.validate(req['graph']);off=0;metrics=[]
 for patch,nx,ny in rows:
  region=f[off:off+nx*ny];off+=nx*ny;used=sorted({i for q in region for i in q});idx={i:z for z,i in enumerate(used)}
  outline=e.o.Outline(*patch[1:]);guide=[k.project(tree,*e.o.interpolate(outline.guide,i/96)) for i in range(97)]
  m=e.r.measure(tree,[v[i] for i in used],[tuple(idx[i] for i in q) for q in region],e.r.boundary(tree,outline,nx,ny),guide,nx,ny,outline)
  assert not m['reasons'];metrics.append({key:m[key] for key in ('source_sample_error','guide_error','min_projected_double_area','boundary_exact')})
 out=session.commit(req,payload);assert x.signature(src,corners,req)==before and len(out.data.polygons)==168
 out.name=src.name+'_'+req['policies'][0]
 return {'accepted':True,'methods':report['methods'],'topology':report['topology'],'exact':report['exact'],'metrics':metrics,'source_unchanged':True},out
def main():
 report={'blender':bpy.app.version_string,'cases':{},'controls':{},'proxy_only':True}
 for name in PROFILES:
  src,corners=source(name)
  for policy in ('auto','guided'):
   req={'graph':j.fixture('grid'),'policies':[policy,'auto','auto','auto']}
   row,out=evaluate(src,corners,req);report['cases'][name+'_'+policy]=row
   if out:out.hide_set(True)
   print('R49V_CASE',name,policy,json.dumps(row),flush=True)
  src.hide_set(True)
 src,corners=source('shoulder_cap',back=True);req={'graph':j.fixture('grid'),'policies':['auto']*4}
 row,out=evaluate(src,corners,req)
 assert out is None and not row['accepted'] and ('ambiguous_projection' in row['reason'] or 'degenerate_projection' in row['reason']),row
 report['controls']['closed_shell_rejected']=row;src.hide_set(True)
 report['accepted']=sum(row['accepted'] for row in report['cases'].values())
 # Positive expectation: ordinary shoulder and hip caps must support Auto.
 report['complete']=all(report['cases'][name+'_auto']['accepted'] for name in ('shoulder_cap','hip_cap'))
 (R/'native_result.json').write_text(json.dumps(report,indent=2));print('R49V_SUMMARY',json.dumps({'accepted':report['accepted'],'complete':report['complete'],'controls':report['controls']}),flush=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'anatomical_proxy_comparison.blend'))
 assert report['complete']
if __name__=='__main__':main()
