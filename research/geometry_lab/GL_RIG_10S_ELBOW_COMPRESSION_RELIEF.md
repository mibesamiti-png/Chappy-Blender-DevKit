# GL-RIG-10S — local elbow compression relief
2026-12-07 JST. Continued 10R. Original private ZIP SHA256 64a065d740e3d116bb9d4775e244fc201e897a4cf40a73bc7409d8ffdf24d224 unchanged. Reused 10R candidate BLEND SHA256 8fbc3424c6c771d5f4ed2396f7826a84de3068fbb117c1e00c3c699fdac198f1, candidate weights 713bb0afcbeefc65b1e7ebd7fe3576247b91cc9f07ee543f64437fe40a28ba1d, actual 10O arrays and 10P bones. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Use 10R hinge and candidate weights; neutral at matched ~101.093-degree proxy angle as sole correction training pose. Local bilateral smooth gate around elbow bisector (axial outer .32, transition .18; radial outer .38, transition .14). 378 gate-supported vertices, 86 with actual displacement norm >1e-9. 60 Jacobi iterations projecting compressed quad edges toward minimum .70 of same-body rest length, weighted by gate and softly anchored to original pose. Fixed step .8 and anchor .985; no parameter sweep. No collision-pair objective or anatomy calibration. Maximum posed delta .01695329, pre-skin delta .01897194 model units. Invert actual weighted bone linear matrices to convert posed offsets to one manual relative shape key; neutral training pose native reconstruction max error 2.132312e-7. Script smoothstep activation from 60 to 101.093 degrees, clamped; no persistent angle driver. All prior 52 keys, 21 drivers, 152 bones, candidate weights and exact topology retained.

## Native evaluation
36 states = three body presets x six angles x candidate uncorrected/corrected. Same-body rest-relative strain screens as 10R; BVH nonshared-vertex candidate pairs, not exact or continuous collision certification. Correction not fitted to soft/athletic. At rest and 60 zero correction. 
| Angle | Before edge/area/BVH | After edge/area/BVH |
|---|---|---|
| rest |0/0/0|0/0/0|
| 60 |0/0/0|0/0/0|
| 75 |20/0/0|10/0/0|
| 90 |60/42/0|0/0/9|
| matched ~101.1 |62/68/162|0/3/160|
| 110 |74/58/212|0/9/224|
90 degree min edge before/after neutral .23844/.55755, soft .17765/.50609, athletic .19296/.52127. BVH after 90 =0/2/7. At matched angle after =40/58/62. At 110 after =74/74/76. Compression benefit generalizes to tested bodies but introduces candidate contact at 90 and increases at 110. Do not adopt or treat as natural geometry. Separate native reopen confirmed 53 keys plus Basis, all zero, exact faces, 152 bones, 21 valid drivers, max weight error 2.977549e-8 and key coordinate error 2.383640e-7. Six actual cropped Workbench views (athletic 90/matched, neutral 110, before/after). Render exit 0 despite EGL_BAD_MATCH startup warnings. Visual change subtle; inner fold contact remains and outer silhouette still rounded. Red denotes candidate participants, not confirmed intersections; crop ends intentional. No continuous motion, extension, forearm twist, shoulder interaction, top4, Unity/VRChat or anatomical acceptance.

## Decision
Keep candidate separate; do not replace 10R. Next distinguish opposing skin surfaces and contact separation from edge strain; examine joint center/axis and topology if both objectives cannot be met without unnatural shape. Avoid repeated unconstrained gain sweeps.

Private archive Geometry_Lab_GL_RIG10S_elbow_compression_relief_private.zip: 19 entries, CRC passed, 12690905 bytes, SHA256 58e001d5ed9cd3651a6fbbfcf3864b5c2419830b94cf67288f27ae2e35a6a8cf. Editable neutral BLEND, 36 pose arrays, correction arrays, scripts, metrics/logs, six images and montage, README with dependency hashes and internal SHA256SUMS. Requires sibling 10O/10P/10R inputs for regeneration. Public aggregate record only. Library registration not independently confirmed.
