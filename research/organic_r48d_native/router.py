"""Native-first bounded routing. No production approval; sampled shape guard only."""
import bpy, pathlib, sys, os, json, hashlib, subprocess, time, traceback
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r48c_native'))
import probe as native
POLICIES={
 'clean':dict(max_error=1e-6,min_angle=8.,min_removed=4,min_quad_ratio=0.,no_ngons=True),
 'quad':dict(max_error=.02,min_angle=10.,min_removed=0,min_quad_ratio=.70,no_ngons=True),
 'impossible':dict(max_error=1e-6,min_angle=8.,min_removed=1000,min_quad_ratio=1.,no_ngons=True)}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(path,m):
 v,f=native.snapshot(m)
 path.write_text('o '+path.stem+'\ns 1\n'+''.join('v %.12g %.12g %.12g\n'%tuple(p) for p in v)+''.join('f '+' '.join(str(i+1) for i in q)+'\n' for q in f))
def gate(a,p,n,expected_edges):
 reasons=[]
 for k in ('topology_ok','tessellation_ok','boundary_exact','locked_retained','detail_retained'):
  if not a[k]:reasons.append(k)
 if a['protected_edges']!=expected_edges:reasons.append('protected_edges')
 if max(a['to_raw']['max'],a['from_raw']['max'])>p['max_error']:reasons.append('sampled_error')
 if a['min_native_angle']<p['min_angle']:reasons.append('angle')
 if n-a['vertices']<p['min_removed']:reasons.append('reduction')
 if a['quads']/a['faces']<p['min_quad_ratio']:reasons.append('quad_ratio')
 if p['no_ngons'] and a['ngons']:reasons.append('ngons')
 return reasons
def route(name,task,meta):
 path=R/(name+'_raw.obj');assert sha(path)==meta['sha256']
 v,f=native.prior.read_obj(path);raw=native.build(name+'_raw',v,f)
 rv,rf=native.snapshot(raw);base={e for e,n in native.edges(rv,rf).items() if n==1}
 protected={native.ek(rv[a],rv[b]) for a,b in meta['protected_edges']}
 locked={native.key(rv[i]) for i in meta['locked']};detail={native.key(rv[i]) for i in meta['detail']}
 tree,pts,_=native.sample(raw);reference=(tree,pts)
 p=POLICIES[task];mode='clean' if task=='clean' else 'quad'
 attempts=['native_exact'] if mode=='clean' else ['native_join','native_exact_join']
 attempts.append('fallback_'+mode)
 row={'policy':p,'attempts':[],'chosen':'UNCHANGED','fallback_invocations':0}
 start=time.perf_counter()
 try:
  for candidate in attempts:
   m=native.build(name+'_'+candidate,v,f)
   try:
    if candidate.startswith('fallback'):
     row['fallback_invocations']+=1
     env=os.environ.copy();env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None)
     subprocess.run([os.environ['R48D_PYTHON'],str(R/'inputs.py'),'--fallback',name,mode],env=env,check=True,timeout=120)
     fv,ff=native.prior.read_obj(R/(name+'_fallback_'+mode+'.obj'))
     bpy.data.meshes.remove(m);m=None;m=native.build(name+'_fallback',fv,ff)
    else:
     if 'exact' in candidate:native.dissolve(m,protected,locked|detail,base,.001)
     if 'join' in candidate:native.join(m,protected,0.)
    a=native.assess(m,reference,base,protected,locked,detail)
    reasons=gate(a,p,len(v),len(protected));row['attempts'].append({'candidate':candidate,'reasons':reasons,'metrics':a})
    if not reasons:
     row['chosen']=candidate;out=R/(name+'_'+task+'_selected.obj');save(out,m);row['output_sha256']=sha(out);break
   finally:
    if m is not None:bpy.data.meshes.remove(m)
  if row['chosen']=='UNCHANGED':row['output_sha256']=sha(path)
  row['input_unchanged']=sha(path)==meta['sha256'] and native.snapshot(raw)==(rv,rf)
  assert row['input_unchanged'] and row['fallback_invocations']<=1
  assert not row['chosen'].startswith('native') or row['fallback_invocations']==0
  assert row['chosen']=='UNCHANGED' or not row['attempts'][-1]['reasons']
  if task=='impossible':assert row['chosen']=='UNCHANGED'
  row['seconds']=time.perf_counter()-start
  return row
 finally:bpy.data.meshes.remove(raw)
def main():
 data=json.loads((R/'inputs.json').read_text());report={'blender':bpy.app.version_string,'input_metadata':data,'cases':{}}
 for name,meta in data.items():
  for task in ('clean','quad')+ (('impossible',) if name=='straight' else ()):
   k=name+'_'+task
   try:report['cases'][k]=route(name,task,meta)
   except Exception:report['cases'][k]={'error':traceback.format_exc()}
   print('R48D_CASE',k,json.dumps(report['cases'][k],allow_nan=False),flush=True)
 report['complete']=len(report['cases'])==9 and all('error' not in r for r in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2,allow_nan=False))
 print('R48D_COMPLETE',report['complete'],flush=True);assert report['complete']
if __name__=='__main__':main()
