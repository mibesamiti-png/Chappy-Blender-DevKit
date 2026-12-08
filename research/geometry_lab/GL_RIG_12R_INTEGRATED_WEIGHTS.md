# GL-RIG-12R — integration of thumb web weights across generated proportions
2026-12-08 JST. Continue from 12Q with broader integration, not grasp optimization. Actual Blender 4.4.3 build 802179c51ccc. Verified prior archives 12Q da08a61c781dbcd75153218fbe7032c434d31fde12b4fcfcc7714365a5318e94 and 12O fe7e0145fbc72594e36fae9f6a666bfdab242a2897edfa106179ec6fac149475; source BLEND 11T 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6 and 12O weighted b7d64afe16d26ccc49ba14ed6a2756c4704510c1ffcf8f3316379d7d55e7a05e. Public aggregate only.

## Method
Reuse 12G seven skeletal and five morphology controls, four selected presets. Generate each from original 11T source; transfer only differing saved 12O vertex weights after proportion generation, verify group ordering and exact dense weight equality. 76 changed vertices, rejected tangent key excluded. Original generated key coordinates and bind endpoints exact before/after transfer. No new deformation algorithm or add-on release. Four presets x ten fixed synthetic poses x two variants =80 native evaluations. All 24 overlapping original arrays reproduce 12G exactly. Thumb command uses current bind directions and inherited fixed .12 model-unit palm bias (not fully scale-normalized anatomical motion).

## Results
Four-preset totals edge/area/BVH:
| Pose | Original | Integrated |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Combined |71/39/4|71/39/4|
| Step |36/21/4|36/21/4|
| Reach |42/18/0|42/18/0|
| Grip |64/4/0|64/4/0|
| Toe bend |28/0/0|28/0/0|
| Thumb |0/4/23|0/0/0|
| Thumb roll |2/2/3|2/0/0|
| Thumb out |8/0/0|0/0/0|
| Grip+thumb |64/8/425|64/4/402|
Individual thumb BVH counts 3/7/4/9 to zero. No new BVH pair identities across all 40 matched comparisons. Rest max coordinate difference 1.1920928955078125e-7 model units across all four presets. Independent reopen of four candidate BLENDs: exact dense weights, topology, 57 key blocks including Basis, 152 bones, 25 drivers by count; all 40 pose arrays exactly reproduced. Both native processes exit zero. No new renders, this is weight-only integration, not visual anatomy acceptance.

## Decision
Retain integrated candidate files for subsequent broader work. Do not claim general acceptance: compact knee and combined grip failures remain; BVH candidates not exact intersections, no continuous motion or engine verification. Do not automatically update the 12K add-on yet. Next prioritize broader anatomy or export acceptance rather than further thumb optimization.

Private archive Geometry_Lab_GL_RIG12R_integrated_weights_private.zip: 26 entries, CRC passed, 49166489 bytes, SHA256 5e27d0dff0132059f7a6f24c156f21f231e664a8222edf40a632fe036b4d6eb4. Includes two source BLENDs, four generated candidate BLENDs, 80 evaluated and 24 reference arrays, scripts, metrics, logs, README and hashes. Blender executable omitted. No private geometry published; library registration not independently confirmed.
