"""Local-only explicit OBJ/face-region batch; reuse R49X/R49Q, no network."""
import bpy,pathlib,sys,json,hashlib,importlib.util,math
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('gl_private_region',R.parent/'organic_r49x_native'/'sidebar.py')
a=importlib.util.module_from_spec(spec);sys.modules[spec.name]=a;spec.loader.exec_module(a)
e=a.e;x=a.x;k=a.k
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load_obj(path):
 points=[];faces=[]
 for line in path.read_text().splitlines():
  s=line.split()
  if not s or s[0].startswith('#'):continue
  if s[0]=='v':
   p=tuple(map(float,s[1:4]))
   if len(p)!=3 or not all(map(math.isfinite,p)):raise ValueError('invalid_vertex')
   points.append(p)
  elif s[0]=='f':
   q=tuple(int(i.split('/')[0])-1 for i in s[1:])
   if len(q) not in (3,4) or len(set(q))!=len(q) or min(q)<0:raise ValueError('invalid_face')
   faces.append(q)
 if not points or not faces or len(points)>20000 or len(faces)>12000 or any(max(q)>=len(points) for q in faces):raise ValueError('source_budget')
 return points,faces
def main():
 manifest,out=map(lambda p:pathlib.Path(p).resolve(),sys.argv[sys.argv.index('--')+1:])
 if out.exists():raise ValueError('output_exists')
 job=json.loads(manifest.read_text())
 if job['schema']!=1 or not 1<=len(job['cases'])<=16:raise ValueError('manifest_scope')
 prepared=[]
 for case in job['cases']:
  name=case['name'];p=(manifest.parent/case['source']).resolve()
  if not name or not all(c.isascii() and (c.isalnum() or c in '_-') for c in name):raise ValueError('case_name')
  if not p.is_relative_to(manifest.parent) or p.suffix.lower()!='.obj' or sha(p)!=case['sha256']:raise ValueError('source_digest')
  points,faces=load_obj(p);verts,polys=a.subset_geometry(points,faces,case['face_ids'])
  corners=case['corners'];x.n.Frame(corners)
  prepared.append((name,p,case,verts,polys))
 if len({r[0] for r in prepared})!=len(prepared):raise ValueError('duplicate_case')
 out.mkdir(mode=0o700,parents=True,exist_ok=False)
 report={'blender':bpy.app.version_string,'cases':{},'private_local_only':True}
 for name,p,case,verts,polys in prepared:
  mesh=k.make_mesh(name+'_region',verts,[],polys);src=bpy.data.objects.new(name+'_region',mesh);bpy.context.scene.collection.objects.link(src)
  bpy.context.view_layer.update()
  req={'graph':e.graph_engine.fixture('grid'),'policies':['auto']*4}
  session=e.PolicySession(src,case['corners']);before=x.signature(src,case['corners'],req)
  try:
   payload=session.preview(req);r=json.loads(payload.report_json)
   result=session.commit(req,payload);result.name=name+'_retopology'
   assert not r['exact']['hits'] and r['topology']['quads']==168
   row={'accepted':True,'topology':r['topology'],'methods':r['methods'],'exact':r['exact']}
  except ValueError as exc:
   session.cancel();row={'accepted':False,'reason':str(exc)}
  assert x.signature(src,case['corners'],req)==before and sha(p)==case['sha256']
  row['input_unchanged']=True;report['cases'][name]=row
 # Do not print coordinates, filenames, or private geometry; results stay local.
 report['accepted']=sum(r['accepted'] for r in report['cases'].values())
 report['complete']=True
 (out/'result.json').write_text(json.dumps(report,indent=2))
 bpy.ops.wm.save_as_mainfile(filepath=str(out/'comparison.blend'))
 print('GL_LOCAL_BATCH_RESULT',json.dumps({'cases':len(prepared),'accepted':report['accepted'],'complete':True}),flush=True)
if __name__=='__main__':main()
