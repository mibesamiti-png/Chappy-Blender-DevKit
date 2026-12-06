# GL-RIG-10Q — joint localization and shape-dependent pivot pilot

2026-12-07 JST. Continued 10P. Reused actual 10O arrays SHA256 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P BLEND e6689e9d35d027e5e256543d3306db2d763b68df7bb219d0386baa1710de85b2, full weight NPZ 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6 and bones JSON 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89. Original 10O and 10P private ZIP hashes verified unchanged, CRC passed. No private geometry published. Container command interface failed; Python subprocess successfully ran isolated existing Blender 4.4.3 build 802179c51ccc.

## Method
Compare fixed skeleton and a local shape-dependent joint translation hypothesis, with same full normalized vertex weights, LBS, no new shape fields. Unique head/tail points 181, 64 nearest original body surface vertices per joint, weights exp(-2(d/d64)^2) normalized; translate each point by weighted average of corresponding shape displacement. Shared endpoints use same offsets. Recompute rest bone directions from moved endpoints; keep rotation axes in original rest world directions to isolate the test from arbitrary target axis changes. No calibrated anatomical center fit, roll planes, or optimized support weights. Body presets neutral F/M/B=0, soft .8/.1/.5, athletic .1/.8/.5, frame 0/0/1. Eight poses: rest, additional arm lowering 30, forward upper arm 40 + forearm 55, hip 35 + knee 55, and four isolated components of combined poses. 64 actual Blender depsgraph evaluations. Original rest upperarm-to-forearm proxy already has 46.90 degree directional change (head-to-elbow and elbow-to-lowerarm02 tail), not straight; do not treat additional command as total anatomical flexion. 
Classify edge/triangle centroids by nearest original shoulder/elbow/hip/knee within .45 model units, else other. This is proximity localization, not exact anatomical segmentation. BVH pair candidates exclude shared-vertex pairs, not exact or continuous collision certification. Same edge/area screens as 10P, relative to same-body rest. Independent matrix LBS max error 1.8822057477052567e-6.

## Results
| Body/pose | Fixed edge/area/BVH | Fitted edge/area/BVH |
|---|---|---|
| Neutral down |10/6/56|10/6/56|
| Neutral reach |22/14/67|22/14/67|
| Neutral squat |20/15/0|20/15/0|
| Soft down |6/7/92|6/7/96|
| Soft reach |24/10/77|24/10/76|
| Soft squat |24/15/0|26/14/7|
| Athletic down |6/6/74|6/7/79|
| Athletic reach |24/10/77|22/10/77|
| Athletic squat |24/13/6|26/12/10|
| Frame down |6/7/66|6/7/66|
| Frame reach |24/14/67|24/14/67|
| Frame squat |20/15/0|20/15/0|
| Totals (12 states per variant) |210/132/582|212/131/601|

Fixed reach candidates exclusively same-side elbow proximity pairs across all four bodies, elbow-only exactly reproduces counts 67/77/77/67. Shoulder forward only zero candidates, edge warnings 4/6/6/6. Knee-only fixed has 18/22/22/18 edge warnings and 0/0/6/0 candidates; hip-only fixed 2 edge warnings and 0 candidates for each body. Lowering has shoulder and other region pairs. Rest BVH zero. All 64 including isolated motions sum fixed 392/238/876 vs fitted 396/235/905; those sums include overlapping pose types, not unique elements. Soft shoulder/elbow/hip/knee left head shifts .004331/.004025/.036310/.008050; athletic .012794/.001840/.032236/.009447; frame .001779/0/.034305/0, symmetrical. Shape-dependent translation hypothesis does not improve overall and adds candidate overlaps in soft squat; do not adopt. 
Independent native reopening of saved neutral fixed skeleton research copy confirmed exact 13380 vertices/13378 quad faces, 52 keys plus Basis, 152 bones, 21 valid drivers, weights max error 2.977255e-8 and key coords 2.383640e-7. Fitted bind not stored as active rig or automatic control. Six actual Workbench diagnostic renders on athletic posed coordinates, left shoulder/elbow/knee cropped triangulated surface, fixed and fitted, red shows BVH candidate participants only; cut boundaries intentional. Montage inspected, elbow inner fold overlap and knee pinching persist; similar appearance between variants, not anatomy acceptance. EGL_BAD_MATCH startup warning, exit 0. No new shapes, no top4 change, no continuous motion, official pose, Unity/VRChat, or production rig validation. Next prioritize elbow hinge center/axis and weight support, distinguish existing rest bend and additional rotation, compare correction vs fixed baseline without arbitrary gains. Preserve earlier 07N and 10P.

Private archive Geometry_Lab_GL_RIG10Q_joint_localization_private.zip: 20 entries, CRC passed, 17061909 bytes, SHA256 496c38b19946b5aa967ef61c22dc85e3a2f4e51c280563f299dce7a0be2c7570. Neutral editable BLEND, 64 posed arrays, joint neighborhood data, numeric/native records, scripts, six diagnostics and montage, README and internal SHA256SUMS. Sibling 10O arrays and 10P BLEND/weights/bones required to regenerate. Public aggregate record only. Library registration not independently confirmed.
