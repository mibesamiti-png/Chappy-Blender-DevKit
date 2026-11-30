"""R48C: replay R48B frozen synthetic inputs and original custom outputs."""
import numpy as np, networkx as nx, collections as C, math, pathlib, hashlib,json
R=pathlib.Path(__file__).resolve().parent
N,M=16,10
CASES=[('bent',91,.13),('taper',123,.19),('twisted',165,.24)]
EXPECTED=[
['ff846e1eca899716ff5f2e740080b81b64ed3d9832e315fb442e569f441ab281','c7baf25d74c41575f8ee86a0f541748b4fce017f2f38c01e52a62894fe418387','769461572d054c05a01c16ffba1848ceb6ecda6b82f9ab8faef83d492adc8ab2','6c74529624fa70604ffe2c65e3612f0a5ec4493fe868ec2930d51798a7317f02'],
['0ccad33db46d28728ed1c49e359a3a82a35070702caa420e52d2c1a4bc535b85','be458d7d7c96299953391a8ac0ee450e55eb40090a1dece525beb9127726475b','43d3d842b048c66d8b27c0dc8e4c122207e31212df2bfdde12c309e3d9a932c7','1c8d79e56b481812e6ea16871df5bcbad3bf30b41c6e9aa83ef720c827a54c96'],
['2af315f650347ce7f49738084b3645bd76a25d9674480ff38ce8708a5d05728e','0d18f9d65e464f6eff8b9783f39bae300994745cf0b5ee101a5b2cf4f0902fe4','cdda200d172f6fc4646c33c669ba0220e38d040aaef0896f91de38bfce57d71f','3d2e8f868e0a3cc65fc7c84feb1cc6a6efaeea8d8cfff6de45c10c775deec89c']]
def edge(a,b):return tuple(sorted((a,b)))
def edges(f):return [edge(a,b) for a,b in zip(f,f[1:]+f[:1])]
def make(name,seed,jitter):
 rng=np.random.default_rng(seed);v=[];f=[]
 for j in range(M+1):
  for i in range(N):
   t=2*np.pi*(i+(rng.uniform(-jitter,jitter) if 0<j<M else 0))/N;z=(j+(rng.uniform(-jitter,jitter) if 0<j<M else 0))*.32
   r=1+(.16*np.sin(z*1.8) if name=='bent' else -.10*z if name=='taper' else .08*np.cos(z*2+t))
   x=r*np.cos(t);y=r*np.sin(t)*(1 if name=='bent' else .75)
   if name=='bent':x+=.15*z*z
   if name=='twisted':a=.45*z;x,y=x*np.cos(a)-y*np.sin(a),x*np.sin(a)+y*np.cos(a)
   v.append([x,y,z])
 for j in range(M):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;c=b+N;d=a+N
   f.extend([[a,b,c],[a,c,d]] if rng.random()<.5 else [[a,b,d],[b,c,d]])
 protected={edge(j*N+i,j*N+(i+1)%N) for j in (3,7) for i in range(N)}
 ids=set(rng.choice(len(f),25,replace=False).tolist());special=sorted(ids)[:2];out=[];locked=set();detail=set()
 for k,t in enumerate(f):
  if k not in ids:out.append(t);continue
  p=np.mean(np.array(v)[t],axis=0)
  if k==special[0]:
   a,b,c=np.array(v)[t];n=np.cross(b-a,c-a);p+=.035*n/np.linalg.norm(n);detail.add(len(v))
  i=len(v);v.append(p.tolist());out.extend([[t[l],t[(l+1)%3],i] for l in range(3)])
  if k==special[1]:locked.add(i)
 perm=rng.permutation(len(v));inv=np.argsort(perm);out=[[int(inv[i]) for i in t] for t in out];rng.shuffle(out)
 return np.array(v)[perm],out,{edge(int(inv[a]),int(inv[b])) for a,b in protected},{int(inv[i]) for i in locked},{int(inv[i]) for i in detail}
def clean(v,f,protected,locked):
 fs=[x[:] for x in f];inc=C.defaultdict(list)
 for j,t in enumerate(fs):
  for i in t:inc[i].append(j)
 removed=[]
 for i,js in inc.items():
  if len(js)!=3 or any(fs[j] is None for j in js):continue
  rim=[]
  for j in js:
   t=fs[j];k=t.index(i);rim.append((t[(k+1)%3],t[(k+2)%3]))
  nxt=dict(rim)
  if len(nxt)!=3 or set(nxt)!=set(nxt.values()):continue
  a=min(nxt);t=[a,nxt[a],nxt[nxt[a]]]
  if len(set(t))!=3 or nxt[t[-1]]!=a:continue
  if i in locked or any(i in e for e in protected):continue
  A=v[t];U=np.column_stack((A[1]-A[0],A[2]-A[0]));b=np.linalg.lstsq(U,v[i]-A[0],rcond=None)[0];err=np.linalg.norm(U@b-(v[i]-A[0]))
  if min(b[0],b[1],1-b.sum())<=1e-9 or err>1e-9:continue
  for j in js:fs[j]=None
  fs[js[0]]=t;removed.append(i)
 fs=[t for t in fs if t is not None];keep=sorted(set(sum(fs,[])));mp={i:j for j,i in enumerate(keep)}
 return v[keep],[[mp[i] for i in t] for t in fs],{edge(mp[a],mp[b]) for a,b in protected},removed,keep
def merge(t,u):
 cnt=C.Counter(edges(t)+edges(u));rim=[(a,b) for f in (t,u) for a,b in zip(f,f[1:]+f[:1]) if cnt[edge(a,b)]==1];n=dict(rim)
 if len(n)!=4 or set(n)!=set(n.values()):return None
 a=min(n);q=[a,n[a],n[n[a]],n[n[n[a]]]]
 return q if len(set(q))==4 and n[q[-1]]==a else None
def angle(a,b):return math.degrees(math.acos(float(np.clip(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1))))
def quality(v,fs):
 return min(angle(v[f[i-1]]-v[f[i]],v[f[(i+1)%3]]-v[f[i]]) for q in fs for f in ([q[0],q[1],q[2]],[q[0],q[2],q[3]],[q[0],q[1],q[3]],[q[1],q[2],q[3]]) for i in range(3))
def convex(v,f):
 w=v[f,:2];d=np.roll(w,-1,axis=0)-w;e=np.roll(d,-1,axis=0);return np.all(d[:,0]*e[:,1]-d[:,1]*e[:,0]>1e-9)
def local(v,q):
 a,b,c,d=v[q];normal=np.cross(b-a,c-a)+np.cross(c-a,d-a);n=np.linalg.norm(normal)
 if n<1e-12:return None
 normal/=n;x=(b-a)/np.linalg.norm(b-a);x-=normal*np.dot(normal,x);x/=np.linalg.norm(x);y=np.cross(normal,x);p=(v[q]-a)@np.array([x,y,normal]).T
 if not convex(p,list(range(4))):return None
 A,B,C,D=p;m=np.column_stack((C[:2]-A[:2],B[:2]-D[:2]));s,t=np.linalg.solve(m,B[:2]-A[:2]);gap=abs(float((A+s*(C-A))[2]-(B+t*(D-B))[2]))
 return quality(v,[q]),gap
def pair(v,f,protected,budget):
 owners=C.defaultdict(list)
 for i,t in enumerate(f):
  for e in edges(t):owners[e].append(i)
 g=nx.Graph();g.add_nodes_from(range(len(f)));qs={}
 for e,ii in owners.items():
  if len(ii)!=2 or e in protected:continue
  i,j=ii;q=merge(f[i],f[j]);m=local(v,q) if q else None
  if m is None or m[0]<15 or m[1]>budget:continue
  g.add_edge(i,j,weight=round(m[0]*1e6));qs[edge(i,j)]=(q,m)
 match=nx.max_weight_matching(g,maxcardinality=True);used={i for e in match for i in e};return [qs[edge(*e)][0] for e in sorted(edge(*e) for e in match)]+[t for i,t in enumerate(f) if i not in used]
def obj(path,v,fs):
 path.write_text('o '+path.stem+'\ns 1\n'+''.join('v %.12g %.12g %.12g\n'%tuple(p) for p in v)+''.join('f '+' '.join(str(i+1) for i in f)+'\n' for f in fs))
def main():
 meta={}
 for cfg,hashes in zip(CASES,EXPECTED):
  name=cfg[0];v,f,p,l,d=make(*cfg);c,fs,pr,removed,keep=clean(v,f,p,l);assert len(removed)==23
  meta[name]={'protected_edges':sorted(p),'locked':sorted(l),'detail':sorted(d)}
  for mode,V,F,h in zip(('raw','clean','strict','relaxed'),(v,c,c,c),(f,fs,pair(c,fs,pr,.015),pair(c,fs,pr,.045)),hashes):
   path=R/f'{name}_{mode}.obj';obj(path,V,F);actual=hashlib.sha256(path.read_bytes()).hexdigest();assert actual==h,(name,mode,actual,h);print('MATCH',name,mode,h)
 (R/'protection.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':main()
