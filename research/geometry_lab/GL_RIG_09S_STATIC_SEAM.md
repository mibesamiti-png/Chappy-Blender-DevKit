# GL-RIG-09S — static shoulder splice with unequal boundary counts

2026-12-06 JST. Anatomy-first, engine integration deferred. Reused 09R native A50 evaluated original body and normalized reference, 09N reference axis, local Blender 4.4.3 build 802179c51ccc. Original adopted 07N SHA256 verified before/after. Source MakeHuman CC0 base.obj pinned commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482, blob d26635e9326e3cca30778fd7b9c00062b03cce09. No original mesh edits.

## Method
Expand original crop by 2/4/6 face-adjacency rings, remove the expanded patch from a static normalized duplicate of full evaluated body. Preserve exactly all 271 reference vertices and 234 reference quads and all retained original vertex positions. Determine directed boundary loops, align phase by normalized arc length matching, build new triangle zipper bands with dynamic programming minimizing triangle shape and length cost with arc correspondence bound. No direct reference deformation or added intermediate vertices. One shoulder only. Mixed triangle/quad topology. Three whole-body meshes saved, no rig, weights or shape keys migrated.

| Metric | band2 | band4 | band6 |
|---|---:|---:|---:|
| removed original quads | 1040 | 1329 | 1630 |
| torso outer loop vertices | 146 | 162 | 178 |
| arm outer loop vertices | 40 | 40 | 40 |
| total vertices | 20830 | 20549 | 20256 |
| total quads | 20698 | 20409 | 20108 |
| new triangles | 260 | 276 | 292 |
| triangle quality p10 (1 equilateral) | .27023 | .12411 | .07256 |
| band triangles quality below .2 | 2 | 80 | 159 |
| seam dihedral p95 degrees | 107.98 | 75.76 | 66.50 |
| seam dihedral max degrees | 176.80 | 159.41 | 179.30 |

All three: one connected component, zero boundary edges, zero edges with >2 incident faces, zero orientation conflicts, zero nonmanifold vertex links, Euler characteristic 2, Blender mesh.validate unchanged, zero nonshared-vertex BVH overlap candidates across full static mesh (baseline also zero). BVH is not exact/continuous collision certification. Separate Blender process readback verified exact face order and coordinates within 2.384e-7 normalized units. Twelve approximate depth-sorted wireframe projections inspected, not shaded Blender renders; first row original local patch, other rows cropped views of full splices. Visible abrupt seam, severe normal discontinuity, increasingly elongated triangles for wider bands. Narrow band2 useful as topology/triangle-quality baseline only; no acceptable smooth anatomical join or candidate adoption. Next design intermediate-ring quad-dominant transition with explicit tangency/dihedral guard and preserve reference core, not wider one-step zippers. No weight/shape-key transfer or deformation tests in this stage.

Private archive Geometry_Lab_GL_RIG09S_static_seam_private.zip: 16 entries, CRC verified, 5595152 bytes, SHA256 6ec87a913e5cc7bfa7c2998070cfb04404df77b38877aaaf836bc4d16fbd845a. Includes editable three-mesh BLEND, arrays, scripts, logs, metrics, comparison, README and dependency digests. Sibling 09R/09N inputs required for reproduction. Public record aggregate only, no private geometry, coordinates, images, BLEND or links.
