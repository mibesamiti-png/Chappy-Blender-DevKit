# GL-RIG-08Z — explicit shoulder sectional landmark trial and intermediate poses

2026-12-06 JST. User noted severe unnatural shoulder bending; continue anatomy-first study before engine integration. Existing dedicated local Blender 4.4.3 build 802179c51ccc reused; original 07N digest verified before/after. Reuse 08Y rest arrays, evaluation and CBDK renderer. Independent trial from 07N, not accumulated 08Y geometry or weights. No gait or export work.

## Design
Ten axial cross sections of shoulder/proximal arm measured from triangulated original cage with strict plane crossings; exact plane-through-vertex cases omitted. Explicit anterior, posterior, superior (deltoid cap) and inferior (axillary) extremum targets at the section knots; monotone piecewise cubic interpolation of offset profile, fixed moderate .75 gain selected before pose evaluation. Warp the normalized source sectional coordinates into target bounds, symmetrically, with zero offsets at axial endpoints. This is a fixed-connectivity local sectional redesign pilot, not a true retopology or calibrated anatomical reconstruction. Same displacement applied to all existing shape blocks; weights and bones untouched. 806 vertices changed, max displacement .05713112 model units, original-to-trial rest edge ratio .92912177–1.17921524, min triangulated area ratio .94887688, min normal dot .95798063. At one representative shoulder section depth increased about 16.9%, cap moved superiorly and inferior contour rose. Heuristic targets, not scan-fit.

## Actual evaluation
Original and candidate x eight poses x native/raw = 32 actual Blender evaluations. Native/raw definitions as 08Y (raw disables preserve volume, downstream modifiers and driven keys). Fresh baselines, not copied earlier metrics. Right shoulder down30/60/75/85, forward60, elbow100, combined, neutral. ROI based on dominant shoulder/forearm weights, own-neutral edge ratios. BVH excludes triangles sharing vertices; candidates not exact/continuous intersection certification.

| Pose | Native minimum original/trial | Raw minimum original/trial | Raw severe edges original/trial | Raw low-area ROI triangles original/trial |
|---|---|---|---|---|
| down30 | .8363/.8370 | .7551/.7549 | 0/0 | 0/0 |
| down60 | .7034/.7057 | .4807/.4984 | 5/3 | 0/0 |
| down75 | .6513/.6529 | .3369/.3636 | 25/26 | 0/0 |
| down85 | .6223/.6235 | .2404/.2769 | 30/30 | 9/2 |
| forward60 | .6491/.6519 | .3975/.3684 | 10/12 | 0/0 |
| elbow100 | .6221/.6221 | .3892/.3892 | 23/23 | 2/2 |
| combined | .6764/.6773 | .4165/.4064 | 18/20 | 0/0 |

Down85 whole-mesh BVH native 470→458, raw 502→496; other sampled poses zero for both. 18 actual cropped renders reviewed: static front/oblique/underside plus three intermediate/final angles in native/raw, shared bounds per mode. Rest cap somewhat clearer, raw down85 sharp fold persists; moderate static contour change not sufficient to fix the posed shoulder. No candidate adoption, no modified BLEND saved. Preserve 07N. Do not repeat sectional gain sweeps. Next distinguish bone-chain motion and pose-conditioned surface deformation from rest contour, using existing 07M/08I/08J knowledge; inspect actual joint centers and skeletal motion with surface overlay before deciding on a genuinely different redesign. Anatomy, UV, exact continuous collision and Unity/VRChat untested.

Private archive Geometry_Lab_GL_RIG08Z_shoulder_landmarks_private.zip: 68 entries, CRC verified, 16702547 bytes, SHA256 345fc7be41eb8ace91b81733b494d75bb3d61623379c368ff70195957646a0e8. Includes private design, evaluation, render and montage scripts, source/rest arrays, candidate delta, logs, all metrics, render images and input digest. Original 07N separately required. Public repository receives aggregate evidence only, no private geometry, coordinates, images, BLEND or asset links.
