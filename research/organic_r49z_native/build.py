"""Build a deterministic, isolated legacy Blender add-on ZIP from accepted research assets."""
import pathlib,hashlib,json,re,zipfile,sys
R=pathlib.Path(__file__).resolve().parent
ROOT=R.parent
PACKAGE='chappy_patch_lab'
FILES=(
 'organic_r49y_native/sidebar.py','organic_r49x_native/sidebar.py','organic_r49v_native/experiment.py',
 'organic_r49t_native/sidebar.py','organic_r49h_native/sidebar.py','organic_r49g_native/sidebar.py',
 'organic_r49d_native/sidebar.py','organic_r49c_native/sidebar.py','organic_r49a_native/sidebar.py',
 'organic_r48z_native/sidebar.py','organic_r48y_native/sidebar.py',
 'organic_r49r_native/sidebar.py','organic_r49r_native/document_sidebar.py',
 'organic_r49q_native/engine.py','organic_r49n_native/experiment.py',
 'organic_r49k_native/experiment.py','organic_r49j_native/experiment.py',
 'organic_r49i_native/experiment.py','organic_r49f_native/experiment.py',
 'organic_r48x_native/experiment.py','organic_r48w_native/experiment.py',
 'organic_r48v_native/experiment.py','organic_r48u_native/experiment.py',
 'organic_r48s_native/experiment.py','organic_r48r_native/experiment.py',
 'organic_r48q_native/experiment.py','organic_r48p_native/experiment.py',
 'organic_r48o_native/experiment.py','organic_r48n_native/experiment.py',
 'organic_r48m_native/sidebar.py','organic_r48l_native/experiment.py',
 'organic_r48k_native/experiment.py','organic_r48i_native/audit.py',
 'organic_r47p_native/native_acceptance.py','geometry_lab/cbdk_geometry/exact.py',
)
def sha(b):return hashlib.sha256(b).hexdigest()
def transform(path,source):
 # Existing path-relative loading preserved; isolate dynamic module names.
 source=re.sub(r'spec_from_file_location\(([^,\n]+),',r"spec_from_file_location(__name__.split('.')[0]+'.'+\1,",source)
 native="""import importlib.util
_native_spec=importlib.util.spec_from_file_location(__name__.split('.')[0]+'.native_acceptance',R.parent/'organic_r47p_native'/'native_acceptance.py')
_native_module=importlib.util.module_from_spec(_native_spec);sys.modules[_native_spec.name]=_native_module;_native_spec.loader.exec_module(_native_module)
"""
 if path.endswith('organic_r48k_native/experiment.py'):
  source=source.replace("sys.path.insert(0,str(R.parent/'organic_r47p_native'))\nimport native_acceptance as audit",native+"audit=_native_module")
 if path.endswith('organic_r48i_native/audit.py'):
  source=source.replace("sys.path.insert(0,str(R.parent/'organic_r47p_native'))\nimport native_acceptance as native",native+"native=_native_module")
  source=source.replace("sys.path.insert(0,str(R.parent/'geometry_lab'))\nfrom cbdk_geometry.exact import classify_pair","""_exact_spec=importlib.util.spec_from_file_location(__name__.split('.')[0]+'.exact',R.parent/'geometry_lab'/'cbdk_geometry'/'exact.py')
_exact_module=importlib.util.module_from_spec(_exact_spec);sys.modules[_exact_spec.name]=_exact_module;_exact_spec.loader.exec_module(_exact_module)
classify_pair=_exact_module.classify_pair""")
 assert 'sys.path.insert' not in source,path
 compile(source,path,'exec')
 return source.encode()
ENTRY="""bl_info={'name':'Chappy Patch Lab (Research)','author':'Chappy Geometry Lab','version':(0,3,0),'blender':(4,4,3),'location':'View3D > Sidebar > Geometry Lab','category':'Mesh'}
import importlib.util,pathlib,sys
_root=pathlib.Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location(__name__+'.sidebar',_root/'organic_r49y_native'/'sidebar.py')
adapter=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=adapter;_spec.loader.exec_module(adapter)
def register():adapter.register()
def unregister():adapter.unregister()
"""
def build(out):
 out.mkdir(parents=True,exist_ok=True)
 entries={'__init__.py':ENTRY.encode()};manifest={}
 for path in FILES:
  raw=(ROOT/path).read_bytes();built=transform(path,raw.decode())
  entries[path]=built;manifest[path]={'source_sha256':sha(raw),'packaged_sha256':sha(built)}
 entries['manifest.json']=json.dumps({'schema':1,'files':manifest},sort_keys=True,indent=2).encode()
 archive=out/(PACKAGE+'.zip')
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for path,raw in sorted(entries.items()):
   info=zipfile.ZipInfo(PACKAGE+'/'+path,(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,raw)
 return archive
if __name__=='__main__':
 out=pathlib.Path(sys.argv[1]).resolve();archive=build(out);print('R49Z_PACKAGE',archive,sha(archive.read_bytes()),len(FILES))
