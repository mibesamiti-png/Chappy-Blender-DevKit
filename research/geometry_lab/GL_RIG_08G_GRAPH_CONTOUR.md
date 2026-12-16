# GL-RIG-08G — constrained connectivity-aware axillary contour trial

2026-12-06 JST. Same dedicated local Blender 4.4.3 build 802179c51ccc as 08F, original 07N input SHA256 unchanged, no runtime-route change. No gait work. Reuse 08F audit and CBDK renderer. Four variants × two modes × eight poses = 64 actual Blender evaluations (six old poses plus two holdouts: down80 and down70/forward15/elbow45/twist-30). Raw linear disables preserve volume, corrective modifiers and driven shapes; no four-weight trim. No topology, skeleton or weight changes; identical displacement added to all shape-key blocks.

## Method and results
Diffusion of scalar contour relief along mesh edges, inverse-edge-length neighbor weights, 0.65 blend per pass, zero outside a fixed support expanded by three graph rings, peak normalize. Compare 0/6/18 passes and unchanged baseline. Gain bisection within 0–.05, require all original-to-candidate rest cage edge ratios within [.85,1.15], safety factor .999. These are experimental guards, not calibrated anatomical thresholds. Kernel (caller supplies adjacency and support, no model-specific values):
```python
def diffuse_scalar(values, src, dst, weight, support, passes, np):
    den = np.bincount(src, weights=weight, minlength=len(values))
    for _ in range(passes):
        avg = np.bincount(src, weights=weight*values[dst], minlength=len(values))
        values = np.where(support, .35*values+.65*avg/np.maximum(den,1e-12), 0.)
    return values / max(values.max(),1e-12)
```

| Variant | Gain | Rest min/max | Down85 raw ROI min | Down85 native total / shoulder-both candidates | Down85 raw total | Down80 raw total / shoulder-both |
|---|---:|---|---:|---|---:|---|
| unchanged | 0 | 1 / 1 | .24037 | 470 / 33 | 502 | 140 / 36 |
| spatial constrained | .017865 | .85015 / 1.07675 | .27888 | 464 / 29 | 496 | 132 / 29 |
| graph6 | .035519 | .85015 / 1.10491 | .30997 | 458 / 24 | 494 | 120 / 18 |
| graph18 | .049950 | .85154 / 1.11359 | .33343 | 448 / 16 | 494 | 82 / 0 |

Down80 native total 82 for all. Other six poses zero non-shared-vertex BVH candidates across both modes. Edge ratios in poses normalize to own neutral; rest ratios independently compare against unchanged source. ROI spatial heuristic. Graph18 changes 778 vertices vs 378 in 08F, while rest min improves versus 08F strong .58065. No exact or continuous collision claim. Twelve cropped native renders reviewed (baseline vs graph18, front/back, neutral/native85/raw85); slight relief, angular posed axilla still visible in raw mode. No candidate promoted or BLEND saved, 07N unchanged. Retain graph18 as comparison only; next compare anterior/posterior contour directions and local linear-skinning weight gradients under fixed rest guard; do not continue gain sweeps just to improve one statistic. No Unity import, runtime/game validation or anatomical acceptance.

Private archive Geometry_Lab_GL_RIG08G_graph_contour_private.zip: 60 entries, CRC verified, 16363769 bytes, SHA256 b76e017789100914caeabdda26e0fd1b8ab5cca6fbe081722553ad84ac5f7c61. Scripts, metrics, logs, renders and private arrays included; original 07N required separately. Public repository receives aggregate metrics and generic kernel only, no private model/images/coordinates/links.
