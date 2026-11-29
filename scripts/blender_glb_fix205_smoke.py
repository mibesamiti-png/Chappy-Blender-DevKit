"""FIX205 native regression using GL's independent analytic box oracle.

Fixtures, box construction, decode, ray_hits, oracle, compare reused verbatim
from Geometry Lab research audit 6d3b5a08d9c234da042214617812109dda708935
research/organic_shape_phase213/silhouette_audit/audit.py
(blob 1dbf1ec499f1929fc42e8387a37cb6cda9074d5d).
Only repository-owned fixed synthetic fixtures; no user paths/code.
"""
import bpy
import sys
import json
import hashlib
import importlib.util
import struct
import types
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts/blender_glb_render.py"
OUT = ROOT / "reports/ci/glb_fix205"
BASE_BLOB = "ec3cf01810743c628abbbb41c44bab390b1d567d"
VIEWS = {"front.png":(0,-1,0),"back.png":(0,1,0),"right.png":(1,0,0),
         "left.png":(-1,0,0),"top.png":(0,0,1),"bottom.png":(0,0,-1),"iso.png":(1,-1,.8)}
fixtures={
    "anisotropic":[((-.91,-.42,-.73),(.37,.28,.88))],
    "offset_pair":[((-1.24,-.57,-.66),(-.11,.33,.94)),((.22,-.19,-.32),(.93,.76,.47))],
    "overlap_projection":[((-.85,-.67,-.83),(.49,-.12,.36)),((-.33,.17,-.34),(.86,.71,.92))]
}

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


def load_renderer():
    spec = importlib.util.spec_from_file_location("fix205_renderer", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def baseline_renderer():
    # Reconstruct the exact original production module, not a simulated
    # raster/positioner. Verify Git blob identity before loading pinned bytes.
    data = SOURCE.read_bytes()
    sync = (b"    _look_at(camera, center)\n"
            b"    bpy.context.view_layer.update()\n"
            b"    camera.data.ortho_scale = _projected_extent(points, camera) * 1.18\n"
            b"    bpy.context.view_layer.update()\n")
    original = (b"    _look_at(camera, center)\n"
                b"    camera.data.ortho_scale = _projected_extent(points, camera) * 1.18\n")
    provenance = b'        "silhouette_camera_revision": "view_layer_sync_v1",\n'
    assert data.count(sync) == data.count(provenance) == 1
    old = data.replace(sync, original, 1).replace(provenance, b"", 1)
    blob = hashlib.sha1(b"blob " + str(len(old)).encode() + b"\0" + old).hexdigest()
    assert blob == BASE_BLOB, (blob, BASE_BLOB)
    module = types.ModuleType("fix205_pinned_baseline")
    exec(compile(old, str(SOURCE), "exec"), module.__dict__)
    return module


def one_update(r, camera, center, points, radius, direction):
    # Diagnostic only: not the production candidate or release recommendation.
    camera.location = center + Vector(direction).normalized() * radius * 4.
    r._look_at(camera, center)
    bpy.context.view_layer.update()
    camera.data.ortho_scale = r._projected_extent(points, camera) * 1.18


def check_groups(r, baseline):
    results = []
    fixed_position = r._position_camera
    for name, boxes in fixtures.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        objs = [make_box(f"box{i}", b) for i,b in enumerate(boxes)]
        cam = r._make_camera()
        bpy.context.view_layer.update()
        groups = {"scene": (objs, boxes, VIEWS)}
        for i,obj in enumerate(objs):
            groups[f"part{i}"] = ([obj],[boxes[i]],{k:VIEWS[k] for k in r.OBJECT_SILHOUETTE_VIEWS})
        for group,(objects,bb,vv) in groups.items():
            pts = r._points_for(objects)
            _,_,center,_,radius = r._bounds(pts)
            fixed_position(cam,center,pts,radius,VIEWS["iso.png"])
            seed = [list(row) for row in cam.matrix_world]
            old = baseline._view_silhouettes(cam,objects,pts,center,radius,vv)
            stale = [list(row) for row in cam.matrix_world] == seed
            fixed = r._view_silhouettes(cam,objects,pts,center,radius,vv)
            reverse = r._view_silhouettes(cam,objects,pts,center,radius,dict(reversed(list(vv.items()))))
            assert fixed == reverse, (name,group,"order dependence")
            assert len({x["bits_hex"] for x in fixed.values()}) > 1, (name,group,"identical asymmetric views")
            r._position_camera = lambda *args: one_update(r,*args)
            try:
                single = r._view_silhouettes(cam,objects,pts,center,radius,vv)
                single_reverse = r._view_silhouettes(cam,objects,pts,center,radius,dict(reversed(list(vv.items()))))
            finally:
                r._position_camera = fixed_position
            rows = {}
            for view,direction in vv.items():
                fixed_position(cam,center,pts,radius,direction)
                expected,alignment,scale = oracle(cam,bb,direction)
                row = dict(baseline=compare(decode(old[view]),expected),
                           fixed=compare(decode(fixed[view]),expected),
                           single=compare(decode(single[view]),expected),
                           alignment=alignment,scale=scale)
                assert row["fixed"]["mismatch"] == 0, (name,group,view,row)
                rows[view] = row
            results.append(dict(fixture=name,group=group,views=rows,
                                baseline_matrix_equal_seed=stale,
                                baseline_unique=len({x["bits_hex"] for x in old.values()}),
                                fixed_unique=len({x["bits_hex"] for x in fixed.values()}),
                                order_invariant=True,single_order_invariant=single==single_reverse))
    flat = [v for group in results for v in group["views"].values()]
    assert len(results) == 8 and len(flat) == 41
    if tuple(bpy.app.version) == (4,4,3):
        assert sum(v["baseline"]["mismatch"] > 0 for v in flat) == 33
        assert sum(v["baseline"]["mismatch"] for v in flat) == 7788
        assert all(g["baseline_matrix_equal_seed"] and g["baseline_unique"]==1 for g in results)
    return results


def check_actual_glb(r):
    boxes = fixtures["offset_pair"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs = [make_box(f"box{i}",box) for i,box in enumerate(boxes)]
    bpy.context.view_layer.update()
    source = OUT / "fixture.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(source),export_format="GLB") == {"FINISHED"}
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
    fixed_position, fixed_signature = r._position_camera, r._silhouette_signature
    frames, masks = [], {}
    direction_now = None

    def inspect_position(camera,center,points,radius,direction):
        nonlocal direction_now
        fixed_position(camera,center,points,radius,direction)
        direction_now = tuple(direction)
        m = camera.matrix_world
        right,up,back = (m.to_3x3().col[i] for i in range(3))
        assert back.dot(Vector(direction).normalized()) > .999999
        x = [(p-m.translation).dot(right) for p in points]
        y = [(p-m.translation).dot(up) for p in points]
        scale = 1.18*max(max(x)-min(x),max(y)-min(y),1e-4)
        assert abs(scale-camera.data.ortho_scale)<2e-5
        assert max(abs(v) for v in x+y) < camera.data.ortho_scale/2, ("clipping",direction)
        frames.append(dict(direction=list(direction),scale=float(camera.data.ortho_scale)))

    def inspect_signature(camera,objects,**kwargs):
        result = fixed_signature(camera,objects,**kwargs)
        names = tuple(sorted(o.name for o in objects))
        assert names in (("box0","box1"),("box0",),("box1",)), names
        selected = [boxes[int(o.name[-1])] for o in objects]
        for obj,box in zip(objects,selected):
            bounds = r._object_world_bounds(obj)
            for key,expected in zip(("min","max"),box):
                assert all(abs(x-y)<2e-6 for x,y in zip(bounds[key],expected))
        expected,_,_ = oracle(camera,selected,direction_now)
        assert decode(result) == expected, (names,direction_now,"GLB mask mismatch")
        view = next(k for k,d in VIEWS.items() if tuple(d)==direction_now)
        assert (names,view) not in masks
        masks[names,view] = result
        return result

    r._position_camera, r._silhouette_signature = inspect_position, inspect_signature
    saved_argv = sys.argv
    output = OUT / "preview"
    try:
        sys.argv = [str(SOURCE),"--",str(source),str(output),"256"]
        r.main()
    finally:
        sys.argv = saved_argv
        r._position_camera, r._silhouette_signature = fixed_position,fixed_signature
    metadata = json.loads((output/"scene_metadata.json").read_text(encoding="utf-8"))
    assert metadata["silhouette_camera_revision"] == "view_layer_sync_v1"
    assert metadata["object_count"] == 2
    assert set(metadata["views"]) == set(VIEWS)
    assert len(frames) == 24 and len(masks) == 15
    scene = metadata["silhouettes"]
    assert set(scene) == set(VIEWS)
    assert len({v["bits_hex"] for v in scene.values()})>1
    for view,mask in scene.items():
        assert mask == masks[("box0","box1"),view]
    parts = {}
    for row in metadata["objects"]:
        name,views = row["name"],row["silhouettes"]
        assert set(views)==set(r.OBJECT_SILHOUETTE_VIEWS)
        assert len({v["bits_hex"] for v in views.values()})>1
        for view,mask in views.items():
            assert mask == masks[(name,),view]
        parts[name]=views
    assert set(parts)=={"box0","box1"}
    assert any(parts["box0"][k]["bits_hex"]!=parts["box1"][k]["bits_hex"] for k in r.OBJECT_SILHOUETTE_VIEWS)
    files = list(VIEWS) + [row["file"] for row in metadata["object_thumbnails"]]
    assert len(files)==9 and len(set(files))==9
    for file in files:
        raw=(output/file).read_bytes()
        assert raw[:8]==b"\x89PNG\r\n\x1a\n" and raw[12:16]==b"IHDR"
        assert struct.unpack(">II",raw[16:24])==(256,256)
    assert hashlib.sha256(source.read_bytes()).hexdigest()==source_sha
    return dict(glb_sha256=source_sha,frames=len(frames),scene_views=7,part_views=8,
                png_count=len(files),oracle_mismatches=0,framing_verified=True,
                source_unchanged=True)


def main():
    assert bpy.app.background and tuple(bpy.app.version) in ((4,4,3),(4,5,15),(5,2,1))
    OUT.mkdir(parents=True,exist_ok=False)
    before = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    r = load_renderer()
    groups = check_groups(r,baseline_renderer())
    glb = check_actual_glb(r)
    flat = [v for g in groups for v in g["views"].values()]
    result = dict(blender=".".join(map(str,bpy.app.version)),baseline_blob=BASE_BLOB,
                  renderer_sha256=before,groups=groups,views=len(flat),
                  baseline_exact=sum(v["baseline"]["mismatch"]==0 for v in flat),
                  baseline_mismatch_cells=sum(v["baseline"]["mismatch"] for v in flat),
                  fixed_exact=sum(v["fixed"]["mismatch"]==0 for v in flat),
                  fixed_mismatch_cells=sum(v["fixed"]["mismatch"] for v in flat),
                  single_update_mismatch_cells=sum(v["single"]["mismatch"] for v in flat),
                  single_update_order_invariant=all(g["single_order_invariant"] for g in groups),
                  glb=glb)
    assert result["fixed_exact"]==41 and result["fixed_mismatch_cells"]==0
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before
    (OUT/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print("CBDK_FIX205_NATIVE_PASS "+json.dumps({k:v for k,v in result.items() if k!="groups"},sort_keys=True),flush=True)


if __name__=="__main__":
    main()
