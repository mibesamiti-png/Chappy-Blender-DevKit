"""Analytic rigid ideal mold cases. Independent expected geometry."""
import pathlib,sys,types,json
import numpy as np
pkg=types.ModuleType("chappy_intersection_checker")
pkg.__path__=[str(pathlib.Path(__file__).resolve().parent)]
sys.modules[pkg.__name__]=pkg
from chappy_intersection_checker.mold import inspect_master,recommend_split

def rings(levels):
    # Closed square frusta, outward consistent winding.
    v=[(s*x,s*y,z) for z,s in levels for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    f=[(0,2,1),(0,3,2)]
    for i in range(len(levels)-1):
        for j in range(4):
            a=4*i+j;b=4*i+(j+1)%4;c=b+4;d=a+4
            f.extend(((a,b,c),(a,c,d)))
    k=4*(len(levels)-1);f.extend(((k,k+1,k+2),(k,k+2,k+3)))
    return np.array(v,dtype=float),np.array(f,dtype=int)

def main():
    rows=[]
    cases=[
        ("straight_wall",[(0,1),(2,1)],"LOWER",2,"clear_ideal",False,False),
        ("positive_draft",[(0,.5),(2,1)],"LOWER",2,"clear_ideal",False,False),
        ("reverse_draft",[(0,1),(2,.5)],"LOWER",2,"blocked",True,False),
        ("bulge_one_piece",[(0,.5),(1,1),(2,.5)],"LOWER",2,"blocked",True,False),
        ("bulge_split_widest",[(0,.5),(1,1),(2,.5)],"TWO",1,"clear_ideal",False,False),
        ("bulge_split_low",[(0,.5),(1,1),(2,.5)],"TWO",.5,"blocked",False,True),
        ("bulge_split_high",[(0,.5),(1,1),(2,.5)],"TWO",1.5,"blocked",True,False),
        ("neck_two_piece",[(0,1),(1,.5),(2,1)],"TWO",1,"blocked",True,True),
        ("upper_release",[(0,1),(2,.5)],"UPPER",0,"clear_ideal",False,False),
        ("upper_reverse",[(0,.5),(2,1)],"UPPER",0,"blocked",False,True),
        ("closed_top_below_opening",[(0,1),(2,1)],"LOWER",1.5,"clear_ideal",False,False),
    ]
    for name,levels,mode,plane,status,lower,upper in cases:
        v,f=rings(levels)
        for axis,perm in (("Z",[0,1,2]),("X",[2,0,1]),("Y",[1,2,0])):
            vv=v[:,perm]
            for scale in (1e-6,1.,1e6):
                q=inspect_master(vv*scale,f,axis=axis,plane=plane*scale,mode=mode)
                assert (q["status"],bool(q["lower"]),bool(q["upper"]))==(status,lower,upper),(name,axis,scale,q)
        rows.append(dict(name=name,status=status,lower=lower,upper=upper))
    v,f=rings([(0,1),(2,1)])
    for name,vv,ff,kwargs in [
        ("open",v,f[:-1],{}),("reversed",v,f[:,::-1],{}),
        ("inconsistent",v,np.concatenate((f[:1,::-1],f[1:])),{}),
        ("degenerate",v,np.concatenate((f,[[0,0,1]])),{}),
        ("multiple_shells",np.concatenate((v,v+5)),np.concatenate((f,f+len(v))),{}),
        ("loose_vertex",np.concatenate((v,[[4,4,4]])),f,{}),
        ("budget",v,f,{"pair_budget":0}),
        ("bad_split",v,f,{"plane":2}),
        ("timeout",v,f,{"seconds":0}),
    ]:
        q=inspect_master(vv,ff,**kwargs)
        assert q["status"]=="unknown",(name,q)
        rows.append(dict(name=name,status=q["status"],reason=q["reason"]))
    print("CIC_MOLD_ACCEPTANCE "+json.dumps({"analytic":len(cases)*9,"guards":9,"cases":rows}))

def cavity_voxels():
    # Hollow chamber with an opening to +Z, single connected exterior shell.
    # Lines through the cavity but outside the opening are obstructed on all axes.
    solid={(x,y,z) for x in range(7) for y in range(7) for z in range(7)
           if not (2<=x<=4 and 2<=y<=4 and 2<=z<=4)
           and not (x==3 and y==3 and z>=5)}
    # Outward CCW cube faces. Reuse exact shared topology.
    corners=((0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1))
    sides=(((0,0,-1),(0,3,2,1)),((0,0,1),(4,5,6,7)),
           ((0,-1,0),(0,1,5,4)),((1,0,0),(1,2,6,5)),
           ((0,1,0),(2,3,7,6)),((-1,0,0),(3,0,4,7)))
    v=[];index={};f=[]
    for cell in sorted(solid):
        for d,quad in sides:
            if tuple(a+b for a,b in zip(cell,d)) in solid:continue
            ids=[]
            for j in quad:
                p=tuple(a+b for a,b in zip(cell,corners[j]))
                if p not in index:index[p]=len(v);v.append(p)
                ids.append(index[p])
            a,b,c,d=ids;f.extend(((a,b,c),(a,c,d)))
    return np.asarray(v,dtype=float),np.asarray(f,dtype=int)

def recommendation_tests():
    # Independent grid sampling of inspect_master at each axis and each
    # vertex height/midpoint, plus explicit known limits and no-axis case.
    count=0
    for levels in ([(0,1),(2,1)],[(0,.5),(2,1)],
                   [(0,.5),(1,1),(2,.5)],[(0,1),(1,.5),(2,1)],
                   [(0,.25),(.5,1),(1.5,1),(2,.25)]):
        v,f=rings(levels)
        for scale in (1e-6,1.,1e6):
            vv=v*scale
            for mode in ("TWO","LOWER","UPPER"):
                q=recommend_split(vv,f,mode,"Z")
                assert q["status"] in ("recommended","no_axis"),q
                for axis,k in zip("XYZ",range(3)):
                    r=next(x for x in q["candidates"] if x["axis"]==axis)
                    heights=sorted(set(vv[:,k]))
                    if mode=="TWO":
                        samples=heights[1:-1]+[(a+b)/2 for a,b in zip(heights,heights[1:])]
                    else:samples=[heights[-1] if mode=="LOWER" else heights[0]]
                    expected=any(inspect_master(vv,f,axis=axis,plane=p,mode=mode)["status"]=="clear_ideal" for p in samples)
                    assert r["feasible"]==expected,(levels,scale,mode,r,expected)
                    if r["feasible"]:
                        assert inspect_master(vv,f,axis=axis,plane=r["plane"],mode=mode)["status"]=="clear_ideal",r
                    count+=1
    v,f=rings([(0,.5),(1,1),(2,.5)])
    q=recommend_split(v,f,"TWO")
    z=next(r for r in q["candidates"] if r["axis"]=="Z")
    assert z["interval"]==(1.,1.) and z["plane"]==1.,z
    v,f=rings([(0,.25),(.5,1),(1.5,1),(2,.25)])
    q=recommend_split(v,f,"TWO")
    z=next(r for r in q["candidates"] if r["axis"]=="Z")
    assert z["interval"]==(.5,1.5),z
    v,f=cavity_voxels()
    q=recommend_split(v,f)
    assert q["status"]=="no_axis" and all(not r["feasible"] for r in q["candidates"]),q
    for mode in ("LOWER","UPPER"):
        assert recommend_split(v,f,mode)["status"]=="no_axis"
    assert recommend_split(v,f[:-1])["status"]=="unknown"
    assert recommend_split(v,f,seconds=0)["status"]=="unknown"
    print("CIC_RECOMMEND_ACCEPTANCE "+json.dumps({"axis_mode_scale_comparisons":count,
          "known_intervals":2,"no_axis_modes":3,"guards":2,"cavity_triangles":len(f)}))

if __name__=="__main__":
    main()
    recommendation_tests()

