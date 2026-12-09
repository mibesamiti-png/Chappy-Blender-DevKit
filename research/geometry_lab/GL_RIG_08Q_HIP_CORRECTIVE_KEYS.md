# GL-RIG-08Q — sparse angle-sampled corrective shape keys for hip LBS

2026-12-06 JST. Existing local dedicated Blender 4.4.3 build 802179c51ccc reused. Original adopted 07N source SHA256 matches 08P manifest after test. Reuse 08P pose/evaluation code and CBDK renderer. No base geometry, weights, topology or skeleton changes. No gait work.

## Existing asset audit
113 shape blocks including Basis, 112 shape drivers. Armature followed by four Corrective Smooth modifiers. Nine hip poses (neutral, flexion45/65/75/90/105, hip85+abduction15+knee70, hip100+knee90, hip45+abduction30) x native, linear+existing driven keys only, raw linear (no shape values) = 27 actual Blender evaluations. No existing non-Basis key active above 1e-6 on these poses in native; keys-only metrics equal raw across nine poses. Not a claim about other joint motions or all driver conditions.

## Corrective-key pilot
At three pure hip flexion anchors 45/75/105 degrees, use existing native deformation as target; solve per vertex in pre-skin space:
```python
def corrective_delta(weights, bone_linear, native, raw, np):
    A = np.einsum('vi,ijk->vjk', weights, bone_linear)
    return np.linalg.solve(A, (native-raw)[...,None])[...,0]
```
Min singular values .92388/.79335/.60876, max delta magnitudes .09155/.21878/.44017 model units; 1637/1683/1700 vertices above 1e-5 displacement. Threshold only numerical noise below 1e-5. Add three relative shape keys in memory; disable original driven shapes, preserve-volume and downstream modifiers. Explicit manual/scripted piecewise linear coefficients at angle knots 0/45/75/105; zero at neutral. Five held-out nonneutral poses, three anchor poses, neutral. Nine fresh actual Blender evaluations, total 36. No four-influence trimming. Anchor max vertex error vs native <=9.984e-6 model units; neutral max error 1.067e-6. Correction targets include the effects of native preserve-volume and all corrective modifiers, not isolated anatomy ground truth.

| Pose | Raw / corrective / native minimum ROI edge ratio | Raw / corrective / native BVH candidates | Whole-mesh RMS error vs native raw → corrective |
|---|---|---|---|
| hip65 holdout | .3379/.5623/.5704 | 0/0/0 | .010925→.000481 |
| hip75 anchor | .2582/.5143/.5143 | 13/0/0 | .013361→<.000001 |
| hip90 holdout | .1778/.4267/.4403 | 46/0/0 | .017296→.000829 |
| hip105 anchor | .1037/.3574/.3574 | 202/22/22 | .021452→<.000001 |
| hip85+abd15+knee70 holdout | .2828/.4586/.4830 | 22/0/0 | .018491→.010005 |
| hip100+knee90 holdout | .1236/.3051/.3840 | 185/0/0 | .024465→.014073 |
| hip45+abd30 holdout | .5121/.6488/.6363 | 0/0/0 | .008195→.004654 |

ROI heuristic, edge ratios to own mode neutral. BVH pairs exclude shared vertices; not exact/continuous collision proof. Nine cropped renders of three holdouts reviewed: hip90 contour approaches native; combined poses retain knee and some hip differences. At hip90 severe ROI edges raw 50, corrected 41, native 29; low-area triangles 55/9/13. RMS improvements 95.2% at hip90 and 42.5–45.9% for combined/abducted holdouts. Native target itself imperfect (hip105 22 BVH candidates). No adoption, no candidate BLEND saved. Three extra keys only in memory; private delta data retained. 07N unchanged. Next test independent knee corrective keys and joint composition with held-out combined motions; assess four-influence trim, bilateral behavior, shape count/storage and actual exporter/engine feasibility separately. No Unity/FBX/VRChat validation or runtime driver mapping; do not imply three keys alone are a production solution.

Private archive Geometry_Lab_GL_RIG08Q_hip_corrective_keys_private.zip: 27 entries, CRC verified, 10235178 bytes, SHA256 985863cb55d610372d7841a914a625616555fd3dd4b45005b673fb65e4cee93f. Includes private scripts, arrays, per-key deltas, logs, metrics, renders and input manifest. Original 07N input required separately. Public record contains aggregate data and generic algorithm only, no private geometry, coordinates, images, BLEND or asset links.
