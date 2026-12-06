# GL-RIG-09I — rounded opening and loft transition

2026-12-06 JST. Anatomy-first independent shoulder prototype, no engine work. Reused dedicated local Blender 4.4.3 and 09H generator, renderer, pose definitions and weights. Original 07N digest verified before and after; source full-body model not loaded or changed.

## Design and static checks
Map rectangular hole perimeter to superellipse (exponent 2.6) in torso azimuth/height domain, extend displacement harmonically over three adjacency rings with fixed outer and torso end boundaries. Recompute initial loft angles and accelerate round-off in first two loft rings; retain distal angular mapping. Same exact face connectivity and weight arrays as 09H (array equality verified), same bone construction. 582 vertices, 536 quads, 94 boundary edges, zero edges with >2 incident faces, Euler -1; three open ends intentional. 140 vertices changed at >1e-6, max displacement .14276873 model units. Local dihedral metric from quad normals summed from two oriented triangle normals, 380 adjacent pairs incident to changed faces: p95 46.1442→30.0204 degrees, max 69.7162→60.9547; minimum corresponding quad normal dot .82418. This is a smoothness proxy, not anatomical accuracy.

## Actual Blender evaluation
Six new pose evaluations, same ROI as 09H, original results reused. Linear armature only. BVH excludes shared-vertex triangles; not exact/continuous collision certification.
| Pose | Min edge ratio 09H / 09I | Severe edges | Low-area triangles | BVH candidates |
|---|---|---|---|---|
| neutral | 1/1 | 0/0 | 0/0 | 0/0 |
| down30 | .63226/.65905 | 0/0 | 0/0 | 0/0 |
| down60 | .33527/.37338 | 8/7 | 0/0 | 0/0 |
| down75 | .33787/.34892 | 10/13 | 0/0 | 55/59 |
| down85 | .36949/.38759 | 7/12 | 4/1 | 49/56 |
| forward60 | .23634/.25669 | 8/6 | 5/3 | 0/0 |

Nine actual new Blender render images inspected. Static abrupt ledge reduced, deep bent axilla still kinks. Paired montage reuses 09H renders (slightly different framing, resized), so not pixel-level comparison. Editable neutral BLEND saved. No anatomy acceptance or promotion, no full-body integration. Keep as comparison candidate, not an adopted model. Next distinguish anterior/posterior and inferior/superior weight transitions on independent prototype, with explicit anatomical landmarks and same geometry controls; prioritize visible shape, not scalar sweeps. 

Private archive Geometry_Lab_GL_RIG09I_rounded_opening_private.zip: 23 files, CRC verified, 4261752 bytes, SHA256 29ca0e9010013a06b3924b0cb9a82a58d69dd1bb2da3e698398177d3a2206593. Includes neutral editable BLEND, scripts, arrays, logs, metrics, renders, comparison and dependency hashes. Sibling 09H required for complete reproduction and paired montage. Public record aggregate only, no private geometry, coordinates, images, BLEND or links.
