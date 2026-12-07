# GL-RIG-11S — bidirectional thorax aspect and waist distribution
2026-12-07 JST. Continued 11R. Native Blender 4.4.3 build 802179c51ccc. Verified unlimited 11E source BLEND SHA256 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6 and bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89. Prior 11R ZIP ef87a3d3d6dc0f906e41b366f3a6e60d0771d8b840e13ea2d33744274bb169ec matches record. No private geometry published.

## Method
Reuse 11R central torso component and sections. Four manual keys default zero: wide and deep reciprocal lateral/depth scaling from same neutral reference (452 vertices each); anterior and lateral radial waist profiles (340 vertices each). Solve neutral polygon area balance separately for both signs at 36 sampled heights by bisection on lateral coefficient, then interpolate fields on mesh. Same neutral-derived fields applied across all body presets. Not biological adipose distribution, exact volume conservation, anatomical calibration or additive inverse of already deformed surface. Test alternatives separately; combinations and intermediate slider values not certified. No new weight, bone or connectivity edits.
44 sampled native horizontal sections per mode (four bodies x 11 heights). At selected thorax section wide width +9.46–9.50%, depth -8.38–8.54%; deep width -8.64–8.68%, depth +9.28–9.36%. Max absolute section area change across 44 comparisons .133353% and .139066%. Selected waist section front width -5.95–6.06%, depth +5.48–6.16%; lateral width +5.32–5.41%, depth -5.49–6.16%. Max absolute section area change .229860% and .185072%. Sampled area only, not tissue volume.

## Native results
Four body presets x four poses x five modes =80 actual native evaluations. 16/16 baseline metric dictionaries reproduce 11R. Four-body sums same-variant rest-relative edge/area/BVH:
| Pose | Base | Wide | Deep | Anterior | Lateral |
|---|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
| Torso twist |0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |63/32/0|63/32/0|63/32/0|63/32/0|63/32/0|
| Bend |1/0/0|0/0/0|0/0/0|1/0/0|1/0/0|
No new original-rest edge/area warnings. Nonshared-vertex BVH candidates, not exact collision certification. Ten native Workbench torso crops inspected: subtle but visible width/depth and waist silhouette differences; intentionally open crop ends. Independent native reopen confirms exact original topology, all 53 original key block coordinates and weights, 57 total blocks including Basis, 152 bones, 21 valid drivers, athletic lateral combined replay error zero. Numeric subprocesses emitted unrelated spreadsheet warmup tracebacks, exited 0. No production adoption, continuous motion, engine validation or anatomy acceptance.

## Decision
Retain independent controls; avoid repeated amplitude adjustments. Next evaluate composition-dependent morphology or integrated body-shape control semantics, preserving separate candidates and checking meaningful visual variation. Existing reference unchanged.

Private archive Geometry_Lab_GL_RIG11S_torso_distribution_private.zip: 34 entries, CRC passed, 18021743 bytes, SHA256 b1deaaf98679362d2db71c83bd2d13f31944f85568bad55ea66a36aa82cf7966. Editable BLEND, four fields, 80 pose arrays, section reports, coefficients, scripts, ten renders/montage, logs, README and internal hashes. Sibling inputs from 11R required for regeneration. Public aggregate record only; library registration not independently confirmed.
