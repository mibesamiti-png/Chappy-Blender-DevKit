# GL-RIG-07Z — Pelvis and upper-body coordination

2026-12-06 JST. Experimental kinematic checkpoint. Extend 07Y (d3c22dd3cf14f2eb53d1e7c275898f47f5b92f0a), reusing 07R forefoot rig and existing shoulder/elbow drivers. No changes to rest geometry, hierarchy or weights. Retain five-second two-step schedule. Relative forward placement of feet determines a bounded phase signal; pelvis yaw +/-4 degrees, chest relative yaw -2 times pelvis yaw, shoulder-down command 75 degrees, opposing shoulder-forward commands +/-15 degrees, elbow bend command 12 degrees. These are trial controls, not anatomical measurements. Recompute hip origins after pelvis rotation, then root-height reach limit and anterior-pole leg IK to preserve the original foot targets.

Public schedule kernel:
```python
def upper_controls(left_forward, right_forward, step):
    d = max(-1., min(1., (left_forward-right_forward)/step))
    return dict(shoulder_down=75., right_forward=15*d,
                left_forward=-15*d, pelvis_yaw=4*d,
                chest_relative_yaw=-8*d, elbow_bend=12.)
```

Initial 70-condition probe timed out. Reduced to 3 candidates x 5 poses: 65 down/no pelvis yaw, 75 down/4 yaw, 85 down/4 yaw yielded maximum BVH non-shared triangle overlap counts 0, 0, 746. Selected 75. Split key sampling into 3 processes; baked 55 sampled frames, 83 channels, 4565 points.

## Validation defect and correction
Existing validator initialization called reset() on an animated rig. This caused shoulder_down to evaluate at 60 instead of keyed 75 in subsequent validation; direct clean reload had 75. Replaced initialization with loading the neutral rest coordinate array and read-only frame evaluation without resetting pose or explicitly tagging the rig. All 121 final frames confirmed 75. Prior metrics/renders from the mutating validator are superseded; exact internal Blender clamping mechanism is not established. This is a test-isolation defect, not evidence of a playback bug. For future checks, never call pose reset during animated playback validation; compare expected custom property values and sample bone transforms as well as geometry.

## Actual Blender 4.4.3 clean-reload results
- 121/121 integer frames: zero non-shared-triangle BVH overlap candidates.
- 46/46 single-support frames: projected uniform-density mesh volume centroid inside measured contact hull. Minimum margin +.14748712448; overall +.14711644243.
- Max floor penetration .00134229660 versus 07Y .00131320953. Flat selected patch XY RMS .00023323871; toe .00150376555; heel .00065947645. Minimum contact counts flat/toe 24/24, heel 7/15.
- Leg edge ratios .79740672–1.21261995, upper body .64693799–1.55466335. 164 valid drivers; 6/6 rendered views completed with EGL warning. Rest coordinate array exactly matched 07Y.

## Decision and limitations
Keep private experimental checkpoint; 07N static baseline unchanged. Motion still slow, nonperiodic two steps with pauses and staggered final pose. Arm movement is driven by relative foot placement rather than a continuous gait phase; arms cannot yet be lowered fully without overlap. No physical dynamics, anatomical mass distribution, friction, continuous collision proof or validation against measured human gait. Floor band and centroid remain geometric proxies. Next: continuous repeatable forward cadence and contact transition verification, then refine upper body motion. Do not stop overall human research.

Private archive: Geometry_Lab_GL_RIG07Z_upper_body_coordination_private.zip, 51 files, CRC verified, 21373879 bytes, SHA256 6539ee1950343be208a21d123a1a36a197fe6d930d77ffb3385ce7dcdc59c49b. Full reproduction scripts, logs and private BLEND retained there; 07R input BLEND required separately. No private human mesh, images, coordinates or BLEND uploaded. Earlier record recovery remains separate.
