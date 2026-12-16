# GL-RIG-12A — common proportion generation pilot
2026-12-08 JST. Continued 11Z, independent from 11T. Actual Blender 4.4.3 build 802179c51ccc. Verified previous 11Z ZIP b1f0685d9234c27e003a4013b6005c6d6644981fe56dc87e46e1ad7bebc34fc9 and 11T source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate record only.

## Method
Reuse axial, width and limb maps from 11X/Y/Z. Sum their displacements computed at common source coordinates, rather than sequentially applying maps. All ten isolated parameter signs reproduce original absolute key-coordinate transformations exactly. Sequential versus additive maximum neutral coordinate difference up to .0426891 model units. This eliminates processing order dependence by definition, not cross-coupling of realized anatomical proportions. Transform all 57 key blocks and 152 bind bones, preserve weights and 25 driver expressions, project roll, restore connections. Fixed base and three combined variants (long/wide, short/narrow, mixed). Five body presets x four poses x four variants =80 actual native states. All twenty base coordinate arrays reproduce 11Z exactly. No matched end-effector trajectories, anatomy measurement or live slider.

## Results
Five-body sums edge/area/BVH:
| Pose | Base | Long/wide | Short/narrow | Mixed |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|66/33/0|102/52/28|69/35/0|
| Step |41/29/0|29/23/0|51/32/28|31/24/0|
| Reach |51/13/0|47/10/0|55/24/0|48/11/0|
All new nonshared-vertex BVH candidates classified near left knee by original coordinate proximity. Not exact intersections. Fifteen candidate static comparisons to original body rest: zero edge/area warning counts, ratio range .711559–1.273680. Neutral height drift <=1.2e-7 model units. Bind error <=2.23e-7, neutral map error <=1.45e-6. Independent reopening of all three BLENDs confirms exact transformed shape blocks, topology and unchanged weights, 152 bones, 25 valid unchanged driver expressions, mixed-body combined replay error zero. Eight actual Workbench images inspected, clear broad proportion differences, opaque diagnostic material not clothing mesh. Render EGL startup warning, all processes exit zero.

## Decision
Retain independent common generator prototype; reject unrestricted short/narrow combination, no production adoption. Realized segment ratios are coupled (e.g. long/wide upperarm only +1.85% despite positive isolated parameter; thigh +16.04%). Next investigate explicit target-ratio constraints and joint-aware map composition rather than gain sweeps. No deep flexion, continuous motion, anatomical acceptance, FBX/engine validation.

Private ZIP Geometry_Lab_GL_RIG12A_integrated_proportions_private.zip: 29 entries, CRC passed, 30921566 bytes, SHA256 1f0aef21d684d93922e7c536a24c9499517bfb7d90e028006219606dd5210380. Three editable BLENDs, 80 native arrays, scripts, metrics, eight renders/montage, logs, README and internal hashes. Source dependencies not duplicated; exact hashes in inputs.json. No private geometry published; library registration not independently confirmed.
