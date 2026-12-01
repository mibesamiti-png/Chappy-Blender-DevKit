"""R48T: native subdivision quality audit of archived R48S meshes.
No geometry regeneration, no template tuning.
"""
import bpy, pathlib, sys, json, math, collections, importlib.util, traceback, hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48p',R.parent/'organic_r48p_native'/'experiment.py')
p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;spec.loader.exec_module(p)
k=p.k
INPUT=R/'archived'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def quant(values,q):
 a=sorted(values);i=(len(a)-1)*q;lo=int(i);hi=min(lo+1,len(a)-1)
 return a[lo]+(a[hi]-a[lo])*(i-lo)
def audit(mesh,tree,base_tree,base_points):
 v,f=k.audit.snapshot(mesh);a=k.audit.audit(v,f)
 assert a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding'] and a['faces']==a['quads']
 owners=collections.Counter(tuple(sorted((i,j))) for q in f for i,j in zip(q,q[1:]+q[:1]))
 degree=collections.Counter(i for e in owners for i in e)
 boundary={i for e,n in owners.items() if n==1 for i in e}
 val=collections.Counter(degree[i] for i in range(len(v)) if i not in boundary)
 corners=[];ratios=[]
 for q in f:
  pts=[Vector(v[i]) for i in q];lengths=[(b-a).length for a,b in zip(pts,pts[1:]+pts[:1])]
  assert min(lengths)>1e-9
  ratios.append(max(lengths)/min(lengths))
  for i in range(4):
   corners.append(math.degrees((pts[i-1]-pts[i]).angle(pts[(i+1)%4]-pts[i],0)))
 mesh.calc_loop_triangles();tri=[tuple(t.vertices) for t in mesh.loop_triangles]
 assert all(t.area>1e-10 for t in mesh.loop_triangles)
 tess=k.audit.audit(v,tri)
 assert all(a[x]==tess[x] for x in ('euler','components','nonmanifold','invalid_links','winding'))
 projected=[(Vector(v[j])-Vector(v[i])).cross(Vector(v[h])-Vector(v[i])).z for i,j,h in tri]
 samples=[Vector(pt) for pt in v]
 for i,j,h in tri:
  x,y,z=[Vector(v[t]) for t in (i,j,h)];samples.extend([(x+y)/2,(y+z)/2,(z+x)/2,(x+y+z)/3])
 bvh=BVHTree.FromPolygons(v,tri,all_triangles=True)
 flags=sum(i<j and not set(tri[i]).intersection(tri[j]) for i,j in bvh.overlap(bvh))
 source=[tree.find_nearest(x)[3] for x in samples];drift=[base_tree.find_nearest(x)[3] for x in samples];reverse=[bvh.find_nearest(x)[3] for x in base_points]
 return {'topology':a,'interior_valence':dict(sorted(val.items())),'interior_nonfour':sum(n for d,n in val.items() if d!=4),'min_quad_angle':min(corners),'p05_quad_angle':quant(corners,.05),'max_edge_ratio':max(ratios),'p95_edge_ratio':quant(ratios,.95),'min_projected_double_area':min(projected),'nonincident_bvh_flags':flags,'source_max':max(source),'source_p95':quant(source,.95),'cage_drift_max':max(max(drift),max(reverse))}
def run(path):
 v,f=k.audit.read_obj(path);mesh=k.make_mesh('R48T_archived',v,[],f);obj=bpy.data.objects.new(path.stem,mesh);bpy.context.collection.objects.link(obj)
 try:
  assert len(v)==83 and len(f)==66
  original=k.audit.snapshot(mesh);base_tree=BVHTree.FromPolygons(v,[tuple(t.vertices) for t in (mesh.calc_loop_triangles() or mesh.loop_triangles)],all_triangles=True)
  base_points=[Vector(x) for x in v]
  for t in mesh.loop_triangles:
   a,b,c=[Vector(v[i]) for i in t.vertices];base_points.extend([(a+b)/2,(b+c)/2,(c+a)/2,(a+b+c)/3])
  tree=k.reference();row={'archive_sha256':sha(path),'levels':{}}
  row['levels']['0']=audit(mesh,tree,base_tree,base_points)
  sub=obj.modifiers.new('Native Catmull-Clark','SUBSURF');sub.boundary_smooth='PRESERVE_CORNERS'
  for level in (1,2):
   sub.levels=level;bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());em=ev.to_mesh()
   try:
    a=audit(em,tree,base_tree,base_points);assert a['topology']['faces']==66*4**level;row['levels'][str(level)]=a
    vv,ff=k.audit.snapshot(em);out=R/(path.stem+'_subd'+str(level)+'.obj');out.write_text('o '+out.stem+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in vv)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in ff))
   finally:ev.to_mesh_clear()
  row['original_unchanged']=k.audit.snapshot(mesh)==original;assert row['original_unchanged']
  row['all_levels_positive']=all(a['min_projected_double_area']>0 for a in row['levels'].values())
  row['all_levels_bvh_clean']=all(a['nonincident_bvh_flags']==0 for a in row['levels'].values())
  return row
 finally:bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
def main():
 report={'blender':bpy.app.version_string,'source_run':46632675843,'cases':{}}
 files={p.name:p for p in INPUT.rglob('*.obj')};assert set(files)=={'straight_merged.obj','curved_merged.obj'}
 for name,path in sorted(files.items()):
  try:report['cases'][name]=run(path)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48T_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
