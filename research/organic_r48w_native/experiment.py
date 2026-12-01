"""R48W: finite even-count transition composition, no tuning.
Previously unsupported 4:6, 6:4, 6:10. Explicit boundary IDs.
"""
import bpy,pathlib,sys,json,math,collections,importlib.util,traceback
from mathutils import Vector
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r48v',R.parent/'organic_r48v_native'/'experiment.py')
vmod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=vmod;spec.loader.exec_module(vmod)
s=vmod.s;r=s.r;p=s.p;o=s.o;k=s.k;l=s.l
def blocks(a,b):
 if type(a) is not int or type(b) is not int or min(a,b)<2 or max(a,b)>16 or a%2 or b%2 or max(a,b)>2*min(a,b):raise ValueError('unsupported_counts')
 n=min(a,b)//2;m=max(a,b)//2
 lengths=[2*(m*(i+1)//n-m*i//n) for i in range(n)]
 return [(2,z) if a<=b else (z,2) for z in lengths]
def strip(tree,left,right,a,b):
 plan=blocks(a,b);L=s.samples(tree,left,a);H=s.samples(tree,right,b);v=L+H;f=[]
 i=j=0;joins=[]
 for da,db in [(0,0)]+plan:
  i+=da;j+=db
  joins.append(len(v));v.append(k.project(tree,(L[i][0]+H[j][0])/2,(L[i][1]+H[j][1])/2))
 i=j=0
 for index,(da,db) in enumerate(plan):
  loop=[i,joins[index]]+list(range(a+1+j,a+1+j+db+1))+[joins[index+1]]+list(range(i+da,i,-1))
  loop=loop[1:]+loop[:1];assert len(loop)==da+db+4 and len(loop)%2==0
  center=len(v);xy=[v[t] for t in loop]
  v.append(k.project(tree,sum(t[0] for t in xy)/len(xy),sum(t[1] for t in xy)/len(xy)))
  for t in range(0,len(loop),2):f.append((loop[t],loop[(t+1)%len(loop)],loop[(t+2)%len(loop)],center))
  i+=da;j+=db
 F=(a+b)//2+2*len(plan);B=a+b+4;top=k.audit.audit(v,f)
 assert top['vertices']==F+B//2+1 and top['faces']==top['quads']==F and top['boundary']==B and top['euler']==1 and top['components']==1 and top['nonmanifold']==top['invalid_links']==0 and top['winding'],top
 quality=vmod.strip_quality(tree,v,f)
 if quality['min_projected_double_area']<=1e-9 or quality['source_max']>.025:raise ValueError('strip_quality')
 return v,f,L,H,plan,top,quality
def run(name,a,b,curved):
 left,right,patches=s.fixture(curved);tree=k.reference();before=l.digest([left,right,patches])
 V,F,L,H,plan,top,quality=strip(tree,left,right,a,b);dims=[(4,a),(4,b)]
 cs=[r.candidate(tree,patch,*dim) for patch,dim in zip(patches,dims)]
 regions=[];seams=[]
 for c,e in zip(cs,(L,H)):
  V,F,region,ids=s.attach(V,F,c,e);regions.append(region);seams.append(ids)
 A=k.audit.audit(V,F);total=4*(a+b)+top['faces'];boundary=a+b+20
 assert A['vertices']==total+boundary//2+1 and A['faces']==A['quads']==total and A['boundary']==boundary and A['euler']==1 and A['components']==1 and A['nonmanifold']==A['invalid_links']==0 and A['winding'],A
 owners=collections.Counter(tuple(sorted((i,j))) for face in F for i,j in zip(face,face[1:]+face[:1]))
 assert all(owners[tuple(sorted((i,j)))]==2 for seam in seams for i,j in zip(seam,seam[1:]))
 errs=[]
 for patch,dim,c,(off,count) in zip(patches,dims,cs,regions):
  outline=o.Outline(*patch[1:]);faces=F[off:off+count];used=sorted({i for face in faces for i in face});mapping={i:j for j,i in enumerate(used)}
  rv=[V[i] for i in used];rf=[tuple(mapping[i] for i in face) for face in faces]
  m=r.measure(tree,rv,rf,r.boundary(tree,outline,*dim),c[2],*dim,outline);assert not m['reasons'],m;errs.append(m['guide_error'])
 ex=p.exact_check(V,F);assert not ex['hits'],ex
 assert before==l.digest([left,right,patches])
 out=R/(name+'_merged.obj');out.write_text('o '+name+'\n'+''.join('v %.12g %.12g %.12g\n'%tuple(pt) for pt in V)+''.join('f '+' '.join(str(i+1) for i in face)+'\n' for face in F))
 return {'counts':[a,b],'blocks':plan,'strip':top,'quality':quality,'topology':A,'methods':[c[3] for c in cs],'guide_errors':errs,'exact':ex,'input_unchanged':True}
def main():
 report={'blender':bpy.app.version_string,'cases':{},'controls':{}}
 for a,b in ((3,6),(2,6),(4,17),(0,4)):
  try:blocks(a,b)
  except ValueError as e:report['controls'][str((a,b))]=str(e)
  else:raise AssertionError('invalid count accepted')
 for name,a,b,curve in [('straight_4_6',4,6,False),('curved_6_4',6,4,True),('curved_6_10',6,10,True)]:
  try:report['cases'][name]=run(name,a,b,curve)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R48W_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in x for x in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
