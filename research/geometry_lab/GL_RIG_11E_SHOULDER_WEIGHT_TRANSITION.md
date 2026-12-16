# GL-RIG-11E — shoulder weight transition candidate
2026-12-07 JST. Continued 11D. Reused 10V connected BLEND SHA256 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10R candidate weights 713bb0afcbeefc65b1e7ebd7fe3576247b91cc9f07ee543f64437fe40a28ba1d. 11D archive SHA256 3c17b3e2519a2cbc29857c6a9afa911b336b533052ec7792c2fcad51e4533495 matches record. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Three fixed Jacobi neighbor-average passes over original quad-edge graph, inverse edge-length weights, .5 step multiplied by bilateral smoothstep distance gate (outer radius .67, transition .30 from shoulder head). Average all 124 weight groups; 778 vertices changed, zero change outside support, max absolute weight change .114015828, normalization error 3.33e-16. No gain sweep or anatomy-specific muscle partition. Worst 11D edge endpoints' combined upperarm weights .712/.446 become .679811/.517506. Influence maximum grows 9 to 12 (2 vertices with 12 influences); 136 vertices with >9 influences. Not game-ready, no top-four trimming performed. Reuse 11D pose script exactly with only candidate weights substituted; 36 new native evaluations, compare stored 36 baseline measurements (not rerun). No topology/bone/shape edits.

## Results
Four-body totals edge/area/BVH:
| Additional angle | Mode | Original | Candidate |
|---|---|---|---|
|30|Arm|19/0/0|0/0/0|
|30|Clavicle|20/0/0|5/0/0|
|30|Coordinated|27/0/0|16/0/0|
|60|Arm|45/0/0|46/0/0|
|60|Clavicle|52/0/0|58/0/0|
|60|Coordinated|69/0/0|73/0/0|
|95|Arm|109/1/0|127/0/0|
|95|Clavicle|123/0/0|123/0/0|
|95|Coordinated|145/0/0|137/0/0|
95-degree maximum edge ratio original/candidate: arm 5.449051/3.605816, clavicle 6.449174/4.147625, coordinated 7.340697/4.671734 (36.36% reduction). Minimum edge ratios .301133/.360895, .392786/.471556, .535562/.563628. Peak stretch reduces, but warnings spread/increase in several cases. All candidate BVH counts zero; not exact or continuous collision certification. Six actual Workbench diagnostic renders inspected; red denotes triangles with any triangulated edge ratio outside [.5,2] relative to 11C connected rest (includes diagonals, not the quad-edge counts above). Visual change modest; shoulder/armpit still stretched. Cut edges intentional. Initial diagnostic script indentation error corrected and rerun exit 0, EGL_BAD_MATCH startup warnings. Independent native reopening: exact original topology, all 53 key blocks coordinate-identical, 152 bones, 21 valid drivers, weight max error 2.977549e-8, athletic95 coordinated replay error zero. No adoption, other pose regression, continuous motion, anatomy acceptance or engine verification.

## Decision
Preserve candidate separately. Next consider anatomy-aware weight group boundaries and influence budget rather than repeat smoothing passes; broaden pose testing if a candidate is adopted. No optimization solely for warning count.

Private archive Geometry_Lab_GL_RIG11E_shoulder_weight_transition_private.zip, 24 entries, CRC passed, 12055175 bytes, SHA256 42df747acf8deee928f3dce5ddef59945aa6c33aa2b5f1923d316482bff0da36. Editable neutral candidate BLEND, 36 pose arrays, weights, scripts, metrics, six renders and montage, logs, dependency hashes and internal SHA256SUMS. Sibling dependencies required to reproduce. Public aggregate record only; library registration not independently confirmed.
