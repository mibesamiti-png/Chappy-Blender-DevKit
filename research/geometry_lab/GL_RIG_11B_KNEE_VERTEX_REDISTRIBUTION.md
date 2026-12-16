# GL-RIG-11B — knee rest surface vertex redistribution
2026-12-07 JST. Continued 11A. Reused actual 10V connected elbow BLEND SHA256 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89, original 11A ZIP 290304aa3e404fe171d8ba6f5f553a13a8a6552ad0c16c11896a7a4f7b882a4b match previous records after evaluation. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
One fixed tangential umbrella Laplacian step (.5 gain), normal projection removed using area-weighted triangulated normals; bilateral posterior knee smoothstep gate axial .48/.25, radial .42/.18 and posterior .12. Project trial points onto original triangulated surface with Blender BVH nearest point, compute barycentric correspondence; interpolate all original shape key coordinates and normalized bone weights using same correspondence. 236 supported/moved vertices; unchanged connectivity (13380 vertices,13378 quads), not an edge-flow or remeshing experiment. No correction stacking or gain sweep. Max base displacement .00584245 model units, sampled old-to-new and new-to-old vertex-to-surface maximum .001154539 and 4.805516e-7 respectively; not continuous Hausdorff distance. Max weight change .00709014, maximum influence count 9. On fixed support incident edges/faces: edge length CV .30584493 to .29934085; P95 quad longest/shortest edge ratio 2.16126719 to 2.13248097; min edge .05803791 to .05964015. No anatomical acceptance.

## Native evaluation
Three body presets, six poses, two variants =36 actual native evaluations. Baseline 18/18 metric dictionaries equal 10Z. Same-body, same-variant rest-relative strain; BVH nonshared-vertex candidate pairs, not independent exact intersections. Three-body totals edge/area/BVH:
| Pose | LBS baseline | Redistributed |
|---|---|---|
|Rest|0/0/0|0/0/0|
|30|0/0/0|0/0/0|
|60|50/36/0|50/38/0|
|90|64/47/245|64/48/246|
|110|54/78/341|56/77/345|
|Combined90|70/53/247|70/54/248|
No meaningful posed improvement; retain as separate research candidate, do not adopt. Six actual Workbench renders (neutral rest, athletic90, neutral110 x two variants) inspected; silhouettes nearly indistinguishable, posterior overlap persists. Red denotes BVH candidate participants; open cropped edges intentional. Independent native reopen: exact topology, 53 keys including Basis, 152 bones, 21 valid drivers, neutral keys zero; weight error 2.9527802e-8, basis error 2.3836403e-7, athletic90 pose replay error zero. Independent comparison of all 53 saved key coordinate arrays to original/interpolated expected: max interpolation error 2.381229e-7 and exactly zero outside selected vertices. No continuous motion, new reference anatomy, Unity/VRChat or exact collision verification. Next avoid repeated local redistribution gains; consider genuinely different edge connectivity/section layout or broader body/rig integration. Current result cannot establish that topology redesign is ineffective.

Private archive Geometry_Lab_GL_RIG11B_knee_vertex_redistribution_private.zip: 23 entries, CRC passed, 10643863 bytes, SHA256 58d985c38249b83e7d638f564b51fb2f01b3f07f0bc34a4e1bb452b76dc3c28c. Editable neutral candidate BLEND, transfer correspondence/weights, 36 pose arrays, six renders and montage, scripts, metrics/logs, README and internal SHA256SUMS. Sibling inputs required for regeneration. Public aggregate record only; library registration not independently confirmed.
