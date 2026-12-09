# GL-RIG-11A — knee contact plane and lateral escape pilot
2026-12-07 JST. Continued 10Z. Reused 10V connected elbow BLEND SHA256 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89. Original 10Z ZIP SHA256 6101d78335b2a4840b43515b85521595f7e8a8a47db8be09e056bb89f0b02e39 and 10V BLEND unchanged. Native Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Method
Partition by signed rest knee bisector longitudinal coordinate. Define posed separating plane through actual knee endpoint, normal normalized sum of posed femur/tibia directions. Project posterior local vertices toward their assigned side using negative signed distance and smoothstep gates (zero at hinge, longitudinal outer 3r, transverse outer 2r, r=.234344573 from 10X). Lateral variant adds half weighted correction along transverse axis, sign smoothly determined from rest lateral coordinate. No physical volume conservation, contact solver, tissue measurement, or gain sweep. No correction at rest/60. Compute each pose/body independently; invert actual normalized LBS linear transforms to realize offsets via a temporary shape key in native Blender. Not a transferable fixed corrective shape or continuous driver. No persistent key, changed weights, bind or saved BLEND. Three body presets x five poses x three variants =45 actual evaluations; 15/15 baseline metric subsets exactly match 10Z. Max moved vertices 122, max displacement .1078706845, max inverse error 8.7196492e-7, zero knee endpoint gaps.

## Results
Three-body sums, same-body rest-relative edge/area warnings and full-body nonshared-vertex BVH candidates:
| Pose | LBS | Plane | Lateral |
|---|---|---|---|
|Rest|0/0/0|0/0/0|0/0/0|
|60|50/36/0|50/36/0|50/36/0|
|90|64/47/245|68/47/203|66/47/185|
|110|54/78/341|56/73/495|56/104/472|
|Combined90|70/53/247|74/53/199|72/53/195|
Reuse 10T/10Z independent float64 transverse crossing classifier, knee ROI radius .85. At 90 counts 245/203/185 and segment sums 4.130320197/2.813738089/2.838228804. At 110 counts 341/488/465 and segment sums 6.911471529/9.197653376/9.240571879. Across 45 cases 32 contact-ambiguous pairs, not resolved. Full-body BVH includes hip pairs, and independent transverse criteria differ from BVH at deeper flexion. Do not claim exact agreement or exact arithmetic. Lateral lowers 90 candidate count 24.5%, but length slightly increases relative to plane; both worsen deep flexion substantially. No production adoption. Six native Workbench diagnostic renders inspected: red visible area narrower in some corrected views despite increased deep crossing counts; local crease remains unnatural; red denotes BVH participants and crop ends intentional. No new anatomical validation, continuous motion or engine testing. Audit subprocess emitted unrelated spreadsheet warmup traceback, exit 0 and outputs present.

## Decision
Do not stack these corrections or continue gain tuning. Several consecutive knee approaches have failed deep flexion; shift toward rest mesh topology/cross-sectional structure or broader full-body pose evaluation. Keep independent candidates and reference baseline. No physical tissue simulation required for game-model goals.

Private archive Geometry_Lab_GL_RIG11A_knee_contact_plane_private.zip, 21 entries, CRC passed, 5217793 bytes, SHA256 290304aa3e404fe171d8ba6f5f553a13a8a6552ad0c16c11896a7a4f7b882a4b. 45 native pose arrays, temporary correction arrays, scripts, independent records, six renders/montage, logs, README and internal hashes. Sibling dependencies required to regenerate. Public aggregate record only; library registration not independently confirmed.
