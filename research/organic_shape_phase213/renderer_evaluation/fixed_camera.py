"""Fixed nonpolar cameras and flat silhouette evidence from real Blender."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index("--")+1]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out/"fixture.glb"))
scene=bpy.context.scene
scene.render.engine="BLENDER_WORKBENCH"
scene.display.shading.light="FLAT"
scene.display.shading.color_type="OBJECT"
scene.display.shading.show_shadows=False
scene.display.shading.show_cavity=False
scene.display.shading.show_object_outline=False
scene.display.shading.background_type="WORLD"
scene.world=bpy.data.worlds.new("black")
scene.world.color=(0,0,0)
scene.render.film_transparent=True
scene.render.image_settings.file_format="PNG"
scene.render.image_settings.color_mode="RGBA"
scene.render.resolution_x=scene.render.resolution_y=256
scene.render.resolution_percentage=100
meshes=sorted([o for o in scene.objects if o.type=="MESH"],key=lambda o:o.name)
assert len(meshes)==2
for o,col in zip(meshes,[(1,0,0,1),(0,0,1,1)]):
    o.color=col
cam=bpy.data.objects.new("camera",bpy.data.cameras.new("camera"))
scene.collection.objects.link(cam);scene.camera=cam
cam.data.type="ORTHO";cam.data.ortho_scale=3.
target=Vector((0,0,0))
views={}
for name,d in {"front":(0,-1,0),"right":(1,0,0),"iso":(1,-1,.8)}.items():
    cam.location=target+Vector(d).normalized()*8
    cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
    bpy.context.view_layer.update()
    scene.render.filepath=str(out/f"A-fixed-{name}.png")
    bpy.ops.render.render(write_still=True)
    views[name]={"camera_matrix":[list(row) for row in cam.matrix_world],"ortho_scale":cam.data.ortho_scale,"resolution":256}
(out/"fixed-cameras.json").write_text(json.dumps({"views":views,"objects":[o.name for o in meshes],"engine":scene.render.engine,"diagnostic":"flat object color, alpha mask; not default CBDK clay"},indent=2))
