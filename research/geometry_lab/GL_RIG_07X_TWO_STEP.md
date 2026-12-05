# GL-RIG-07X — Two forward steps and support exchange

2026-12-06 JST. Experimental kinematic checkpoint, not anatomical or production validation.

## Purpose and implementation
Extend 07W (967f84852aeff0fe84cbc88ba26acc690768604d) from returning swing feet to their original positions to forward landing and support exchange. Reuse the 07R forefoot trial and 07W anterior-pole IK, root-height calculation, bake and verification. No changes to rest mesh, hierarchy or weights. The five one-second phases shift right, swing and land left, transfer to left, swing and land right, and settle in staggered stance. Root forward displacement .51; left/right landing displacements .34/.68; peak clearance .18 model units. Trial values, not anthropometric measurements.

Public trajectory core, with forward positive here (negative model Y):
```python
def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)

def trajectory(t):
    # t in seconds, 0..5
    step, height = .34, .18
    l = r = hl = hr = 0.
    if t <= 1:
        q = smooth(t)
        x, forward = .35*q, 0.
    elif t <= 2:
        q = smooth(t-1)
        x, forward = .35, 0.
        l, hl = step*q, height*4*q*(1-q)
    elif t <= 3:
        q = smooth(t-2)
        x, forward, l = .35-.70*q, step*q, step
    elif t <= 4:
        q = smooth(t-3)
        x, forward, l = -.35, step, step
        r, hr = 2*step*q, height*4*q*(1-q)
    else:
        q = smooth(t-4)
        x, forward, l, r = -.35*(1-q), step*(1+.5*q), step, 2*step
    return x, forward, l, r, hl, hr
```
Use 07W root-height limit and anterior-pole IK; knee target transitions from rest to 12 degrees during the initial shift. Bake with four-frame key spacing at 24 fps.

## Actual Blender 4.4.3 evidence
- 21 initial static samples and 121/121 reopened integer animation frames: zero non-shared-triangle BVH overlap candidates.
- 45 frames with exactly one foot clear of the floor by >.01 model units: all had projected uniform-density volume centroid inside the measured contact hull; minimum signed margin +.14689505. Overall minimum +.14544691.
- All scheduled grounded feet retained 24/24 selected forefoot contact vertices; maximum XY RMS deviation relative to scheduled grounded anchor .0002134124.
- Maximum ground penetration .00131321 (including interpolation), worse than 07W .000585556; maximum actual clearance .18000007.
- Final left/right forefoot forward displacement .34000030/.68000020; root .50999999. Leg edge ratio .7964839–1.1966278. Start/rest error zero.
- 164 valid drivers; 63 animation channels; 1953 key points; 6/6 rendered views, EGL warning remained.

## Decision and next
Preserve experimental forward-motion checkpoint. Not natural walking: feet land flat, arms remain extended, pauses and slow phases, final staggered pose rather than loop. No forces, inertial/dynamic balance, friction, anatomical mass distribution or continuous collision proof. Support floor band and volume centroid are geometric proxies. Next: heel strike/toe-off using existing forefoot control, then continuous cadence and arm swing. Do not declare whole-body research complete.

Private archive: Geometry_Lab_GL_RIG07X_two_step_private.zip, 31 entries, CRC verified, SHA256 fa95c8785cec3cc903a96e0b3df8aa368d942bd8f52a3fbf6dcae127f0650639. Full scripts, logs, and private BLEND retained there; source 07R BLEND required for reproduction. No private mesh, images, or BLEND uploaded. Prior record recovery remains separate.
