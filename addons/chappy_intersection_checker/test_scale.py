"""Scale diagnostics under actual v0.3 default budgets, not a release gate
for arbitrary mesh size. Record incomplete cases instead of hiding them.
No external dependencies beyond the existing kernel and numpy.
"""
import importlib.util
import json
import pathlib
import numpy as np
spec=importlib.util.spec_from_file_location("test_kernel",pathlib.Path(__file__).with_name("test_kernel.py"))
test=importlib.util.module_from_spec(spec); spec.loader.exec_module(test)
k=test.k

def measure(name,v,f,owner):
    r=k.scan(v,f,owner,seconds=30,pair_budget=10000000)
    # Clean separated/torus fixtures should never report an intersection,
    # but an incomplete result must NOT be described as a clean mesh.
    assert not r["hits"],(name,r)
    assert not r["invalid"],(name,r)
    assert r["status"]=="complete" or (r["status"]=="incomplete" and r["reason"] in ("time_limit","pair_limit")),r
    return dict(name=name,**{key:r[key] for key in ("status","reason","triangles","seconds","scanned","candidates","integer_decisions","rational_fallbacks")})

def main():
    rows=[]
    for n,m in ((128,96),(160,160),(224,224)):
        v,f=test.tube(n,m,.4)
        rows.append(measure("connected_torus",v,f,np.zeros(len(f),dtype=int)))
    # Two meshes on disjoint sides of a gap. Combined sizes approximate
    # master and surrounding tooling, without claiming a mold fixture.
    v,f=test.tube(112,112,.2)
    n=len(v); vv=np.concatenate((v,v+np.array([10.,0.,0.])))
    ff=np.concatenate((f,f+n))
    owners=np.repeat([0,1],len(f))
    rows.append(measure("separated_two_objects",vv,ff,owners))
    print(json.dumps({"default_pair_budget":10000000,"default_seconds":30,"rows":rows},indent=2))
if __name__=="__main__": main()
