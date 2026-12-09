# GL-RIG-12L — independent finger contour candidates
2026-12-08 JST. Continued 12K, geometry study independently from 11T. Actual Blender 4.4.3 build 802179c51ccc. Verified previous archive SHA256 2e00c0e5a7dcb0ca12b6e5d1517c1af2535d8f40795fb2cde74f35bc21e106d9 and 11T source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Method
Two independent manual relative shape keys default zero. Dorsal joint relief on bilateral digits 2–5 at PIP and DIP, using current bind joint axes, existing finger ownership gate, inferred palm direction opposite prior grip target, compact axial/angular envelope, amplitude 18% of median local radial distance. 756 supported vertices, max displacement .006868626 model units. Anatomical motivation https://pmc.ncbi.nlm.nih.gov/articles/PMC11558498/ and https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/hand-middle-phalanges/approach/dorsal-approach-to-pip-joint ; no measured anatomy or tendon simulation. Separate normal-only fairing, two fixed adjacency passes at factor .35 with ownership gate and original normals, 2284 supported vertices, max displacement .005273867. Thumb excluded. No gain sweep. Five bodies x four shape modes x four pose commands =80 native states. Fifteen baseline coordinates exactly match 12F. 

## Results
Five-body totals edge/area/BVH:
| Pose | Base | Relief | Fairing | Both |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Half grip |0/0/0|0/0/0|0/0/0|0/0/0|
| Grip |90/0/0|90/0/0|110/0/0|110/0/0|
| Reach |51/13/0|51/13/0|51/13/0|51/13/0|
All 15 static comparisons against same-body original rest zero edge/area threshold warnings, edge ratio range .767810–1.182634. Nonshared-vertex BVH candidates, not exact crossing certification. Eight native Workbench hand crops inspected; differences subtle, bent fingers remain angular; open crop boundaries intentional. EGL_BAD_MATCH startup messages, all three processes exit zero. Independent reload verifies all 57 source key blocks exactly retained, 59 total including Basis, exact original topology and weights, 152 bind bones and 25 original driver paths/expressions unchanged; 12 mixed-body pose replays exact.

## Decision
Keep relief as independent optional research candidate, not formal anatomy acceptance; fairing rejected for grip regression. No new add-on version, no stacking of previously rejected shapes. Next consider finger joint topology and pose-aware geometry or palm/thumb form, not repeat smoothing gains. Continuous motion, arbitrary finger rotations, anatomical acceptance and game-engine validation unverified.

Private archive Geometry_Lab_GL_RIG12L_finger_contours_private.zip: 27 entries, CRC passed, 15521599 bytes, SHA256 1f62c11632ba8ef8cd6649904f71d9e6f1239451a072c820d8fe40783b939de1. Editable BLEND, two fields, 80 native arrays, scripts, metrics, eight renders/montage, logs, README and hashes. Source dependencies omitted, exact digests in inputs.json. No private geometry published; library registration not independently confirmed.
