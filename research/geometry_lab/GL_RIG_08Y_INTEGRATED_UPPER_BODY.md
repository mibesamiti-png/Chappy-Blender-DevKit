# GL-RIG-08Y — integrated arm/chest contour and shoulder weight transition

2026-12-06 JST. Continue anatomy-first user direction. Existing dedicated local Blender 4.4.3 build 802179c51ccc reused; original adopted 07N digest unchanged before/after. Reuse 08W and 08X geometry deltas, verify identical source arrays, reuse 08N baseline metrics and CBDK rendering helper. No engine, gait or runtime-route changes.

## Geometry and weight pilot
Add the two independent deltas and scale jointly under the earlier rest guards (edge ratio .8–1.2, triangle area ratio >=.65, normal dot >=.90). Selected scale .66394155, 4762 vertices moved, max displacement .04646324 model units, rest edge ratio .86781455–1.20000000, minimum area ratio .86702374 and normal dot .97130668. Apply the same displacement to all existing shape blocks. No topology, bones or shape block additions. This is a constrained combination, not a new shoulder-patch reconstruction.

Compare identical combined geometry with and without a geometry-aware local clavicle/humerus influence redistribution. Smooth lateral transition, shifted laterally at the inferior axillary surface, with bounded spatial support and 25% maximum blend. Only vertices already having both weights are eligible; other groups including scapular/thoracic groups remain unchanged. Target is a spatial heuristic, not anatomically calibrated. Generic redistribution kernel:
```python
def redistribution(clavicle, humerus, target, alpha, np):
    delta = alpha*((clavicle+humerus)*target-humerus)
    delta = np.clip(delta, -.9*humerus, .9*clavicle)
    return clavicle-delta, humerus+delta
```
584 vertices changed bilaterally; max individual weight delta .04596786; measured stored weight sum change <=2.9803e-8 and max target error <=2.9598e-8. Positive influence support unchanged at 1e-8; >4 influence count remains 1744. No new influences. No claim that this choice models actual muscle attachments.

## Actual pose and visual checks
Two candidates x seven poses x native/raw = 28 new Blender evaluations; original matching 14 evaluations reused from 08N. Raw disables preserve-volume, downstream modifiers and driven shape keys; no four-weight trim. Fixed original dominant shoulder/forearm edge/triangle ROI; ratios normalized to each candidate's own neutral. BVH candidates exclude shared vertices, not exact/continuous collision certification.

| Pose/mode | ROI min original / combined / weighted | Whole-body BVH original / combined / weighted |
|---|---|---|
| shoulder85 native | .62225/.62414/.63013 | 470/468/468 |
| shoulder85 raw | .24037/.23631/.29908 | 502/506/502 |
| elbow100 native | .62214/.61005/.61005 | 0/0/0 |
| elbow100 raw | .38918/.38912/.38912 | 0/0/0 |
| combined native | .67641/.67825/.68878 | 0/0/0 |
| combined raw | .41647/.41695/.46163 | 0/0/0 |

Raw shoulder85 severe ROI edge count 30/28/25, candidate low-area ROI triangles 8→11 after weight change. Raw combined severe edges 18/15/15, low-area ROI triangles 0→1 between candidates. All other sampled poses zero BVH candidates. Twenty-two actual cropped Blender renders reviewed: original/combined neutral front, back, oblique and shoulder underside/rear-oblique cutouts; original/combined/weighted shoulder85 native/raw front and back. Same face sets and shared bounds within groups. Static mass changes subtle, shoulder-to-arm boundary remains poorly distinguished; sharp raw axillary fold persists. Cutouts show open surface shells, not internal anatomy. No modified BLEND saved, no adoption. Preserve 07N and candidate evidence. Next prioritize genuinely distinct local shoulder/chest contour reconstruction with explicit landmarks and section targets, or another form region if no new method is justified. Do not repeat small gain or weight sweeps. UV, anatomical acceptance, Unity and VRChat remain untested.

Private archive Geometry_Lab_GL_RIG08Y_integrated_upper_body_private.zip: 71 entries, CRC verified, 16815591 bytes, SHA256 cd4f2dd378e04547f51750bacb5a5076d88b07cf4d2e963340bc724e5bc84c8e. Contains private scripts, delta and weights, logs, arrays, metrics, renders and comparison montage scripts. Full reproduction requires original 07N and 08W/08X/08N private inputs separately. No private geometry, coordinates, images, BLEND or links uploaded publicly.
