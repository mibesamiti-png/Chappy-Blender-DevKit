"""Synthetic density fixture: linear subdivision, same evaluated surface."""
import json, sys, hashlib
from pathlib import Path
import trimesh
import numpy as np
out=Path(sys.argv[1]).resolve()
src=out/"fixture.glb"
s=trimesh.load(src,force="scene",process=False,skip_materials=True)
result={"source_sha256":hashlib.sha256(src.read_bytes()).hexdigest(),"levels":{}}
for level in (2,4):
    target=trimesh.Scene()
    counts=[]
    for node in sorted(s.graph.nodes_geometry):
        t,name=s.graph.get(node)
        g=s.geometry[name]
        v=trimesh.transform_points(g.vertices,t)
        f=g.faces.copy()
        initial=len(f)
        for _ in range(level):
            v,f=trimesh.remesh.subdivide(v,f)
        assert len(f)==initial*4**level
        target.add_geometry(trimesh.Trimesh(vertices=v,faces=f,process=False),node_name=str(node),geom_name=str(node))
        counts.append(len(f))
    p=out/f"dense-{level}.glb"
    p.write_bytes(target.export(file_type="glb"))
    check=trimesh.load(p,force="scene",process=False,skip_materials=True)
    assert len(check.graph.nodes_geometry)==len(counts)==2
    assert sum(len(check.geometry[check.graph.get(n)[1]].faces) for n in check.graph.nodes_geometry)==sum(counts)
    result["levels"][str(level)]={"triangles":sum(counts),"parts":counts,"sha256":hashlib.sha256(p.read_bytes()).hexdigest(),"bounds":check.bounds.tolist()}
(out/"density-fixtures.json").write_text(json.dumps(result,indent=2))
