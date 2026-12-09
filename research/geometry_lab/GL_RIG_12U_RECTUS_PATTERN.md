# GL-RIG-12U — rectus pattern control
2026-12-08 JST. Continued 12T independently on four 12R integrated models. Native Blender 4.4.3 build 802179c51ccc. Prior archive SHA256 b8b382d555bc08077ad4237713a5e68bf2b26dcfe5bd4a91ffb78b6aa02c6d95 verified. Public aggregate only.

## Method
Inspect existing 25 drivers first: rectus, oblique, thigh and glute controls already couple composition; do not duplicate them. Reuse original three-pair and four-pair rectus keys; research-only object pattern property default 0, clamp to [0,1]. Replace original three-pair driver with muscle*(1-.8*fat)*(1-pattern), add driver to formerly manual four-pair key with muscle*(1-.8*fat)*pattern. Constant coefficient sum does not imply constant physical volume. Four-pair manual editing is replaced by driver in candidate. No new shape fields, no anatomy-calibrated dimensions. Other 24 driver expressions/paths, all 57 existing key blocks, topology, weights, bind endpoints preserved. Independent of 12S and 12T shape candidates.

## Results
Four skeletons x four compositions x three pattern values (0,.5,1) x three static commands =144 actual native states.
| Pose | Three | Blend | Four |
|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|
| Combined |274/149/21|274/149/21|274/149/21|
| Torso |0/0/0|0/0/0|0/0/0|
Counts are edge/area/nonshared-vertex BVH candidates, not exact intersections. 48 default arrays exactly reproduce prior 12T baseline states. All 96 matched candidate pair sets identical. All 32 nondefault static comparisons against original same-composition rest zero threshold warnings; edge ratio range .8958745–1.1114566. Independent reopening of four candidate BLENDs verifies driver gains, default property, original key coordinates, topology, dense weights, bone endpoints and unrelated drivers; 144/144 replay arrays exact. Six actual Workbench abdomen-only crops inspected: low-fat differences small, discrete blocks poorly differentiated, high-fat changes weaker, existing angular navel remains. Open crop boundaries intentional. Native, replay and render completed successfully.

## Decision
Retain optional candidate, default remains original, not production adoption. No new add-on version. Shape variety control works but visual quality remains insufficient to claim convincing three/four-pair anatomy. Avoid repetitive amplitude tuning. Next prioritize broader silhouette or consolidating validated regional controls, with visual acceptance separately from metric stability. No continuous motion, anatomical acceptance, exact collision or engine certification.

Private archive Geometry_Lab_GL_RIG12U_rectus_pattern_private.zip: 42 entries, CRC passed, 81995928 bytes, SHA256 33c1da30f88d8223172324c1f6c6ee3b9c57af469388b68d115654dc77649a91. Includes original source and four 12R/four candidate BLENDs, dependencies, 144 evaluated arrays, 48 reference arrays, scripts, metrics, six renders/montage, logs, README and hashes. Blender executable omitted; integration.py reused for definitions only. No private geometry published; library registration not independently confirmed.
