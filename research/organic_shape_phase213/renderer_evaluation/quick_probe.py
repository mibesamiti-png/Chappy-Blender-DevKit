"""Research-only adapter: reuse the pinned Quick renderer, no core edits."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
import trimesh
from PIL import Image
from cbdk import glb_quick_render as q
from mpl_toolkits.mplot3d import proj3d
out=Path(sys.argv[1]).resolve()
src=out/"fixture.glb"
target=out/"B-axis-corrected";target.mkdir(exist_ok=True)
np_,tm,plt,poly=q._load_optional_dependencies()
rows=q._apply_transforms(q._scene_meshes(trimesh.load(src,force="scene",process=False,skip_materials=True),np),tm,np)
q._validate_budget(rows)
raw=np.vstack([r["vertices"] for r in rows])
for r in rows:
    r["vertices"]=r["vertices"][:,[0,2,1]]*np.array([1,-1,1])
world=np.vstack([r["vertices"] for r in rows])
views=q._view_definitions()
# Match native iso elevation atan(.8/sqrt(2)); other axes already align after coordinate conversion.
views["iso.png"]=(float(np.degrees(np.arctan2(.8,np.sqrt(2)))),-45.)
for name,(el,az) in views.items():
    q._render(rows,target/name,elev=el,azim=az,resolution=256,np=np,plt=plt,Poly3DCollection=poly)
# The actual Quick code uses a separate Poly3DCollection per part. Two coincident
# projected triangles cross in depth, with known winners at +/-0.4, z=-0.6.
verts=np.array([[-1.,0.,-1.],[1.,0.,-1.],[-1.,0.,1.]])
a=verts.copy();a[:,1]=-a[:,0]
tri=np.array([[0,1,2]])
r0={"vertices":a,"faces":tri};r1={"vertices":verts,"faces":tri}
def probe(rows,name):
    q._render(rows,out/name,elev=0,azim=-90,resolution=256,np=np,plt=plt,Poly3DCollection=poly)
    # Recreate only the projection (not the renderer or its depth decision).
    _,_,center,_,radius=q._bounds(rows,np)
    fig=plt.figure(figsize=(2.56,2.56),dpi=100)
    ax=fig.add_subplot(111,projection="3d")
    ax.set_xlim(center[0]-radius,center[0]+radius)
    ax.set_ylim(center[1]-radius,center[1]+radius)
    ax.set_zlim(center[2]-radius,center[2]+radius)
    ax.set_box_aspect((1,1,1));ax.view_init(elev=0,azim=-90)
    ax.set_proj_type("ortho");ax.set_axis_off();fig.subplots_adjust(left=0,right=1,bottom=0,top=1)
    fig.canvas.draw()
    image=np.asarray(Image.open(out/name).convert("RGB"))
    samples=[]
    for x in (-.4,.4):
        px,py,_=proj3d.proj_transform(x,0,-.6,ax.get_proj())
        X,Y=ax.transData.transform((px,py))
        ix,iy=int(X),255-int(Y)
        value=float(np.median(image[iy-2:iy+3,ix-2:ix+3,0]))
        # Shade assigned by list index, 0.40 or 0.47.
        actual=int(abs(value-.47*255)<abs(value-.40*255))
        expected_part=0 if x>0 else 1
        expected=expected_part if rows[0] is r0 else 1-expected_part
        samples.append({"world_x":x,"pixel":[ix,iy],"gray":value,"expected_row":expected,"observed_row":actual,"correct":actual==expected})
    plt.close(fig)
    return samples
res={"raw_bounds":[raw.min(0).tolist(),raw.max(0).tolist()],"corrected_bounds":[world.min(0).tolist(),world.max(0).tolist()],"iso_elevation":views["iso.png"][0],"occlusion":{"forward":probe([r0,r1],"B-occlusion-forward.png"),"reverse":probe([r1,r0],"B-occlusion-reverse.png")},"limitations":"coordinate and view direction correction only; native and Quick framing differ. Test is crossing triangles, not general occlusion."}
(out/"quick-probe.json").write_text(json.dumps(res,indent=2))
