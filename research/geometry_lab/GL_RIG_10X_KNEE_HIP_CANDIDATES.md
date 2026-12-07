# GL-RIG-10X — knee and hip deformation candidates
2026-12-07 JST. Continued 10W. Reused 10V connected elbow BLEND SHA256 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610, 10R candidate weights 713bb0afcbeefc65b1e7ebd7fe3576247b91cc9f07ee543f64437fe40a28ba1d, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P weights/bones. All six dependency hashes unchanged after evaluation; 10V ZIP SHA256 a6c7f95da45a6345d1cd5d199cffb2a80dd148b791f378774f8d19f79b7bbc41. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Three body presets neutral/soft/athletic; eight poses (rest, knee 30/60/90/110, hip additional 35, combined hip35/knee60 and hip35/knee90); three variants (original LBS, Blender preserve-volume DQ, candidate LBS), 72 actual native evaluations. Signed knee sagittal projection angle measured from hip-to-knee and knee-to-distal-lowerleg vectors, global X axis rotation, rest projected angle 7.716974 degrees; not anatomical calibration. Maximum knee-only target discrepancy .000205 degrees, measured knee endpoint gap zero in all states. Hip rotation is additional, not measured flexion, grounded squat or IK. One local candidate transfers weight only between upperleg02/lowerleg01 with their sum preserved, reusing 10R smoothstep bisector method; median radial width .234344573 model units from 63 samples per side, 174 moved vertices per side (348 total), max weight change .530149193, sum error 3.33e-16. No parameter sweep; 10R elbow weights and 10V connected elbow remain unchanged.

## Results
Three-body totals, same-body rest-relative edge (<.5 or >2) and triangle area (<.25) warnings, nonshared-vertex BVH overlap candidates:
| Pose | LBS edge/area/BVH | DQ | Candidate LBS |
|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|
| Knee30 |0/0/0|0/0/0|0/0/0|
| Knee60 |50/36/0|50/37/1|78/42/0|
| Knee90 |64/47/245|114/46/235|70/44/259|
| Knee110 |54/78/341|154/69/335|24/59/337|
| Hip35 |6/6/2|6/6/0|6/6/2|
| Combined60 |56/42/2|56/43/1|84/48/2|
| Combined90 |70/53/247|120/52/235|76/50/261|
Knee90 LBS pair counts neutral/soft/athletic 69/84/92, candidate 79/90/90. Knee110 candidate edge warnings decrease 55.6% and area 24.4%, but mid-flexion strain and 90-degree pair counts worsen. No adoption. Hip35 candidates localized to same-side left hip in soft and athletic LBS; DQ eliminates them in tested states, does not eliminate strain and worsens deep-knee edge warnings. Localization by nearest baseline hip/knee within .65 model units, not anatomical segmentation. BVH candidates not independent exact intersections or continuous collision certification.
Nine actual Workbench diagnostic crops (athletic knee90, neutral knee110, athletic hip35, three variants). Inspected montage: posterior knee fold remains pronounced, candidate changes shape but contact remains, DQ hip visible difference modest. Red indicates candidate triangle participants; jagged crop ends intentional. Native reopen of neutral LBS candidate confirmed exact 13380 vertices/13378 quad topology, 53 keys including Basis, 152 bones, 21 valid drivers, max weight error 2.977549e-8, key coord error 2.383641e-7, evaluated rest coord error 1.190912e-6. No new geometry/shape keys. No exact crossing verification, continuous motion, engine or anatomy acceptance. Next examine knee-specific joint/skin geometry and posterior fold clearance, rather than repeating elbow weight rule or optimizing solely BVH counts. Preserve original and candidate separately.

Private archive Geometry_Lab_GL_RIG10X_knee_hip_candidates_private.zip, 26 entries, CRC passed, 14435095 bytes, SHA256 a61868deaa86ab00ba8fa1ccbbe1805dab3ae4d1df844bb9df77c07db48ca26e. Editable candidate BLEND, 72 posed arrays, original/candidate weights, code, metrics, nine renders/montage, logs, README and internal SHA256SUMS. Sibling inputs required to regenerate. Public aggregate record only. Library registration not independently confirmed.
