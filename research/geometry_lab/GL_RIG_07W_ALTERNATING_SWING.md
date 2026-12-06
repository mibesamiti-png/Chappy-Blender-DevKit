# GL-RIG-07W — Alternating forward swing

2026-12-06 JST. Experimental checkpoint, not anatomical or production validation.

## Purpose and provenance
Extend 07V (commit e579d75cdcb218eb2dd6b4aadb503890a20bfc0a) from one-sided support to alternating support with forward leg motion. Reuse 07R forefoot trial, 07V anterior-pole IK and animation validation. No change to rest geometry, weights or hierarchy. Both feet return to their original positions; this is not forward locomotion.

## Implementation and failure handling
Two five-second cycles, 24 fps. Each cycle shifts the pelvis laterally while both feet are down, lifts and advances the opposite foot, holds, then reverses. The second cycle mirrors the first. Reuse the 07V analytic IK with explicit anterior pole and root height calculated from leg lengths and minimum target knee bend (12 degrees). Motion test inputs: lateral shift 0.35, clearance 0.18, anterior displacement 0.34 model units. These are trial values, not human measurements.

Core schedule (public, no mesh assets):
```python
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t*t*(3-2*t)

def schedule(frame, rest_knee):
    t = frame-1
    side = "L" if t <= 120 else "R"
    t = t if t <= 120 else t-120
    q = min(t,120-t)
    if q <= 24:
        k = rest_knee+(12-rest_knee)*smooth(q/24)
        x = .35*smooth(q/24)
        h = fw = 0.
    else:
        k = 12.
        x = .35
        h = .18*smooth((q-24)/24)
        fw = .34*smooth((q-24)/24)
    return side, x if side=="L" else -x, h, fw, k
```
The first bake with two-frame key spacing exceeded a 40-second process timeout. Final bake used four-frame key spacing and four Blender threads. All integer frames, including interpolated frames, were tested in a separate process.

## Actual Blender 4.4.3 results
- 17 initial static samples: zero nonshared triangle BVH overlap candidates.
- 241/241 reopened animation frames: zero overlap candidates.
- 65 lifted-foot frames per side (clearance >0.01); all projected uniform-density volume centroids inside stance contact hull; minimum signed margin +0.15244378. Whole support minimum margin +0.15158003.
- Maximum clearance 0.18000007, forward displacement 0.33999983, stance forefoot XY RMS displacement 0.000034486, ground penetration 0.000585556 (interpolation included).
- Leg edge ratios 0.80089953–1.21622667. Start/rest and end/start coordinate errors zero.
- 63 animation channels, 3843 key points, 164 valid drivers. Six CBDK rendered views completed with EGL warning.

## Decision and limitations
Retain as experimental motion checkpoint. The ground-band test and uniform-density volume centroid are geometric proxies, not contact physics, anatomical mass distribution or dynamic stability. No continuous collision proof. Arms remain extended. Foot placement returns to baseline; no forward landing or sequential support exchange yet. Next: move the landing point ahead, shift support to that foot without returning to baseline, then consecutive steps.

Private archive: Geometry_Lab_GL_RIG07W_alternating_swing_private.zip, 37 entries, ZIP CRC verified. Full reproduction scripts and logs are retained there. No private human mesh, renders, or BLEND uploaded. Earlier record recovery remains a separate task.
