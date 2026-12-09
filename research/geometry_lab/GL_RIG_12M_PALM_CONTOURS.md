# GL-RIG-12M — independent thenar and hypothenar contours
2026-12-08 JST. Continued 12L, independently from 11T. Actual Blender 4.4.3 build 802179c51ccc. Verified prior archive SHA256 1f62c11632ba8ef8cd6649904f71d9e6f1239451a072c820d8fe40783b939de1 and source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. Public aggregate only.

## Method
Two independent relative shape keys default zero. Bilateral palm frame from current wrist and digit root landmarks, compact elliptical envelopes in normalized palm plane, proximal hand-group ownership and surface-normal gates. Thenar 104 supported vertices, hypothenar 86, peak displacements .02720527/.01736081 model units. Anatomical motivation https://www.ncbi.nlm.nih.gov/books/NBK580533/ ; https://www.ncbi.nlm.nih.gov/books/NBK546622/ ; https://www.ncbi.nlm.nih.gov/books/NBK537229/ . Not measured muscle geometry, physical simulation or anatomical acceptance. No new weights/bones/topology, no prior rejected shapes stacked. Five bodies x four modes x five static commands =100 actual native evaluations. Fifteen matching prior 12L baseline coordinates exact. New thumb-in/out commands are synthetic directional rotations, not validated anatomical opposition.

## Results
Five-body aggregate edge/area/BVH identical for every mode:
| Pose | Count triplet |
|---|---|
| Rest |0/0/0|
| Grip |90/0/0|
| Reach |51/13/0|
| Thumb in |0/5/15|
| Thumb out |10/0/0|
All 15 candidate original-rest comparisons zero edge/area threshold warnings, edge ratio range .947181–1.353110. Additional pair-identity audit of 20 thumb-in arrays finds three nonshared-vertex BVH pairs per body, exactly identical sets for all four modes (no added or removed pairs). Counts are candidates, not exact intersection certification. Eight actual Workbench palm crops inspected: modest local contour changes, thumb-in contact/overlap concern remains; crop boundaries intentionally open. Independent reopening verifies exact original 57 key blocks, 59 total including Basis, topology, original weights, 152 bind bones and 25 original driver paths/expressions; 20 mixed-body pose replay arrays exact. Native evaluation, render and readback exit zero.

## Decision
Preserve two independent optional shape candidates, no formal adoption. Existing grip and thumb-in deformation problems remain. No new add-on version; no continuous motion, validated opposition, anatomical acceptance or engine verification. Next consider actual thumb articulation and web geometry or broader hand topology quality rather than repeat contour amplitudes.

Private archive Geometry_Lab_GL_RIG12M_palm_contours_private.zip: 36 entries, CRC passed, 24073792 bytes, SHA256 72d1cfd8f2e21f46f49655e927db3b7b77bdd1b331fa6f5a7db43a1dbb5b87bb. Includes source BLEND and numeric inputs, editable candidate BLEND, two fields, 100 native arrays, scripts, metrics, pair audit, eight renders/montage, logs, README and hashes. Blender executable omitted. No private geometry published; library registration not independently confirmed.
