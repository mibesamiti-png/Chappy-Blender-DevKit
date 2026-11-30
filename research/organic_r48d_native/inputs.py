"""R48D: independent synthetic tubes; only raw inputs generated eagerly.
Fallback imports R48C implementation and is invoked by the native router on demand.
"""
import pathlib,sys,json,hashlib
import numpy as np
R=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent/'organic_r48c_native'))
import reproduce as old
CASES={'straight':(203,0.,0),'wave':(227,.17,17),'twist':(251,.28,19),'detail':(283,.21,0)}
N=16;M=8
def make(name,cfg):
 seed,jitter,extra=cfg;rng=np.random.default_rng(seed);v=[];f=[]
 for j in range(M+1):
  for i in range(N):
   t=2*np.pi*(i+(rng.uniform(-jitter,jitter) if 0<j<M else 0))/N
   z=(j+(rng.uniform(-jitter,jitter) if 0<j<M else 0))*.36
   r=1. if name=='straight' else .92+.12*np.cos(2*z+t)+.07*np.sin(3*t)
   x=r*np.cos(t);y=r*np.sin(t)
   if name=='wave':x+=.22*np.sin(1.7*z);y*=.84
   if name=='twist':
    y*=.62;a=.58*z;x,y=x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a)
   if name=='detail':
    r2=1+.12*np.exp(-((z-1.44)/.35)**2)*np.cos(4*t);x*=r2;y*=r2
   v.append([x,y,z])
 for j in range(M):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;c=b+N;d=a+N
   f.extend([[a,b,c],[a,c,d]] if rng.random()<.5 else [[a,b,d],[b,c,d]])
 p={old.edge(j*N+i,j*N+(i+1)%N) for j in (2,6) for i in range(N)}
 locked={N*4+2};detail={N*4+7};ids=set(rng.choice(len(f),extra,replace=False).tolist());out=[]
 for k,t in enumerate(f):
  if k not in ids:out.append(t);continue
  idx=len(v);v.append(np.mean(np.array(v)[t],axis=0).tolist());out.extend([[t[l],t[(l+1)%3],idx] for l in range(3)])
 perm=rng.permutation(len(v));inv=np.argsort(perm);out=[[int(inv[i]) for i in t] for t in out];rng.shuffle(out)
 return np.array(v)[perm],out,{old.edge(int(inv[a]),int(inv[b])) for a,b in p},{int(inv[i]) for i in locked},{int(inv[i]) for i in detail}
def generate():
 meta={}
 for name,cfg in CASES.items():
  v,f,p,l,d=make(name,cfg);path=R/(name+'_raw.obj');old.obj(path,v,f)
  meta[name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'protected_edges':sorted(p),'locked':sorted(l),'detail':sorted(d)}
 (R/'inputs.json').write_text(json.dumps(meta,indent=2));print('R48D_INPUTS',json.dumps(meta),flush=True)
def fallback(name,mode):
 meta=json.loads((R/'inputs.json').read_text())[name];path=R/(name+'_raw.obj')
 assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
 v=[];f=[]
 for line in path.read_text().splitlines():
  t=line.split()
  if t[0]=='v':v.append(list(map(float,t[1:])))
  if t[0]=='f':f.append([int(i)-1 for i in t[1:]])
 v=np.array(v);p={tuple(e) for e in meta['protected_edges']};l=set(meta['locked'])|set(meta['detail'])
 c,fs,pr,removed,keep=old.clean(v,f,p,l)
 if mode=='quad':fs=old.pair(c,fs,pr,.015)
 elif mode!='clean':raise ValueError(mode)
 out=R/(name+'_fallback_'+mode+'.obj');old.obj(out,c,fs)
 print('R48D_FALLBACK',name,mode,len(removed),hashlib.sha256(out.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
 if sys.argv[1:]==['--generate']:generate()
 elif len(sys.argv)==4 and sys.argv[1]=='--fallback':fallback(sys.argv[2],sys.argv[3])
 else:raise ValueError(sys.argv)
