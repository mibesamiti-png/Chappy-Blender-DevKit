# GL-RIG-08W — directional arm mass design

2026-12-06 JST. User priority: anatomy and weights before Unity/VRChat. Reuse original adopted 07N (source SHA256 verified unchanged before/after), 08V rest arrays and anatomy inspection, dedicated Blender 4.4.3 build 802179c51ccc, 08V validation/CBDK render helpers. No environment route change, gait or export work.

## Design and inspection
Instead of uniformly rounding the arm, construct directional radial volume profiles with distinct axial Gaussian peaks for superior/lateral deltoid, anterior and posterior upper-arm masses and proximal forearm, with smooth boundary taper and elbow/wrist preservation. Generic localized profile exp(-0.5*((x-center)/width)^2) times a directional cosine gate; actual placement and magnitude are heuristic, not scan-fitted anatomy. Use original sampled section centers/radii and a fixed connectivity symmetric displacement. Select gain by bisection within [0,1] under rest edge ratio [.8,1.2], triangle area ratio >=.65, normal dot >=.90. Selected gain .899492; 2404 vertices moved, maximum displacement .044434 model units; rest edge ratio .810236–1.200000, minimum area ratio .808857, minimum normal dot .930016. No bones, weights, topology or new shape keys; same displacement added to each existing shape block. No independent key/driver equivalence test.

Ten measured arm cross-sections (model X, strict plane crossings on triangulated cage) show proximal upper-arm anterior/posterior depth +15.5% and height +11.2% at one sampled section; mid-upper-arm depth +15.7%, proximal forearm depth +9.1%, distal wrist section depth difference -0.31%. These are sample-specific shape changes, not target anatomy measurements. Twelve actual Blender renders of same cropped source/trial face sets, matched view bounds: front/back/top/oblique plus isolated shoulder underside and rear-oblique. Cutout is an open display shell, not internal anatomy. Visually the upper arm has more volume and a clearer taper, but shoulder/chest connection remains indistinct and tube-like impression is not fully resolved. Chest not reconstructed in this stage.

## Pose check
12 new actual Blender evaluations (six poses x native/raw), 12 matching baseline metrics reused from 08N. Raw disables preserve volume, downstream modifiers and driven shape keys. Shoulder/forearm dominant-weight ROI min edge ratio relative to own neutral.
| Pose/mode | Original / trial min edge ratio | Original / trial whole-mesh BVH candidates |
|---|---|---|
| shoulder85 native | .62225/.62270 | 470/468 |
| shoulder85 raw | .24037/.23727 | 502/506 |
| elbow100 native | .62214/.59491 | 0/0 |
| elbow100 raw | .38918/.38770 | 0/0 |
| twist75 raw | .79553/.79553 | 0/0 |
| combined raw | .41647/.41569 | 0/0 |

Raw combined severe ROI edges 18→13, elbow100 23→21; raw shoulder85 30→29. All other tested poses zero BVH candidates, not exact/continuous collision certification. Native elbow compression worsened. No meaningful overall anatomy/pose acceptance; no candidate promoted or modified BLEND saved. Preserve 07N. Next move to chest/ribcage and shoulder junction as a coherent surface design, use partial cutouts and multi-plane sections; evaluate weights in relation to resulting contour, not repeat radial gain tuning. No clinical reference fit or Unity acceptance.

Private archive Geometry_Lab_GL_RIG08W_directional_arm_private.zip: 40 entries, CRC verified, 9480080 bytes, SHA256 a253637a55189c3d3941dad177255efa5edace3ee4b4394bf5f0de8ef54e0fee. Contains private scripts, arrays, logs, render comparisons and metrics; original 07N and 08N baseline required for full independent reproduction. No private geometry, coordinates, images, BLEND or asset links uploaded publicly.
