# GL-RIG-07Y — Heel strike, flat support and toe-off

2026-12-06 JST. Experimental kinematic checkpoint, not anatomical or production validation.

## Purpose and provenance
Extend 07X (7268a3eb7bebf3300697ec222ee484ddb26002c7) using 07R forefoot trial and 07V anterior-pole IK. Keep the two-step root and placement schedule and rest geometry, hierarchy and weights unchanged. Add departing-foot roll +15 degrees, compensated by -15 degrees forefoot rotation, and heel landing -12 degrees; flatten over eight frames. Angles are trial values, not human measurements.

## Reusable implementation
For each foot at each sample, evaluate the posed foot in rest with the specified ankle and forefoot rotations. Select the heel patch for negative angle, forefoot patch otherwise. Align its mean XY position to the translated rest patch and the minimum foot Z to floor plus scheduled clearance. Add that offset to the posed ankle head, then use 07V IK with anterior pole and root-height reach limit. Public numerical kernel (numpy arrays, no mesh data):

```python
def ankle_target(ankle, rest_patch, posed_patch, posed_foot,
                 forward, clearance, floor):
    d = rest_patch.mean(axis=0) - posed_patch.mean(axis=0)
    d[1] -= forward  # forward is negative model Y
    d[2] = floor + clearance - posed_foot[:, 2].min()
    return ankle + d
```

At frames 19–25 and 67–73, raise departing heel smoothly from 0 to +15 degrees. During swing, transition to -12 degrees over 18 frames, hold until landing (49/97). Flatten at frames 49–57 and 97–105. Forefoot angle = -max(0, foot angle). Retain earlier swing clearance and support transfer.

## Actual Blender 4.4.3 evidence
- 21 static samples: zero non-shared-triangle BVH overlap candidates.
- Initial sparse bake (2331 key points): max floor penetration .004950523376464844 over 121 integer frames; no BVH overlap candidates.
- Final bake: one key per frame in grounded roll intervals, otherwise mostly four-frame spacing; 63 channels, 3465 points. Reopened in separate process: 121/121 frames zero BVH overlap candidates. Max floor penetration .0013132095336914062, equal to 07X (not better); max during grounded toe/heel rolls 1.430511474609375e-6. Increase in key density reduced sparse-bake maximum by 73.5%.
- 46 frames with exactly one foot clear by >.01 model units: all projected uniform-density volume centroids inside contact hull. Min signed single-support margin .15163293428388325, overall .15146344713814644.
- 196 scheduled grounded foot-frame instances: 168 flat, 12 toe, 16 heel. Flat forefoot 24/24 and heel 15/15; toe forefoot 24/24 and heel 0 at peak; heel minimum 7/15 with forefoot 0 at landing. Maximum selected patch XY RMS deviation from translated rest patch: flat .00021341237235256123, toe .0015037655459236108, heel .0006594793987359735. This is not direct physical slip measurement because the patch rotates/deforms.
- Leg edge ratio .7971311799177438–1.2111457546489246; start/rest error zero; 164 valid drivers; six cropped lower-leg rendered views completed, EGL warning remained.

## Decision and limits
Keep experimental motion checkpoint; 07N static baseline unchanged. Still slow two-step motion, arms extended, no force-driven propulsion, dynamic balance, inertia, friction, anatomical mass distribution or continuous/subframe collision proof. Floor band .01 model units and uniform density volume centroid are proxies. Next: continuous cadence, pelvis rotation and arm swing, check contact transitions and regression. Earlier record recovery remains separate.

Private archive: Geometry_Lab_GL_RIG07Y_heel_to_toe_private.zip (35 entries, CRC verified, 20995839 bytes, SHA256 3d1ef3ef3efb98065709ed6201781b35304febed809ff0560a163ae03bfb3bc1). Full reproduction scripts, sparse/final audit logs and private BLEND retained there; original 07R BLEND required. No private human mesh, images, coordinate arrays or BLEND uploaded.
