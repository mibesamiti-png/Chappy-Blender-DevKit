# GL-RIG-12P — fingertip proximity and combined grip
2026-12-08 JST. Continued 12O. Actual Blender 4.4.3 build 802179c51ccc. Verified prior archive fe7e0145fbc72594e36fae9f6a666bfdab242a2897edfa106179ec6fac149475. Source 11T BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6; unchanged 12O weighted BLEND b7d64afe16d26ccc49ba14ed6a2756c4704510c1ffcf8f3316379d7d55e7a05e, optional rejected tangent key zero. Public aggregate only.

## Method
Compare original and 12O weights without new deformation changes. Independent bilateral seven-angle finite-difference least-squares solves for thumb/index skeletal tip separation, using sum of median radial distances of distal bone-dominant vertices as heuristic target, bounded angles and regularization around initial command. Nine solver iterations per side, target .0582930594 and realized .0585099541 model units; not exact pad contact, human joint limits, force or object grasp. Distal sampled nearest-vertex distance at final pose .01311819 model units, not exact surface separation. Five bodies x seven synthetic static commands x two variants =70 actual native states. 30 previous base/weighted arrays exactly reproduce 12O. No new shape/weight/bind or add-on version.

## Results
Five-body sums edge/area/BVH:
| Pose | Original | 12O weight candidate |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Thumb |0/5/15|0/0/0|
| Grip |90/0/0|90/0/0|
| Grip + thumb |90/5/555|90/0/540|
| Grip + thumb roll |90/0/505|90/0/500|
| Pinch half |0/10/5|0/0/0|
| Pinch |20/15/115|20/5/10|
Pair identities: pinch final removes 110, retains five, adds five; net decrease 105. Grip+thumb retains all 540 digit1+digit2 pairs; rotation retains 500 such pairs, according to original source weight ownership of triangles, not anatomical segmentation. Weighted pinch residual classified five palm+palm and five digit1+palm. BVH candidates are not exact intersections. Six actual Workbench hand crops inspected: obvious overlap concern in combined grip, skeletal pinch proximity visually plausible but no verified pad contact; local weight differences subtle, deliberately open wrist crops. Independent reopening and replay of saved solver angles: all 70 vertex arrays exactly match, original key coordinates and bind endpoints preserved. Native, render, replay exit zero; renderer EGL_BAD_MATCH startup warnings.

## Decision
Retain 12O as an independent promising weight option, not formal adoption. Pinch has five new pair identities despite large net improvement. Do not repeat angle sweeps merely to reduce counts. Next consider collision-aware target and pad orientation for grasping or integration across body proportions; existing combined grip command unsuitable as a validated natural grasp. No continuous motion, exact intersection, anatomical acceptance or game-engine validation.

Private archive Geometry_Lab_GL_RIG12P_hand_coordination_private.zip: 32 entries, CRC passed, 22951333 bytes, SHA256 2dd564b2aef21000b62b4b3cee2f5d34491ea00d64aab13e6d919736f93ab6f0. Includes unchanged source and weighted BLENDs, dependencies, 30 prior reference arrays, 70 evaluated arrays, solver and replay scripts, metrics, pair audit, six renders/montage, logs, README and hashes. Blender executable omitted. No private geometry published; library registration not independently confirmed.
