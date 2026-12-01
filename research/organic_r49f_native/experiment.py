"""R49F: two adjacent patches on an actual source chart, shared seam identity.
Reuse R48R candidates, R48P seam audit, R48X commit contract. No arbitrary graph.
"""
import bpy,pathlib,sys,json,math,collections,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49f_x',R.parent/'organic_r48x_native'/'experiment.py')
x=importlib.util.module_from_spec(spec);sys.modules[spec.name]=x;spec.loader.exec_module(x)
p=x.p;r=x.r;o=x.o;k=x.k;l=x.l;m=x.m;n=x.n;s=x.s
def requests(req):
 if set(req)!=set(('mode','seam','patches')) or req['mode']!='pair' or len(req['patches'])!=2:raise ValueError('pair_scope')
 seam=req['seam'];x.strip_input(seam)
 rows=[]
 for index,patch in enumerate(req['patches']):
  if set(patch)!=set(('bottom','top','outer','guide','nx','ny')):raise ValueError('request_fields')
  nx,ny=patch['nx'],patch['ny']
  if any(type(i) is not int or i not in (4,6,8,10,12) for i in (nx,ny)):raise ValueError('division_budget')
  a,b=(patch['outer'],seam) if index==0 else (seam,patch['outer'])
  rows.append(((None,(patch['bottom'],b,patch['top'],a),patch['guide']),nx,ny))
 if rows[0][2]!=rows[1][2]:raise ValueError('shared_division_mismatch')
 return seam,rows
def solve(tree,req):
 seam,rows=requests(req)
 cs=[r.candidate(tree,patch,nx,ny) for patch,nx,ny in rows]
 ny=rows[0][2];expected=[k.project(tree,*o.interpolate(seam,i/ny)) for i in range(ny+1)]
 va,fa=cs[0][:2];vb,fb=cs[1][:2]
 v,f,region,ids=s.attach(va,fa,(vb,fb),expected)
 nx=sum(row[1] for row in rows)
 a=k.audit.audit(v,f)
 if not(a['vertices']==(nx+1)*(ny+1) and a['faces']==a['quads']==nx*ny and a['boundary']==2*(nx+ny) and a['euler']==1 and a['components']==1 and a['nonmanifold']==a['invalid_links']==0 and a['winding']):raise ValueError('merged_topology')
 owners=collections.Counter(tuple(sorted((i,j))) for face in f for i,j in zip(face,face[1:]+face[:1]))
 if any(owners[tuple(sorted((i,j)))]!=2 for i,j in zip(ids,ids[1:])):raise ValueError('seam_incidence')
 errors=[]
 for (patch,px,py),c,(off,count) in zip(rows,cs,((0,len(fa)),region)):
  faces=f[off:off+count];used=sorted({i for face in faces for i in face});remap={i:j for j,i in enumerate(used)}
  rv=[v[i] for i in used];rf=[tuple(remap[i] for i in face) for face in faces]
  outline=o.Outline(*patch[1:])
  measured=r.measure(tree,rv,rf,r.boundary(tree,outline,px,py),c[2],px,py,outline)
  if measured['reasons']:raise ValueError('merged_quality:'+json.dumps(measured))
  errors.append(measured['guide_error'])
 ex=p.exact_check(v,f)
 if ex['hits']:raise ValueError('exact_contact')
 return v,f,'shared_pair',{'topology':a,'methods':[c[3] for c in cs],'shared_vertices':len(ids),'shared_edges':len(ids)-1,'guide_errors':errors,'exact':ex}
class Session(x.Session):
 # Reuse commit/cancel and immutable Payload unchanged, with pair-specific solver.
 def preview(self,req):
  self.cancel();ctx=bpy.context
  if ctx.mode!='OBJECT':raise ValueError('object_mode_required')
  active=ctx.view_layer.objects.active;selected={obj.name for obj in ctx.selected_objects}
  try:
   before=x.signature(self.source,self.corners,req);frame,tree=x.chart(self.source,self.corners)
   v,f,method,report=solve(tree,json.loads(x.canonical(req)))
   if x.signature(self.source,self.corners,req)!=before:raise ValueError('input_changed')
   vv=tuple(tuple(pt) for pt in v);ff=tuple(tuple(face) for face in f);data=x.canonical(report)
   token=l.digest([self.rev,before,vv,ff,method,data]);payload=x.Payload(vv,ff,method,data,token)
   self.pending=(payload,before,frame,self.rev);return payload
  finally:m.restore(ctx,active,selected)
def fixture(name,dims):
 seam,rows=p.fixture(name);patches=[]
 for index,((b,right,t,left),g) in enumerate(rows):
  px,py=dims[index]
  patches.append({'bottom':b,'top':t,'outer':left if index==0 else right,'guide':g,'nx':px,'ny':py})
 return {'mode':'pair','seam':seam,'patches':patches}
def inventory():
 return (set(bpy.data.objects.keys()),set(bpy.data.meshes.keys()))
def run(name,dims):
 src,_,corners=n.fixture(name,.8,.6,(.4,.3),(1.,-.4,.6))
 req=fixture(name,dims);session=Session(src,corners);before=x.signature(src,corners,req);base=inventory()
 active=bpy.context.view_layer.objects.active;selected={obj.name for obj in bpy.context.selected_objects}
 payload=session.preview(req);assert inventory()==base
 assert bpy.context.view_layer.objects.active==active and {obj.name for obj in bpy.context.selected_objects}==selected
 report=json.loads(payload.report_json);out=session.commit(req,payload)
 v,f=k.audit.snapshot(out.data);frame=n.Frame(corners)
 assert len(v)==len(payload.vertices) and len(f)==len(payload.faces)
 err=max(math.dist(a,frame.world(b)) for a,b in zip(v,payload.vertices));assert err<2e-6
 assert x.signature(src,corners,req)==before;report['world_roundtrip_error']=err;m.delete_owned(out)
 controls={'replay':n.reject(lambda:session.commit(req,payload),'no_preview')}
 wrong=json.loads(x.canonical(req));wrong['patches'][1]['ny']=6
 controls['count_mismatch']=n.reject(lambda:session.preview(wrong),'shared_division_mismatch')
 payload=session.preview(req);session.cancel();controls['cancel']=n.reject(lambda:session.commit(req,payload),'no_preview')
 payload=session.preview(req);edit=json.loads(x.canonical(req));edit['seam'][2][0]+=.01
 controls['seam_edit']=n.reject(lambda:session.commit(edit,payload),'input_changed')
 payload=session.preview(req);loc=src.location.copy();src.location.x+=.02;bpy.context.view_layer.update()
 controls['source_edit']=n.reject(lambda:session.commit(req,payload),'input_changed');src.location=loc;bpy.context.view_layer.update()
 assert inventory()==base and x.signature(src,corners,req)==before and session.pending is None
 report.update(controls=controls,input_unchanged=True,no_temporary_objects=True)
 return report
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name,dims in [('straight',((4,8),(8,8))),('curved',((8,8),(8,8)))]:
  try:report['cases'][name]=run(name,dims)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R49F_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
