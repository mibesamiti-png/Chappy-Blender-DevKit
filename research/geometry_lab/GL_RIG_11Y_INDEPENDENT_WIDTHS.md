# GL-RIG-11Y — independent shoulder and hip width
2026-12-07 JST. Continued 11X, independently from 11T. Native Blender 4.4.3 build 802179c51ccc. Verified prior 11X archive SHA256 dcb20c371b30b60aa80204aa91bd73a6cf28feb6ca0248d13c518c5a765a1916; source 11T BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6 and bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89. No private geometry published.

## Method
Independent compact lateral smoothstep maps, shoulder shift +/- .07 per side and hip shift +/- .05 per side. Transform every absolute shape key and bind head/tail, preserve old local Z roll reference by projection, restore source connections. No weight or topology changes, no stacking of 11X. Fixed candidate variants rather than live sliders. Measured upperarm root separation 1.4736532 to 1.6136532/1.3336532 (+/-9.50%), hip joint separation .9697532 to 1.0697532/.8697532 (+/-10.31%); opposite width and ankle separation unchanged. Upperarm length preserved within 5e-8; hip map changes thigh length slightly. Neutral height drift <=4.77e-7. These are joint proxies, not external anthropometric widths; lateral shoulder shift affects torso and arm positions, hip shift fades toward knee. No anatomy measurement or gain sweep. Five body presets x five variants x six static commands =150 native states, 100 main and 50 extra. Twenty standard base coordinates exactly reproduce 11X. Commands not matched end-effector trajectories; signed thorax/waist controls zero.

## Results
Five-body sums edge/area/BVH:
| Pose | Base | Wide shoulder | Narrow shoulder | Wide hip | Narrow hip |
|---|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|82/42/0|82/42/0|82/42/0|82/42/0|
| Step |41/29/0|41/29/0|41/29/0|41/29/0|41/29/0|
| Reach |51/13/0|51/13/0|51/13/0|51/13/0|51/13/0|
| Coordinated raise95 |170/0/0|180/0/0|168/0/0|170/0/0|170/0/0|
| Hip out30 |30/0/0|30/0/0|30/0/0|30/0/0|30/0/0|
Raise95 max edge ratio 4.671734/4.752329/4.591779/4.671729/4.671729. All 20 candidate original-rest comparisons have zero edge and area warnings, max ratio 1.1614653. All 150 nonshared-vertex BVH counts zero, not exact or continuous intersection certification. Connected endpoints zero gap; only two source bones marked connected. Independent reopen of four BLENDs confirms exact topology and 57 transformed key block coordinates including Basis, unchanged weights, 152 bones, 25 valid original drivers, mixed combined replay error zero. Bind error <=1.16e-7, neutral rest-map error <=1.44e-6. Ten actual Workbench full-body renders inspected, shoulder/hip width differences visible but modest, diagnostic material coverage not separate clothing. All native processes exit zero.

## Decision
Preserve four independent candidates and 11T source, no production adoption. Wide shoulder raises existing shoulder strain, hip width alters thigh orientation/length. Next prioritize independent limb segment proportions or common proportion generator architecture, not more width gain sweeps. Combined width/height changes, continuous values, anatomical acceptance, exact intersections, FBX and Unity/VRChat not verified.

Private archive Geometry_Lab_GL_RIG11Y_independent_widths_private.zip: 36 entries, CRC passed, 45540207 bytes, SHA256 6ec55076c325622fddc8f81cebcf877581f8428d6911c3cf495fb51839768284. Four editable BLENDs, 150 native arrays, scripts, metrics, ten renders/montage, logs, README and internal hashes. Sibling dependencies required for regeneration, exact digests in inputs.json. Public aggregate record only; library registration not independently confirmed.
