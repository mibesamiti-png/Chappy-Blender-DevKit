# GL-RIG-12C — proportion-dependent knee weight adaptation pilot
2026-12-08 JST. Continued 12B. Actual Blender 4.4.3 build 802179c51ccc. Prior 12B ZIP ba3ae44cc7f45fb0e0ab32215ce5f69971b73f3577e25057fed4ff1c4460e06c verified. 11T source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6; 12B short/narrow source 3fa21078bb71e5d357c4993af821031e478b27571b6702a51683dfe28f1a2929. Public aggregate only.

## Method
Four modes: standard LBS, short/narrow LBS, short/narrow with armature preserve-volume enabled globally (DQ diagnostic), short/narrow with localized bilateral knee weight redistribution. Three fixed Jacobi passes over mesh adjacency, blend gate based on distance to actual bind knee, redistribute relative fractions of four thigh/shin groups per side and preserve their combined weight. 492 changed vertices, max individual weight delta .09871447, max sum change 4.2841e-8, unchanged outside selected vertices. No shape key, bind or topology modifications, no gain sweep. Five body presets x eight static pose commands x four modes =160 native states. All 40 matching 12B standard and short/narrow coordinate arrays exactly reproduced. Knee command angles are existing sagittal pose commands, not matched end-effector trajectories.

## Results
Five-body aggregate edge/area/BVH:
| Pose | Standard | Short LBS | Short DQ | Short local redistribution |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|102/52/28|103/43/24|116/49/0|
| Step |41/29/0|51/32/28|59/37/24|65/29/0|
| Reach |51/13/0|55/24/0|49/9/0|55/24/0|
| Knee30 |0/0/0|0/0/0|0/0/0|0/0/0|
| Knee60 |41/29/0|51/32/28|59/37/24|65/29/0|
| Knee90 |59/47/227|57/48/242|92/72/237|61/52/206|
| Knee110 |50/54/313|47/50/343|111/50/321|39/52/311|
Nonshared-vertex BVH candidates, not exact crossing certification. Local weight adjustment alone removes 60-degree candidates while edge warnings increase; deep flexion remains problematic even in standard geometry. This establishes weight sensitivity, not sole cause of collision. Eight native Workbench knee crops inspected: DQ visibly increases knee volume, local redistribution modest appearance change; deliberately open crop ends. EGL_BAD_MATCH startup warnings, render exit zero. Independent native reopen confirms exact 57 shape blocks including Basis, 152 bind endpoints, topology and 25 original driver paths/expressions; mixed compound pose replay error zero. No formal adoption, continuous motion, anatomical or engine acceptance.

## Decision
Retain short/narrow baseline and separate localized candidate. Avoid repeated smoothing gain sweeps; investigate pose-dependent compression/contact or geometry-aware joint support, distinguish collision reduction from strain. Preserve target proportions. No unrestricted short/narrow approval.

Private ZIP Geometry_Lab_GL_RIG12C_knee_weight_adaptation_private.zip: 26 entries, CRC passed, 26629058 bytes, SHA256 bf7202e3dd639e6473175a4a95c3af5151e4d828c12a0dbcbd3017bcc77b303b. Editable candidate BLEND, 160 native arrays, scripts, metrics, eight renders/montage, logs, README and hashes. Source dependencies omitted, exact digests in inputs.json. No private geometry published; library registration not independently confirmed.
