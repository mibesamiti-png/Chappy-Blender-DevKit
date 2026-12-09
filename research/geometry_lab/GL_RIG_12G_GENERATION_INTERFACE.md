# GL-RIG-12G — common generation interface
2026-12-08 JST. Continued 12F from independent 11T source. Native Blender 4.4.3 build 802179c51ccc. Verified 12F archive SHA256 b626662615c23dd3c5f3bfe85a13a8c387b224af752eb7964729c608b15dad58, 11T source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Implementation
JSON interface with seven normalized skeletal inputs (leg span, shoulder width, hip width, arm ratio, leg ratio, hand size, foot size) and five existing morphology controls (fat, muscle, frame, thorax aspect, waist distribution). Reuse 12B proximal maps; solve target measurements from current native bind heads by finite-difference Newton least squares and line search with research coefficient bounds +/-2. Then apply 12F distal maps around transformed wrist/ankle landmarks, relative to the post-proximal dimensions. Preserve all 57 transformed absolute key blocks including Basis, topology, 152 bones, weights and 25 original driver expressions. Four isolated distal transforms match direct 12F-style map arrays exactly. No new shape or weight algorithm. CLI generates fresh BLEND from source, rejects existing output paths by design, no live skeletal UI. Five morphology values stored as object properties. Four malformed/range input examples rejected (missing control, skeletal >1, negative fat, NaN). Separate fifth example config generated successfully via actual CLI; not pose-evaluated. No production acceptance.

## Native results
Four presets (base, long/wide, compact, mixed) each with selected and neutral morphology x six commands =48 native states; 24 additional matched-morphology states on original skeleton =72 evaluation states. Six neutral base arrays exactly reproduce 12F. Selected morphology edge/area/BVH compared to matched original skeleton:
| Pose | Long original -> generated | Compact original -> generated | Mixed original -> generated |
|---|---|---|---|
| Rest |0/0/0 -> 0/0/0|0/0/0 -> 0/0/0|0/0/0 -> 0/0/0|
| Combined |19/10/0 -> 15/8/0|18/10/0 -> 21/12/4|19/10/0 -> 16/9/0|
| Step |10/6/0 -> 7/5/0|9/6/0 -> 11/7/4|10/5/0 -> 8/4/0|
| Reach |11/4/0 -> 10/3/0|11/4/0 -> 11/5/0|11/5/0 -> 10/5/0|
| Grip |18/0/0 -> 24/0/0|18/0/0 -> 12/4/0|18/0/0 -> 10/0/0|
| Toe bend |6/0/0 -> 4/0/0|6/0/0 -> 10/0/0|6/0/0 -> 8/0/0|
Compact neutral also one BVH candidate each in combined and step. Nonshared-vertex BVH candidates not exact intersections; no independent localization in this round. All original skeleton matched controls zero candidates. Native five target measurements maximum baseline-normalized residual .000008443%; distal size ratio residual <=.000004143 percentage points relative to post-proximal dimensions. Neutral height drift <=7.16e-7 model units. Independent reopen four preset BLENDs: exact transformed keys, topology and weights, 152 bones, 25 valid original drivers, selected morphology values retained, all 24 replay coordinates exact. Eight native Workbench renders inspected; visible broad morphology differences; material coverage diagnostic, not clothing geometry. Render EGL_BAD_MATCH startup warnings, all native/CLI/render/readback processes exit zero.

## Decision
Preserve common generator as research pilot. Compact regression, hand grip strain and small-foot toe bend remain; no blanket range certification. Next consider usable Blender panel or export contract after explicit quality gates; avoid more narrow knee gain sweeps. No continuous motion, deep flexion, arbitrary combinations, anatomy acceptance or engine validation. Independent 11T source retained; no 12E corrective or unaccepted 11U-W fields stacked.

Private ZIP Geometry_Lab_GL_RIG12G_generation_interface_private.zip: 41 entries, CRC passed, 48282876 bytes, SHA256 4de16140964b4e29b4cdc58f861f40327e22578ce66c2500a6cdd20bac7cf852. Includes source 11T BLEND and dependencies, four preset BLENDs, separate CLI example BLEND, JSON inputs, 72 evaluation arrays, scripts, metrics, eight renders/montage, logs, README and hashes. Blender executable not included. No private geometry published; library registration not independently confirmed.
