# GL-RIG-10K — equal-volume body comparison and upper-arm forms

2026-12-07 JST. Continued 10J at 8b39416fb41d7ce57673660aeda8cd4a6d162764. Reused actual 10J private arrays SHA256 5a278038be3d2db20b2ef0f2023ae311f73cea809256588305fd841fe8941c6c, ZIP SHA256 62345408aa39c6de6382c679a59c4d06f173758d5230728f55674cd05d445553 (CRC passed, unchanged). All 46 old arrays exactly preserved (41 fields and 5 base/mapping arrays). Existing Blender 4.4.3 build 802179c51ccc restored using child environment without inherited LD_*, MALLOC*, PYTHON* variables. No private geometry uploaded.

## Reference audit
MakeHuman pinned a8bc2d54ff0ac92e78ff71431b1023eda42bf482, body group only, sparse target rows validated for index, arity, finiteness and uniqueness. Actual connector blob IDs and squared source XYZ component shares:
| Target under armslegs/ | Blob | Nonzero body vertices | X/Y/Z % |
|---|---|---:|---|
| l-upperarm-fat-incr.target | a91c7e5fb4088ec533d3b6529f090b66c5c5f1fb |412|19.65/40.93/39.41|
| l-upperarm-muscle-incr.target | 6d60be62441dddd428523bf1c1f01bb78a237631 |209|23.09/26.24/50.67|
| l-upperarm-shoulder-muscle-incr.target | 8b7a68ae1755075505aae515a367e9ba57312653 |163|38.33/20.66/41.01|
Reference evidence of authored directional/support differences, not biological calibration. These data were analyzed via connector, not transferred to 10K arrays or independently hashed in local runtime.

## Implementation
Three new heuristic bilateral fields using approximate shoulder-to-elbow axis inferred from actual model, smooth longitudinal and radial gates, front/back angular masks for muscle and superior mask for shoulder cap. Support 658/510/244 vertices respectively; max displacement .063998/.086874/.071975 model units. No skeletal fit, specific muscle insertion geometry or physical tissue simulation. Keep all previous 18 driver expressions; append GL_Upperarm_Soft_Envelope=F, GL_Upperarm_Muscle_Form=M(1-.35F), GL_Shoulder_Cap_Form=M(1-.3F). Same three inputs and 21 drivers total, 44 keys + Basis. No extra exposed inputs. Legacy Upperarm_Taper remains independent/manual. No gain sweep.

## Equal-volume evidence
Fixed frame B=.5, pure soft (M=0) or athletic (F=0), compare old/new. Volume from absolute signed tetrahedron sum over fixed triangulated closed mesh. Target neutral-at-B=.5 plus .85 of the smallest positive endpoint increase across four paths; verify monotonicity on 21 samples each, solve with 40 bisections. This is geometric volume, not mass or body composition. All four volume ratios match target 1.0877565601939108 within 4.1e-14.
| Case | F | M | Min edge | Max edge | Min area |
|---|---:|---:|---:|---:|---:|
| Old soft |.790326|0|.927063|1.241855|.920503|
| Old athletic |0|.855719|.945834|1.357577|.944616|
| New soft |.672079|0|.894368|1.292631|.893821|
| New athletic |0|.707431|.944800|1.419424|.930302|
All warning counts 0. Pure endpoint ratios old soft/athletic 1.109106/1.101280; new 1.127449/1.121451. Fixed baseline-coordinate masks, per-region corresponding vertex RMS differences between matched soft/athletic pairs:
| Region | vertices | Old | New |
|---|---:|---:|---:|
| Upperarm |288|.000153031|.014858863|
| Shoulder |114|0|.023112530|
| Abdomen |211|.042384144|.036173229|
| Thigh |390|.015226275|.012554828|
Added shape difference in shoulder/arm at cost of smaller abdomen/thigh difference under matched total volume. RMS does not establish visually distinct or anatomically correct shape. No forced independent regional volume matching.

## Native evidence
27 grid states F/M/B in {0,.5,1} numeric evaluation: all zero edge (<.5/>2), area (<.25) and corresponding negative normal dot warnings, worst min edge .8142004395, min area .8154818140, max edge 1.7548574188. All 31 native states (27 grid + 4 matched) zero nonshared-vertex BVH overlap candidates. Native coords vs NumPy max error 4.7569013e-7; weights max error 2.3841858e-8. Exact topology, 13380 vertices/13378 quads. Old comparison temporarily mutes only 3 new drivers; neutral saved before renders with 21 active drivers. Independent Blender readback verified all 44 keys plus Basis, exact faces, all neutral, max key error 2.3836403e-7; 4 post-load states including interior and all-max, max coord error 4.2849943e-7. 12 actual full-body Workbench views (4 x front/side/back), successful render despite EGL_BAD_MATCH startup warning. Montage inspected: shoulder/arm distinction remains relatively subtle at full-body scale, muscular landmarks weak, earlier stylized abdomen and chest limitations remain. No anatomical acceptance, rig, pose, engine, exact collision or continuous control certification. Next prioritize actual shoulder/arm region visual/anatomical landmark evaluation or individual shape distribution at equal volume rather than simply increasing gains or adding sliders; retain unresolved chest/navel candidates.

Private archive Geometry_Lab_GL_RIG10K_equal_volume_arm_forms_private.zip, 27 entries, CRC passed, 7573258 bytes, SHA256 49c74060fa7bb12600b40cf4bfa2f0c5501d5cbd8a3d6afdb2b90f599591fbd8. Editable BLEND, complete arrays, 12 actual renders and montage, build/native/readback scripts, previous composition/renderer helpers, metrics/logs, README, internal SHA256SUMS. Sibling 10J arrays/BLEND required for regeneration. Public aggregate record only. Library registration not independently confirmed.
