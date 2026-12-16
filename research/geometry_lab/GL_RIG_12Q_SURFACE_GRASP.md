# GL-RIG-12Q — surface-aware grasp pilot
2026-12-08 JST. Continued 12P. Actual Blender 4.4.3 build 802179c51ccc. Prior archive SHA256 2dd564b2aef21000b62b4b3cee2f5d34491ea00d64aab13e6d919736f93ab6f0 verified. Original 11T and 12O weighted source BLEND hashes unchanged (5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6 and b7d64afe16d26ccc49ba14ed6a2756c4704510c1ffcf8f3316379d7d55e7a05e). Public aggregate only.

## Method
Keep nonthumb digits at 12P grip angles. Derive thumb distal pad proxy from ten bind vertices and target from eight posed middle-index-phalanx vertices on root-facing side, with small outward offset. Per-side five bounded angle variables, finite-difference least squares on pad center, opposing radial normal proxy, regularization and sampled nearest-triangle signed-distance penalty against partial digit surface. One hundred sampled thumb vertices per side. This is not robust inside/outside or exact surface contact, anatomical joint limit, or force model. Initial solver clipped step components independently and stopped after two iterations; revised uniform step scaling and line search produced lower residual but hit bounds, asymmetric solutions and worse BVH counts. No further gain sweeps. Two passes of 60 actual native states (five bodies x six poses x two weights); 60 final, 40 matching previous arrays exact.

## Results
Five-body totals edge/area/BVH:
| Pose | Original | 12O weighted |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Grip without thumb |90/0/0|90/0/0|
| Prior grip+thumb |90/5/555|90/0/540|
| Prior grip+roll |90/0/505|90/0/500|
| Proposed half |100/0/20|90/0/0|
| Proposed final |150/50/1255|145/10/835|
Initial solver final counts 1045/740; revised final worse. Neutral pad-to-offset-target error decreases from .148465 to .028499/.038002 model units, final normal dot .06082/.13339 (desired -1), not successful alignment. Half pose does not meet contact target; not a validated grasp or continuous collision-free path. Six actual Workbench crops inspected: half leaves thumb open, final overlaps index, intentionally open wrist crop. Independent source replay 60/60 arrays exact. Separate weighted neutral diagnostic BLEND six constant-interpolated frame snapshots, independent reopening 6/6 exact, defaults to partial pose. No geometry, weight or bind edits. No new add-on version. No exact intersection, anatomy acceptance or game-engine validation.

## Decision
Reject solver as production grasp. Stop thumb-specific optimization; actual opposed contact requires better surface representation and feasible coupled joint constraints, not lower proxy residual alone. Retain independent 12O weight evidence and partial pose diagnostic. Return to broader anatomical morphology or integration/export validation to avoid repeated local tuning.

Private archive Geometry_Lab_GL_RIG12Q_surface_grasp_private.zip: 40 entries, CRC passed, 29550164 bytes, SHA256 da08a61c781dbcd75153218fbe7032c434d31fde12b4fcfcc7714365a5318e94. Source BLENDs, editable diagnostic BLEND, 60 final arrays, 40 prior reference arrays, both solver records, metrics, scripts, renders, logs and hashes. Blender executable omitted. No private geometry published; library registration not independently confirmed.
