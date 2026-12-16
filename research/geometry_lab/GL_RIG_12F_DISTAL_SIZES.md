# GL-RIG-12F — independent distal size pilot
2026-12-08 JST. Continued 12E, independently from 11T. Actual Blender 4.4.3 build 802179c51ccc. Previous 12E archive SHA256 cbdf11386941ea2cb72dab41e5df9cb477c585d757c25b7af96184fd54db93d1 verified. Source 11T BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Method
Independent bilateral hand isotropic scaling around actual bind wrist and foot horizontal scaling around actual bind ankle, with smooth proximal transition and spatial gates. Fixed +/-15% variants, not live controls. Transform all 57 absolute key blocks including Basis and 152 bind bones, preserve weights and 25 drivers, project previous roll reference and restore connections. Basis support 3406 hand and 2246 foot vertices. Left wrist-to-middle-finger tip distance, middle-finger middle phalanx length and ankle-to-big-toe tip horizontal distance scale by +/-15% within floating precision. Wrist and ankle heads unchanged; height drift <=4.77e-7 model units. Foot vertical coordinates intentionally unchanged; not full three-axis foot size. No anatomy measurement or contact solve. Five bodies x six static poses x five variants =150 actual native states. Grip uses palm-plane direction from existing 11C approach without thumb flexion; toe bend uses fixed foot and toe rotations, not ground contact. 20 baseline coordinate arrays reproduce 12A exactly.

## Results
Five-body sums edge/area/BVH:
| Pose | Base | Hand large | Hand small | Foot large | Foot small |
|---|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|82/42/0|82/42/0|82/42/0|82/42/0|
| Step |41/29/0|41/29/0|41/29/0|41/29/0|41/29/0|
| Reach |51/13/0|51/13/0|51/13/0|51/13/0|51/13/0|
| Grip |90/0/0|90/0/0|90/0/0|90/0/0|90/0/0|
| Toe bend |30/0/0|30/0/0|30/0/0|10/0/0|70/0/0|
All 20 same-body original-rest comparisons zero edge/area threshold warnings. Nonshared-vertex BVH candidates zero, not exact intersection certification. Maximum bind-map error 1.21e-7 and rest-map error 1.44e-6 model units. Independent native reopening of four BLENDs verifies exact transformed key blocks, topology, weights, 152 bones and 25 original valid driver expressions; 12 mixed-body pose replays exact. Twelve actual Workbench distal crops inspected, visible size differences, open crop boundaries intentional; finger bending remains angular. Native processes completed. No production adoption.

## Decision
Preserve independent candidates. Small-foot toe-bend regression, existing grip strain, and combined proportion controls remain unresolved. Next prioritize common generation interface or independent visual quality study of hands/feet, not repeated size sweeps. No continuous motion, arbitrary finger poses, ground contact, anatomy acceptance or engine export validation.

Private archive Geometry_Lab_GL_RIG12F_distal_sizes_private.zip: 34 entries, CRC passed, 43873634 bytes, SHA256 b626662615c23dd3c5f3bfe85a13a8c387b224af752eb7964729c608b15dad58. Four editable BLENDs, 150 native arrays, scripts, metrics, 12 renders/montage, logs, README and hashes. Source inputs omitted, exact dependencies in inputs.json. No private geometry published; library registration not independently confirmed.
