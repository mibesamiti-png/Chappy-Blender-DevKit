# GL-RIG-09K — A-pose rebinding sensitivity pilot

2026-12-06 JST. Anatomy-first; engine integration deferred. Reused dedicated local Blender 4.4.3, original 09I independent shoulder model, 09J evaluation concepts and CBDK rendering helper. Original 07N and dependency digests verified before/after. No original model edit.

## Method
Bake actual linear-skinned 09I lowering35 surface into a new rest mesh, rotate upper-arm rest bone by 35 degrees about model Y, preserve joint head, bone length, connectivity and vertex weights. Compare T bind and A35 bind at 11 identical absolute bone orientations each, including raised20, forward60 and mixed directions. Actual quaternion and pivot agreement asserted at each pose, new rest mesh reproduces baked A35 within 2e-6 model units. 582 vertices, 536 quads, two influences maximum. This is rebinding a previously deformed shape, NOT independently sculpting a relaxed A-pose. Evaluate both common original T rest ratios and own-bind ratios to avoid denominator bias. Same fixed 09I transition ROI. No corrective shapes/smoothing. BVH pairs exclude shared vertices, not exact/continuous collision certification.

## Actual results
22 Blender pose evaluations; 16 rendered mesh views using common camera bounds. 
| Pose | Min edge ratio common T reference Tbind/Abind | Min edge ratio own bind Tbind/Abind | BVH candidates Tbind/Abind |
|---|---|---|---|
| T | 1/.89573 | 1/.66001 | 0/0 |
| A35 | .60265/.60265 | .60265/1 | 0/0 |
| down60 | .37338/.35924 | .37338/.59611 | 0/0 |
| down75 | .34892/.26797 | .34892/.44465 | 59/31 |
| down85 | .38759/.26724 | .38759/.44344 | 56/51 |
| forward60 | .25669/.25792 | .25669/.23842 | 0/0 |
| down75 forward45 | .45851/.33118 | .45851/.48906 | 54/54 |
| raised20 | .74601/.60353 | .74601/.44115 | 0/0 |

Common-reference low-area triangles at down85 1→2, forward60 3→6, down75 forward45 1→6. Same pose A35 maximum vertex difference 2.92e-7, T return max .03232 model units; non-rigid blended transforms do not generally compose to identity. Images show persistent shoulder kink and pinching, modest silhouette change. No adoption; retain 09I and 07N. A35 editable BLEND saved privately. No anatomical acceptance or full-body integration. Do not repeat bind-angle or weight parameter sweeps; next consider independently constructed relaxed-pose shoulder with explicit anatomical surface landmarks and direct shape comparison, or pause shoulder trials if no distinct design is justified. Engine tests deferred.

Private archive Geometry_Lab_GL_RIG09K_A_pose_rebind_private.zip: 27 files, CRC verified, 4348832 bytes, SHA256 15cb6aec97bfc15f19df9145214f8ab390da955d47c05e9dd268132578d8e873. Includes editable neutral BLEND, scripts, logs, metrics, arrays, 16 renders, montage and dependency hashes. Requires 09I and existing local runtime for reproduction. No private mesh, coordinates, images, BLEND or links uploaded publicly.
