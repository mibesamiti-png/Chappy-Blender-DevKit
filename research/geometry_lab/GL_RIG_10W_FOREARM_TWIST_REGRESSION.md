# GL-RIG-10W — elbow extension and forearm twist regression
2026-12-07 JST. Continued 10V. Reused 10R fixed candidate BLEND SHA256 8fbc3424c6c771d5f4ed2396f7826a84de3068fbb117c1e00c3c699fdac198f1 and 10V connected BLEND 045339a1d348d19764b0d0ae0623e5702fe93695f65ebe43477e89a98a50f610. Original 10V ZIP SHA256 a6c7f95da45a6345d1cd5d199cffb2a80dd148b791f378774f8d19f79b7bbc41 matches record. Existing Blender 4.4.3 build 802179c51ccc, Python subprocess. No new geometry, weights, BLEND or rig edits; no private geometry published.

## Method
Two rigs, three existing body presets, five flex-only targets 15/30/60/90/101.093 degrees and eight combined cases at 60/90 with mirrored signed local Y twist commands +/-45 degrees, either entirely lowerarm02 or half each on lowerarm01 and lowerarm02. 78 actual native evaluations. Reuse 10V hinge axis, target proxy flex from each rig rest angle before twist; same-body rest-relative strain. These are axial bone rotation commands, not anatomically calibrated pronation/supination, nor identical measured hand orientations. Connected forearm segments are noncollinear, so distributed twist changes actual proxy flex and wrist position; no compensation applied. Full body nonshared-vertex BVH candidate count, not exact intersection or continuous collision certification.

## Results
Three-body totals (edge/area/BVH):
| Flex only | Fixed | Connected |
|---|---|---|
|15|0/0/0|0/0/0|
|30|0/0/0|0/0/0|
|60|0/0/0|0/0/0|
|90|60/42/0|50/18/0|
|101.093|62/68/162|62/51/76|
For each twist allocation, sum over 3 bodies x 2 twist directions:
| Flex and allocation | Fixed | Connected |
|---|---|---|
|60 split|0/0/0|0/0/0|
|60 distal|0/0/0|0/0/0|
|90 split|96/77/38|82/39/0|
|90 distal|120/84/0|100/36/0|
All 78 measured elbow endpoint gaps zero. Maximum wrist position shift compared to no-twist at same target flex: fixed 1.78813934e-7, connected .01610368282 model units (original upper-arm proxy length 1). Maximum flex target discrepancy .18381155 degrees (connected split twist). Thus connected split comparison is not strictly matched final pose; improvement remains promising but not anatomical acceptance. No twist gain sweep, exact crossing test, continuous motion or other joint regression. Eight actual cropped Workbench images, successful render despite EGL_BAD_MATCH startup warnings. Montage inspected: forearm/hand orientations visibly differ, crease still pinched, some fingertips and upper-arm ends clipped by diagnostic crop; do not infer mesh defects from cut edges. Existing shape key count 52 plus Basis, 152 bones and topology checked on load for each rig. No new saved BLEND or formal adoption. Next move to knee/hip deformation or anatomical shoulder/arm shape rather than repeating elbow scalar tuning. Revisit distributed twist with matched final wrist orientation and anatomical radius/ulna model if warranted.

Private archive Geometry_Lab_GL_RIG10W_forearm_twist_regression_private.zip, 18 entries, CRC passed, 8198645 bytes, SHA256 f277f503edf835b73eb3d8a0a6e6d8a1fd099154b0295fa002a24b0cbb56c0f5. Scripts, 78 posed arrays, metrics, 8 renders and montage, logs, input hashes, README and SHA256SUMS. Sibling 10R/10V BLENDs and 10O/10P assets required. Public aggregate record only; library registration not independently confirmed. No Unity/VRChat validation.
