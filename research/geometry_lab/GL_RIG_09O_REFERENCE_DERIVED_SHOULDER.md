# GL-RIG-09O — reference-derived independent shoulder patch

2026-12-06 JST. User preferred MakeHuman upper row in 09N. Anatomy-first, engine integration deferred. Reused actual 09N reference crop and 09M comparison arrays, dedicated local Blender 4.4.3 build 802179c51ccc and CBDK renderer. Original 07N digest and dependency hashes verified before/after.

## Method
Use the actual CC0 MakeHuman patch from pinned base.obj commit a8bc2d54ff0ac92e78ff71431b1023eda42bf482, blob d26635e9326e3cca30778fd7b9c00062b03cce09: https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data/3dobjs/base.obj . Candidate is explicitly derived from reference topology, not a newly invented topology. In shoulder-centered upper-arm-length-normalized coordinates, blend the shortest rotation between source A50.35 axis and prototype A35 axis with smoothstep of source axial station. Preserve 40 torso-side vertices, move 231, max displacement .181253 normalized units. Rest edge ratios .82124–1.26701, triangle area ratios .81388–1.48806. Reference and derived patch retain exact 271 vertices/234 quads. Prototype crop 172/134. Boundary loops reference 50/24 vertices vs prototype 46/30; no direct stitch or full-body fit attempted. All three meshes validate without changes, zero nonmanifold (>2 incident faces) edges, zero rest BVH candidates.

Compare cropped 09M A35, unmodified reference A50, and derived A35 with same heuristic two-bone smoothstep linear weight law per axial coordinate; reference pair shares exact weights. These are neither original MakeHuman weights nor original 09M weights. Match absolute arm direction by minimum rotation from bind axis; does not establish identical axial twist. Nominal A50 command has zero forward angle whereas actual source axis has small out-of-plane component. Eight poses x three variants = 24 actual Blender evaluations. Ratios to each variant's own bind; differing topology, density, ROI and crop boundary. No direct whole-body comparison.

| Pose | Minimum edge ratio prototype/reference/derived | Severe edges | Low-area triangles | BVH candidates |
|---|---|---|---|---|
| T | .4880/.3576/.5133 | 3/4/0 | 0/0/0 | 0/0/0 |
| down60 | .6759/.8140/.5919 | 0/0/0 | 0/0/0 | 0/0/0 |
| down75 | .4695/.5838/.4459 | 2/0/3 | 0/2/4 | 0/0/0 |
| down85 | .3329/.5056/.3822 | 7/0/5 | 4/4/6 | 0/0/0 |
| forward60 | .3671/.1165/.0730 | 1/19/18 | 2/9/7 | 0/28/21 |
| down65 forward20 | .5872/.5686/.4535 | 0/0/1 | 0/0/0 | 0/0/0 |

BVH excludes triangles sharing vertices; not exact/continuous collision certification. 18 actual Blender renders (3 variants x 3 poses x 2 views), inspected montage: reference-derived candidate retains rounded shoulder and axillary recess relative to old loft but has severe forward fold. Open crop boundaries are intentional; no full-body contact conclusions. Separate Blender process readback verified all three meshes, two-bone rigs, normalized weights and coordinate agreement. No adoption or original modification. Next investigate actual reference rig/weight assets and multi-directional motion with reference geometry, before contemplating boundary integration. No repeated heuristic shape/weight sweeps, no Unity/VRChat test.

Private archive Geometry_Lab_GL_RIG09O_reference_derived_private.zip: 33 entries, CRC verified, 3225872 bytes, SHA256 b9dcfaeb80dd2cb74b33f510ba3ad808dd0eabb40894342ee495cd9012301ccb. Includes scripts, private editable comparison BLEND, evaluated arrays, metrics, logs, renders, montage, README and dependency digests. 09N/09M inputs separately required for reproduction. Public record aggregate only; no private coordinates, mesh, BLEND, images or links.
