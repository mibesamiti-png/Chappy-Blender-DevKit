# GL-RIG-08P — hip compression/stretch/area objective comparison

2026-12-06 JST. Existing local dedicated Blender 4.4.3 build 802179c51ccc reused. 07N source SHA256 verified before/after. 07N adopted moderate pelvis/thigh weights; earlier excess pelvis transfer produced overlap and excess thigh transfer increased stretch. Reuse 08O actual evaluation and 08J LBS decomposition; no changes to geometry, bones, topology, or gait. Right-side only.

## Method
Nine poses: neutral, hip45/75/90/105, hip45+abduction30, holdouts hip65, hip85+abduction15+knee70, hip100+knee90. Three variants × nine × two modes = 54 actual Blender evaluations. Raw disables volume preservation, downstream modifiers and driven shapes; no four-influence trim. ROI right pelvis/thigh dominant edges, not calibrated anatomy; combined poses can include knee-edge effects. Ratios to each same-mode neutral. BVH nonshared-vertex triangle pairs are candidates, not exact/continuous intersection certification.

Original raw severe edge-pose instances (<.5) 300; all 300 transform-only ratio >=.5 and gradient projection negative. Across all three variants independent predicted vertices match actual Blender to <=1.007e-6 model units; edge decomposition residual <=1.086e-6. Reuse two-existing-dominant-weight bounded linear least squares (sum/positive support held). Same 344 vertices, 753 incident edges, 802 incident triangles for both candidates, two-ring support around union of 62 compressed and 74 overstretched training edges. Five training poses, three holdouts. Compression-only objective targets .65 neutral length for ratios <.5, preserves others at .35 weight; ridge .8. Balanced adds targets 1.6 for lengths >1.8 and first-order signed projected area target .4 neutral for areas <.25 (weight .7, others .12). Area linearization:
```python
def projected_area_derivative(u, z, du, dz, normal, np):
    return np.sum((np.cross(du,z)+np.cross(u,dz))*normal, axis=-1)
```
Bounds .15 and positivity; max individual delta .08979 compression, .15 balanced (bound reached). Stored deform sum change <=3.353e-8; positive support unchanged at 1e-8. No explicit collision term or nonlinear area guarantee.

## Results (original / compression / balanced)
| Mode/pose | Minimum edge ratio | Maximum edge ratio | Severe edge count | Low-area triangles (whole body) | Whole-body BVH |
|---|---|---|---|---|---|
| raw hip75 | .2582/.2447/.2577 | 2.3871/2.4685/1.8335 | 42/35/30 | 36/34/32 | 13/15/3 |
| raw hip90 | .1778/.1776/.1789 | 2.6505/2.7267/2.0404 | 50/36/44 | 55/39/35 | 46/67/58 |
| raw hip105 | .1037/.1477/.1571 | 2.9121/2.9460/2.2270 | 51/40/62 | 55/39/45 | 202/213/207 |
| raw hip65 holdout | .3379/.3379/.3462 | 2.2070/2.2780/1.7050 | 28/24/21 | 12/14/15 | 0/1/0 |
| raw hip85 combined holdout | .2828/.2996/.3098 | 2.4863/2.5107/1.9581 | 45/40/34 | 53/42/41 | 22/20/25 |
| raw hip100+knee90 holdout | .1236/.1643/.1736 | 2.8292/2.8776/2.1675 | 82/66/84 | 55/37/40 | 185/181/177 |
| native hip90 | .4403/.4381/.4454 | 1.7316/1.7392/1.6050 | 29/28/27 | 13/13/8 | 0/0/0 |
| native hip105 | .3574/.3534/.3577 | 1.8555/1.8644/1.7089 | 54/53/54 | 28/28/29 | 22/22/5 |

Twelve native Blender-rendered cropped comparisons (90/105, two modes, three variants) reviewed. Sharp anterior hip fold persists; differences modest. Balanced improves stretch and some native overlaps, but deep raw compression/overlaps still severe and 90/105 overlap counts increase. Neither candidate adopted; no modified BLEND saved. Preserve 07N. No anatomical ROM or Unity acceptance. Do not repeat weight-objective sweeps merely to optimize a statistic. Consider explicit rest-form/weight co-design or assess export-compatible corrective morphs as a distinct alternative (runtime/driver mapping not established); compare visual fidelity and complexity before pursuing. 

Private archive Geometry_Lab_GL_RIG08P_hip_balanced_private.zip: 49 entries, CRC verified, 11161666 bytes, SHA256 d65446f4f6b67aa35bb7c7d130ac5d9238e035f648bcdb93e4c783e1e2f28437. Private scripts, input digest, arrays, metrics, logs and renders. Original 07N required separately. Public record contains aggregate results and generic method only; no private geometry, coordinates, images, BLEND or links.
