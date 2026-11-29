"""Local-only execution of a reviewed, pinned legacy core; no core redistribution."""
import hashlib,importlib.util,json,sys
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image,ImageDraw
from normal_wire.candidate import unit,transform_normals
CORE_SHA="d3eb22e3464e68e60466b9d60ac66af6a0ce9bc9f5c42aa7c66465001ca0d639"
src,out,core=map(Path,sys.argv[1:4]);mode=sys.argv[4];N=int(sys.argv[5])
if mode not in ("shape","topology") or not 256<=N<=768:raise ValueError("mode/resolution")
if hashlib.sha256(core.read_bytes()).hexdigest()!=CORE_SHA:raise ValueError("core mismatch")
# Refuse external resources even when this local adapter is invoked directly.
import struct
with src.open("rb") as stream:
    magic,version,total=struct.unpack("<4sII",stream.read(12))
    length,kind=struct.unpack("<I4s",stream.read(8))
    if magic!=b"glTF" or version!=2 or total!=src.stat().st_size or kind!=b"JSON" or length>64*1024*1024:raise ValueError("GLB header")
    doc=json.loads(stream.read(length))
if any("uri" in x for key in ("buffers","images") for x in doc.get(key,[])):raise ValueError("URI refused")
spec=importlib.util.spec_from_file_location("legacy_raster",core)
mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
scene=trimesh.load(src,force="scene",process=False,skip_materials=True)
T=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
parts=[];normal_modes=[]
for node in sorted(scene.graph.nodes_geometry):
    t,name=scene.graph.get(node);g=scene.geometry[name]
    if t.shape!=(4,4) or not np.isfinite(t).all() or not np.allclose(t[3],[0,0,0,1]):raise ValueError("affine transform required")
    supplied=g._cache.cache.get("vertex_normals")
    v,f,n,how=transform_normals(g.vertices,g.faces,supplied,T@t[:3,:3])
    v=v+T@t[:3,3]
    if not np.isfinite(v).all():raise ValueError("nonfinite mesh")
    parts.append((v,f,n));normal_modes.append(how)
if not parts or len(parts)>32 or sum(len(p[1]) for p in parts)>250000:raise ValueError("mesh budget")
def join(ps):
    v=[];f=[];n=[];off=0
    for a,b,c in ps:v.append(a);f.append(b+off);n.append(c);off+=len(a)
    return np.concatenate(v),np.concatenate(f),np.concatenate(n)
def draw(mesh,d):
    v,f,n=mesh;d=unit(np.asarray(d,float))
    r=unit(np.cross([0.,0.,1.],d)) if abs(d[2])<.999 else np.array([1.,0,0])
    u=np.cross(d,r);p=v-(v.max(0)+v.min(0))/2
    xy=np.stack((p@r,p@u),1);extent=max(float(np.ptp(xy,axis=0).max()),1e-6)
    uv=np.column_stack((N/2+xy[:,0]*N/(1.18*extent),N/2-xy[:,1]*N/(1.18*extent)))
    dep=p@d;lights=[unit(.8*d+sx*.45*r+sy*.55*u) for sx,sy in ((-1,-1),(-1,1),(1,-1),(1,1))]
    imgs=[mod.raster(uv,dep,n,f,l,N,N) for l in lights]
    avg=np.rint(np.mean(imgs,axis=0)).astype(np.uint8)
    if mode=="topology":
        im=Image.fromarray(avg);pen=ImageDraw.Draw(im)
        edges={tuple(sorted((int(a),int(b)))) for tri in f for a,b in zip(tri,np.roll(tri,-1))}
        for a,b in sorted(edges):pen.line([tuple(uv[a]),tuple(uv[b])],fill=(30,55,85),width=1)
        return [np.asarray(im)]
    return [avg]+imgs
out.mkdir()
mesh=join(parts)
views={"front":(0,-1,0),"back":(0,1,0),"right":(1,0,0),"left":(-1,0,0),"top":(0,0,1),"bottom":(0,0,-1),"iso":(1,-1,.8)}
for k,d in views.items():
    for i,img in enumerate(draw(mesh,d)):
        Image.fromarray(img).save(out/(k+("" if i==0 else f"-light{i}")+".png"))
for i,p in enumerate(parts):
    Image.fromarray(draw(p,views["iso"])[0]).save(out/f"part{i}.png")
(out/"local_metadata.json").write_text(json.dumps({"mode":mode,"core_sha256":CORE_SHA,"parts":len(parts),"triangles":len(mesh[1]),"normal_modes":normal_modes,"wire":"xray_triangles" if mode=="topology" else None,"lighting":"four directional images plus mean" if mode=="shape" else "four-light mean with X-ray edges","limitations":"local trusted inputs only; GLB imported normals cache is not an independent accessor validator; no native or material evidence"},indent=2))
