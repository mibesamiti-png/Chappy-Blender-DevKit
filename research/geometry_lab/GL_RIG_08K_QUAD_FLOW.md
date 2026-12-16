# GL-RIG-08K — constrained local quad edge-flow retiling

2026-12-06 JST. Existing dedicated Blender 4.4.3 build 802179c51ccc reused. Adopted 07N source digest unchanged. Use private 08J raw LBS positions; no new gait work. Distinguish connectivity from actual vertex/weight redistribution; this is not a complete edge-loop redesign.

## Selection and implementation
For each severe training edge shared by two quads, trace its oriented six-vertex boundary and test the other two internal diagonals splitting it into two quads. General enumeration (caller validates patch orientation, six unique vertices, existing edge set and manifoldness):
```python
def alternate_quads(h):
    for s in range(3):
        q = h[s:] + h[:s]
        yield (q[:4], [q[3], q[4], q[5], q[0]])
```
Training poses 1,2,3,4,5,9 of 08J; holdout 6,7,8. Rest guard: triangulated minimum triangle quality >= max(.15,.9*original), consistent triangulation normals, patch-normal dot >=.7, hinge increase <=.17 rad. Training guard: consistent triangle normals, quality >=.85*original, minimum internal edge ratio gain >=.05, hinge reduction >=.035 rad at worst original compression, average hinge increase <=.02 rad. These are heuristic pilot thresholds, not anatomical acceptance. 100 severe training edges yield 200 alternatives: 173 rejected by rest guard, 12 by posed quality, 5 by edge ratio, 9 by hinge. One left-side survivor, no independently passing mirror pair under asymmetric training coverage (not proof that bilateral retiling is impossible). Validate that one unpaired survivor only as sensitivity.

## Actual Blender evaluation
BMesh removed one shared edge and rebuilt two quads. Exact edge-set comparison one edge removed/one added. 21,506 vertices, 21,504 quads, all edges incident to two faces. Hash of all 113 shape-key coordinate blocks, vertex group indices/weights and 112 shape-driver paths/indices unchanged. Not a full scene equivalence or driver-expression proof. Two variants x ten poses x native/raw linear = 40 actual evaluations. Raw disables preserve volume, downstream modifiers and driven shapes; no four-weight trim.

| Metric | Original | Retiled |
|---|---:|---:|
| Selected internal edge, training min ratio | .49563 | .59739 |
| Selected patch hinge at worst training pose (deg) | 21.13 | 12.17 |
| Selected internal edge, raw holdout left down80 ratio | .46298 | .57715 |
| Native internal edge ratio, left down80 | .67532 | .64811 |
| Native shoulder ROI min ratio, left down80 | .63618 | .61377 |
| Native shoulder ROI min ratio, bilateral down75 | .65125 | .63107 |
| Raw shoulder ROI min ratio, down85 | .24037 | .24037 |

Internal-edge metrics compare different edges. ROI calculated on each variant's own edge set. Raw evaluated vertex positions exactly identical on five saved samples (neutral, right down85, right down80, left down80, bilateral down75). Native left down80/bilateral down75 changed 213/212 vertices by >1e-6, max .02551/.02375 model units respectively; existing corrective smoothing depends on connectivity. All 20 pose/mode BVH aggregate and shoulder-both counts match original. BVH candidates are not exact or continuous intersection certification. Eight native Blender cropped renders reviewed (left down80, front/back, both variants/modes); no meaningful visual improvement. No candidate adopted or modified BLEND saved. 07N retained. Next region-level surface-constrained patch design and explicit weight transfer, evaluate silhouette and native/raw deformation together; avoid further isolated edge rotations or scalar sweeps. Unity, anatomy, and broader topology redesign untested.

Private archive Geometry_Lab_GL_RIG08K_quad_flow_private.zip: 42 entries, CRC verified, 10370209 bytes, SHA256 c80628b62d016ec4f1baad0ab1e38bc428d7434dd49ed168cfdc2c3a3118f53f. Scripts, metrics, private arrays and renders included; original 07N and 08J private inputs required separately. No private geometry, coordinate data, images, BLEND or private links uploaded.
