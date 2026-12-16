# GL-RIG-09J — directional shoulder weights on independent prototype

2026-12-06 JST. Anatomy-first; engine integration deferred. Reused existing local dedicated Blender 4.4.3, 09I editable prototype, exact connectivity and reference arrays, CBDK render helpers. Original 07N and 09I dependency digests verified before/after. No full-body mesh loaded or modified.

## Method
Keep 582 vertices, 536 quads, bone positions and surface unchanged. Compare original, directional, and spread. Directional advances upper-arm influence over superior cap, delays inferior floor, with smaller anterior term; w'=clamp(w+w*(1-w)*(.8*s+.2*f),0,1), s/f normalized superior/anterior components of radial vector. Spread applies 12 graph iterations to directional field with .55 original directional fidelity and .45 inverse-edge-length neighbor mean, on original transition vertices and two adjacent rings, keeping distal rigid arm fixed. Heuristic rather than anatomy-calibrated. Directional changes 120 vertices, max delta .20484, no new influence support; spread 183 vertices, max delta .18606, 63 new upper-arm support vertices at 1e-6 threshold. Two influences maximum, measured weight sum error <=2.981e-8. Editable neutral BLENDs saved for both variants.

## Actual results
27 fresh Blender evaluations, 9 poses x 3 variants; original six pose arrays reproduce 09I within 2e-6. Same fixed original 09I edge/triangle ROI for all variants; newly supported vertices outside ROI not included in edge/area counts. Linear armature only; BVH excludes shared-vertex triangles, not exact or continuous collision certification.
| Pose | Minimum edge ratio original/directional/spread | Severe edges | Low-area triangles | BVH candidates |
|---|---|---|---|---|
| down60 | .37338/.44723/.44135 | 7/3/3 | 0/2/2 | 0/0/0 |
| down75 | .34892/.50638/.52022 | 13/0/0 | 0/4/2 | 59/68/56 |
| down85 | .38759/.45966/.47062 | 12/1/1 | 1/4/4 | 56/62/54 |
| forward60 | .25669/.10804/.19186 | 6/7/6 | 3/9/7 | 0/0/0 |
| down45 forward35 | .44121/.41601/.42077 | 7/7/6 | 0/0/0 | 0/0/0 |
| down65 forward20 | .38347/.46010/.45523 | 8/3/3 | 0/3/3 | 2/10/0 |
| down75 forward45 | .45851/.44783/.44131 | 4/2/3 | 1/3/3 | 54/63/58 |

18 actual cropped Blender render images inspected using common camera bounds; shoulder kink persists and forward fold is still unnatural. Intentional open torso/arm ends, not new holes. Weight plots are vertex projections, not occlusion-corrected surface render. No anatomy acceptance or adoption. Preserve 09I as reference prototype and original 07N. The reduction in severe edges for lowering does not generalize to forward rotation, and low-area triangles worsen. Next avoid more scalar weight trials; investigate a rest-frame reorientation/relaxed A-pose independent prototype with identical intended posed directions and evaluate whether shorter deformation path helps, distinguishing rest shape and target pose. No full-body integration or Unity/VRChat test.

Private archive Geometry_Lab_GL_RIG09J_directional_weights_private.zip: 31 files, CRC verified, 5272816 bytes, SHA256 634fc3317e8ea9af88bcd6840f2960a9629baa49af83f15c510dcd6a19c53216. Includes two neutral editable BLENDs, trial/montage scripts, arrays, metrics, logs, renders, weight plots, README and dependency hashes. 09I source required for reproduction. Public record contains aggregate evidence only; no private geometry, coordinates, images, BLEND or links.
