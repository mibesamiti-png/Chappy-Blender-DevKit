# GL-RIG-10L — equal-volume regional allocation pilot

2026-12-07 JST. Continued 10K at 46e55fc5de43c7b9ec4695b1c895c2b4d0a12226. Reused actual 10K arrays SHA256 da8dfa3558d44048f4609b61adca6721e8a5b5b26e0ff1331104ad96645a40a7 and existing Blender 4.4.3 build 802179c51ccc. 10K archive SHA256 49c74060fa7bb12600b40cf4bfa2f0c5501d5cbd8a3d6afdb2b90f599591fbd8 unchanged. No new shape fields; all 44 and 5 base/mapping arrays retained byte-for-byte, same 13380 vertices and 13378 quads. No private geometry published.

## Method
Reuse 21 existing driver formulas. Allocate upper/central/lower field groups of 7/3/11 fields (see private reproducible build script). Uniform multipliers I=(1,1,1), U=(1.5,.85,.65), C=(.7,1.5,.8), L=(.65,.85,1.5). For each group use effective F=nominal F * regional fat multiplier * common scale, effective M=nominal M * regional muscle multiplier * common scale; fixed B=.5. These are heuristic control coefficients, not tissue amounts. For fat family nominal F=.5,M=0; muscle F=0,M=.5; mixed F=M=.4. Solve common scale with 45 bisections against each family's uniform enclosed geometric volume, bounded so all effective inputs in [0,1]. 21 sampled monotonic checks for each path passed; no extrapolation/clamping. This matches total mesh volume only, not independent muscle/fat volume, and does change effective inputs. No new exposed inputs or active regional controller: native evaluation temporarily mutes drivers and applies calculated shape weights; saved neutral BLEND retains all original 21 active drivers and inert JSON text with 11 profiles. Profile switch UI not implemented.

## Results
| Profile | Scale | Volume ratio | Min edge | Max edge | Min area |
|---|---:|---:|---:|---:|---:|
| Fat uniform |1|1.067531|.907418|1.217650|.907567|
| Fat upper |1.2121|1.067531|.876517|1.395949|.876498|
| Fat central |1.1328|1.067531|.915305|1.248825|.915320|
| Fat lower |.7865|1.067531|.926074|1.179710|.925753|
| Muscle uniform |1|1.064577|.945074|1.294920|.943533|
| Muscle upper |1.1047|1.064577|.942280|1.492518|.922976|
| Muscle central |1.2531|1.064577|.945155|1.258258|.943906|
| Muscle lower |.8071|1.064577|.945387|1.250571|.944030|
| Mixed uniform |1|1.095504|.914592|1.346712|.914960|
| Mixed upper muscle/lower fat |.9093|1.095504|.926895|1.380474|.927004|
| Mixed upper fat/lower muscle |.9716|1.095504|.900861|1.338768|.900452|

Max matched volume ratio error 2.22e-15. All 11 numeric states zero edge/area/negative-normal warnings (10D criteria), and all 11 native states zero nonshared-vertex BVH candidates. Max native coordinate error 4.7569013e-7. Independent reopen verified exact topology, 44 keys plus Basis, neutral, 21 valid active drivers, all 11 inert profile records exact, max key error 2.3836403e-7; retained original uniform driver state matched expected 4.1796422e-7. Not collision certification or continuous controls.
Fixed base-coordinate masks shoulder 96, upper arm 276, abdomen 211, thigh 390 vertices. RMS difference versus uniform family:
| Profile | Shoulder | Upperarm | Abdomen | Thigh |
|---|---:|---:|---:|---:|
| Fat upper |.01420|.02077|.00096|.00480|
| Fat central |.00359|.00526|.02209|.00212|
| Fat lower |.00848|.01241|.01047|.00407|
| Muscle upper |.01968|.01876|.00055|.00657|
| Muscle central |.00368|.00351|.00789|.00006|
| Muscle lower |.01423|.01357|.00282|.00491|
| Mixed upper muscle/lower fat |.00500|.00307|.00631|.00277|
| Mixed upper fat/lower muscle |.00419|.00326|.00482|.00357|

16 actual Workbench renders (8 of 11 profiles x front/side), common framing, inspected montage. EGL_BAD_MATCH startup message, exit 0. Abdominal and shoulder differences visible but modest, lower-body/mixed differences weak. RMS is not anatomy or silhouette quality. Existing 10K forms limit visible individual differences; next prioritize improving anatomically grounded local contours and relative regional volume/shape distribution (not further repeated scalar tuning), unresolved chest and navel, and pose/rig compatibility. No new anatomy source or body measurement data acquired. No rig, engine, formal anatomy acceptance, continuous-control certification or operational profile UI.

Private archive Geometry_Lab_GL_RIG10L_regional_distribution_private.zip: 31 entries, CRC passed, 7073876 bytes, SHA256 9d55b0434a405af917937e1ad4dccf49fbf00f4fc4b8c7b0400751f0e2e9c5a0. Editable BLEND, identical full arrays, 11 profile records, numerical/native/readback scripts, metrics, logs, 16 renders and montage, README and internal hashes. Prior 10K BLEND required for regeneration; public record only, no private geometry or images uploaded. Library registration not independently confirmed.
