# GL-RIG-09H — independent shoulder topology prototype

2026-12-06 JST. Anatomy-first; engine integration remains deferred. Reused dedicated local Blender 4.4.3, CBDK rendering helper, prior upper-body research scale and pose conventions. Original 07N digest verified before/after. Distinct from earlier fixed-connectivity warp, retiling and support-loop trials: generate a completely independent open torso/upper-arm shell without copying original vertices, faces, weights or shape keys.

## Prototype
Elliptical torso rings with a lateral rectangular opening; bridge its perimeter to eight new arm rings with progressive angular redistribution, directional contour and a recessed axillary center. All quads. Three intentional open ends (top/bottom torso and distal upper arm). Two-bone armature, heuristic progressive ring weights and fixed torso. 582 vertices, 536 quads, 94 boundary edges, zero edges incident to more than two faces, Euler characteristic -1. Blender mesh.validate reported no changes. Static minimum triangle double area .00649918 model units squared. Neutral editable BLEND saved separately; no original modification. Not a reference-fitted anatomical model.

## Actual Blender evaluation
Six poses with ordinary linear armature deformation, no downstream smoothing or corrective keys. Local transition ROI is defined by nontrivial arm weights, not comparable directly with earlier whole-body ROI. BVH pairs exclude triangles sharing vertices; candidates not exact/continuous intersection certification.
| Pose | Min edge ratio | Severe edges | Low-area triangles | BVH candidates |
|---|---:|---:|---:|---:|
| neutral | 1 | 0 | 0 | 0 |
| down30 | .63226 | 0 | 0 | 0 |
| down60 | .33527 | 8 | 0 | 0 |
| down75 | .33787 | 10 | 0 | 55 |
| down85 | .36949 | 7 | 4 | 49 |
| forward60 | .23634 | 8 | 5 | 0 |

Nine actual Blender render images inspected (neutral/down75/down85, front/back/oblique, common bounds). Visible shoulder cap and continuous topology, but abrupt rectangular-hole-to-loft transition causes sharp axillary ledge even in neutral; bent arm retains unnatural kink and contacts. Open torso/arm ends are intentional cutouts. No anatomical acceptance or adoption. Preserve 07N and do not transfer old corrective keys to this incompatible topology. Next design rounded opening/perimeter transition and independent anterior/posterior axillary landmarks, assess rest contours and surface continuity before tuning weights. No engine tests or integration; no claim of improvement over original based on differently defined metrics.

Private archive Geometry_Lab_GL_RIG09H_independent_shoulder_private.zip: 19 files, CRC verified, 2939636 bytes, SHA256 8293b9c3b602e1bf5fdf5d19bc839aaffa0a1e16aca9fccfaab75cc56a1e561a. Contains editable neutral prototype BLEND, generation/evaluation/render scripts, metrics, arrays, logs, images, README and source digest. Public record contains aggregate evidence and general method only; no private geometry, coordinates, images, BLEND or asset links.
