# GL-RIG-08A — Periodic forward gait

2026-12-06 JST. Experimental kinematic checkpoint. Extend 07Z (d7887ba63080bbfad47c829d5a1ce5e1042f887a) with the 07R forefoot rig, anterior-pole IK and contact alignment. Static baseline 07N unchanged. No rest geometry, hierarchy or weights changed.

## Implementation
Start in staggered stance. 30 frames per half-cycle at 24 fps, 60 per full cycle. Four steps over 120 frame intervals (5 s), forward stride .34 model units per step; root moves linearly. First 40% of each half-cycle transfers support, incoming heel flattens and outgoing heel lifts. Remaining 60% swings the trailing foot forward by two steps and returns it to the floor. Opposing arm/chest and pelvis rotation use cosine phase instead of relative foot position. Trial settings: shoulder down 75 deg, elbow 12, arm swing +/-15, pelvis yaw +/-4, knee reach target 12, height .18, heel strike -12, toe roll +15. These are not measured human values.

Reusable public trajectory (no private geometry):
```python
import math
def smooth(t):
    t=max(0.,min(1.,t))
    return t*t*(3.-2.*t)
def trajectory(frame, step=.34, height=.18):
    t=frame-1
    j=int(t//30)
    u=(t-j*30)/30
    swing="L" if j%2==0 else "R"
    stance="R" if swing=="L" else "L"
    side=1 if stance=="R" else -1
    pos={stance:j*step,swing:(j-1)*step}
    h={"L":0.,"R":0.}; ang={"L":0.,"R":0.}
    x=side*.35*(2*smooth(u/.4)-1)
    forward=(j-.5+u)*step
    if u<=.4:
        ang[stance]=-12*(1-smooth(u/.2))
        ang[swing]=15*smooth((u-.2)/.2)
    else:
        q=smooth((u-.4)/.6)
        pos[swing]+=2*step*q
        h[swing]=height*4*q*(1-q)
        ang[swing]=15-27*smooth((u-.4)/.45)
    toe={s:-max(0.,ang[s]) for s in h}
    d=-math.cos(math.pi*t/30)
    return x,forward,pos,h,ang,toe,d
```
Model forward is negative Y. Reuse 07Y patch alignment and 07Z recomputation of hip origins after pelvis rotation. Bake one cycle and reuse local transforms with root translated .68 forward. First sparse bake every two frames; final dense bake every integer frame.

## Verification and failure handling
13 static poses, no non-shared-triangle BVH overlap candidates. Initial playback validator inherited stale 07Z schedule; corrected and compared its schedule text to generator. Invalid initial contact metrics discarded. Non-mutating playback audit retained from 07Z. Corrected sparse bake max penetration .005977153778; dense bake .000001430511 at integer frames only (99.976% reduction). Dense keys do not prove subframe contact; check next.

Actual Blender 4.4.3 separate-process reopen: 121/121 integer frames zero BVH candidates; 60/60 single-support frames (other foot clearance >.01) inside uniform-density mesh centroid support hull. Min single-support margin .1501041203, all-frame .1444205489. Scheduled flat/toe/heel foot-frame instances 125/24/25, minimum patch counts 24/24,24/24,7/15, max XY RMS .000000413081/.001503774/.000659476. Peak clearance .180000067. Leg edge ratios .7828193–1.2286336, upper .6469382–1.5546631. Root forward displacement 1.36000006, speed about .272 model units/s. Five sampled corresponding frame pairs across cycles (1/61,61/121,59/119,60/120,31/91), translation-adjusted max vertex residual 1.527071e-6. 83 channels, 10043 key points, 164 valid drivers, shoulder down 75 throughout. Six final CBDK renders completed.

## Decision and limits
Preserve as experimental periodic kinematic checkpoint. Slow 48 steps/min, no start/stop, no measured human gait validation, forces, friction, inertia, anthropometric mass distribution or continuous collision proof. Support hull and patch RMS are geometric proxies. Subframe interpolation untested. Next: subframe contact audit, smooth contact constraint and cadence/stride variation. Keep overall research active. Earlier record recovery separate.

Private archive Geometry_Lab_GL_RIG08A_periodic_walk_private.zip: 76 files, ZIP CRC verified, 40320058 bytes, SHA256 769ab4cf56a6cee279487e198ff5b8880faf047d48b82c373f0bf0271674f112. Scripts and logs included; source 07R BLEND required separately. No private mesh, image, coordinate array or BLEND uploaded.
