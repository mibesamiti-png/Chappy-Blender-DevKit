# GL-RIG-09E — contact localization and lateral clearance feasibility

2026-12-06 JST. Anatomy-first; existing pinned local Blender 4.4.3 build 802179c51ccc reused. Original 07N and dependency digests verified. Reuse 20 actual original 09C pose arrays (10 settings x raw/native), 08Z rest and weights, 09D renderer. No new rig evaluations or modifications to rest geometry, weights, bones or source BLEND.

## Contact diagnosis
Blender BVH pairs exclude triangles sharing vertices; candidates are not exact/continuous collision certification. Classify each triangle by largest mean vertex deform weight. At raw down85, all 502 pairs involve right arm versus trunk/lower body: humerus 147 (chest 93, lumbar 42, pelvis 12), forearm 148 (pelvis), wrist/fingers 207 (pelvis/thigh). Native down85 470 = 115 upper arm, 148 forearm, 207 hand. Thus 355 distal pairs are not local axillary compression. Raw down75+forward45 70 pairs all chest/humerus. Whole-mesh overlap is not a shoulder-specific quality metric.

## Feasibility trial
Use torso-dominant triangle subset BVH and rays parallel to lateral X at each eligible posed upper-arm vertex. Estimate lateral clearance against outer envelope. Ignore .010001 sampling margin to reject shared-boundary near-zero hits; add .005 margin only for positive penetration proxy. Smooth support gate from rest axial location and existing humerus weight; constrain displacement to .12*gate. Projected graph diffusion of scalar outward displacement for 100 iterations, inverse squared rest edge weighting and .97 neighbor averaging with lower floor of capped ray requirement. This is a heuristic direction-specific pose-space diagnostic, not signed distance or general collision avoidance; ray occlusion and shared anatomy limit interpretation. No anatomical fold reconstruction or transferable runtime mapping. 17 of 20 poses unchanged, three altered. 40 mesh configurations evaluated with Blender BVH.

| Pose | All BVH original/trial | Upper arm pairs | Forearm pairs | Hand pairs | Min shoulder ROI edge ratio |
|---|---|---|---|---|---|
| raw down85 | 502/378 | 147/14 | 148/157 | 207/207 | .24037/.24037 |
| native down85 | 470/378 | 115/14 | 148/157 | 207/207 | .62225/.62225 |
| raw down75 forward45 | 70/0 | 70/0 | 0/0 | 0/0 | .40991/.40991 |

Raw down85 533 vertices moved, max .07864459 model units, 43 positive ray requirements (6 capped), low-area upper-arm patch triangles 3→2, patch min edge .40385→.39734. Native down85 533 moved, max .03955816. Raw compound 529 moved, max .04493340. Aggregate BVH across 20 pose instances 1042→756, not unique intersections. Twelve actual cropped render images inspected: subtle arm clearance improvement but sharp axillary fold remains; crop edges are open display boundaries. No anatomy acceptance or adoption. Next investigate arm-to-torso spacing using relaxed arm-down target and full-body silhouette, separately from local anterior/posterior axillary surface reconstruction; preserve distal spacing and avoid conflating overlap counts with shoulder shape. No repeat of scalar gain sweeps, Unity/VRChat deferred.

Private archive Geometry_Lab_GL_RIG09E_contact_clearance_private.zip: 31 entries, CRC verified, 16040686 bytes, SHA256 4377ea4d77c3209c197f825727a487a172eaaf0f4d9cbb2ed609acc51891a195. Includes scripts, source dependencies manifest, private arrays, contact pairs, metrics, logs, renders and montage. 07N/09C/08Z inputs required separately. Public record aggregate only, no private geometry, coordinates, images, BLEND or links.
