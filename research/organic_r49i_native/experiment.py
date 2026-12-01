"""R49I: bounded three-patch chain on a single real-source chart.
Explicit shared boundaries, no global weld or existing mesh mutation.
"""
import bpy,pathlib,sys,json,math,collections,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49i_f',R.parent/'organic_r49f_native'/'experiment.py')
f=importlib.util.module_from_spec(spec);sys.modules[spec.name]=f;spec.loader.exec_module(f)
x=f.x;p=f.p;r=f.r;o=f.o;k=f.k;l=f.l;m=f.m;n=f.n;s=f.s
def requests(req):
 if set(req)!=set(('mode','boundaries','patches')) or req['mode']!='chain' or len(req['patches'])!=3 or len(req['boundaries'])!=4:raise ValueError('chain_scope')
 boundaries=req['boundaries']
 for side in boundaries:x.strip_input(side)
 rows=[]
 for i,patch in enumerate(req['patches']):
  if set(patch)!=set(('bottom','top','guide','nx','ny')):raise ValueError('request_fields')
  nx,ny=patch['nx'],patch['ny']
  if type(nx) is not int or nx not in (4,6,8) or type(ny) is not int or ny not in (4,6,8):raise ValueError('division_budget')
  rows.append(((None,(patch['bottom'],boundaries[i+1],patch['top'],boundaries[i]),patch['guide']),nx,ny))
 if len({row[2] for row in rows})!=1:raise ValueError('shared_division_mismatch')
 return boundaries,rows
def solve(tree,req):
 boundaries,rows=requests(req)
 cs=[r.candidate(tree,patch,nx,ny) for patch,nx,ny in rows]
 ny=rows[0][2];v,faces=cs[0][:2];regions=[(0,len(faces))];seams=[]
 for i,c in enumerate(cs[1:],1):
  expected=[k.project(tree,*o.interpolate(boundaries[i],j/ny)) for j in range(ny+1)]
  v,faces,region,ids=s.attach(v,faces,c,expected);regions.append(region);seams.append(ids)
 nx=sum(row[1] for row in rows);a=k.audit.audit(v,faces)
 if not(a['vertices']==(nx+1)*(ny+1) and a['faces']==a['quads']==nx*ny and a['boundary']==2*(nx+ny) and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('merged_topology')
 if len(set(seams[0]+seams[1]))!=2*(ny+1):raise ValueError('seam_identity_overlap')
 owners=collections.Counter(tuple(sorted((i,j))) for face in faces for i,j in zip(face,face[1:]+face[:1]))
 if any(owners[tuple(sorted((i,j)))]!=2 for ids in seams for i,j in zip(ids,ids[1:])):raise ValueError('seam_incidence')
 errors=[]
 for (patch,px,py),c,(off,count) in zip(rows,cs,regions):
  region=faces[off:off+count];used=sorted({i for face in region for i in face});remap={i:j for j,i in enumerate(used)}
  rv=[v[i] for i in used];rf=[tuple(remap[i] for i in face) for face in region]
  outline=o.Outline(*patch[1:]);measured=r.measure(tree,rv,rf,r.boundary(tree,outline,px,py),c[2],px,py,outline)
  if measured['reasons']:raise ValueError('merged_quality:'+json.dumps(measured))
  errors.append(measured['guide_error'])
 ex=p.exact_check(v,faces)
 if ex['hits']:raise ValueError('exact_contact')
 return v,faces,'shared_chain',{'topology':a,'methods':[c[3] for c in cs],'shared_vertices':[len(ids) for ids in seams],'shared_edges':[len(ids)-1 for ids in seams],'guide_errors':errors,'exact':ex}
class Session(x.Session):
 def preview(self,req):
  self.cancel();ctx=bpy.context
  if ctx.mode!='OBJECT':raise ValueError('object_mode_required')
  active=ctx.view_layer.objects.active;selected={obj.name for obj in ctx.selected_objects}
  try:
   before=x.signature(self.source,self.corners,req);frame,tree=x.chart(self.source,self.corners)
   v,faces,method,report=solve(tree,json.loads(x.canonical(req)))
   if x.signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
   vv=tuple(tuple(pt) for pt in v);ff=tuple(tuple(face) for face in faces);data=x.canonical(report)
   token=l.digest([self.rev,before,vv,ff,method,data]);payload=x.Payload(vv,ff,method,data,token)
   self.pending=(payload,before,frame,self.rev);return payload
  finally:m.restore(ctx,active,selected)
def fixture(name,dims):
 ys=(-.8,-.4,0,.4,.8);xs=(-.9,-.3,.3,.9)
 offsets=((0,0,0,0,0),(0,.04,.07,.03,0),(0,-.03,-.06,-.02,0),(0,0,0,0,0)) if name=='curved' else ((0,)*5,)*4
 sides=[[(xx+dx,yy) for dx,yy in zip(row,ys)] for xx,row in zip(xs,offsets)]
 def horiz(a,b):return [tuple(a[d]+(b[d]-a[d])*i/4 for d in range(2)) for i in range(5)]
 patches=[]
 for i,(nx,ny) in enumerate(dims):
  g=horiz(sides[i][2],sides[i+1][2])
  if name=='curved':g=[(px,py+(0,.04,.06,.03,0)[j]*(-1 if i==1 else 1)) for j,(px,py) in enumerate(g)]
  patches.append({'bottom':horiz(sides[i][0],sides[i+1][0]),'top':horiz(sides[i][-1],sides[i+1][-1]),'guide':g,'nx':nx,'ny':ny})
 return {'mode':'chain','boundaries':sides,'patches':patches}
def run(name,dims):
 src,_,corners=n.fixture(name,.8,.6,(.4,.3),(1.,-.4,.6));req=fixture(name,dims)
 session=Session(src,corners);before=x.signature(src,corners,req);base=f.inventory()
 payload=session.preview(req);assert f.inventory()==base
 report=json.loads(payload.report_json);out=session.commit(req,payload)
 v,faces=k.audit.snapshot(out.data);frame=n.Frame(corners)
 err=max(math.dist(a,frame.world(b)) for a,b in zip(v,payload.vertices))
 assert err<2e-6 and len(v)==len(payload.vertices) and len(faces)==len(payload.faces)
 assert x.signature(src,corners,req)==before
 m.delete_owned(out);controls={'replay':n.reject(lambda:session.commit(req,payload),'no_preview')}
 wrong=json.loads(x.canonical(req));wrong['patches'][2]['ny']=4
 controls['count_mismatch']=n.reject(lambda:session.preview(wrong),'shared_division_mismatch')
 wrong=json.loads(x.canonical(req));wrong['patches'].pop()
 controls['scope']=n.reject(lambda:session.preview(wrong),'chain_scope')
 payload=session.preview(req);session.cancel();controls['cancel']=n.reject(lambda:session.commit(req,payload),'no_preview')
 payload=session.preview(req);edit=json.loads(x.canonical(req));edit['boundaries'][2][2][0]+=.01
 controls['second_seam_edit']=n.reject(lambda:session.commit(edit,payload),'input_changed')
 assert f.inventory()==base and x.signature(src,corners,req)==before and session.pending is None
 report.update(controls=controls,input_unchanged=True,no_temporary_objects=True,world_roundtrip_error=err)
 return report
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name,dims in [('straight',((4,8),(6,8),(8,8))),('curved',((6,8),(6,8),(6,8)))]:
  try:report['cases'][name]=run(name,dims)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R49I_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
