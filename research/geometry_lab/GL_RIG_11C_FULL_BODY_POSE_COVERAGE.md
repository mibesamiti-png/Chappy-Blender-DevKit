# GL-RIG-11C — full-body pose coverage and hand-axis isolation
2026-12-07 JST. Continued 11B. Reused fixed 10R candidate BLEND SHA256 8fbc3424c6c771d5f4ed2396f7826a84de3068fbb117c1e00c3c699fdac198f1 and 10V connected BLEND 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610. 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89, weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6, 11B archive 58d985c38249b83e7d638f564b51fb2f01b3f07f0bc34a4e1bb452b76dc3c28c match earlier records. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Four body presets (neutral, soft, athletic, frame), two existing rigs, seven synthetic static poses =56 actual native evaluations. Reuse 10W elbow hinge and 10X knee angle proxy. Asymmetric reach, overhead, step, torso rotation, hand articulation, compound body commands and rest. These are additional bone rotation commands and not anatomically calibrated, matched end-effector or functional IK poses. Fixed rest-coordinate joint proximity labels for diagnostics; labels are not anatomy segmentation. Same-body rest-relative edge/area thresholds as 11B, full-body nonshared-vertex BVH candidate pairs, not exact or continuous intersection. Exact original topology, 52 non-Basis keys, 152 bones and 21 drivers on loading both rigs; no modifications saved. Elbow/knee endpoint gaps zero in all 56 states.

## Results
Four-body sums edge/area/BVH:
| Pose | Fixed | Connected |
|---|---|---|
|Rest|0/0/0|0/0/0|
|Reach|50/35/11|42/17/11|
|Overhead|155/9/11|155/9/11|
|Step|31/24/0|31/24/0|
|Torso|0/0/0|0/0/0|
|Hands|96/24/392|96/24/392|
|Compound|80/50/0|72/32/0|
Overhead connected max edge ratio 6.694237915; 147 of 155 edge warnings near left shoulder, 8 near right shoulder; 11 candidate pairs near right shoulder (also in reach). Left overhead rotation command not anatomical calibration; do not infer normal shoulder range acceptance. Compound connected reduces edge/area counts but no global adoption. Step warnings near left knee. 
Hand axis isolation: additional 16 native states (four bodies x wrist-only, original fixed global +Y target for each finger, two opposite normals of approximate palm plane formed by second/fifth finger base and wrist). Same finger rotation amounts 35/45/25 degrees for three phalanges of fingers 2–5; thumb unchanged, wrist command unchanged. Original hand result exactly reproduces stored native vertices (max discrepancy 0). Four-body sums:
| Mode | Edge/area/BVH |
|---|---|
|Wrist only|0/0/0|
|Original|96/24/392|
|Plane plus|72/0/0|
|Plane minus|16/0/0|
This strongly identifies command-axis dependency; not proof of faulty weights or validated anatomical hand. Visual inspection of 12 actual Workbench images (six full-body and six hand crops) shows plane-minus lower-warning pose has unnatural finger direction; do not select it from numeric scores. Plane plus also not calibrated. Red denotes BVH participants, hand crop open by design. EGL_BAD_MATCH startup messages but render exit 0. No new BLEND, no new weights/keys, no exact crossing test, continuous motion, Unity/VRChat or anatomical acceptance. Next prioritize anatomically meaningful pose/axis definitions and shoulder/clavicle coordinated motion, rather than repeat knee gains or optimize arbitrary commands. Retain all prior candidates separately.

Private archive Geometry_Lab_GL_RIG11C_full_body_pose_coverage_private.zip, 29 entries, CRC passed, 10337281 bytes, SHA256 4c82f21fe6e962c3fb4dd1cbeab71aab7e7854fb1a81ffc0cab5ffba579a793d. 72 native posed arrays, scripts, metrics, 12 renders/two montages, logs, dependency hashes and internal SHA256SUMS. Sibling dependencies needed for regeneration. Public aggregate record only; library registration not independently confirmed.
