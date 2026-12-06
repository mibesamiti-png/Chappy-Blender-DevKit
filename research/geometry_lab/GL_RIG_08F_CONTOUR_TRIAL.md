# GL-RIG-08F — bounded axillary contour trial

2026-12-06 JST. Prior adopted GL-RIG-07N recovered privately; GL-RIG-08E archive CRC and recorded SHA256 verified. Actual local official Blender 4.4.3 build 802179c51ccc. Dedicated runtime transport run [47605261753](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47605261753), local ZIP/inner SHA verification, original bootstrap Git blob matched, native version/bpy and 07N readback passed. See [README](README.md) for recovery path.

## Hypothesis and implementation
A smooth, bilateral, spatially bounded displacement of the inferior proximal upper-arm contour can reduce compression when lowering the arm, without modifying rig, weights or topology. Apply identical displacement to all shape-key coordinate blocks. The spatial support is heuristic, not a calibrated anatomy segmentation. General kernel (caller supplies private support and direction):
```python
def smoothstep(t):
    t = max(0., min(1., t))
    return t*t*(3.-2.*t)
def bounded_relief(support_terms, gain):
    from math import prod
    return gain * prod(smoothstep(t) for t in support_terms)
```
Three settings (baseline, weak, strong), each independent Blender process, two modes (native and raw linear with corrective modifiers disabled and shape drivers muted; no four-influence trim), six poses, 36 conditions. Modified support 378 vertices. Relative edge lengths use each candidate's same-mode neutral as denominator; separately audit original-to-candidate rest edges. BVH pairs exclude shared vertices; shoulder ROI is a spatial triangle-centroid heuristic.

## Actual results
| gain | 85-degree native BVH | native shoulder-both BVH | raw linear BVH | raw linear shoulder ROI min edge ratio | rest min edge ratio |
|---|---:|---:|---:|---:|---:|
| baseline | 470 | 33 | 502 | .24037 | 1.00000 |
| weak | 464 | 29 | 496 | .29446 | .79030 |
| strong | 452 | 16 | 494 | .34961 | .58065 |

Other five poses had zero non-shared-vertex candidate pairs in both modes for all settings. Nine native cropped renders with reused CBDK helper, reviewed comparison. Larger relief deepens neutral axillary contour while angular posed fold persists; larger rest compression is a serious tradeoff. Neither variant adopted; 07N unchanged. No candidate BLEND saved. No gait, Unity import, continuous collision or anatomical acceptance. Next: connectivity-aware contour/edge-flow smoothing with explicit rest-quality constraints and anterior/posterior fold assessment; compare native/raw jointly before further weight changes.

Private archive `Geometry_Lab_GL_RIG08F_contour_trial_private.zip`: 47 entries, CRC verified, 12184704 bytes, SHA256 `bde02a566e8d20c8d40780d65b2d61360cde84dec3cb3d8451e0041b193aa02e`. Includes private full scripts, metrics, logs, arrays, renders and input manifest; original 07N required separately. No private geometry, coordinates, images, BLEND, or asset links uploaded publicly.
