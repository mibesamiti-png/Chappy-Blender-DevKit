# GL-RIG-11Z — independent limb segment proportions
2026-12-08 JST. Continued 11Y, independently from 11T. Native Blender 4.4.3 build 802179c51ccc. Verified prior 11Y archive SHA256 6ec55076c325622fddc8f81cebcf877581f8428d6911c3cf495fb51839768284 and 11T source BLEND 5b921be54361e204f5cf8d4cc014df90e9a60f1887bd5fbe40e49cfbabb829b6; same 10O arrays and 10P metadata hashes as 11Y. No private geometry published.

## Method
Bilateral independent arm and leg fields along the proximal-to-distal endpoint chord, compact axial smoothstep envelope centered at the intermediate joint, spatial gate by distance to piecewise centerline and side. Fixed shifts +/-0.10 arm and +/-0.15 leg model units. Apply to every absolute shape key and bind head/tail, project old roll reference, restore original connections. No weight, topology or driver edits. Left joint-to-joint length proxies: upperarm +9.5504/-9.4158%, forearm -9.4611/+9.5988%; thigh +8.0874/-8.0844%, shin -8.9168/+8.9213%. Left rest wrist and ankle heads exactly unchanged; height drift <=4.77e-7 model units. Endpoint positions in posed states not matched. Nonlinear transform of absolute keys does not commute with arbitrary shape blending. Fixed variants, not live sliders; no anatomical measurement.

## Native results
Five bodies x five variants x four static commands =100 states. Twenty base arrays exactly reproduce 11Y. Five-body sums edge/area/BVH:
| Pose | Base | Long upperarm | Short upperarm | Long thigh | Short thigh |
|---|---|---|---|---|---|
| Rest |0/0/0|0/0/0|0/0/0|0/0/0|0/0/0|
| Combined |82/42/0|82/43/0|83/42/0|82/43/0|82/42/0|
| Step |41/29/0|41/29/0|41/29/0|41/30/0|41/29/0|
| Reach |51/13/0|51/14/0|52/13/0|51/13/0|51/13/0|
All 20 candidate comparisons to original same-body rest zero edge/area threshold warnings, edge ratio range .751949–1.256516. All 100 nonshared-vertex BVH counts zero, not exact intersection certification. Bind error <=1.689e-7, neutral rest-map error <=1.433e-6. Independent reopen of four BLENDs: exact topology, 57 transformed key blocks including Basis, unchanged weights, 152 bones, 25 valid original drivers and mixed combined replay error zero. Ten native Workbench renders inspected: subtle differences in full-body silhouette, diagnostic material coverage not separate clothing. EGL_BAD_MATCH startup warnings, all native processes exit zero.

## Decision
Preserve independent candidates, not formal adoption. Minor warning regressions for three variants, deep elbow/knee flexion untested. Do not repeat gain sweeps. Next consider common proportion generator with combined controls and explicit endpoint/pose semantics, or anatomically grounded hand/foot sizing. No continuous movement, anatomy acceptance, exact crossing or engine validation.

Private archive Geometry_Lab_GL_RIG11Z_limb_ratios_private.zip: 32 entries, CRC passed, 39534041 bytes, SHA256 b1f0685d9234c27e003a4013b6005c6d6644981fe56dc87e46e1ad7bebc34fc9. Four editable BLENDs, 100 pose arrays, scripts, metrics, ten renders/montage, logs, README and internal hashes. Four source inputs from prior working dependencies required for regeneration, exact hashes in inputs.json. Public aggregate record only; library registration not independently confirmed.
