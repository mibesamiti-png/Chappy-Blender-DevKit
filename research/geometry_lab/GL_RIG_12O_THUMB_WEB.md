# GL-RIG-12O — thumb web transition patch
2026-12-08 JST. Continued 12N independently from 11T. Actual Blender 4.4.3 build 802179c51ccc. Verified prior archive 144ab4244678f9e59e661185da16b211af6bd9e33266fc1fd0c6121d9ca14398 and bundled source 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Method
Prior full-base BVH candidate triangle vertices and reflected counterparts seed a bilateral local patch; two adjacency-ring expansions yield 76 interior and 48 fixed boundary vertices. Candidate A: inverse-edge-length Dirichlet harmonic position interpolation projected onto original vertex tangent plane, relative key default zero. Candidate B: same harmonic interpolation of normalized fractions of four thumb-related bone groups per side, preserving total of those groups and all other weights. Max displacement .03780103 model units, max individual weight delta .37508912; outside patch exact, calculated weight sum error <=4.45e-16. Not measured anatomical web segmentation or contact mechanics.
Five bodies x eight poses x four modes =160 final native states. 30 overlapping baseline arrays reproduce 12N exactly. Initial readback exposed restoration failure: newly introduced groups were not removed when switching to original weights. Fixed union of original and candidate group indices, reran all 160 states, independent replay and renders. Initial candidate outputs discarded. Count triplets unchanged after fix.

## Results
Five-body sums edge/area/BVH:
| Pose | Base | Geometry | Weights | Both |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Half base |0/0/0|0/0/0|0/0/0|0/0/0|
| Half +20 |0/0/0|0/0/0|0/0/0|0/0/0|
| Full base |0/5/15|0/0/5|0/0/0|0/0/0|
| Full +20 |0/0/5|0/5/5|0/0/0|0/0/0|
| Full -20 |0/10/115|0/10/60|0/5/5|0/5/0|
| Thumb out |10/0/0|20/0/0|0/0/0|0/0/0|
| Grip |90/0/0|90/0/0|90/0/0|90/0/0|
Rest comparison against original same-body rest: geometry and both each 40 edge warnings, minimum edge ratio .37348; weight-only zero warnings and ratio within .9999929–1.0000100. Geometry-only adds 70 BVH pair identities across sample states; weight-only and both add zero. BVH candidates are not exact intersections. Eight actual Workbench hand crops inspected, local appearance changes small, intentional open crop ends. Independent reopen of both BLENDs verifies all 57 original key blocks, topology, bind endpoints and 25 driver expressions/paths exact; 58 total blocks including Basis and optional rejected tangent key. Geometry file original dense weights exact, weighted file expected weight error <=2.69e-8. All 160 replay arrays exact.

## Decision
Prefer independent weight-only candidate with tangent key zero, reject tangent redistribution and combined geometry for static strain. Not production adoption; adverse -20 pose retains five candidates, grip warnings remain. Avoid further local gain sweeps. Consider broader hand functionality or integrated validation on new body proportions. No actual pinch contact, arbitrary rotation, continuous motion, anatomy acceptance or engine validation. No new add-on version.

Private archive Geometry_Lab_GL_RIG12O_thumb_web_private.zip: 38 entries, CRC passed, 37336732 bytes, SHA256 fe7e0145fbc72594e36fae9f6a666bfdab242a2897edfa106179ec6fac149475. Includes source and dependencies, two editable candidates, 160 final native arrays, prior comparison arrays, fields, metrics, scripts, eight renders/montage, logs and checksums. Blender executable omitted. No private geometry published; library registration not independently confirmed.
