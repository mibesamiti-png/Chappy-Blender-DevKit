# GL-RIG-07V — Single-support transfer and IK pole correction

Date: 2026-12-06 JST. Research checkpoint, not a production or anatomical validation.

## Goal and provenance
Reuse the GL-RIG-07R forefoot trial and the 07U animation-baking/validation methods. Transfer load geometrically from bilateral stance to right-foot support, raise the other foot, then return. 07N remains the adopted static research baseline; this animation is experimental. Actual Blender 4.4.3 execution and a separate-process reload were performed. Private mesh, coordinates, images and BLEND files are excluded from this public record.

## Failure and correction
The previous analytic two-link IK selected its bend pole by projecting the rest thigh direction onto the plane perpendicular to the current hip-to-ankle direction. With lateral root translation, this can rotate the bend plane toward the opposite leg. In 20 static tests (five lateral shifts and four lift heights), 15 conditions produced non-shared-triangle BVH overlap candidates (maximum 384); at the representative 0.30 shift / 0.18 lift, there were 328 candidates concentrated on the inner leg surfaces.

Use an explicitly defined anterior pole, projected perpendicular to the current target direction. For this model the anterior direction is (0,-1,0). All 20 revised conditions had zero BVH overlap candidates. The following core calculation is independent of private mesh data (Blender mathutils vectors, lengths and target supplied by caller):

```python
import math
from mathutils import Vector

def knee_target(hip, ankle, l1, l2, anterior=(0,-1,0)):
    delta = ankle - hip
    d = delta.length
    if not abs(l1-l2) < d < l1+l2:
        raise ValueError("unreachable")
    u = delta.normalized()
    pole = Vector(anterior)
    pole -= u * pole.dot(u)
    if pole.length < 1e-8:
        raise ValueError("singular pole")
    pole.normalize()
    q = float((l1*l1-l2*l2+d*d)/(2*d))
    return hip + q*u + math.sqrt(max(0,l1*l1-q*q))*pole
```

The singular-pole guard is an additional defensive recommendation in this extracted snippet; the tested local solver did not exercise that case. The full reproduction scripts are retained privately.

## Animation and measured evidence
5 s at 24 fps, frames 1–121, 9 bones, 63 animation channels, 3843 keyframe points; first shift laterally with both feet down, then lift the left foot, hold, reverse. All integer frames evaluated after reopening the saved BLEND in a separate Blender process.
- 121/121 frames: no non-shared-triangle BVH overlap candidates.
- 65 frames with lifted-foot clearance >0.01 model units: all had uniform-density mesh volume centroid projection inside right-foot contact hull. Minimum signed margin +0.152055 model units. Minimum whole-support margin +0.151580.
- Maximum lifted-foot clearance 0.180000 model units; maximum support forefoot XY RMS displacement 0.000008654.
- Maximum ground penetration 0.000146866 model units (interpolated frames included).
- Leg edge length ratio range 0.796911–1.174002; frame 61 knee bend R 12.00°, L 41.63°.
- First/last and start/rest maximum coordinate error zero; 164 valid existing drivers; 6/6 rendered views. EGL warning remained but renders completed.

## Decision / limits / next
Preserve as a private experimental motion checkpoint; no changes to rest geometry, bone hierarchy, or weights. This is geometric static balance, not force, inertia, friction, mass distribution, or proof of stability; BVH counts are candidate counts, not exact continuous collision testing. Support definition is a 0.01 model-unit floor band. Test mirrored support, then anterior swing and landing with support switching. Do not declare whole-body research complete. Initial script failed on numpy scalar times mathutils Vector; explicit float conversion fixed it.

Private archive: Geometry_Lab_GL_RIG07V_single_support_private.zip (not uploaded to GitHub). Earlier recovery remains separate and is not claimed complete here.
