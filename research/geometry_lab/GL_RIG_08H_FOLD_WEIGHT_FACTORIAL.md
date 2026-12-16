# GL-RIG-08H — front/back contour and local weight factorial comparison

2026-12-06 JST. Actual local Blender 4.4.3 build 802179c51ccc, same dedicated runtime and original 07N input (SHA unchanged). Reuse 08G graph18 and CBDK renderer. Five variants × native/raw linear × ten poses = 100 evaluations, including eight earlier poses, left down80 and bilateral down75. Raw linear disables volume preservation, corrective modifiers and driven shapes; no four-influence trim. No gait work, topology or skeleton changes.

## Methods
Compare original, graph18, front/back directional relief, graph18 plus weight smoothing, directional relief plus weight smoothing. Directional variant adds a signed depth component to vertical relief, with smooth tanh transition and unit direction; gain bounded by the same rest edge guard [.85,1.15]. Direction cues are spatial heuristics, not anatomical segmentation. Weight variant blends selected shoulder/torso deform-group weights with their inverse-edge-length one-ring average, normalized to the original subset mass, using 0.35 times the existing relief mask as blend. Other groups unchanged; actual stored sums checked. General kernel:
```python
def mix_subset(old, neighbor, alpha, np):
    mass = old.sum(axis=1, keepdims=True)
    den = neighbor.sum(axis=1, keepdims=True)
    normalized = np.divide(neighbor*mass, den, out=old.copy(), where=den>1e-12)
    return old*(1-alpha[:,None])+normalized*alpha[:,None]
```

| Variant | Rest edge ratio min/max | Down85 raw ROI min | Down85 raw total/shoulder BVH | Down85 native total/shoulder BVH | Down80 raw total/shoulder BVH |
|---|---|---:|---|---|---|
| Original | 1/1 | .24037 | 502/61 | 470/33 | 140/36 |
| Graph18 | .85154/1.11359 | .33343 | 494/49 | 448/16 | 82/0 |
| Directional | .85374/1.14985 | .32681 | 490/49 | 450/15 | 82/0 |
| Graph18 + weights | .85154/1.11359 | .33747 | 494/49 | 448/16 | 82/0 |
| Directional + weights | .85374/1.14985 | .33091 | 490/49 | 450/15 | 82/0 |

Left down80 gives the same aggregate counts as right down80. All other seven poses have zero non-shared-vertex BVH candidates in both modes for all variants (including bilateral down75). BVH candidates are not exact or continuous collision certification. Per-candidate pose edge ratios use own neutral. Rest guard compares to original cage. Directional gain differs from graph18 (.046623 vs .049950); do not attribute differences solely to direction. Weight change affects 640 vertices; maximum individual change .004279; maximum actual stored deform sum change 3.62e-8. Vertices with >4 influences at 1e-8 threshold increase 1744→1788. Ten raw down85 front/back renders reviewed: angular crease persists and new variants provide little visible advantage over graph18. No promotion, no candidate BLEND saved. Preserve 07N. Next evaluate joint axis and edge flow relative to the fold and distinguish topology constraints from weight limitations before further sweeps. No Unity import or anatomy acceptance.

Private archive Geometry_Lab_GL_RIG08H_fold_weight_factorial_private.zip: 68 entries, CRC verified, 19235947 bytes, SHA256 520f892b40de91864c6e05a2543c3a9a4df6155d936d5490922807f1f86c6a51. Contains scripts, metrics, logs, arrays and renders for these five variants only; original 07N needed separately. No private geometry/coordinates/images/links uploaded. Other local work-directory experiments excluded from this archive and not claimed as evidence.
