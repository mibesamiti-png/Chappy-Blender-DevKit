# GL-RIG-10M — shoulder and upper-arm landmark candidates

2026-12-07 JST. Continued 10L. Reused 10L actual arrays SHA256 da8dfa3558d44048f4609b61adca6721e8a5b5b26e0ff1331104ad96645a40a7 and BLEND, original archive SHA256 9d55b0434a405af917937e1ad4dccf49fbf00f4fc4b8c7b0400751f0e2e9c5a0 unchanged. All 49 inherited arrays exactly equal, 44 prior shape fields retained. Actual Blender 4.4.3 build 802179c51ccc. No private geometry published.

## Anatomy and design
References https://www.ncbi.nlm.nih.gov/books/NBK537056/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC11064717/ ; https://www.ncbi.nlm.nih.gov/books/NBK482410/ . Deltoid portions converge at lateral humeral insertion; anterior/posterior arm compartments motivate separate longitudinal contours. References do not provide model-specific measured dimensions. Reuse 10K approximate shoulder-to-elbow axis, smooth radial/lateral gates; front and lateral directions orthogonal to proxy axis. Three deltoid angular masks with different distal taper lengths, separate front biceps and rear triceps profiles with distinct peak positions. No physical muscle model, insertion fit or direct source-morph transfer. Three manual alternative keys (not added to macro drivers), do not stack with previous upper-arm muscle/cap. Support counts 340/138/242, max displacement .098424/.084925/.084968. 47 fields, 21 original drivers unchanged. No extra UI.

## Evidence
Fixed old upper-arm muscle and shoulder cap weights .65, new three weights .6374319987709356 solved by 45 bisections after 21-point monotonic volume check. Pure arm muscle cases matched enclosed total mesh geometric volume ratio 1.0125111008269931 within 4.5e-16; not muscle mass. Fixed base-coordinate regional masks (74 proximal lateral, 28 distal lateral, 32 mid front, 54 mid back). Mean radial projection old/new .045789/.047751 proximal lateral, .012735/.007618 distal lateral, .051427/.043904 mid front, .044875/.042915 mid back. Distal lateral reduction 40.18%; not proof of naturalness. With same extra soft envelope weight .4 mixed cases not exactly volume matched (1.020469/1.020374).
| Case | Min edge | Max edge | Min area |
|---|---:|---:|---:|
| Neutral |1|1|1|
| Old matched |.955458|1.384862|.953428|
| New matched |.944560|1.406625|.934080|
| Deltoid |.921938|1.403316|.899988|
| Biceps |.965982|1.550140|.960749|
| Triceps |.977691|1.554868|.976640|
| New full |.921938|1.684530|.899988|
| New half |.951938|1.307780|.947710|
| Old mixed |.946844|1.527950|.947768|
| New mixed |.929129|1.533040|.904254|
All 10 numeric states zero edge/area/negative-normal warnings (10D screens). All 10 actual Blender depsgraph states zero nonshared-vertex BVH overlap candidates, max coordinate discrepancy 2.3836403162391662e-7. Exact prior topology 13380 vertices/13378 quads. Separate native readback exact faces, 47 keys plus Basis, 21 valid active original drivers, all neutral, prior inert profile text retained; max key and new matched coordinate errors 2.3836403162391662e-7. Not exact or continuous collision certification.
12 actual Workbench renders (6 conditions x front/back) with shared arm crop, full object retained. EGL_BAD_MATCH startup warnings, exit 0. Montage inspected: single candidate views show separable shoulder/front/back bulges; matched combined change remains modest, shoulder apex angular, deltoid-biceps transition weak. New candidate not accepted or substituted into default controls. Next examine shoulder base and local topology/landmark transition or another unresolved body region, rather than repeating gain sweeps; no rig or engine validation.

Private archive Geometry_Lab_GL_RIG10M_arm_landmarks_private.zip: 26 entries, CRC passed, 8278489 bytes, SHA256 21f5814d2b17f7eda93afc4cf92765581b3e86ede5fc0151ced16a5bdf729b20. Editable BLEND, complete arrays, 12 renders and montage, reproducible scripts, logs, metrics, README and internal SHA256SUMS. Sibling 10L arrays/BLEND required for regeneration. Public aggregate record only. Library registration not independently confirmed.
