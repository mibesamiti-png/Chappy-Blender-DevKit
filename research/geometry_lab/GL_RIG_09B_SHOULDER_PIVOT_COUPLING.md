# GL-RIG-09B — shoulder pivot coupling with held orientation

2026-12-06 JST. Continue anatomy-first work. Reuse dedicated local Blender 4.4.3 build 802179c51ccc, 09A evaluation and 08Z CBDK renderer. Original 07N digest verified before and after. No original geometry, rest skeleton, weights or drivers modified on disk.

## Method
Use original quaternion drivers in all variants; do not apply 09A coefficient trial. Compare original, scapula-only (same heuristic .2 * lowering angle around model Y as 09A), and coupled. In coupled, transport the rest upper-arm head as a virtual glenoid point using scapular proxy deformation. Set upper-arm head halfway between original clavicular endpoint and transported point, by translating disconnected pose bone in parent/rest-local frame. Preserve original upper-arm rotation; actual quaternion orientation difference reported zero in 48 conditions. Translation target error asserted <2e-5 model units. This is a sensitivity probe, not an anatomical linkage; deliberately allows a gap from clavicle endpoint, no forward-specific scapular rotation. In pure forward pose, stationary proxy target pulls toward rest point.

## Actual results
Three variants × eight poses × native/raw = 48 Blender evaluations. Same raw mode and dominant shoulder/forearm ROI as 09A. BVH overlap candidates exclude shared vertices; not exact/continuous intersection certification.
| Pose/mode | Minimum edge ratio original / scap-only / coupled | BVH original / scap-only / coupled |
|---|---|---|
| down60 raw | .4807/.4807/.5181 | 0/0/0 |
| down85 native | .6223/.6222/.6278 | 470/470/308 |
| down85 raw | .2404/.2404/.2921 | 502/502/364 |
| forward60 native | .6491/.6491/.6260 | 0/0/0 |
| forward60 raw | .3975/.3975/.3451 | 0/0/0 |
| down45 forward35 raw | .4599/.4599/.4691 | 0/0/0 |
| down65 forward20 raw | .4165/.4165/.4560 | 0/0/0 |
| down75 forward45 raw | .4099/.4099/.4541 | 70/70/46 |

Down85 raw low-area ROI triangles 9/9/2; severe edges 30/30/28. Forward60 raw severe edges 10/10/13. Coupled upper-arm head translation and clavicle endpoint gap coincide, maximum about .0365 model units (down85). Eight actual cropped Blender renders reviewed with paired common bounds: down85 front and forward60 oblique, native/raw. Small axillary opening improvement but pronounced fold and unnatural shoulder contour persist. No anatomical acceptance, no adoption or saved modified BLEND. Next examine constrained shoulder-girdle linkage that preserves clavicle endpoint continuity and arm orientation, with direction-specific scapular motion, rather than extending translation gain sweep. Preserve 07N. Unity/VRChat deferred.

Private archive Geometry_Lab_GL_RIG09B_shoulder_pivot_coupling_private.zip: 19 entries, CRC verified, 12248762 bytes, SHA256 808b0088538e6266649ab49c5f9e988d43852406682c6707f2da500c390e2cfa. Includes private evaluation/render/montage scripts, pose arrays, metrics, logs, images, source digest and reproduction instructions. Original 07N required separately. Public record aggregate only; no private mesh, coordinates, images, BLEND or asset links.
