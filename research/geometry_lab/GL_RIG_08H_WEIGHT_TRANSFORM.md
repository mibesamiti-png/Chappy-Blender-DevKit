# GL-RIG-08H — local weight redistribution and transform equivalence

2026-12-06 JST. Existing dedicated local Blender 4.4.3 build 802179c51ccc, no runtime-route change. Original 07N hash unchanged. Reproduce 08G graph18 rest contour identically in every variant; no topology or bone edits. Four independent native processes × 2 modes × 8 poses = 64 conditions. Same pose suite and audit as 08G. Raw linear disables preserve volume, corrective modifiers and driven shapes; no four-weight trim.

## Method
Compare unchanged graph18 weights, six passes of local normalized five-channel graph diffusion (bounded .65 blend), a spatial partition transferring up to .35 of clavicle weight to trunk/arm with anterior Chest / posterior UpperThoracic allocation, and a reverse-direction control swapping the two torso recipients. Smooth support from existing contour, bilateral disjoint halves. All unrelated groups unchanged, stored deform-weight sum drift below 1e-6. No claim that spatial partitions correspond to real muscle boundaries.

Generic redistribution kernel (caller provides normalized local weights, support and target):
```python
def mix_local(old, target, total, blend):
    return old * (1-blend[:,None]) + total[:,None]*target*blend[:,None]
```

## Results
| Variant | Down85 raw ROI min edge ratio | Raw BVH total / shoulder-both | Native BVH total / shoulder-both | Vertices with >4 influences |
|---|---:|---:|---:|---:|
| graph18 unchanged | .33343 | 494 / 49 | 448 / 16 | 1744 |
| local diffusion | .36019 | 490 / 47 | 448 / 16 | 2006 |
| partition | .28804 | 494 / 49 | 456 / 24 | 1772 |
| reversed control | .28804 | 494 / 49 | 456 / 24 | 1780 |

At down80 raw ROI min .37649 -> .40211 with diffusion; all variants raw total 82. Other six poses zero non-shared-vertex BVH candidates in both modes. Diffusion changes 740 vertices, max weight L1 change .05868, actual sum drift 4.11e-8; graph18 rest geometry unchanged across variants. Eight cropped native renders (base/diffusion, native/raw, front/back) with reused CBDK helper, inspected: angular axillary fold persists; no clear visual improvement. Influence counts above 1e-8, not a universal Unity limitation. BVH candidates not exact or continuous collisions.

## Root cause and decision
Independent Blender transform audit: for each of the eight tested arm poses, max absolute element difference of Chest and UpperThoracic skin matrices (pose matrix × inverse rest matrix) is 1.5634214e-7. Saved corresponding partition/reverse-control poses differ by at most 5.094803e-7 in vertex Euclidean distance. Thus anterior/posterior distribution between these recipients is effectively unidentifiable in this particular arm-only pose suite. Not evidence that both bones behave equivalently in trunk motion. The shared clavicle-to-arm redistribution worsens worst-case raw compression. Diffusion gives small numerical benefit but adds 262 vertices with more than four influences. No promotion; retain 07N and graph18 comparison, no candidate BLEND saved. Next: inspect distinct bone contributions including torso/scapular poses, distinguish control limitations from geometry before repeating weight tuning. No gait, Unity import, anatomical acceptance or new corrective shapes.

Private archive Geometry_Lab_GL_RIG08H_weight_transform_private.zip: 132 entries, CRC verified, 38531991 bytes, SHA256 9bcb698443ce8249b6fd4dc6266699adbb9aab31a7971d9cd92d0b631f46b74b. Private scripts, logs, arrays and renders, source required separately. No private model, images, coordinates or access links uploaded to public GitHub.
