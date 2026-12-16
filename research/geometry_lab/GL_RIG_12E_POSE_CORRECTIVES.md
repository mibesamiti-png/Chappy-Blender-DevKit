# GL-RIG-12E — knee pose-driven corrective shapes
2026-12-08 JST. Continued 12D. Actual Blender 4.4.3 build 802179c51ccc. Verified 12D ZIP a5c7547b79199e4aa1bbb8e63eee70bbcbc1de93ebd02cec2be48a435841faf4; short source 3fa21078bb71e5d357c4993af821031e478b27571b6702a51683dfe28f1a2929, corrective source 8e3a36a8b022b6a07c7ab9bda01ca1542b71d22afcaa7d48475fda67c5348c29. Public aggregate only.

## Method
At neutral morphology derive post-armature displacement from 12D short corrective versus short LBS at 60/90/110 sagittal commands independently on each knee. Invert normalized per-vertex LBS linear matrix on same-side compact regional support. Six relative shape keys, 275–279 supported vertices per field, maximum inverse matrix condition 1.583, peak field norm .0839691 model units. Ignore displacements <=1e-6 and opposite side. Six drivers based on local quaternion scalar and vector projection onto sagittal axis, piecewise linear interpolation from zero rotation and clamp at last knot. Not general swing/twist decomposition, no contact solve or physical tissue model. No weight/bind/topology changes, no modifier on candidate beyond original stack. Neutral training left key reconstruction residual against 12D correction <=.000920 model units (not exact). Five bodies x thirteen static commands x two variants =130 actual native states, including nontraining 45/75/100, right90 and both90. Forty overlapping short baseline arrays exactly reproduce 12D. All five rest coordinate arrays exactly equal short source.

## Results
Five-body aggregate edge/area/BVH:
| Pose | Short | Pose shapes |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Combined |102/52/28|117/49/0|
| Step |51/32/28|66/29/0|
| Reach |55/24/0|55/24/0|
| Knee30 |0/0/0|0/0/0|
| Knee45 |15/8/0|18/0/0|
| Knee60 |51/32/28|66/29/0|
| Knee75 |58/37/167|59/41/123|
| Knee90 |57/48/242|46/41/227|
| Knee100 |50/46/301|31/29/273|
| Knee110 |47/50/343|25/29/325|
| Right90 |57/47/212|46/29/200|
| Both90 |104/95/454|82/70/427|
Nonshared-vertex BVH candidates, not exact intersections. Six actual Workbench knee crops inspected: small visible differences, deep posterior compression remains, ends deliberately open. EGL_BAD_MATCH startup warnings, all native processes exit zero. Independent reopen verifies original 57 key blocks exactly retained, 63 total including Basis, unchanged weights/topology/bind endpoints, 152 bones, 31 valid drivers with 25 original expressions/paths unchanged, mixed combined replay error zero, reset all new values zero.

## Decision
Retain independent candidate as evidence of portable shape representation feasibility, not production adoption or actual runtime portability. Moderate angle strain and deep collision remain; stop repeated knee-specific tuning and return to broader morphology or integration/export architecture. Quaternion driver semantics are limited to tested sagittal commands; continuous motion, arbitrary rotations, anatomy and engine export unverified.

Private ZIP Geometry_Lab_GL_RIG12E_pose_correctives_private.zip: 25 entries, CRC passed, 24075702 bytes, SHA256 cbdf11386941ea2cb72dab41e5df9cb477c585d757c25b7af96184fd54db93d1. Editable BLEND, six fields, 130 native arrays, scripts, metrics, six renders/montage, logs, README and hashes. Source inputs omitted, exact dependencies in inputs.json. No private geometry published; library registration not independently confirmed.
