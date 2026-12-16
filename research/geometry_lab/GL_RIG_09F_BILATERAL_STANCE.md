# GL-RIG-09F — bilateral arm-down stance and whole-body silhouette

2026-12-06 JST. Anatomy-first, engine integration deferred. Reused existing local Blender 4.4.3 build 802179c51ccc, original adopted 07N (SHA256 verified before/after), 09C evaluation and 08Z rest/weight arrays (coordinates and connectivity exactly matched; dependency digest checked). No geometry, weight, bone, driver or original BLEND modification.

12 bilateral shoulder command settings x native/raw = 24 fresh Blender evaluations: neutral, down60/65/70/75/80/85/90, and down70/75/80/85 combined with forward5 and elbow8. Both sides use same authored controls; measured upper-arm direction relative to model negative Z is distinct from control angle. Raw disables preserve-volume, downstream modifiers and shape drivers. Shoulder/forearm dominant edge ROI, own-neutral edge ratios. Contact categories from largest mean vertex deform weight per triangle; counts include any pair touching category, not guaranteed mutually exclusive in general. BVH excludes shared-vertex triangles, not exact or continuous collision certification.

| Command | Measured right upper arm from vertical | Raw BVH all / upper / forearm / hand | Native BVH all | Raw/native min edge ratio |
|---|---:|---|---:|---|
| down70 | 18.42 deg | 0/0/0/0 | 0 | .3851/.6675 |
| down75 | 13.44 deg | 0/0/0/0 | 0 | .3369/.6513 |
| down80 | 8.48 deg | 280/116/164/0 | 164 | .2886/.6362 |
| down85 | 3.66 deg | 1004/294/296/414 | 940 | .2404/.6223 |
| down90 | 2.19 deg | 564/360/204/0 | 524 | .1926/.6094 |
| down75 forward5 elbow8 | 13.43 deg | 0/0/0/0 | 0 | .3337/.6497 |
| down80 forward5 elbow8 | 8.48 deg | 268/132/136/0 | 136 | .2862/.6347 |
| down85 forward5 elbow8 | 3.65 deg | 812/298/298/216 | 748 | .2390/.6210 |

At bilateral down85, 502 raw pairs per side (right/left), matching unilateral 09E per side; at down75 raw severe shoulder/forearm edges 50, despite zero overlap candidates. At down90 falling overlap count is not proof of better deformation; min edge decreases and low-area triangles increase 18→50. Eight actual evaluated-mesh orthographic silhouette projections with arm-chain overlay (front/side) generated and inspected; no new shaded renders. Full body proportions measured in model units: rest mesh X extent/Z extent .955756, upper-arm bone length 1.348428, elbow-head to wrist-head .994863. No anthropometric acceptance or external scan fit. No evidence from these measurements alone that arms are excessively long. Silhouette shows arms very close to hips at down80/85; down75 is provisional collision-free comparison stance within sampled settings only, not anatomically validated natural standing pose or motion limit. No formal adoption, preserve 07N. Next focus on static shoulder/upper-arm geometry and anatomical anterior/posterior axillary fold reconstruction; use down75 as an additional reference and retain down85 as stress test. Do not simply restrict movement to avoid contact or treat this as correction of shoulder compression. 

Private archive Geometry_Lab_GL_RIG09F_bilateral_stance_private.zip: 9 entries, CRC verified, 4632759 bytes, SHA256 fa30bb0af7e7752aa73fd6b6f44c9ba3c66a50ad93b2d9248ea20e0306a3bc81. Includes actual evaluated arrays, scripts, log, metrics, silhouette comparison and dependency digests. Original 07N and 08Z private inputs required separately. Public record aggregate only; no private geometry, coordinates, images, BLEND or links.
