# GL-RIG-08L — bilateral surface-constrained redistribution and attribute transfer

2026-12-06 JST. Same dedicated local Blender 4.4.3 build 802179c51ccc. Original 07N input digest checked unchanged before/after. Reuse 08J raw pose arrays, 08K evaluation and CBDK rendering helper. No gait, new runtime route, or modified BLEND saved.

## Method
Fixed-connectivity pilot preceding any broader patch redesign. Select severe right shoulder edges across 08J poses 1,2,3,4,5,9; mirror seed using nearest source coordinates (zero seed error), expand four graph rings, fix outer ring. Move inner vertices toward their one-ring centroid with ring-distance taper; project onto closest incident original triangle. Use barycentric interpolation and global scale search to require rest edge ratios [.85,1.15], triangle area ratio >=.75, normal dot >=.95. Generic interpolation (caller supplies validated source triangles and barycentric coordinates):
```python
def transfer_attribute(attribute, triangles, bary, np):
    return np.einsum('ij,ij...->i...', bary, attribute[triangles])
```
218 seed vertices, 682 moving vertices, 168 fixed outer-ring vertices. Max movement .0097411 model units; rest edge ratio .91673–1.09854, min triangle area ratio .90865, min normal dot .998618. Each moved point lies on an incident piecewise-linear source triangle; this is not bidirectional surface-distance certification or subdivision limit-surface preservation.

## Actual Blender evaluation
Original, geometry-only (same displacement added to all 113 key blocks, unchanged weights), and transfer (barycentric interpolation of all 113 key blocks and all vertex-group values). 3 variants × 2 modes × 10 poses = 60 actual evaluations. Raw linear disables volume preservation, downstream modifiers and driven shapes, no four-weight trim. No topology, bones or UV edits; UV resampling not evaluated.

| Metric | Original | Geometry only | Transfer |
|---|---:|---:|---:|
| Raw down85 shoulder ROI min edge ratio | .24037 | .23707 | .23898 |
| Native down85 shoulder ROI min edge ratio | .62225 | .62236 | .62203 |
| Raw down80 total/shoulder-both BVH (each side) | 140/36 | 140/36 | 138/34 |
| Raw down85 total/shoulder-both BVH | 502/61 | 502/61 | 502/61 |
| Native down85 total/shoulder-both BVH | 470/33 | 470/33 | 470/33 |
| Vertices with >4 deform influences (1e-8 threshold) | 1744 | 1744 | 1764 |

Transfer changes weights on 682 vertices; maximum stored deform sum change 4.5431e-8; outside support exact zero weight difference. Twelve actual cropped down85 front/back raw/native renders reviewed. No meaningful visible improvement, sharp crease persists. No adoption; preserve 07N. Edge ratios refer to each variant's own neutral. BVH candidates not exact or continuous collision proof. No Unity import, anatomy acceptance, or full edge-loop reconstruction. Next consider a true region-level patch redesign using shoulder landmarks and deformation-aware sampling, or pause shoulder in favor of other anatomy if marginal progress persists; avoid repeating small smoothing sweeps.

Private archive Geometry_Lab_GL_RIG08L_surface_transfer_private.zip: 58 entries, CRC verified, 15734562 bytes, SHA256 875be71667a3c0ecc8000aa29f9f688b36df3702229506668947ce23242728dd. Includes private scripts, arrays, metrics, logs, renders and input manifest; original 07N and 08J inputs required separately. Public record contains aggregate results and generic interpolation only, no private geometry/coordinates/images/BLEND/links.
