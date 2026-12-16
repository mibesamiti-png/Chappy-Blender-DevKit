# GL-RIG-08R — independent hip and knee corrective-key composition

2026-12-06 JST. Existing isolated local Blender 4.4.3 build 802179c51ccc reused. Original 07N SHA256 verified before/after; no change to rest geometry, weights, topology, skeleton or existing keys. Reuse 08Q three hip deltas (original vertex and normalized weight arrays exactly matched), inverse LBS method, pose/evaluation code and CBDK renderer. Generate three knee deltas at 45/90/120 degrees from native minus raw, inverse per-vertex blended linear transform. Minimum singular values .92409/.70805/.50199. Threshold delta magnitudes <1e-5 to zero. New keys in memory only. Piecewise linear angle coefficients independently set for hip and knee; both sets additive. Raw and corrective modes disable original driven keys, preserve-volume and downstream modifiers. None of 112 existing non-Basis keys active above 1e-6 in native for these 14 poses. No four-influence trim.

14 right-leg poses x 5 modes (native, raw, hip only, knee only, combined) = 70 actual Blender evaluations. Neutral, pure knee45/90/120 anchors, knee75/105 holdouts, five mixed hip+knee poses, hip45+abduction30, pure hip90, knee100+foot-10. Hip anchor deltas reused from 08Q, not fitted to mixed poses. Knee anchor max vertex error against native <=9.870e-6 model units. Hip ROI right pelvis/thigh dominant edges, knee ROI right thigh/shin dominant edges; overlap at thigh, not isolated anatomical joint measures. Edge and area ratios to each mode's neutral; BVH excludes shared vertex triangles, not exact or continuous collision certification.

| Pose | Knee ROI min raw / combined / native | Whole body BVH raw / combined / native | Low area triangles raw / combined / native | RMS error reduction vs native |
|---|---|---|---|---:|
| knee120 anchor | .09604/.32538/.32538 | 92/0/0 | 147/4/4 | 99.998% |
| knee105 holdout | .17422/.43297/.40666 | 0/0/0 | 56/0/0 | 93.66% |
| hip65+knee75 holdout | .39535/.56570/.57300 | 0/0/0 | 12/0/0 | 91.50% |
| hip85+abd15+knee70 holdout | .40700/.48973/.54559 | 22/0/0 | 53/2/1 | 81.45% |
| hip100+knee90 holdout | .30512/.47776/.48571 | 185/0/0 | 55/22/20 | 98.05% |
| hip90+knee105 holdout | .17422/.43297/.40667 | 46/0/0 | 111/9/12 | 94.33% |
| knee100+foot-10 holdout | .21601/.45958/.43349 | 0/0/0 | 33/0/0 | 93.93% |

Hip100+knee90 hip ROI min .12359→.386 (native .384); RMS raw .024465, hip-only .014073, knee-only .02005, combined .00047763. Hip90+knee105 combined hip ROI min .4267. Across 14 pose instances raw BVH sum 391, combined 0; not unique intersections or complete pose coverage. Pure hip105 (native 22 candidates in 08Q) not sampled here, so no claim of elimination there. Twelve actual cropped native renders of four poses reviewed: hip crease and knee pinching visibly reduced, but native reference itself has stylized/inexact contour. No anatomical correctness or game engine acceptance. No formal adoption, modified BLEND not saved; retain 07N. Next assess four-weight trimming with same six deltas and bilateral behavior, then export/runtime feasibility; do not assume Blender drivers transfer. User observed 08Q contour somewhat unnatural; keep anatomy quality separate from native approximation.

Private archive Geometry_Lab_GL_RIG08R_hip_knee_composition_private.zip: 29 entries, CRC verified, 16942585 bytes, SHA256 12a75df9a1534bf8e07fc73a1c03dc6ed51e5409eb30045f2e40633880b4e4a8. Includes private scripts, six deltas, evaluated arrays, metrics, logs, 12 renders and comparison. Reproduction requires original 07N and 08Q inputs. No private geometry, coordinates, images, BLEND or links uploaded publicly.
