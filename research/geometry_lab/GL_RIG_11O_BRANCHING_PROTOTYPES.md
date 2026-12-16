# GL-RIG-11O — standalone torso-arm branching prototypes
2026-12-07 JST. Continued 11N. Verified prior private ZIP SHA256 f23354604c810e59d227b00bf7248066db0ddfaccc97337ffd0a9139280a2069. Native Blender 4.4.3 build 802179c51ccc. Independent synthetic geometry, no existing full-body edits, no private geometry published.

## Method
Construct an elliptical open-ended torso tube with a side opening; connect its 24-edge rim to an elliptical arm tube with four transition rings and four distal rings. Compare rectangular parameter-space rim versus rounded rim mapped to ellipse-like boundary, with smoothstep fade into neighboring torso rows. Same quad connectivity and ring-based smoothstep two-bone normalized weights. Horizontal synthetic rest arm, two-bone rig and one fixed pivot. No anatomically measured landmarks, full-body transfer, shape keys, or optimization sweep. Two variants x five native static poses (rest, 30/60/90 additional elevation, forward45) =10 states. Per variant 711 vertices, 668 quads, 1380 edges, 88 boundary edges (three intentionally open ends), Euler -1, no edge with incidence greater than two. These are not watertight body models.

## Results
| Pose | Rectangular edge/area/BVH | Rounded edge/area/BVH |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Raise30 |10/0/0|12/0/0|
| Raise60 |20/10/34|18/9/35|
| Raise90 |16/11/47|20/5/52|
| Forward45 |3/0/0|3/0/0|
Same-variant rest-relative edge ratio outside [.5,2], triangle area ratio below .25, nonshared-vertex BVH candidates. Static minimum signed quad corner/length quality .220684846 vs .195791394, both positive; 90-degree min quality negative for both, six vs two nonpositive quads. At 90 max edge ratio 2.701958 for both. Rounded opening reduces area warnings but increases overlap candidates at deep elevation. No exact collision or continuous motion certification. Six native Workbench renders inspected: rounded rim appears less angular at rest, both show pinched surface at high elevation. Open tube ends deliberate. Independent BLEND reopen verifies exact face arrays, arm weights and replayed rest/60/90 coordinates (max error zero for both). Render initially failed due to missing world in empty scene, corrected and reran successfully; EGL_BAD_MATCH startup warnings, exit zero.

## Decision
Standalone generation and validation scaffold only, no production adoption or full-body integration. Opening shape alone insufficient. Consider broader graded weight transition and a rest arm orientation closer to a human shoulder before attempting anatomy-specific reconstruction. Do not conflate synthetic tube results with improvement of actual body. No engine validation or library registration verified.

Private archive Geometry_Lab_GL_RIG11O_branching_prototypes_private.zip: 17 entries, CRC passed, 1899544 bytes, SHA256 c71d22c2b8f1821eb7e5bce52a88734f9d7e1bda76543d211a0466ab75a1cf75. Editable BLEND containing both rigs, native scripts, 10 pose arrays, metrics, six renders/montage, readback/logs, README and internal hashes. Public aggregate record only.
