# GL-RIG-11I — full-body weight budget validation and closure
2026-12-07 JST. Continued 11H. Native Blender 4.4.3 build 802179c51ccc. Prior 11H archive SHA256 324974af63ce5c79b96bd969c0897acde502fd6b7ee9d4f03ee89c9a74eba69a matches record. Reused full 11E BLEND 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 11H fit4 BLEND c2b4e116164dbed9b61d06ff306e88613443c9e89afeda0fa3a29b4412cb6edc, top8 BLEND 1a9d6af9446c83f4e6cf542542d0f59ae12986127f71a27e648b95b5423a0f64. All eight dependency hashes unchanged after evaluation. No private geometry published.

## Method
Four body presets x 16 synthetic static poses x three existing rigs =192 actual native evaluations. Union of 13 prior 11G/11H pose families plus three new commands (side raise, hip turn, wrist spread/partial grasp). Hip axial and flex rotations composed. Not entirely independent holdouts or anatomical calibration. Existing saved BLENDs reopened, topology, 53 key blocks and 152 bones checked. No fitting, weight edits or new BLEND. Same-body rest-relative quad-edge and triangle area warnings, nonshared-vertex BVH candidates. All 72 overlapping full/fit/eight 11H count triplets reproduced.

## Results
| Metric | Full | Fit4 | Top8 |
|---|---|---|---|
| Edge warnings |732|733|732|
| Area warnings |198|198|198|
| BVH candidates |384|384|384|
| Max edge ratio |4.671734018|4.671593542|4.671734018|
| Whole-mesh RMS |0|.00043798979336|.00001682954326|
| Maximum vertex distance |0|.01675863355|.00172518931|
| Nonzero influences |42026|35663|41530|
| Maximum influences |12|4|8|
All 64 top8 individual metric triplets equal full; fit4 edge counts differ in five states, area and BVH counts equal in all states. Equal counts do not imply identical geometry or pairs. RMS pooled over corresponding vertices and all 64 poses including rest. Weight count reduction is not runtime speedup. Deep knee contains 372 baseline candidate pairs; trunk bend 12. Other pose families zero pairs. Six actual Workbench renders of soft trunk twist and neutral overhead (worst coordinate discrepancies for fit4/top8) inspected; differences minor at diagnostic resolution; open jagged crop boundaries deliberate. Shoulder contour remains strained. EGL_BAD_MATCH startup warnings, native render exit 0.

## Decision
Close budget iteration for now. Retain unlimited 11E as research reference, fit4 as lightweight experimental candidate and top8 as high-fidelity candidate. Do not require four everywhere or claim universal engine compatibility. No engine runtime, FBX, continuous motion, exact intersection or anatomical acceptance. Return to natural rest geometry and shoulder/arm contour rather than further budget fitting.

Private archive Geometry_Lab_GL_RIG11I_full_body_budget_validation_private.zip, 19 entries, CRC passed, 22463924 bytes, SHA256 996519c1abfd8e6d36174bf60fc07d85e10b0106442ac06035d1c1c0a23a925a. 192 posed arrays, metrics, scripts, six renders/montage, logs, README and internal hashes. No new BLEND; existing 11H archive required. Public aggregate record only; library registration not independently confirmed.
