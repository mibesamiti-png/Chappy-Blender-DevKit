# GL-RIG-08J — exact linear-skinning edge decomposition and bounded weight optimization

2026-12-06 JST. Existing dedicated local Blender 4.4.3 build 802179c51ccc reused; original adopted 07N input SHA256 unchanged. No geometry, topology, rest bones, corrective or gait changes. Reuse 08I pose schedule, zero virtual pivot, raw linear (no volume preservation, downstream modifiers or driven shapes, no four-weight trim). Native/raw validation uses existing 08I original baseline.

## Exact decomposition and actual verification
For a normalized LBS edge a→b, let m=(a+b)/2, d=b-a, wbar=(wa+wb)/2, dw=wb-wa, with affine bone transforms A_i,t_i in mesh-local coordinates. The posed edge is exactly the sum of a transform-only term and a weight-difference term:
```python
def edge_terms(a,b,wa,wb,A,t,np):
    m=(a+b)/2
    d=b-a
    wbar=(wa+wb)/2
    dw=wb-wa
    return np.einsum('i,ijk,k->j',wbar,A,d), np.einsum('i,ijk,k->j',dw,A,m)+dw@t
```
Across ten actual raw Blender poses, maximum independent predicted vertex error 1.240e-6, edge residual 1.579e-6 model units. 243 severe edge-pose instances (edge ratio <.5 in moving-side ROI; not unique edges), all 243 transform-only ratios >=.5 and all 243 gradient projections oppose the transform-only direction. Right down85: 30 severe edges, mean actual ratio .382359, mean transform-only .869774, mean gradient magnitude .674976, mean signed projection -.621207. Vector magnitudes do not add; the transform-only result is an algebraic diagnostic, not a realizable independent mesh or proof that topology is irrelevant. ROI is a spatial heuristic.

## Bounded optimization pilot
Right side only, two existing largest influences per vertex, no new or removed positive influences; all other weights fixed. Two-ring neighborhood of 75 unique severe training edges. Fit vector corrections over five training poses (down75, down85, raise60, forward60, compound); target .65 neutral edge length along existing posed edge for severe edges, nonsevere preservation penalty .35, regularization .8, per-weight delta bounded by .15 and positivity. SciPy 1.17.0 bounded least squares. Four holdout poses (right down80, compound, left down80 and bilateral down75) excluded from fitting. 256 vertices changed; maximum individual delta .0675793, stored weight sum change <=2.981e-8, vertices with >4 influences at threshold 1e-8 remain 1744. Validate fresh Blender process, ten poses in each of native/raw modes (20 actual candidate evaluations). Original baseline native/raw metrics reused from 08I; raw baseline independently checked by decomposition.

| Condition | Raw minimum edge ratio original → optimized | Severe right edges original → optimized |
|---|---|---|
| Down75 training | .3369 → .4388 | 25 → 16 |
| Down85 training | .2404 → .4074 | 30 → 20 |
| Raise60 training | .3667 → .3886 | 37 → 35 |
| Forward60 training | .3975 → .4163 | 10 → 6 |
| Compound training | .4534 → .4816 | 12 → 7 |
| Right down80 holdout | .2886 → .4220 | 28 → 20 |
| Compound holdout | .3774 → .4568 | 23 → 14 |

Left remains unchanged control; bilateral global minimum remains limited by unmodified left. Native down85 minimum .6223→.6157 (slightly worse). All 20 BVH totals unchanged relative to 08I original, down85 native 470/raw 502 (shoulder-both 33/61). Eight new front/back renders using existing CBDK helper reviewed; visual improvement small, sharp axillary fold persists. No adoption or candidate BLEND saved. Preserve 07N. Next evaluate bilateral edge-flow redesign with silhouette and native quality protection, avoiding repeated scalar optimization without visual improvement. No exact/continuous collision certification, Unity import/runtime, or anatomy acceptance.

Private archive Geometry_Lab_GL_RIG08J_edge_decomposition_private.zip: 39 entries, CRC verified, 10496266 bytes, SHA256 937ab2b9022fcfd894f0d953616e1aff1101fcc4deb2934b502a23610391dc9e. Private scripts, weights, arrays, logs, metrics and renders; original 07N input required separately. No private geometry, coordinates, images, BLEND or links uploaded publicly.
