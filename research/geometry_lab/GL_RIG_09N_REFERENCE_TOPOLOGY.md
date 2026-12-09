# GL-RIG-09N — actual reference shoulder topology comparison

2026-12-06 JST. Anatomy-first, engine integration deferred. Reuse 09M pinned MakeHuman CC0 base.obj (commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482, blob d26635e9326e3cca30778fd7b9c00062b03cce09), local dedicated Blender 4.4.3 build 802179c51ccc and 09M prototype arrays. Original 07N and dependency SHA256 verified. No original geometry or weight changes.

## Reference extraction and comparison
Connector fetched complete OBJ, separated body quads and selected one connected shoulder patch using face centroids in shoulder/elbow normalized coordinates (-.25<t<.4, radial distance <.55, lateral trunk cutoff). Local transfer of selected vertex coordinates at original 4-decimal precision and remapped quad indices via compact integer encoding; counts and aggregate integer sums matched remote output. Full OBJ not stored locally. Local portable full-OBJ extractor syntax checked only. Compare analogous spatial crop of 09M; translate shoulder marker to origin, scale by respective upper-arm length, retain native orientation (reference A50.35 versus prototype A35). Different sampled boundaries, density, pose and form; no matched topology or anatomical equivalence.

| Metric | MakeHuman crop | 09M crop |
|---|---:|---:|
| vertices | 271 | 172 |
| quads | 234 | 134 |
| components | 1 | 1 |
| edges with >2 incident faces | 0 | 0 |
| boundary edges | 74 | 76 |
| interior valence four / five | 194 / 3 | 94 / 2 |
| internal edges in 0–30 / 30–60 / 60–90 degrees to own arm axis | 119/97/215 | 68/70/92 |
| normalized edge-length p10 / p50 / p90 | .04695/.07254/.10029 | .04097/.07964/.16124 |

Visual review of six depth-sorted orthographic wireframe projections (front/back/underside oblique): reference flow curves gradually around axillary recess, whereas prototype's longer chest quads and abrupt loft transition produce a rectangular impression. These are descriptive observations, not causal proof. Edge length variation and angle bins are crop-specific; no claim one topology is universally superior. Open boundaries intentional, projection is approximate occlusion not Blender render.

Actual Blender generated a separate editable comparison scene containing both local meshes and joint-axis markers. mesh.validate made no changes for either; all faces quads. Separate Blender readback confirmed 271/234 and 172/134 vertex/face counts. No rig or new skinning evaluations in this stage. No adoption. Next use reference-informed curved quad flow with matched landmarks and explicit boundary compatibility in an independent reconstruction; test form before weighting. Avoid direct copying into adopted 07N until topology, shape-key and weight transfer implications are resolved.

Private archive Geometry_Lab_GL_RIG09N_reference_topology_private.zip: 15 entries, CRC verified, 736215 bytes, SHA256 541274ce393c2326869ff85da005a74a14c7dd4531a389503eb7d3034b3116c2. Includes local CC0 reference crop, prototype comparison arrays, editable BLEND, wireframe, scripts, logs, metrics, provenance and dependency digests. 09M arrays separately required for full comparison reproduction. Public record aggregate only, no private geometry, coordinates, images, BLEND or links.
