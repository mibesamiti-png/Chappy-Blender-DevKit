# GL-RIG-11M — shoulder grid patch reconstruction pilot
2026-12-07 JST. Continued 11L. Native Blender 4.4.3 build 802179c51ccc. Reused unlimited 11E BLEND SHA256 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89, weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6, 11K/11L stored poses dce258f0ab593475d69171b95f1083d2ea0b680117cee7f826c99b6d487e3f17. No private geometry published.

## Method
Select 5x5 quad grid around worst 11L edge, mirrored to opposite shoulder. Fixed outer boundary, harmonic interior parameterization with boundary corner shifts 0,+/-1,+/-2. Omit degenerate UV triangles from interior barycentric lookup. Preliminary mapped saved-pose proxy, choose +2 shift by best worst rest quality among nonzero shifts, not pose score. 50 patch faces, 38 face index rows changed, 32 interior vertices transferred, all 53 shape key block coordinates and original normalized weights interpolated by same correspondence. No new bones, vertices or faces. Initial native edge recalculation retained obsolete edges; fixed with explicit edge and loop index rebuild. No UV layers in source; texture/custom attribute transfer not validated.
32 actual native states: four body presets x four poses x two variants. All 16 baseline coordinate arrays exactly equal stored 11K/11L arrays. Same-variant rest-relative edge/area warnings; different topology means different elements, not directly comparable strain at every surface location.

## Results
Four-body totals edge/area/BVH:
| Pose | Base | Patch |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Reach |40/8/0|32/8/0|
| Coordinated60 |73/0/0|24/0/0|
| Coordinated95 |137/0/0|110/0/0|
Maximum edge ratio 4.671734018 to 2.960588163, 36.63% reduction. Zero new nonshared-vertex BVH candidates, not exact collision certification. Worst static patch quad quality (11L signed corner/length metric) .275275305 to .017370079, severe degradation despite positive corner criterion. Three other nonzero shifts had negative minimum proxy quality. No adoption. Six actual Workbench crops inspected: smooth-shaded visual differences subtle, shoulder/axilla contour still unresolved; crop edges intentional. Independent native reopen: 13380 vertices,13378 quads,26756 edges, all undirected incidence two and reciprocal directed edges, Euler two; all 53 key blocks, 152 bones, 21 valid drivers; transferred keys exact to float32 expected, outside-mask key error zero, weight error 2.612138e-8, athletic95 replay error zero. No continuous movement, anatomical acceptance, engine validation or independent exact crossing test.

## Decision
Retain as separate topology-transfer pilot. Do not optimize edge-stretch counts alone or adopt tiny/skewed rest quads. Next consider a larger genuinely different branching layout with explicit static surface quality constraints; avoid repeated corner-shift tuning. Existing unlimited research baseline remains intact.

Private archive Geometry_Lab_GL_RIG11M_shoulder_grid_patch_private.zip, 26 entries, CRC passed, 10944999 bytes, SHA256 5ea0f853518906fbf3a4f2128c0af4d0df900f9c8601322c8f0e6f7c69e69309. Editable BLEND, transfer/weights, 32 pose arrays, proxy/native metrics, scripts, six renders/montage, readback/logs, README and internal hashes. Sibling inputs required; hashes in inputs.json. Public aggregate record only; library registration not independently confirmed.
