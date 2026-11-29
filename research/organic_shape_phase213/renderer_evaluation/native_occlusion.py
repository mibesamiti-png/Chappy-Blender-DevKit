"""Native Workbench diagnostic, not a change to CBDK default clay mode."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine="BLENDER_WORKBENCH"
scene.display.shading.light="FLAT"
scene.display.shading.color_type="MATERIAL"
scene.display.shading.show_shadows=False
scene.display.shading.show_cavity=False
scene.display.shading.show_object_outline=False
scene.render.resolution_x=scene.render.resolution_y=256
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
for name,tilted,color in [("tilted",True,(1,0,0,1)),("flat",False,(0,0,1,1))]:
    verts=[(-1,1 if tilted else 0,-1),(1,-1 if tilted else 0,-1),(-1,1 if tilted else 0,1)]
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],[(0,1,2)]);m.update()
    o=bpy.data.objects.new(name,m);scene.collection.objects.link(o)
    mat=bpy.data.materials.new(name);mat.diffuse_color=color;m.materials.append(mat)
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam"));scene.collection.objects.link(cam)
cam.data.type="ORTHO";cam.data.ortho_scale=2.36;cam.location=(0,-8,0)
cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat("-Z","Y").to_euler()
scene.camera=cam;bpy.context.view_layer.update()
scene.render.filepath=str(out/"A-occlusion.png");bpy.ops.render.render(write_still=True)
im=bpy.data.images.load(scene.render.filepath,check_existing=False)
pixels=list(im.pixels);samples=[]
for x in (-.4,.4):
    uv=world_to_camera_view(scene,cam,Vector((x,0,-.6)))
    ix,iy=int(uv.x*256),int(uv.y*256)
    p=pixels[(iy*256+ix)*4:(iy*256+ix)*4+3]
    observed="tilted" if p[0]>p[2] else "flat"
    expected="tilted" if x>0 else "flat"
    samples.append({"world_x":x,"rgb":p,"expected":expected,"observed":observed,"correct":observed==expected})
(out/"native-occlusion.json").write_text(json.dumps({"engine":scene.render.engine,"mode":"flat material diagnostic","samples":samples},indent=2))
