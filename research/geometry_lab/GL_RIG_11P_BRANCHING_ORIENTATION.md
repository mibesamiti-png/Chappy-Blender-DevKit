# GL-RIG-11P — standalone branching orientation and weight support
2026-12-07 JST. Continued 11O. Verified prior ZIP SHA256 c71d22c2b8f1821eb7e5bce52a88734f9d7e1bda76543d211a0466ab75a1cf75. Native Blender 4.4.3 build 802179c51ccc. Reused rounded-rim synthetic generator; no full-body edits or private geometry published.

## Method
2x2 comparison: horizontal versus downward 30-degree rest arm, original local versus broad arm weights. Downward rest mesh obtained by rotation around pivot scaled by original ring weight, not independent anatomical reconstruction. Broad weights: geodesic distance from rim, smoothstep radius .48 and max .25 on torso, .25+.75*original weight on arm transition. Arm-influenced vertices 192 to 300, partially weighted 72 to 180. Same 711 vertices/668 quads, 88 intentional boundary edges per prototype. Six native states each (rest, absolute elevation 0/30/60/90, absolute horizontal forward45) =24 evaluations; horizontal rest and target0 duplicate. Distal direction matches targets within 2.10e-7 vector norm. Endpoint positions and total excursion not equal; downward rest requires greater rotation. All five baseline warning triplets reproduced from 11O, max coordinate difference 2.3841858e-7.

## Results
| Pose | Horizontal local edge/area/BVH | Horizontal broad | Down30 local | Down30 broad |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Target0 |0/0/0|0/0/0|10/0/0|10/0/0|
| Target30 |12/0/0|6/0/0|34/15/0|28/0/0|
| Target60 |18/9/35|14/12/19|39/14/40|41/19/21|
| Target90 |20/5/52|20/10/55|36/9/56|37/21/50|
| Forward45 |3/0/0|0/0/0|19/0/0|12/0/0|
At target90 maximum edge ratios 2.7019583/2.1879614/8.7533550/6.7308538. Same-variant rest-relative strain and nonshared-vertex BVH candidates, not exact intersections. All static minimum signed corner/length quality .1957914, all 90 states negative minimum. Broad weights reduce some overlap and stretch but visibly deform torso wall. Downward initial geometry greatly worsens peak strain for matched final directions; does not establish general inferiority of lower rest arm angle. Twelve native Workbench renders inspected. Independent BLEND reload verifies exact face arrays, weights within 6.62e-9 and 12 replay coordinate arrays within 2.3841858e-7. EGL_BAD_MATCH startup messages, both native processes exit 0. No production adoption, full-body transfer, continuous motion, anatomy or engine validation.

## Decision
Do not repeat tilt/weight gain sweeps. Consider distinct multi-bone articulation and independently constructed anatomical surface, or return to existing full-body reference to avoid spending more iterations on synthetic tubes. Preserve 11O and full-body unlimited baseline.

Private archive Geometry_Lab_GL_RIG11P_branching_orientation_private.zip, 23 entries, CRC passed, 3267198 bytes, SHA256 84624f92de54c8d8ba5539d73a82177b9b29ce43a522521d2287f05713fa5d27. Four editable rigs in BLEND, self-contained generator, 24 native arrays, 12 renders/montage, metrics/readback/logs, README and internal hashes. Public aggregate record only; library registration not independently confirmed.
