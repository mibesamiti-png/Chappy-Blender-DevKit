"""Research-only native regression for pinned CBDK silhouette instrumentation."""
import bpy, sys, json, math, hashlib, importlib.util, struct, zlib
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index("--")+1:]
source,out=map(Path,args)
out.mkdir(parents=True,exist_ok=True)
sha=hashlib.sha256(source.read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location("pinned_render",source)
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
original=r._position_camera
views={"front":(0,-1,0),"back":(0,1,0),"right":(1,0,0),"left":(-1,0,0),
       "top":(0,0,1),"bottom":(0,0,-1),"iso":(1,-1,.8)}
fixtures={
    "anisotropic":[((-.91,-.42,-.73),(.37,.28,.88))],
    "offset_pair":[((-1.24,-.57,-.66),(-.11,.33,.94)),((.22,-.19,-.32),(.93,.76,.47))],
    "overlap_projection":[((-.85,-.67,-.83),(.49,-.12,.36)),((-.33,.17,-.34),(.86,.71,.92))]
}
def candidate(camera, center, points, radius, direction):
    camera.location=center+Vector(direction).normalized()*radius*4.
    r._look_at(camera,center)
    bpy.context.view_layer.update()
    camera.data.ortho_scale=r._projected_extent(points,camera)*1.18
    bpy.context.view_layer.update()

def make_box(name,box):
    lo,hi=box
    bpy.ops.mesh.primitive_cube_add(size=2,location=tuple((a+b)/2 for a,b in zip(lo,hi)))
    o=bpy.context.object;o.name=name;o.scale=tuple((b-a)/2 for a,b in zip(lo,hi));return o

def decode(sig):
    b=bytes.fromhex(sig["bits_hex"])
    return [(b[i//8]>>(i%8))&1 for i in range(1024)]

def ray_hits(origin,d,box):
    # Independent slab intersection on known synthetic boxes, not triangle raster.
    lo,hi=box
    near,far=0.,float("inf")
    for k in range(3):
        if abs(d[k])<1e-7:
            if origin[k]<lo[k] or origin[k]>hi[k]: return False
        else:
            a,b=sorted(((lo[k]-origin[k])/d[k],(hi[k]-origin[k])/d[k]))
            near=max(near,a);far=min(far,b)
            if far<near:return False
    return far>=near

def oracle(camera,boxes,direction):
    m=camera.matrix_world
    loc=m.translation
    right=m.to_3x3().col[0];up=m.to_3x3().col[1];back=m.to_3x3().col[2]
    want=Vector(direction).normalized()
    alignment=float(back.dot(want))
    assert alignment>0.999999,(direction,alignment)
    assert abs(right.dot(up))<1e-6 and abs(right.length-1)<1e-6 and abs(up.length-1)<1e-6
    # Independently derive projected width/height from box corners and basis.
    corners=[Vector((x,y,z)) for lo,hi in boxes for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
    rx=[p.dot(right) for p in corners];uy=[p.dot(up) for p in corners]
    scale=1.18*max(max(rx)-min(rx),max(uy)-min(uy),1e-4)
    assert abs(scale-camera.data.ortho_scale)<2e-5,(scale,camera.data.ortho_scale)
    mask=[]
    for y in range(32):
        for x in range(32):
            o=loc+right*((x+.5)/32-.5)*scale+up*((y+.5)/32-.5)*scale
            mask.append(int(any(ray_hits(o,-back,box) for box in boxes)))
    return mask,alignment,scale

def compare(a,b):
    n=sum(x!=y for x,y in zip(a,b));u=sum(x or y for x,y in zip(a,b));i=sum(x and y for x,y in zip(a,b))
    return {"mismatch":n,"iou":i/u if u else 1.}

def png(path,mask):
    # simple enlarged binary grid, bottom-up to PNG top-down
    scale=5;size=32*scale
    data=b"".join(b"\0"+bytes(235 if mask[(31-y//scale)*32+x//scale] else 25 for x in range(size)) for y in range(size))
    def chunk(k,d):
        return struct.pack(">I",len(d))+k+d+struct.pack(">I",zlib.crc32(k+d)&0xffffffff)
    path.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",size,size,8,0,0,0,0))+chunk(b"IDAT",zlib.compress(data))+chunk(b"IEND",b""))

result={"blender":bpy.app.version_string,"source_sha256":sha,"fixtures":{}}
for name,boxes in fixtures.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs=[make_box(f"box{i}",b) for i,b in enumerate(boxes)]
    cam=r._make_camera()
    bpy.context.view_layer.update()
    groups={"scene":(objs,boxes,views)}
    for i,obj in enumerate(objs):
        groups[f"part{i}"]=([obj],[boxes[i]],{k:views[k] for k in ("front","right","top","iso")})
    result["fixtures"][name]={}
    for group,(objects,bb,vv) in groups.items():
        pts=r._points_for(objects);_,_,center,_,radius=r._bounds(pts)
        # Explicitly seed a known evaluated transform, then use untouched CBDK.
        candidate(cam,center,pts,radius,views["iso"])
        seed=[list(row) for row in cam.matrix_world]
        baseline=r._view_silhouettes(cam,objects,pts,center,radius,vv)
        stale=[list(row) for row in cam.matrix_world]==seed
        # New candidate calls the existing view/silhouette machinery with only
        # camera positioning replaced in-memory; no source file modification.
        r._position_camera=candidate
        try:
            fixed=r._view_silhouettes(cam,objects,pts,center,radius,vv)
            rev=r._view_silhouettes(cam,objects,pts,center,radius,dict(reversed(list(vv.items()))))
        finally:r._position_camera=original
        assert fixed==rev,(name,group,"order dependence")
        rows={}
        for view,d in vv.items():
            candidate(cam,center,pts,radius,d)
            expected,align,scale=oracle(cam,bb,d)
            a,b=decode(baseline[view]),decode(fixed[view])
            rows[view]={"baseline":compare(a,expected),"candidate":compare(b,expected),
                         "direction_alignment":align,"scale":scale,"filled":[sum(a),sum(b),sum(expected)],
                         "camera_matrix":[list(row) for row in cam.matrix_world]}
            if group=="scene":
                for label,mask in (("baseline",a),("candidate",b),("oracle",expected)):
                    png(out/f"{name}-{view}-{label}.png",mask)
        result["fixtures"][name][group]={"baseline_unique":len({x["bits_hex"] for x in baseline.values()}),
            "candidate_unique":len({x["bits_hex"] for x in fixed.values()}),
            "baseline_matrix_equal_seed":stale,"order_invariant":fixed==rev,"views":rows}
assert hashlib.sha256(source.read_bytes()).hexdigest()==sha
(out/"silhouette-audit.json").write_text(json.dumps(result,indent=2)+"\n")
rows=[v for f in result["fixtures"].values() for g in f.values() for v in g["views"].values()]
print("SILHOUETTE_AUDIT",len(rows),sum(v["baseline"]["mismatch"] for v in rows),sum(v["candidate"]["mismatch"] for v in rows))
assert all(v["candidate"]["mismatch"]<=2 for v in rows), "candidate exceeds two cells per view"
assert sum(v["candidate"]["mismatch"] for v in rows)<sum(v["baseline"]["mismatch"] for v in rows)
