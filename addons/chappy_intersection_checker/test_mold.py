"""Analytic rigid ideal mold cases. Independent expected geometry."""
import pathlib,sys,types,json
import numpy as np
pkg=types.ModuleType("chappy_intersection_checker")
pkg.__path__=[str(pathlib.Path(__file__).resolve().parent)]
sys.modules[pkg.__name__]=pkg
from chappy_intersection_checker.mold import inspect_master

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
if __name__=="__main__":main()
