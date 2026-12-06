# GL-RIG-08V — upper-body anatomy and weight review (user-directed priority reset)

2026-12-06 JST. User explicitly requested re-evaluating body form and weights before Unity/VRChat, particularly arms, shoulders and chest, including cutout inspection from hidden directions. Engine integration deferred; 08Q–08U corrective/export results retained as techniques, not anatomy acceptance. Reuse adopted 07N source (digest unchanged, 21506 vertices, 21504 quads, 113 shape blocks), dedicated local Blender 4.4.3 build 802179c51ccc and 08N evaluation/CBDK renderer. No runtime-route change.

## Morphology inspection and candidate
Ten arm cross sections perpendicular to model X (not precisely bone-normal); six horizontal torso sections. Strict plane/triangle crossings on triangulated cage; plane-through-vertex degeneracies omitted, upper torso plots intentionally truncated laterally. Actual sections show repeated rounded rectangular arm cross sections with taper, weak directional contour differentiation; chest front has broad paired convexities and relatively simple posterior contour. Nine actual cropped Blender renders: original/trial front/back/top of upper torso and arm, three views of isolated anterior chest including rear-oblique and side. Face extraction on a detached display mesh, no caps, original untouched. Rear view of isolated anterior surface reveals reverse side of shell, not actual internal anatomy or tissue thickness. Visual assessment: arm still tube-like, weak shoulder/upper arm transition; front chest contours broad and mechanically simple. No clinical anatomy measurement or reference fit.

Reference for next design: OpenStax Anatomy & Physiology 2e §11.5 https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs — distinguish deltoid, anterior/posterior upper arm and forearm masses, pectoral girdle and anterior chest transition. Use stylized surface landmarks, not literal muscle simulation.

One symmetric-direction arm rounding pilot: interpolate actual source section bounding centers/radii, partially map normalized radial distance toward one, taper to zero near shoulder/wrist boundary. Apply same displacement to all existing key coordinate blocks; no topology, bone or weight edits. 2178 vertices moved; max displacement .02749 model units, original-to-trial rest edge ratios .81851–1.07043. Mean radial SD of 10 normalized sampled sections .07230→.03509 (ellipse similarity only; lower is not anatomical correctness). Visual silhouette change small. Chest and shoulder junction not reconstructed. No modified BLEND saved.

## Weight audit and deformation
Right arm spatial ROI 1211 vertices; max deform sum error 7.0781e-8, adjacent edge L1 weight difference p95 .42204, max .55410, 7 vertices >4 influences at 1e-8 threshold. Axial weight profile shows clavicle-to-humerus, elbow and twist transitions; upper-arm central span near single-bone weighting. Numerical normalization does not establish anatomical weighting quality. Inspect front/top distributions and cross-section-specific gradient in subsequent stages. No new weight changes.

12 actual new Blender evaluations (neutral, shoulder85, elbow100, twist75, wrist45, compound × native/raw), reuse 12 matching original evaluations from 08N. Raw disables preserve volume, downstream modifiers and driven shapes. Shoulder/forearm dominant-edge ROI, each variant normalized to own neutral.

| Pose/mode | Min edge ratio original / trial | Whole-mesh BVH candidates original / trial |
|---|---|---|
| shoulder85 native | .62225/.62241 | 470/458 |
| shoulder85 raw | .24037/.24037 | 502/496 |
| elbow100 native | .62214/.61481 | 0/0 |
| elbow100 raw | .38918/.38526 | 0/0 |
| twist75 raw | .79553/.79553 | 0/0 |
| compound raw | .41647/.41648 | 0/0 |

Compound raw severe ROI edges 18→20. No meaningful deformation improvement; trial not adopted. BVH candidate counts not exact/continuous collision certification. No full key/driver, UV, Unity or VRChat acceptance. Next prioritize deliberate landmark-based shoulder/upper-arm/forearm contour design, chest/ribcage/anterior-to-back and shoulder junction independently inspected by sections and partial cutouts, then re-evaluate appropriate region weights in static and posed views. Do not optimize only min edge ratio, or return to export before form/weight review. Preserve 07N and prior corrective work.

Private archive Geometry_Lab_GL_RIG08V_upper_body_review_private.zip: 46 entries, CRC verified, 9126575 bytes, SHA256 097695cbe3a3cfdd2141043f23aa5c8ec942944ad6f2613fb507a06bf9c10050. Includes scripts, section plots, weight plots, render crops, trial deltas, metrics and private arrays. Original 07N and baseline 08N needed separately. Public record contains aggregate metrics and general method only; no private geometry/coordinates/images/BLEND or links.
