# GL-RIG-12B — target-ratio inverse solve
2026-12-08 JST. Continued 12A. Actual Blender 4.4.3 build 802179c51ccc. Verified prior archive 1f0aef21d684d93922e7c536a24c9499517bfb7d90e028006219606dd5210380 and source 11T BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6. No private geometry published.

## Method and correction
Reuse 12A additive deformation maps and solve five normalized coefficients by bounded nonlinear least squares. Five target measurements: hip-ankle vertical span, upperarm-root separation, hip separation, upperarm fraction of two arm segment lengths, thigh fraction of two leg segment lengths. Targets derived from corresponding isolated parameter maps, not external anthropometry or arbitrary requested lengths. First solve used old 10P landmark metadata: maximum predicted baseline-normalized errors 1.941/2.555/1.376% before solve and <1e-6% after, but actual native measurement residual up to .7064%. Discarded that run and extracted actual source BLEND bind heads, retaining original field centers. Corrected targets and solver then evaluate three compound configurations. Final pre-solve max errors 1.625700/2.325866/1.259007%; original coefficient bounds +/-1 compromise errors 1.547181/2.162525/.241132%. Extended bounds +/-2 achieve numerical residual <1e-6%, largest used absolute coefficient 1.261379. Native measurement maximum residual .000005783% (baseline-normalized). This is a research extension beyond previously tested coefficient bounds, not general feasibility or safe extrapolation. No matched end-effector trajectories.

## Native results
80 final states (five bodies, four variants, four poses), plus 80 discarded initial states. Final five-body totals edge/area/BVH:
| Pose | Base | Long/wide | Short/narrow | Mixed |
|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|66/32/0|102/52/28|69/35/0|
| Step |41/29/0|29/23/0|51/32/28|31/24/0|
| Reach |51/13/0|47/9/0|55/24/0|48/11/0|
Short/narrow BVH candidates still localized to left knee (nonshared-vertex BVH, not exact intersections). 20 baseline arrays reproduce 12A exactly in initial pass; final source and baseline commands unchanged. Bind error <=2.29e-7 and neutral map error <=1.46e-6 model units. Independent reopening of three final BLENDs verifies exact transformed key blocks, topology and original weights, 152 bones, 25 original valid drivers and mixed combined replay error zero. Eight final native Workbench images inspected, broad proportion differences visible; diagnostic material coverage is not clothing. Render EGL startup warning, exit zero. No production adoption, continuous values, anatomy acceptance, deep flexion or engine validation.

## Decision
Use current bind measurements as solver authority, not stale metadata; preserve original maps and record rejected initial solver run. Ratio accuracy alone does not resolve existing knee deformation. Next prioritize explicit joint-aware leg deformation or feasible target constraints, not more coefficient sweeps.

Private archive Geometry_Lab_GL_RIG12B_target_proportions_private.zip: 39 entries, CRC passed, 30872179 bytes, SHA256 ba3ae44cc7f45fb0e0ab32215ce5f69971b73f3577e25057fed4ff1c4460e06c. Three editable BLENDs, final 80 native arrays, actual bind measurements, solve scripts, discarded initial metrics, final images, logs, README, checksums. Source dependencies omitted, hashes in inputs.json. Public aggregate record only; library registration not independently confirmed.
