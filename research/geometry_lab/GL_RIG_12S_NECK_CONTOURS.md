# GL-RIG-12S — lower neck and supraclavicular contours
2026-12-08 JST. Continued 12R with broader surface morphology, not hand optimization. Actual Blender 4.4.3 build 802179c51ccc. Previous research archive SHA256 5e27d0dff0132059f7a6f24c156f21f231e664a8222edf40a632fe036b4d6eb4 verified. Public aggregate only.

## Method
Two independent relative shape keys default zero: lower anterolateral neck ridge inspired by sternocleidomastoid (78 supported vertices), and shallow supraclavicular depression (64). Compact source-space envelopes, transported using existing 12G proportion mapper onto four 12R weighted presets; no new drivers, weight, topology or bone edits. Anatomical motivation https://www.ncbi.nlm.nih.gov/sites/books/NBK532881/ and https://www.ncbi.nlm.nih.gov/books/NBK537265/ . Not measured muscles, physical simulation or individual anatomy. Four presets x four modes x six fixed static commands =96 native evaluations. All 12 overlapping baseline arrays reproduce 12R exactly.

## Results
Four-preset sums edge/area/BVH identical for each mode:
| Pose | Count triplet |
|---|---|
| Rest |0/0/0|
| Combined |71/39/4|
| Reach |42/18/0|
| Head turn |0/0/40|
| Head tilt |0/0/0|
| Raise95 |136/0/0|
All 72 matched candidate pose BVH pair identity sets exactly equal to base. All 12 candidate rest comparisons against original rest zero threshold edge/area warnings, edge ratio range .7798985–1.2208094. New synthetic head-turn command rotates three neck bones 15 degrees each, not validated human movement. Existing head-turn candidates (8/8/12/12 per preset) map to source submandibular vicinity by source triangle vertex locations; exact intersection and cause unverified. Eight actual Workbench local crops inspected: subtle changes, open crop edges intentional. Independent reopening four candidate BLENDs verifies original 57 blocks, topology, dense weights, bind endpoints and 25 driver paths/expressions exact; 59 blocks including Basis, 96/96 replay arrays exact. Native, render and reopen processes completed.

## Decision
Keep independent optional candidates, no formal adoption or new add-on release. Avoid gain sweeps merely to magnify subtle contour. Next consider broader torso geometry or targeted diagnosis of submandibular issue, depending on visual priority. No continuous motion, anatomical acceptance, exact collision or engine certification.

Private archive Geometry_Lab_GL_RIG12S_neck_contours_private.zip: 42 entries, CRC passed, 71155804 bytes, SHA256 bc667749c1cfd1cfd9a10466afaf99a337d52b176bb62f9a2266da3a3bed1e5d. Includes original 11T source, four 12R and four 12S BLENDs, source numeric dependencies, scripts, 96 native arrays, 12 reference arrays, metrics, pair sets, eight renders and montage, logs, README and checksums. Blender executable omitted. Unused 12O source omitted; included integration.py is reused for helper definitions, not standalone rerun of 12R integration. No private geometry published; library registration not independently confirmed.
