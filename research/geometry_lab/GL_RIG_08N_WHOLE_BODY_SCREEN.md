# GL-RIG-08N — whole-body deformation screening and next-region selection

2026-12-06 JST. Reuse dedicated local Blender 4.4.3 build 802179c51ccc, original adopted 07N (21,506 vertices, 21,504 quads, 62 bones); SHA256 before/after identical. No environment-route change, new model, or gait work. Reuse 07N pose/reset and BVH helpers and CBDK renderer. Move away from repeated shoulder tuning after 08M.

## Method
13 poses including neutral, shoulder down85, elbow bend100, forearm twist75, wrist45, hip90, knee105, ankle30, distributed spine bend/twist, neck turn/bend and combined upper/lower pose; two modes, 26 actual Blender evaluations. Raw linear disables preserve volume, post-armature modifiers and driven shapes; no four-influence trimming. Direct rest-axis joint rotations are diagnostic inputs, not verified anatomical ROM. Assign each edge/triangle to the region with the largest sum of its corner vertices' deform-group weights, grouped into pelvis, thigh, shin, foot, spine, shoulder, forearm, hand, fingers and neck/head. No calibrated anatomical boundaries. Compute edge ratios and triangle area ratios relative to same-mode neutral; compression <.5, stretch >1.8, triangle area ratio <.25 are screening heuristics. BVH candidates exclude shared vertices, not exact/continuous intersection certification.

## Results (whole mesh)
| Pose | Native min edge ratio | Raw min edge ratio | Native/raw severe edge counts | Native/raw low area triangle counts | Native/raw BVH candidates |
|---|---:|---:|---:|---:|---:|
| Shoulder85 | .62225 | .24037 | 0/30 | 0/9 | 470/502 |
| Elbow100 | .62214 | .38918 | 0/23 | 0/2 | 0/0 |
| Wrist45 | .72043 | .65674 | 0/0 | 0/0 | 0/0 |
| Hip90 | .44032 | .17778 | 29/50 | 13/55 | 0/46 |
| Knee105 | .40666 | .17422 | 30/78 | 0/56 | 0/0 |
| Ankle30 | .75595 | .72662 | 0/0 | 0/0 | 0/0 |
| Spine bend | .58893 | .58720 | 0/0 | 0/0 | 0/0 |
| Neck bend | .57697 | .58304 | 0/0 | 0/0 | 0/0 |
| Combined | .54446 | .35190 | 0/76 | 0/4 | 0/0 |

Raw hip90 max edge ratio 2.65053 (native 1.73161). Raw knee105 severe edges split thigh 40 and shin 38. All other poses zero BVH candidates in both modes. Six cropped renders (hip90, knee105, neck bend, each native/raw with fixed shared camera per pair) reviewed: knee and hip transitions show stronger pinching without native corrections; neck profile also stylized but no equivalent strong compression signal in this limited screen. EGL warning if present is not evidence of failed renders; six output PNGs verified. No finger flexion pose, static anatomical acceptance, pose sampling coverage, UV, Unity import/runtime, or contact certification. Region labels and extrema are not a full visual quality score.

## Decision
Do not adopt any change; 07N unchanged. Prioritize lower limb: hip compression/stretch and raw overlap, knee compression. For next study use previous 07O–07Q knee shape/pivot/weight/patella findings from archive rather than repeat those candidate sweeps. Apply 08J edge-decomposition knowledge and evaluate game-oriented linear-skinning knee contour/weight strategy with existing native comparison. The choice is provisional, not an anatomical ranking. Shoulder remains open but paused. 

Private archive Geometry_Lab_GL_RIG08N_whole_body_screen_private.zip: 41 entries, CRC verified, 9604648 bytes, SHA256 ed459ae04524439c36784494058f7b641f43d380897fe03959392cba19cc3b10. Contains scripts, metrics, logs, private evaluated arrays and renders; original 07N required separately. Public repository receives only aggregate results and method, no private mesh, coordinates, image, BLEND or links.
