# GL-RIG-10Y — knee anterior landmark and posterior recession pilot
2026-12-07 JST. Continued 10X. Reused 10V connected elbow BLEND 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610 and its original LBS weights, not rejected 10X knee redistribution. 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8. 10X ZIP SHA256 a61868deaa86ab00ba8fa1ccbbe1805dab3ae4d1df844bb9df77c07db48ca26e matches record. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Anatomical motivation: https://www.ncbi.nlm.nih.gov/books/NBK519534/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC7251040/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC6178997/ . Patellar tracking and modified hinge behavior motivate distinguishing anterior and posterior surfaces; no measured patella or tissue geometry imported. Use original knee proxy bisector and projected anterior direction, lateral cross product; radius .234344573 from 10X. Two fixed smoothstep-gated bilateral fields: anterior tapered wedge (60 vertices, max displacement .0469229162), posterior inward recession (218 vertices, max .0623209761). Front held at 1 in front/both variants; rear activated by smoothstep from 60 to 110 degrees in rear/both variants. No gain sweep or actual patellar bone/kinematics, no contact solver. No new weights. Existing 52 non-Basis keys and 21 drivers retained. 2 new manual keys; scripted pose-dependent activation only. Saved neutral with both zero.
Three body presets x six poses (rest, knee30/60/90/110, combined hip35+knee90) x four variants (LBS, front, rear, both) =72 actual native evaluations. All 18 baseline metric dictionaries exactly reproduce corresponding 10X LBS records. Same-variant same-body rest-relative strain, so front-only rest displacement is not included in pose strain; max neutral rest front displacement .04692291. Nonshared-vertex BVH overlap candidates, no independent crossing test.

## Results
Three-body totals edge/area/BVH:
| Pose | LBS | Front | Rear | Both |
|---|---|---|---|---|
|Rest|0/0/0|0/0/0|0/0/0|0/0/0|
|30|0/0/0|0/0/0|0/0/0|0/0/0|
|60|50/36/0|50/36/0|50/36/0|50/36/0|
|90|64/47/245|64/47/245|70/42/212|70/42/212|
|110|54/78/341|54/78/341|56/82/369|56/82/369|
|Combined90|70/53/247|70/53/247|76/48/214|76/48/214|
Front-only changes none of these counts; rear reduces 90-degree candidates 13.5% but increases 110-degree candidates 8.2%; no adoption. Nine actual Workbench side/oblique crops (neutral rest, athletic90, neutral110 x LBS/front/both), inspected montage; front appearance subtly changed, rounded knee and posterior fold remain, deep contact worse by candidate count. Red marks candidate participants only; open jagged crop ends intentional. Independent native reopen confirms exact 13380 vertices/13378 quads, 55 keys including Basis, 152 bones, 21 valid drivers, max weight error 2.977549e-8, key error 2.3836403e-7, rest error 1.1909114e-6. No new anatomical acceptance, continuous motion, exact collision, Unity/VRChat. Next investigate knee-specific moving joint center or opposing thigh/calf surface correspondence instead of more recession gain tuning. Preserve independent candidates.

Private archive Geometry_Lab_GL_RIG10Y_knee_surface_forms_private.zip, 25 entries, CRC passed, 13737819 bytes, SHA256 6dfa0ec6687528f59d2472e4b0b19ea9aa809687c32946de146930408b935334. Editable neutral BLEND, two fields, 72 pose arrays, scripts, metrics, logs, nine renders/montage, README and internal hashes. Sibling input files required for regeneration. Public aggregate record only. Library registration not independently confirmed.
