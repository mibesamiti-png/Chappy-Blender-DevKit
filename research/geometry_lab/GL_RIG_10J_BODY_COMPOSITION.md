# GL-RIG-10J — three-input body composition pilot

2026-12-07 JST. Continued 10I. Reused actual 10I neutral BLEND and candidate arrays SHA256 5a278038be3d2db20b2ef0f2023ae311f73cea809256588305fd841fe8941c6c. Original 10I ZIP SHA256 fb2ca0a03aa13e7257366b78f5c711f3b16e73e89a82c9d295c5aad160322b63 unchanged. All 46 arrays (41 fields and 5 base/mapping arrays) exactly preserved. No new geometry fields; actual Blender native drivers implement three object properties GL_Fat, GL_Muscle, GL_Frame (0..1). Neutral is existing reference body, not zero biological tissue. Frame is limited surface proportion control, not a skeleton or height adjustment. Coefficients are heuristics, not measured physiology. 23 other keys retained manually, but leave at zero for this pilot; driven keys cannot independently be adjusted without driver removal. Adult global/local chest alternatives, breast-volume, navel, legacy thigh/abdomen alternate controls excluded from auto composition because unresolved shape issues or double counting.

## Shared coefficient table
F=fat, M=muscle, B=frame. 
| Field | Weight |
|---|---|
| Chest_Ribcage | .7B |
| Back_Volume | .45B+.35M |
| Pelvis_Width | .8B |
| Forearm_Volume | .5M+.2F |
| Calf_Volume | .55M+.25F |
| Pectoral_Muscle | .35M(1-.35F) |
| GL_Glute_Soft_Volume | F |
| GL_Glute_Muscle_Form | M(1-.25F) |
| GL_Glute_Lower_Contour | .6F(1-.35M) |
| GL_Glute_Upper_Contour | .4M(1-F) |
| GL_Thigh_Soft_Volume | F |
| GL_Thigh_Quadriceps / Hamstrings | M(1-.25F) each |
| GL_Thigh_Adductors / Lateral_Form | .5M(1-.25F) each |
| GL_Abdomen_Soft_Envelope | F |
| GL_Rectus_Three_Pairs | M(1-.8F) |
| GL_Oblique_Form | M(1-.6F) |

At M=1, F=0/.5/1, rectus coefficient 1/.6/.2 and oblique 1/.7/.4. No measured tissue occlusion; attenuation of existing displacement only. Offline input validation finite [0,1]; native custom properties have UI ranges, arbitrary external writes outside domain not evaluated. Fixed neutral/soft/athletic/mixed/large mixed/broad frame previews; no gain sweep.

## Evidence
27 grid states F,M,B in {0,.5,1} evaluated numerically and in native Blender 4.4.3 build 802179c51ccc. All numeric edge/area/negative-normal warnings zero (10D screening thresholds), worst min edge .8916661394, min area .8884540518, max edge 1.5374035294. All 27 actual native BVH nonshared-vertex candidate counts zero. Native actual shape weights vs shared expressions max error 2.3841858e-8, evaluated coordinates vs NumPy max error 4.7569013e-7. 18 valid drivers; 13380 vertices and 13378 quads, exact topology and all existing keys. BVH candidate screen not exact intersection/continuous certification. Independent native reopening of saved neutral BLEND confirmed 41 keys plus Basis, 18 drivers, exact faces and all neutral, max key coordinate error 2.3836403e-7. Four post-load evaluations including interior (.37,.83,.61), all-max, reset; max coordinate error 4.2849943e-7. No extra script execution required for native simple expression drivers in tested launch --disable-autoexec. No custom addon panel yet.
18 actual Workbench renders (six presets x front/side/back), montage inspected. EGL_BAD_MATCH startup warnings, successful exit. Visible lower-body and abdomen differences but modest overall, upper arms and shoulders especially weak, abdomen remains stylized. Enclosed geometric volume ratios neutral 1, soft 1.109106, athletic 1.101280, mixed 1.098884, large mixed 1.192951, broad frame 1.022352. These are model geometric volume ratios not body mass, and soft/athletic are not matched exactly for volume. Next improve distinct silhouette/landmark quality and equal-volume comparison rather than adding sliders; preserve earlier independent controls and unresolved chest/navel research. No rig/pose/engine validation or formal anatomy acceptance.

Private archive Geometry_Lab_GL_RIG10J_body_composition_private.zip: 33 entries, CRC passed, 7689512 bytes, SHA256 62345408aa39c6de6382c679a59c4d06f173758d5230728f55674cd05d445553. Editable neutral BLEND with drivers, all arrays, native/offline/readback code, full metrics, logs, 18 render images plus montage, README, SHA256SUMS. Sibling 10I BLEND/arrays required to regenerate. Public aggregate record only, no private geometry or renders published. Library registration not independently confirmed.
