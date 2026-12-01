"""R49K: transactional graph document, canonical save/load, shared count propagation.
No new geometry algorithms. Bounded edits validated by frozen R49J solver on preview.
"""
import bpy,pathlib,sys,json,importlib.util,traceback
R=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('r49k_j',R.parent/'organic_r49j_native'/'experiment.py')
j=importlib.util.module_from_spec(spec);sys.modules[spec.name]=j;spec.loader.exec_module(j)
x=j.x;l=j.l;m=j.m;n=j.n;f=j.f
MAX_BYTES=65536
def unique_pairs(pairs):
 out={}
 for key,value in pairs:
  if key in out:raise ValueError('duplicate_json_key')
  out[key]=value
 return out
def parse(text):
 if type(text) is not str or len(text.encode('utf8'))>MAX_BYTES:raise ValueError('document_budget')
 data=json.loads(text,object_pairs_hook=unique_pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError('nonfinite_json')))
 if type(data) is not dict or set(data)!=set(('schema','graph')) or type(data['schema']) is not int or data['schema']!=1:raise ValueError('document_schema')
 j.validate(data['graph']);return data['graph']
def serialize(req):
 j.validate(req);text=x.canonical({'schema':1,'graph':req})
 if len(text.encode('utf8'))>MAX_BYTES:raise ValueError('document_budget')
 return text
class Document:
 def __init__(self,source,corners,req):
  self.session=j.Session(source,corners);self._text=serialize(req);self.revision=0;self.pending=None
 def request(self):return parse(self._text)
 def export(self):return self._text
 def cancel(self):
  self.pending=None;self.session.cancel()
 def replace(self,req):
  text=serialize(req)
  if text==self._text:return False
  self.cancel();self._text=text;self.revision+=1;return True
 def import_text(self,text):return self.replace(parse(text))
 def set_divisions(self,key,count):
  if type(count) is not int or count not in (4,6,8):raise ValueError('division_budget')
  req=self.request()
  if key not in req['edges']:raise ValueError('unknown_edge')
  group={key}
  # Each pair of opposite edges is an equality constraint. Shared IDs
  # propagate changes transitively without changing perpendicular counts.
  while True:
   more=set(group)
   for row in req['patches']:
    b,r,t,a=row['edges']
    for u,v in ((b,t),(r,a)):
     if u in group or v in group:more.update((u,v))
   if more==group:break
   group=more
  for eid in group:req['edges'][eid]['n']=count
  self.replace(req);return sorted(group)
 def set_guide(self,index,points):
  req=self.request()
  if type(index) is not int or not 0<=index<len(req['patches']):raise ValueError('patch_index')
  req['patches'][index]['guide']=points
  # Reject malformed guide before editing the document; final quality is
  # checked separately by R49J at preview time.
  keys=req['patches'][index]['edges']
  j.o.Outline(tuple(req['edges'][key]['points'] for key in keys),points)
  return self.replace(req)
 def preview(self):
  self.cancel();req=self.request();payload=self.session.preview(req)
  self.pending=(self.revision,self._text,payload);return payload
 def commit(self,payload):
  pending=self.pending;self.pending=None
  if not pending:raise ValueError('no_document_preview')
  if pending!=(self.revision,self._text,payload) or payload is not pending[2]:
   self.session.cancel();raise ValueError('stale_document_preview')
  return self.session.commit(self.request(),payload)
def reject(fn,reason):
 try:fn()
 except ValueError as e:assert str(e)==reason,(str(e),reason);return True
 raise AssertionError('unexpected acceptance')
def run(name):
 src,_,corners=n.fixture(name,.8,.6,(.4,.3),(1,-.4,.6));req=j.fixture(name)
 doc=Document(src,corners,req);base=f.inventory();before=x.signature(src,corners,req);checks={}
 original=doc.export();assert serialize(parse(original))==original
 checks['canonical_roundtrip']=True
 clone=doc.request();clone['edges'].clear();assert doc.export()==original
 checks['copy_isolation']=True
 preview=doc.preview();report=json.loads(preview.report_json)
 rev=doc.revision;key=req['patches'][0]['edges'][0]
 checks['invalid_count']=reject(lambda:doc.set_divisions(key,5),'division_budget')
 checks['invalid_json']=reject(lambda:doc.import_text('{"schema":1,"schema":1,"graph":{}}'),'duplicate_json_key')
 checks['bad_schema']=reject(lambda:doc.import_text('{"schema":2,"graph":{}}'),'document_schema')
 checks['oversize']=reject(lambda:doc.import_text(' '*65537),'document_budget')
 assert doc.export()==original and doc.revision==rev and doc.pending[2] is preview
 checks['invalid_edit_preserves_preview']=True
 group=doc.set_divisions(key,6);changed=doc.request()
 assert len(group)>=2 and all(changed['edges'][eid]['n']==6 for eid in group)
 assert all(changed['edges'][eid]['n']==edge['n'] for eid,edge in req['edges'].items() if eid not in group)
 assert doc.revision==rev+1
 checks['count_propagation']=True
 checks['old_preview_rejected']=reject(lambda:doc.commit(preview),'no_document_preview')
 assert f.inventory()==base
 updated=doc.preview();updated_report=json.loads(updated.report_json)
 assert not updated_report['exact']['hits']
 out=doc.commit(updated);assert len(out.data.polygons)==updated_report['topology']['quads'];m.delete_owned(out)
 checks['edited_commit']=True
 assert doc.import_text(original);assert doc.export()==original
 rev=doc.revision;assert not doc.import_text(original) and doc.revision==rev
 checks['restore_and_noop']=True
 preview=doc.preview();doc.cancel();checks['cancel']=reject(lambda:doc.commit(preview),'no_document_preview')
 assert f.inventory()==base and x.signature(src,corners,req)==before
 checks['originals_unchanged']=True
 return {'checks':checks,'propagated_edges':group,'before_quads':report['topology']['quads'],'after_quads':updated_report['topology']['quads'],'revision':doc.revision}
def main():
 report={'blender':bpy.app.version_string,'cases':{}}
 for name in ('L','grid'):
  try:report['cases'][name]=run(name)
  except Exception:report['cases'][name]={'error':traceback.format_exc()}
  print('R49K_CASE',name,json.dumps(report['cases'][name]),flush=True)
 report['complete']=all('error' not in row for row in report['cases'].values())
 (R/'native_result.json').write_text(json.dumps(report,indent=2));assert report['complete']
if __name__=='__main__':main()
