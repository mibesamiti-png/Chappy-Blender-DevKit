# GL-RIG-09D — axillary edge-flow localization and fixed-boundary pose-space feasibility

2026-12-06 JST. Anatomy-first, no engine integration. Reuse 09C actually evaluated original pose arrays, 08Z rest arrays, pinned Blender 4.4.3 build 802179c51ccc and CBDK rendering helper. Exact rest coordinate/connectivity agreement between input arrays checked. Original 07N source digest verified before and after. No new rig evaluations; 14 previously evaluated poses (7 each in raw/native) reused. No repeat of 08K edge flip or 08M support-loop addition.

## Diagnosis and experiment
At raw lowering85, all 30 severely compressed edges (ratio <.5) in the spatial right shoulder ROI have model X as dominant rest edge direction (mean absolute unit X component .9784). They form 15 disconnected two-edge chains, 45 distinct vertices, all valence four. This is a concentrated strip of axial compression, not evidence of extraordinary-valence poles as its cause. Grow four edge-adjacency rings from those vertices, hold outer 50 vertices fixed, allow 165 interior vertices to move. 362 incident quad edges and 396 incident triangulated faces used for local metrics. No topology changes.

Fixed-boundary as-rigid-as-possible (ARAP) feasibility trial in already posed coordinates: weighted local rotations from polar SVD of rest/posed edge covariance, global sparse Laplacian solve with mean endpoint rotation target and soft fidelity to input pose (diagonal penalty .25 times weighted graph degree); 25 iterations, inverse squared rest edge lengths with lower length clamp. Fixed boundary and all other vertices unchanged. Independent solve per pose, same patch selected from lowering85 only; not a transferable runtime correction or new rest mesh. No collision constraint. Neutral raw max motion ~1.83e-15 model units.

| Pose/mode | Patch min edge original/relaxed | Severe edges | Low-area patch triangles | Whole mesh BVH original/relaxed |
|---|---|---|---|---|
| raw down60 | .4807/.5382 | 5/0 | 0/0 | 0/0 |
| raw down85 | .2404/.3344 | 30/24 | 9/2 | 502/498 |
| raw forward60 | .3975/.4732 | 7/3 | 0/0 | 0/0 |
| raw down65 forward20 | .4165/.4843 | 18/8 | 0/0 | 0/0 |
| raw down75 forward45 | .4099/.4759 | 15/6 | 13/7 | 70/75 |
| native down85 | .6223/.6391 | 0/0 | 0/0 | 470/470 |

28 mesh configurations checked with actual Blender BVH (not new skinning evaluations). Pairs touching at least one triangle incident to the movable patch at raw down85: 63→59, native 38→38. At raw down75 forward45: 35→40. BVH excludes shared vertices; candidates not exact/continuous intersection certification. 12 actual cropped Blender renders reviewed (front/underside at raw down85, raw forward60, native down85, original/relaxed). EGL warnings present but rendering completed. Visual change small, axillary fold persists. Open crop boundaries are not mesh holes. No anatomy acceptance, no adoption, no modified BLEND, no rig/weights/rest edits. Next distinguish broader arm-to-torso contact pairs from local axial compression and design a larger coherent anatomical surface patch with explicit anterior/posterior axillary landmarks and pose-space clearance targets, rather than repeat localized relaxation or loop gain tuning. Existing topology feasibility not ruled out; no new topology tested.

Private archive Geometry_Lab_GL_RIG09D_axillary_patch_private.zip: 26 entries, CRC verified, 9665504 bytes, SHA256 eef572bf6c66838ec5c834c3550ccdd6939a58955e5ea15eb967f0e95e90c4e5. Includes scripts, private arrays, metrics, render log, comparison and topology plot, dependency digests; original 07N and 09C/08Z inputs separately required for reproduction. Public record contains aggregate evidence only, no private geometry, coordinates, images, BLEND or asset links.
