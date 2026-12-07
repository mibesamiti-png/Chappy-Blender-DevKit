# GL-RIG-11H — independent bone excitation and influence budget
2026-12-07 JST. Continued 11G. Native Blender 4.4.3 build 802179c51ccc. Prior 11G ZIP SHA256 5463ec056e4925543e51c05a8f240837d87d942a0c8acbd8db8db7a113ec21c3 matches record. Full 11E source BLEND 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, previous weights NPZ c93f476f537719c6a7f4f46d7b3b8e70819d3099f35847c3d2a1714866ba5892, prior training NPZ b67a6e7f2202164d49f817466f2936135aaf6ab8a9cb6126115d11e6152a57ba. No private geometry published.

## Method
Append 24 independent commands (spine01–05, neck01–03 each rotated +20 degrees around three rest-world axes) to 19 prior training commands. Native LBS reconstruction maximum error 1.2598681e-6. Refit 1853 vertices with nonzero spine/neck influence and >4 original influences using existing regularized NNLS backward elimination; 117 fallbacks to 11G weights if combined training residual would worsen. Outside this mask preserve 11G exactly. Compare separate simple top8 normalized candidate across whole mesh (308 original vertices exceed eight). Independent training ROI RMS 11G .007237739442, refit4 .000799692156, top8 .000049332824. No gain sweep, no geometry/bind edits.

## Results
96 actual native evaluations: four body presets x six static poses x four variants. Fresh full 11E and 11G baselines. Two new compound trunk poses not used in training; other pose families reused from 11G. Four-body totals edge/area/BVH:
| Pose | Full | 11G | Refit4 | Top8 |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Torso |0/0/0|79/28/68|0/0/0|0/0/0|
| Combined |63/32/0|95/52/0|63/32/0|63/32/0|
| Step |31/24/0|31/24/0|31/24/0|31/24/0|
| New trunk bend |28/16/12|199/24/12|28/16/12|28/16/12|
| New trunk twist |0/0/0|101/16/13|0/0/0|0/0/0|
Totals full/refit4/top8 122/72/12; 11G 405/144/93. Same counts do not establish identical geometry. Evaluation RMS over target vertices and 20 nonrest states: 11G .009270296244, refit4 .001423830624, top8 .000063469698; whole mesh RMS .003449874255/.000529868355/.000023619793. Same-body rest-relative strain, nonshared-vertex BVH candidate counts, not exact intersection or continuous certification. Eight actual Workbench renders inspected: new twist 11G lateral fold absent visually in both candidates; crop edges intentionally open. Native independent reopen of both BLEND files verifies exact topology (13380 vertices,13378 quads), all 53 key blocks coordinate-identical, 152 bones, 21 valid drivers, max influence 4/8, weight error below 3e-8, athletic new twist replay error zero. Unrelated spreadsheet startup traceback in fitting process and EGL_BAD_MATCH in render, both exited 0.

## Decision
Promising recovery of torso regression, not global adoption. Retain full, refit4 and top8 independently. Eight is a research budget option, not universal game-engine requirement. Prior 11G outside-mask weights still present in refit4. No complete full-body regression, independent exact collision, continuous movement, anatomical calibration or Unity/VRChat validation. Next verify other movement families and consider region-specific requirements rather than continued fitting to same trunk tests.

Private archive Geometry_Lab_GL_RIG11H_independent_bone_weight_budget_private.zip, 35 entries, CRC passed, 34295499 bytes, SHA256 324974af63ce5c79b96bd969c0897acde502fd6b7ee9d4f03ee89c9a74eba69a. Two editable BLENDs, prior and independent training arrays, 96 posed arrays, scripts, metrics, eight renders and montage, logs, README and internal hashes. Sibling inputs required; dependency hashes in inputs.json. Public aggregate record only. Library registration not independently confirmed.
