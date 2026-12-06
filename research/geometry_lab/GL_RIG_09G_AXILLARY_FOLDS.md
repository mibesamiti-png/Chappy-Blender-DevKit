# GL-RIG-09G — anterior/posterior axillary fold surface pilot

2026-12-06 JST. Anatomy-first; Unity/VRChat deferred. Existing isolated local Blender 4.4.3 build 802179c51ccc reused. Original adopted 07N digest verified before/after; 08Z rest and 09F evaluated arrays/metrics dependency digests verified. Reuse 09F bilateral pose audit and CBDK renderer. No original BLEND saved or modified.

## Method
Design two independent smooth curved ridge fields across lateral torso-to-proximal-arm transition (anterior/posterior), with separate recessed central floor field. Cubic smoothstep axial support and Gaussian distance to heuristic curved paths in rest coordinates. Push anterior/posterior outward in depth and slightly downward, raise central floor. Symmetric, same displacement added to all existing shape blocks, no weight/bone/topology changes. This is still fixed-connectivity surface warping, not anatomical fold reconstruction or retopology. One candidate strength bounded by preexisting rest guards (edge .8–1.2, area >=.65, normal dot >=.9), not optimized against pose score. Gain .42421534, 1390 vertices moved above 1e-5 model units, max displacement .03743740, rest edge ratios .87282121–1.1999999995, min area ratio .84444594, min normal dot .95095289.

## Actual evaluation
24 fresh Blender evaluations (12 bilateral poses x native/raw); 24 original evaluations reused from 09F. Raw disables preserve volume, downstream modifiers and shape drivers. Original dominant shoulder/forearm ROI; own-neutral ratios. Contact category from largest mean triangle deform weight; BVH excludes shared-vertex triangles, not exact/continuous collision certification.

| Pose | Raw min edge original/trial | Raw severe edges original/trial | Raw low-area triangles original/trial | Raw BVH all original/trial |
|---|---|---|---|---|
| down60 | .48075/.52663 | 10/0 | 0/0 | 0/0 |
| down75 | .33690/.39883 | 50/54 | 0/0 | 0/0 |
| down80 | .28858/.35511 | 56/56 | 4/2 | 280/256 |
| down85 | .24037/.31173 | 60/60 | 18/6 | 1004/992 |
| down90 | .19260/.26685 | 60/62 | 50/18 | 564/564 |
| relax75 | .33373/.38851 | 50/54 | 0/0 | 0/0 |
| relax85 | .23895/.30611 | 60/60 | 22/10 | 812/800 |

Native down75 min .65125→.65424, down85 .62225→.62221. Native down85 total BVH 940→924. Raw down85 upper-arm pairs 294→282; forearm 296 unchanged, hand 414 unchanged. 18 actual cropped Blender render images reviewed: neutral front/back/underside and native down75, raw down75/down85 front/back (paired bounds). Front/back ridges remain indistinct, sharp axillary fold persists; improvements in scalar strain insufficient to establish anatomical quality. Open crop edges are display boundaries. No arbitrary forward-motion tests, full shape-key equivalence, anatomy acceptance or engine verification. Candidate not adopted. Preserve 07N. Stop repeating fixed-connectivity displacement/weight/pivot parameter experiments; next design a separately constructed shoulder/axillary topology prototype with explicit anterior/posterior fold landmarks and independent form evaluation before transferring to adopted mesh. If not feasible, record concrete blocker rather than repeat the same trials.

Private archive Geometry_Lab_GL_RIG09G_axillary_folds_private.zip: 35 files, CRC verified, 12308281 bytes, SHA256 dcd535c140cbb21df090ba7598d7ba03c6c95d42223fbd05427603f4b70bf599. Contains scripts, private arrays, candidate delta, metrics, logs, images, reproduction README and dependency digests. Original 07N and 08Z/09F inputs separately required. No private mesh, coordinates, images, BLEND or asset links uploaded publicly.
