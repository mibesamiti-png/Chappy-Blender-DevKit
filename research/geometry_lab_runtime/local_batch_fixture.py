"""Public R49V fixture for local batch entry acceptance only."""
import bpy,pathlib,sys,json,hashlib,importlib.util
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('gl_public_proxy',R.parent/'organic_r49v_native'/'experiment.py')
v=importlib.util.module_from_spec(spec);sys.modules[spec.name]=v;spec.loader.exec_module(v)
out=pathlib.Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=False)
src,corners=v.source('shoulder_cap',back=True)
points,faces=v.e.m.mesh_points(src)
p=out/'public_fixture.obj'
p.write_text(''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in points)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in faces))
case={'name':'public_front','source':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'face_ids':list(range(2304)),'corners':corners}
(out/'job.json').write_text(json.dumps({'schema':1,'cases':[case]}))
case['sha256']='0'*64
(out/'bad_hash.json').write_text(json.dumps({'schema':1,'cases':[case]}))
