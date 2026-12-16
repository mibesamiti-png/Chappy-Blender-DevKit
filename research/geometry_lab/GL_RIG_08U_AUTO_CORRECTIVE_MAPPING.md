# GL-RIG-08U — automatic angle extraction and corrective coefficient mapping after FBX import

2026-12-06 JST. Existing isolated Blender 4.4.3 build 802179c51ccc reused; 07N SHA256 check passed. Reuse 08T private FBX and source reference arrays, 08S pose manifest. No source FBX edit, new anatomy, rig or weight change. Separate imported Blender process, original FBX has no drivers. No new render: mapping objective evaluated numerically.

## Method
Use the imported rest-local joint frame and explicit flexion-axis calibration. Compute parent-relative current rotation, then remove parent-relative rest rotation: q_delta = inverse(q_rest_local) * q_current_local. Project the unit quaternion vector onto the calibrated unit axis, obtain signed twist as 2 atan2(projected vector, scalar), wrap to [-180,180). Sign convention per joint. For known swing-then-flexion convention this recovers flexion; not an arbitrary anatomical Euler decomposition. Map angle to independent piecewise-linear corrective coefficients (hip knots 0/45/75/105, knee 0/45/90/120), clamp outside anchor range; no extrapolation. At most two adjacent keys active per joint. Stage coefficient computation before writing values; invalid/singular input raises, no runtime fallback or stale-value recovery claimed.

Generic implementation and synthetic tests: [angle_kernel.py](corrective_mapping/angle_kernel.py), [test_angle_kernel.py](corrective_mapping/test_angle_kernel.py). Run python -m unittest -v test_angle_kernel in that directory. Four actual tests passed; quaternion hemisphere sign, known swing-twist, interpolation continuity on sampled scalar grid, invalid input/180-degree swing singularity. No private calibration vectors or mesh included.

## Actual Blender result
20 replay poses reapply 08T bone transforms, compare independent auto-extracted angles and coefficients with known commands and hand-assigned coefficients. 10 fresh imported-rig poses constructed directly in rest-local frames, with pelvis and root perturbations, asymmetric bilateral angles, abduction, pure abduction, negative flexion and angles beyond final knots. Fresh manual coefficient reference uses known authored angles, not anatomy target or independent engine. Both automatic and manual mesh evaluated for each pose (60 evaluations in final run).
- 30/30 poses met angle error <.001 deg, key coefficient error <.0001, auto/manual vertex max <2e-5 model units.
- Actual maximum angle error 3.356638293894321e-5 degrees.
- Actual max key coefficient error 1.1288135387532705e-6 (0–1).
- Actual max auto/manual vertex difference 4.915124925881322e-7 model units.
- 20 replay auto vs 08T source max 3.032003769070917e-6 model units.

No new adopted model. This confirms mapping for the calibrated imported skeleton and specified rotation convention only. No arbitrary twist/scale, temporal runtime, Blender driver transfer, anatomy, Unity or VRChat acceptance; out-of-range clamping not proof of appropriate deformation. Next distinguish ordinary Unity runtime implementation from VRChat supported avatar mechanisms; evaluate target platform constraints before implementing more mapping, and use actual engine when available. Existing correction deltas unchanged.

Private archive Geometry_Lab_GL_RIG08U_auto_corrective_private.zip: 9 entries, CRC verified, 9431 bytes, SHA256 b3b2681401a5fe179c97af1c083262b46b8758ad831fbefde69af9ab09d7e2d2. Scripts, logs, metrics with private calibration, dependency hashes, README. Requires 08T FBX/source arrays and 08S pose manifest. No private model, geometry, axes, image, BLEND, FBX or asset link uploaded publicly.
