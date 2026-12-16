# GL-RIG-08I — virtual shoulder pivot and edge-gradient sensitivity

2026-12-06 JST. Existing dedicated local Blender 4.4.3 build 802179c51ccc reused; original 07N input digest unchanged before/after. Reuse 08H pose setup, evaluation and CBDK renderer; 5 variants × 2 modes × 10 poses = 100 actual evaluations. No rest mesh, bone hierarchy, weight or shape key changes; no gait work. Raw linear disables volume preservation, downstream modifiers and driven shapes; no four-weight trim.

## Method
Virtual pivot offset in upper-arm rest-local coordinates: apply a pose-dependent local translation d - R*d, where R is the normalized driven shoulder quaternion. This changes the upper-arm chain position, not rest bone placement. Compare zero offset and four directions (in/out/up/down) at 2% of upper-arm bone length, mirrored bilaterally. Generic kernel:
```python
def pivot_compensation(rotation, local_offset):
    return local_offset - rotation @ local_offset
```
Neutral displacement relative to original evaluated neutral is zero in both modes for all variants. No anatomical landmark calibration. Test is sensitivity, not a proposed production pivot.

| Direction | Down85 native total / shoulder-both BVH candidates | Down85 raw total / shoulder-both | Down85 raw ROI min edge ratio | Down80 raw total / shoulder-both |
|---|---|---|---:|---|
| original | 470 / 33 | 502 / 61 | .24037 | 140 / 36 |
| outward | 364 / 18 | 406 / 51 | .26966 | 32 / 0 |
| inward | 586 / 41 | 614 / 68 | .22450 | 196 / 40 |
| upward | 584 / 49 | 608 / 74 | .18489 | 194 / 52 |
| downward | 354 / 4 | 404 / 49 | .29822 | 64 / 0 |

Left down80 matched aggregate BVH counts for right. Other seven poses zero candidates in both modes for all five variants. BVH excludes shared-vertex triangles; not exact collision certification. Same-mode own-neutral edge reference; ROI heuristic. Downward offset reduces total native candidates 24.7%, shoulder-both 87.9%, and increases raw minimum edge ratio by 5.79 percentage points; outward is better for raw down80. Neither resolves whole-body collisions in down85.

## Edge-flow diagnostic
Original right shoulder ROI in raw down85: 30 edges with ratio <.5. Mean L1 deform-weight difference across those edges .39811 versus .16489 across all right ROI edges (~2.41×); mean absolute normalized rest edge X component .97843 versus .52429. Downward offset reduces severe-edge count to 26. These are associations, not topology-causality evidence. Right-side diagnostic only: do not interpret counts from left-only pose as left ROI measures. Need to directly separate per-edge transform/weight-gradient contributions before redesign. Six cropped front/back native Blender renders of raw down85 (original/out/down) reviewed: sharp axillary fold remains, no clear visual resolution. No candidate adopted, no saved modified BLEND. 07N retained, 08G remains comparison. Next compare gradient contribution and constrained edge-flow/weight design, not additional pivot sweeps merely to optimize BVH. Actual rest-pivot editing, anatomical correctness, Unity export/runtime and continuous collision untested.

Private archive Geometry_Lab_GL_RIG08I_pivot_sensitivity_private.zip: 64 entries, CRC verified, 18648485 bytes, SHA256 67417ca1277815ad6131bf55a0a121ef8f0871a5dc1f6b6bd5626c89d99bd434. Contains full private script, arrays, logs, rendered images, metrics and input manifest. Original 07N input required separately. Public repository receives only general kernel and aggregates, no private geometry, coordinates, images, BLEND or links.
