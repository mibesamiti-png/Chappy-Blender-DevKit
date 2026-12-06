# GL-RIG-08M — targeted weight-support loops

2026-12-06 JST. User suggested adding vertices explicitly for weighting. Reused dedicated local Blender 4.4.3 build 802179c51ccc, original 07N and private 08J inputs/weight delta. Original source digest unchanged. No gait work.

## Method
Build adjacency of opposite edges across quads; severe training edges (08J raw poses 1,2,3,4,5,9, ROI ratio <.5) occupy five opposite-edge connected components of 40 edges each. Select two highest severity components and their reflected partners: four closed strips, 160 edges covering 89/100 severe training edges. Each affected face has exactly two opposite selected edges. Use BMesh subdivide_edges(cuts=1,use_grid_fill=True); midpoint interpolation of existing shape blocks and group weights. General algorithm:
```python
def opposite_edge_pairs(quad):
    e=[tuple(sorted((quad[i],quad[(i+1)%4]))) for i in range(4)]
    return [(e[0],e[2]),(e[1],e[3])]
```
New midpoint optimization fits each vertex to mean of the two posed parent endpoints, adjusts two existing dominant deform weights with sum preserved, least squares over six training poses, rest-edge-length normalized, ridge .8 and delta bound .15/positivity. Max new individual delta .021108. Holdout 6,7,8. Combined variant reuses 08J right-only old weights (256 vertices), recomputes targets and midpoint weights. New weights not symmetry constrained despite symmetric connectivity; this is not general joint optimization of all vertices.

## Actual results
Five variants × two modes × ten poses = 100 Blender evaluations; 20 front/back cropped renders. Raw linear disables volume preservation, downstream modifiers and driven shapes; no four-weight trim. 160 vertices and 160 quads added (21666 V/21664 Q); sampled refined cage all 43328 edges incident to two faces. Original vertex positions and original-index coordinates of all 113 shape key blocks unchanged; midpoint shape interpolation error <=5.821e-11. Driver path/index/expression list unchanged in split variants; not a full scene equivalence. 14 additional vertices have >4 deform influences at 1e-8 threshold. New weight sum error <=8.66e-8.

| Variant | Down85 raw ROI min | Down85 native ROI min | Down85 raw original parent chord min | Down80 raw ROI min |
|---|---:|---:|---:|---:|
| Original | .24037 | .62225 | .24037 | .28858 |
| Split + interpolation | .24034 | .43682 | .24037 | .28866 |
| Split + midpoint weight fit | .23249 | .43502 | .24037 | .27455 |
| Old weights optimized (08J) | .40737 | .61574 | .40737 | .42197 |
| Combined | .32594 | .43475 | .40737 | .34309 |

Ratios relative to own neutral. Refined edge sets differ; original parent chord is separately comparable. Original raw down85 evaluated vertex positions exactly identical for interpolation/new-only fit. Native down85 557 original vertices changed above 1e-6 (max .048194 units for interpolated), so existing corrective behavior is connectivity-sensitive. Raw down85 normalized midpoint deviation mean .02419→.01883 for new-only fit; combined .01725. Down85 BVH candidates unchanged across variants (470 native/502 raw, shoulder-both 33/61); not exact/continuous collision certification. Initial three-variant comparison reviewed, sharp axillary fold remains and no meaningful visual improvement. Additional two variants rendered; quantitative result shows no advantage over old-only optimization. No modified BLEND saved or candidate adopted. UV interpolation accuracy, anatomical correctness, and Unity untested. Pause incremental shoulder trials: retain support-loop and edge decomposition knowledge, revisit only with genuinely different patch/rest-form/weight co-design or an identified user need. Consider other anatomy or whole-model assessment next.

Private archive Geometry_Lab_GL_RIG08M_weight_support_loops_private.zip: 96 entries, CRC verified, 25459715 bytes, SHA256 f0e2d2e6a8efbebda87e39553fef4849845aac5f28776057f30b4561ff720c38. Private scripts, plan, arrays, metrics, logs, renders. Original 07N and 08J private inputs required separately. Public record contains aggregate metrics and generic code only, no private models/coordinates/images/BLEND or asset links.
