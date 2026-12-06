# GL-RIG-09P — actual reference weights and simplified shoulder motion

2026-12-06 JST. Anatomy-first, engine integration deferred. Reused 09N actual CC0 shoulder crop, 09O comparator arrays and existing dedicated local Blender 4.4.3 build 802179c51ccc. Original adopted 07N and dependency digests verified before/after.

## Source evidence
MakeHuman pinned commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482:
- base.obj blob d26635e9326e3cca30778fd7b9c00062b03cce09
- default.mhskel blob b02cbecae00143856410d7561adf006d83bf9b3e: https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/rigs/default.mhskel
- default_weights.mhw blob 66185806afacf87749be8e5cf6dbf66496b2a6b0: https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/rigs/default_weights.mhw
Both rig and weight metadata CC0. Full files retrieved and parsed in GitHub connector; not copied locally. Same crop selection and sorted source vertex indices as 09N, checked coordinate/index sums. 13 contributing groups on 271 vertices. Original influence histogram 2:8, 3:33, 4:78, 5:57, 6:48, 7:26, 8:21. Raw per-vertex weight sum 0.998–1.002. Source hierarchy includes clavicle→shoulder01→upperarm01→upperarm02. Aggregate weights by motion role: upperarm01/02 and lowerarm01 into Arm, shoulder01 into Shoulder, clavicle into Clavicle, remaining groups into Fixed. Integer thousandth aggregates transferred locally, checked per-group sums and index-weighted checks, normalized. Not individual full weight transfer or full MakeHuman rig recreation.

## Actual evaluation
Same exact 271 vertices,234 quads and reference A50 bind in three variants. Heuristic 09O weights; source-derived aggregated weights with shoulder locked; same weights with shoulder rotating 20% of shortest arm orientation quaternion around source scapular pivot and compensated arm orientation. Clavicle fixed; simplified four-bone rig, linear armature, all edges/triangles in same crop ROI. Coupling is a new heuristic, not MakeHuman motion logic. 8 orientations x 3 = 24 actual Blender evaluations, matched target arm direction within 2e-6 and heuristic pose arrays reproduce 09O within 2e-6. Shoulder pivot changes for coupled trial. BVH excludes shared-vertex triangles, not exact/continuous collision certification.
| Pose | Min edge ratio heuristic/locked/coupled | Severe edges | Low-area triangles | BVH candidates |
|---|---|---|---|---|
| T | .35762/.67146/.72530 | 4/0/0 | 0/0/0 | 0/0/0 |
| down60 | .81397/.62457/.61629 | 0/0/0 | 0/0/0 | 0/0/0 |
| down75 | .58383/.22958/.14612 | 0/4/4 | 2/5/4 | 0/9/19 |
| down85 | .50562/.25313/.22435 | 0/4/3 | 4/4/4 | 0/31/29 |
| forward60 | .11653/.24776/.34988 | 19/9/7 | 9/6/0 | 28/0/0 |
| down65 forward20 | .56864/.58915/.58971 | 0/0/0 | 0/0/0 | 0/0/0 |

18 actual render views inspected with common bounds: substantial reduction in forward fold, deeper axillary pinching when lowering. Open crop boundaries intentional. No anatomy acceptance, full-body integration or engine test; no adoption. Next obtain source individual uncollapsed influences and actual bone split/rotation conventions plus an appropriate reference motion sample; test shoulder/clavicle chain with explicit target arm orientation and complete reference weighting before considering transfer to original. Avoid repeating arbitrary coupling gain sweeps. Preserve 07N and 09O.

Private archive Geometry_Lab_GL_RIG09P_reference_weights_private.zip: 33 entries, CRC verified, 3541353 bytes, SHA256 dcabaaf7d5122f28f901b4f3c8abde11087b72e04e9f41685da681d3811085bb. Includes editable comparison BLEND, aggregated reference weights, arrays, metrics, scripts, logs, renders, README and dependency hashes. 09N/09O inputs separately required. No full source rig/weight files stored locally or separate BLEND readback in this round. Public record aggregate only; no private mesh, coordinates, images, BLEND or private links.
