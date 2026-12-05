"""Synthetic Blender regression for the GL-RIG-07G connected-endpoint invariant.

Run: blender --background --factory-startup --disable-autoexec \
    --python-exit-code 7 --python connected_bone_refit.py
No Geometry Lab assets, rig names, target dimensions, or model coordinates are used.
"""
import bpy
from mathutils import Vector


def transform(point):
    return Vector((2 * point.x + 0.25, 1.5 * point.y, point.z))


def assert_close(a, b):
    if (a - b).length >= 1e-6:
        raise AssertionError(f"endpoint mismatch: {a!r}, expected {b!r}")


def run():
    rig = bpy.data.armatures.new("SyntheticArmature")
    ob = bpy.data.objects.new("Synthetic", rig)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    root = rig.edit_bones.new("a")
    root.head, root.tail = (0, 0, 0), (1, 0, 0)
    child = rig.edit_bones.new("b")
    child.head, child.tail = (1, 0, 0), (2, 1, 0)
    child.parent, child.use_connect = root, True
    tip = rig.edit_bones.new("c")
    tip.head, tip.tail = (2, 1, 0), (3, 1, 1)
    tip.parent, tip.use_connect = child, True
    snapshot = {b.name: (b.head.copy(), b.tail.copy(), b.z_axis.copy(), b.use_connect)
                for b in rig.edit_bones}
    root.tail = transform(root.tail)
    assert_close(child.head, root.tail)
    assert (child.head - snapshot["b"][0]).length >= 1e-6
    for item in rig.edit_bones:
        item.use_connect = False
    for item in rig.edit_bones:
        h, t, axis, _ = snapshot[item.name]
        item.head, item.tail = transform(h), transform(t)
        item.align_roll(axis)
    for item in rig.edit_bones:
        item.use_connect = snapshot[item.name][3]
    bpy.ops.object.mode_set(mode="OBJECT")
    for item in rig.bones:
        h, t, _, connected = snapshot[item.name]
        assert_close(item.head_local, transform(h))
        assert_close(item.tail_local, transform(t))
        assert item.use_connect == connected
    print("PASS: 3 synthetic connected-bone endpoints and connection flags")


if __name__ == "__main__":
    run()
