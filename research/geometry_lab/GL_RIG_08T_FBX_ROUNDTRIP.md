# GL-RIG-08T — private FBX export/import roundtrip

2026-12-06 JST. Reused existing dedicated Blender 4.4.3 build 802179c51ccc. Original 07N source digest verified before and after. Reused 08S pose schedule, twelve delta arrays and four-weight trimming. No new anatomy, gait or runtime-route changes.

Transient source copy: retain all 113 original shape blocks including Basis and add 12 corrective keys; trim positive deform influences to four. Remove downstream modifiers, disable preserve volume and mute original shape drivers. Reproduce 20 corrected4 positions against 08S (assert max error <2e-5 model units each). Capture evaluated world-space bone deformation matrices D, pose coefficients and reference positions. Before export remove rig and key animation data, reset pose and morph values. Export FBX 7400, selected mesh and armature only, use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, forward -Z, up Y. No original file overwritten.

Fresh separate Blender process imports FBX without animation or automatic bone orientation. Compare world-space rest coordinates, vertex ordering, unordered face connectivity (not winding), named bone hierarchy, normalized weights and all named non-Basis shape deltas. Reapply original world-space deformation transforms and morph coefficients explicitly; does not test driver transfer, independent angle extraction or animation export. General transform relation: target_pose = inverse(imported_rig_world) @ source_world_deformation @ imported_rig_world @ imported_rest_bone. Convert desired pose matrix to local basis with parent pose/rest matrices.

## Observed results
- 21,506 vertices, 21,504 quads; vertex ordering unchanged; unordered face connectivity identical.
- 62 bone names and parent relationships identical.
- 125 shape blocks including Basis, all 124 named non-Basis keys present. All twelve corrective keys preserved.
- Four deform influences maximum, normalized weight maximum difference 0.
- Maximum world-space rest position error 7.5972677e-7 model units.
- Maximum shape delta error across all keys 7.5526988e-7, twelve new keys 7.2678016e-8.
- 20 actual corrected source evaluations and 20 actual reimport evaluations. Max posed vertex error 3.0320038e-6, max per-pose RMS 9.0785099e-7 model units.
- Imported rig and shape drivers: zero (removed deliberately on export copy).
- FBX size 1,945,436 bytes; SHA256 9432531b833ec24651ccfdddc74b1f1be9160db8ae6809b09952e0dab6fef03a.

No new render: numeric roundtrip comparison is sufficient for this limited objective; anatomy acceptance is unchanged. UVs, normals, winding, materials, nondeform attributes, FBX animation, independent driver mapping, Unity import/runtime and VRChat compatibility not evaluated. No adoption or original BLEND change. Next prioritize independent joint-angle extraction and morph coefficient mapping, and actual engine-side verification when available; do not mistake Blender FBX roundtrip for game-engine acceptance.

Private archive Geometry_Lab_GL_RIG08T_fbx_roundtrip_private.zip: 11 entries, CRC verified, 12,526,405 bytes, SHA256 926a3de02250f7723432faa262f3f7597b6d12958b6d0d11ae3a925f300b0b7d. Contains private FBX, scripts, logs, source and imported arrays, metrics, README and input manifest; original 07N and extracted 08S required for full reproduction. No private geometry, coordinates, FBX, images, BLEND or private links uploaded publicly.
