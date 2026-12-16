# GL-RIG-08O — knee LBS gradient diagnostic and bounded weight pilot

2026-12-06 JST. Reused existing dedicated local Blender 4.4.3 build 802179c51ccc, adopted 07N source SHA256 verified before and after. Prior 07O–Q shape/pivot/patella trials not repeated; reuse 08J exact decomposition and bounded least-squares implementation, 08N reset/evaluation and CBDK rendering helper. No geometry, bones, topology or gait changes.

## Method and evidence
Nine poses (neutral; knee60/90/105/120, hip45+knee90; holdouts knee75, hip30+knee100, hip65/abduction10/knee80/foot-10), two modes, two variants = 36 actual native Blender evaluations. Raw disables volume preservation, downstream modifiers and driven shapes; no four-influence trim. ROI is right thigh/shin dominant edges, not calibrated knee anatomy. Exact LBS decomposition from 08J independently checked against Blender: maximum vertex error 8.056e-7, edge residual 8.409e-7 model units across both variants. Original raw: 406 severe edge-pose instances (ratio <.5), all 406 transform-only ratio >=.5 and all 406 weight-gradient projection negative. Knee105: 78 severe instances, mean actual ratio .36755 versus transform-only .62741. This is an algebraic diagnostic, not a realizable separate mesh or proof that topology is irrelevant.

Fit only two existing dominant weights per vertex with constant sum, two-ring support around 102 unique severe training edges, 261 vertices/564 incident edges, target .65 of neutral length, preservation .35, ridge .8, delta bound .15 and positivity. Maximum delta .0339608, actual stored deform sum change 2.981e-8, positive influence support unchanged at 1e-8 threshold. Training poses 1–5; holdout 6–8. No new weights or modified BLEND saved.

| Pose | Raw ROI min original → optimized | Raw severe edges | Native ROI min | Whole-body raw BVH candidates |
|---|---|---|---|---|
| knee60 | .57524→.6074 | 0→0 | .65958→.6675 | 0→0 |
| knee90 | .30511→.3731 | 51→43 | .48823→.5018 | 0→0 |
| knee105 | .17422→.2773 | 78→71 | .40666→.4235 | 0→0 |
| knee120 | .09604→.2074 | 102→117 | .32538→.3479 | 92→100 |
| knee75 holdout | .44205→.4887 | 19→7 | .5730→.5836 | 0→0 |
| hip30+knee100 holdout | .21601→.3053 | 69→62 | .43349→.4492 | 0→0 |
| compound holdout | .39652→.4150 | 36→21 | .54446→.5561 | 0→0 |

Raw whole-mesh low-area triangles (<.25 neutral) knee105 56→32, knee120 147→155. Native knee120 low-area triangles 4→1 and BVH zero both. Eight cropped side-oblique renders (105 and holdout 100+hip30, original/optimized × native/raw) reviewed; differences small, knee contour remains pinched in raw mode. BVH candidates exclude shared vertices, not exact or continuous collision proof. No anatomical ROM or Unity acceptance. No adoption: retain 07N, retain diagnostic and candidate weights as research only. Next use existing hip studies and whole-body screening to prioritize hip or test a distinct deformation-aware knee contour strategy; do not simply tune the same scalar objective repeatedly. Deep flexion needs area and collision protection.

Private archive Geometry_Lab_GL_RIG08O_knee_gradient_private.zip: 31 entries, CRC verified, 7085210 bytes, SHA256 356507cd8c2fab8e67e47fa236f5f87b47c613f5315978fee58b429ca1ed389f. Scripts, arrays, metrics, logs, renders and source digest included; original 07N required separately. Public repository receives aggregate findings only; no private geometry/coordinates/images/BLEND or links.
