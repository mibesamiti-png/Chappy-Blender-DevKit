# GL-RIG-12D — local post-armature corrective smooth
2026-12-08 JST. Continued 12C. Actual Blender 4.4.3 build 802179c51ccc. Verified prior archive bf7202e3dd639e6473175a4a95c3af5151e4d828c12a0dbcbd3017bcc77b303b; short source 3fa21078bb71e5d357c4993af821031e478b27571b6702a51683dfe28f1a2929 and weighted source 322ad2c04f58632021b4480bfb0ebda0266a5ce5c723a309849fbdc9f384d9bb. Public aggregate only.

## Method
Factorial comparison of 12B short LBS and 12C local weight redistribution, each with and without native Corrective Smooth after armature. Bilateral distance-based smoothstep mask around actual neutral bind knees, 586 supported vertices, separate non-bone vertex group. Fixed factor .5, five iterations, length-weighted, ORCO reference, not only-smooth mode. No gain sweep, no physical contact or tissue simulation. Five body presets x eight static commands x four modes =160 actual evaluations; 80 unmodified baseline arrays reproduce 12C exactly.

## Results
Five-body sums edge/area/BVH:
| Pose | Short | Weighted | Corrective | Both |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |102/52/28|116/49/0|117/52/0|115/49/0|
| Step |51/32/28|65/29/0|66/32/0|64/29/0|
| Reach |55/24/0|55/24/0|55/24/0|55/24/0|
| Knee30 |0/0/0|0/0/0|0/0/0|0/0/0|
| Knee60 |51/32/28|65/29/0|66/32/0|64/29/0|
| Knee90 |57/48/242|61/52/206|44/35/225|53/41/213|
| Knee110 |47/50/343|39/52/311|28/28/327|28/33/311|
Same-mode rest-relative edge/area thresholds, nonshared-vertex BVH candidates not exact intersections. ORCO correction changes nonneutral rest shape slightly, max .00644014 model units (athletic), neutral/frame <1e-6; zero rest-relative warnings do not imply no rest drift. Eight actual Workbench knee crops inspected: contour differences subtle, posterior compression persists; crop ends deliberately open. Independent native reopening of both candidates verifies exact original topology, 57 key blocks including Basis, 152 bind bones, 25 driver paths/expressions and original vertex weights relative to each parent, mixed combined replay error zero. EGL_BAD_MATCH startup warnings, all native processes exit zero.

## Decision
Preserve two independent candidates; no formal adoption. Corrective modifier alone reduces deep-flexion strain but increases moderate-angle edge warnings; combination is not uniformly superior. Avoid modifier-gain sweeps. Next consider actual pose-dependent corrective shapes with explicit rest preservation and compression constraints, or close this knee sub-study if no meaningful visual improvement. No continuous motion, exact collision, anatomy acceptance or engine export validation; native modifier is not automatically portable to runtime skeletal deformation.

Private ZIP Geometry_Lab_GL_RIG12D_corrective_smooth_private.zip: 27 entries, CRC passed, 33817555 bytes, SHA256 a5c7547b79199e4aa1bbb8e63eee70bbcbc1de93ebd02cec2be48a435841faf4. Two editable BLENDs, 160 native arrays, scripts, metrics, eight renders/montage, logs, README and hashes. Sources omitted, exact dependencies in inputs.json. No private geometry published; library registration not independently confirmed.
