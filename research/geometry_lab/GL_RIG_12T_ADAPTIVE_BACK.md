# GL-RIG-12T — composition-dependent posterior relief
2026-12-08 JST. Continued 12S, independently on four integrated 12R presets. Actual Blender 4.4.3 build 802179c51ccc. Previous 12S archive SHA256 bc667749c1cfd1cfd9a10466afaf99a337d52b176bb62f9a2266da3a3bed1e5d verified. Original 11T source SHA256 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Method
One optional relative shape key combining compact paired longitudinal posterior ridges and median depression, source-space field transported by existing 12G proportion mapper. 214 supported vertices. Anatomical inspiration https://www.ncbi.nlm.nih.gov/books/NBK537074/ and https://www.ncbi.nlm.nih.gov/books/NBK539746/ ; not calibrated muscle geometry. New simple Blender driver gain = enable*(.35+.65*muscle)*(1-fat)^2 with clamped inputs, research enable property default zero. Existing fat/muscle controls are not measured physiological percentages. Four skeletal presets x four composition settings (selected, low fat/low muscle, low fat/high muscle, high fat/high muscle) x two variants x three commands =96 actual native evaluations. Standardized gain .33615/.7047/.0348 respectively. Eight overlapping prior 12R selected rest/combined arrays exactly reproduced.

## Results
Sixteen composition/skeleton configurations summed per pose:
| Pose | Base edge/area/BVH | Adaptive |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Combined |274/149/21|274/149/21|
| Torso |0/0/0|0/0/0|
All 48 matched BVH pair identity sets exactly identical, no new or removed pairs. All 16 candidate static comparisons against matched original rest zero threshold warnings; edge ratio range .8914400–1.2340680. Six actual Workbench back-only crops inspected; low-fat high-muscle median groove clearly visible, somewhat uniform, high-fat difference very subtle. Open crop boundaries intentional. EGL_BAD_MATCH renderer startup messages, all processes exit zero. Independent reopening all four candidate BLENDs verifies original 57 key blocks, topology, dense weights, bind endpoints and 25 original driver expressions/paths exact; 58 total blocks including Basis, 26 drivers; 96/96 replay arrays exact and driver gains verified. 

## Decision
Retain disabled-by-default research option, not formal anatomy acceptance. Do not stack 12S or rejected prior shapes; no add-on release. Composition coupling provides useful new control, but formula is a heuristic, not physical tissue model. Next consider broader regional coupling or contour distribution and visual variation rather than gain sweeps. No exact collision, continuous motion or engine certification.

Private archive Geometry_Lab_GL_RIG12T_adaptive_back_private.zip: 41 entries, CRC passed, 72065147 bytes, SHA256 b8b382d555bc08077ad4237713a5e68bf2b26dcfe5bd4a91ffb78b6aa02c6d95. Includes original source, four 12R and four 12T BLENDs, dependencies, 96 evaluated arrays, reference arrays, scripts, six renders/montage, logs, README and hashes. Blender executable omitted. integration.py reused for definitions only, not standalone rerun of 12R. No private geometry published; library registration not independently confirmed.
