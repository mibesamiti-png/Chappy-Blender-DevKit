# GL-RIG-11N — variable-resolution shoulder patch proxy audit
2026-12-07 JST. Continued 11M. Verified previous archive SHA256 5ea0f853518906fbf3a4f2128c0af4d0df900f9c8601322c8f0e6f7c69e69309. Reused stored 16 original native Blender 4.4.3 pose states dce258f0ab593475d69171b95f1083d2ea0b680117cee7f826c99b6d487e3f17, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8. Unlimited 11E source BLEND hash verified 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9. No new native evaluation or private geometry publication.

## Method
Reuse 11M bilateral 5x5 patch and fixed 20-edge outer boundary. Four reduced rectangular layouts (4x6,3x7,2x8,1x9) with 20 cyclic alignments each, 80 cases including rotationally equivalent arrangements. Harmonic parameterization and barycentric transfer of saved rest/posed coordinates. One fixed increased-resolution candidate: inset original grid by half a grid spacing, add 20 quad ring faces per side and retain 25 interior faces; replace old interior vertices with 36 interpolated vertices per side. No ring gain sweep. Static gate: minimum signed corner/edge ratio >=.20 and >=.80 of original minimum in each body, maximum absolute patch triangulated area change <=2%. Compare local same-body rest-relative edge warnings for four bodies and four poses. Proxy mapping of posed coordinates is not equivalent to transfer of rest shape keys/weights and native LBS reevaluation.

## Results
80 reduced candidates, 16 positive minimum quality, zero static pass; added ring also fails. Best reduced by relative static quality is 1x9 shift2 (equivalent shift12). 
| Metric | Original | Reduced example | Ring |
|---|---|---|---|
| Designed total vertices |13380|13348|13420|
| Designed total quads |13378|13346|13418|
| Local max edge ratio |4.671734018|3.578745588|4.724501909|
| Local minimum quad quality |.275275305|.053767825|.114297121|
| Local edge warnings |170|101|257|
Worst relative static quality reduced .171810022, ring .388347910; max absolute patch area change .030056481 and .003243568 respectively. Distinct topology and edge counts mean warning counts are not equivalent surface samples. For both representative reconstructed full topology arrays, active vertex/quad/edge counts 13348/13346/26692 and 13420/13418/26836, respectively; all undirected edge incidences two, reciprocal directed edges, Euler two. Not proof of valid embedding or collision-free surface. Projection diagram from stored athletic rest/raise95 coordinates and proxy transfer inspected: reduction produces severely elongated faces; ring introduces irregular narrow outer faces. Not Blender render. Unrelated spreadsheet startup traceback in numeric subprocesses, exit zero. Initial plot lookup error corrected.

## Decision
No adoption or new BLEND; no transfer of actual keys or weights performed. Fixed outer boundary and simple rectangular layout are limitations; do not claim variable-resolution retopology generally ineffective. Stop repeated local grid parameter exploration. Next consider broader torso-arm branching boundary redesign or another high-value body region. No new native collision test, continuous movement, anatomical or engine validation. Existing unlimited source unchanged.

Private archive Geometry_Lab_GL_RIG11N_variable_resolution_patch_private.zip: 12 entries, CRC passed, 234811 bytes, SHA256 f23354604c810e59d227b00bf7248066db0ddfaccc97337ffd0a9139280a2069. All candidate metrics, two representative mappings, topology counts, scripts, comparison plot, README and hashes. Sibling 11M inputs required. Public aggregate record only; library registration not independently confirmed.
