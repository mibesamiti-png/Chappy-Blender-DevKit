# GL-RIG-10P — full-body reference rig pilot
2026-12-07 JST. Continued 10O. Reused actual 10O arrays/BLEND and previously recovered CC0 MakeHuman source archive (SHA256 60037f48afa9ab725c9c0cdc7f28bbfe7798227109fd6bc77996e943225a912c). 10O private ZIP SHA256 c6289bd227b06882689c13a2bd4cc1b80d1318d01d28fa1d7ee4ebeac3b64013 unchanged. No private geometry published. Container command interface failed; Python runtime could access existing assets and launch isolated Blender 4.4.3 build 802179c51ccc.

## Transfer
Recovered affine mapping from source positive-side coordinates to existing model using least squares on 6784 source correspondences; max component residual 3.553e-15. Mapped all 13380 vertices, mirrored bone labels for opposite side, average mirrored labels on 188 shared midline vertices. Raw positive source weight sums .954–1.063; all nonzero; normalize. Source joint head/tail centroids transformed with same affine mapping; retain weighted bones and ancestors, 152 bones, 124 contributing groups. Bone roll planes not imported; fixed skeleton for all body shapes; no reproduction of original MakeHuman runtime or IK. Existing 52 shape keys plus Basis and 21 drivers retained, exact 13378 quad topology. Full influence histogram 1:2210,2:4342,3:2833,4:1535,5:1149,6:664,7:296,8:337,9:14. Top4 stable order trim affects 2460 vertices; removed weight max .30, mean .00832337 across all vertices before renormalization. Stable tie break may introduce asymmetry. Both normalized to machine precision. Saved BLEND uses full weights, top4 stored separately. Linear blend skinning, preserve volume disabled.

## Native evidence
24 states: full/top4 x neutral (F/M/B=0), soft (.8,.1,.5), athletic (.1,.8,.5) x rest, additional arm lowering 30 degrees, forward upper-arm 40 and forearm 55 degrees, hip 35 and knee 55 degrees. Synthetic joint rotations toward target directions, not functional reach, grounded squat or official pose samples. Ratios relative to corresponding same-body rest. Counts edge ratio <.5 or >2 and triangle area <.25; no rest-normal comparison for rotations. BVH nonshared-vertex overlap candidates, not exact collision. Max coordinate error against independent matrix LBS 1.882206e-6. First run failed due to concurrent NPZ rewrite, corrected by eager load and no concurrent writes; final all 24 completed. 
| Body / pose | Full min edge | Top4 min edge | Full edge/area/BVH | Top4 edge/area/BVH |
|---|---:|---:|---|---|
| neutral rest |1|1|0/0/0|0/0/0|
| neutral down |.166853|.158503|10/6/56|10/6/54|
| neutral reach |.109188|.109188|22/14/67|30/15/67|
| neutral squat |.088700|.088700|20/15/0|28/15/0|
| soft rest |1|1|0/0/0|0/0/0|
| soft down |.221289|.188161|6/7/92|6/7/95|
| soft reach |.158367|.158367|24/10/77|32/11/77|
| soft squat |.125615|.125615|24/15/0|32/15/0|
| athletic rest |1|1|0/0/0|0/0/0|
| athletic down |.197334|.175643|6/6/74|6/6/77|
| athletic reach |.118998|.118998|24/10/77|30/13/77|
| athletic squat |.131175|.131175|24/13/6|32/13/6|
Totals full/top4: edge warnings 160/206, area 96/101, BVH 449/453 (sums across sampled poses, not unique elements). Maximum corresponding full/top4 vertex distance .0377511 model units. Rest no warnings by comparison to itself, BVH zero. No production acceptance. 
Independent native reopening: exact face indices, 152 bones, 52 keys plus Basis, 21 valid drivers, max key coordinate error 2.383641e-7, full weight max error 2.977255e-8, neutral evaluated coordinate error 1.190911e-6. Six actual Workbench oblique views (neutral/soft lowering, neutral/athletic forward, neutral/athletic squat), inspected montage. EGL_BAD_MATCH startup messages but exit 0. Shoulder pinching and arms crossing/close to chest visible in forward test, knees and hips compressed in unsupported squat. Do not interpret as natural motion. Next localize candidate triangle/edge pairs and audit bone joint pivots, axes and body-dependent fit before corrective weights; use prior 08/09 findings, not generic gain sweeps. No continuous motion, foot IK/contact, Unity/VRChat, full original runtime, or anatomical acceptance.

Private archive Geometry_Lab_GL_RIG10P_full_body_reference_rig_private.zip: 21 entries, CRC passed, 7065037 bytes, SHA256 3413a50139b17e03faa1cc5726c0b0c7a3a50b0e32e2ac70e1fb01bbace3f77c. Editable neutral BLEND, full/top4 weights, joint metadata, transfer/native/readback scripts, logs/metrics, 6 renders/montage, README/internal hashes. Sibling 10O arrays/BLEND and source archive required for regeneration. Public aggregate record only. Library registration not independently confirmed.
