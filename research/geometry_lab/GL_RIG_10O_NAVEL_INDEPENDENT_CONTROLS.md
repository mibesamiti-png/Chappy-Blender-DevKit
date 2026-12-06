# GL-RIG-10O — independent navel depth and translation candidates

2026-12-07 JST. Continued 10N. Reused actual 10N arrays SHA256 1a7ffabc2e405e5ef5db29d6151bb13c7d228a454de6842835a6131bd85efe10 and editable BLEND. Source ZIP SHA256 79011193b9c24e3ed41d59969fb94b14f85c554cbbfa058f0973ab475e1ae8b5 matches 10N. All 53 existing arrays exactly preserved (48 fields plus 5 base/mapping arrays). Four manual alternative keys, 52 fields total; 21 prior drivers unchanged. No private geometry published.

## Method
Investigated source coupling before implementing 10E harmonic correction. Actual source-mapped 10I depth targets contain both tangential X/Z and depth Y displacement. New candidates keep all original Y components exactly and set X/Z components to zero. Core 19 source-mapped vertices; inner 9 retain full inward/outward displacement magnitudes .02723902394/.01230149468 model units. This is an axis-aligned separation, not normal transport or physical modeling. Navel center Z median of inner 9. Height candidate uses smoothstep product over |x|, |z-center| and anterior Y; fixed .055 vertical magnitude, 67 supported vertices including core, all 19 core vertices have gate 1 (rigid vertical translation of core alone). Existing width field unchanged. No gain sweep or topology changes. Do not stack opposing controls or old/new alternatives. 10E harmonic method not applied; original anatomy and chest strain remain open.

## Numerical and native evidence
Three abdominal backgrounds (neutral, soft envelope=1, athletic rectus three-pair and oblique=1); for each, two depth directions, three height settings (none/up/down), width off/on, old and new. 36 old + 36 new + 3 background-only = 75 states. All selected coefficients 1. Metrics relative to original mesh, fixed triangulation, same exploratory 10D screening.
| Metric | Old 36 | New 36 |
|---|---:|---:|
| States without warnings |12|36|
| Worst minimum edge ratio |.330296513|.660586839|
| Worst maximum edge ratio |2.261827902|1.971518774|
| Worst minimum triangle area ratio |.347915759|.671365695|
| Edge warning sum |20|0|
| Area warning sum |0|0|
| Negative normal dot warning sum |37|0|
Negative normal dot is not proof of inversion; sums across cases are not unique vertices or triangles. All 75 actual Blender 4.4.3 build 802179c51ccc depsgraph states zero nonshared-vertex BVH overlap candidates, coordinate discrepancy versus NumPy <=2.3836403162391662e-7. Exact 13380 vertices/13378 quads. Independent native reopening confirmed exact faces, 52 keys plus Basis, all neutral, 21 valid active drivers, prior regional profile text retained, max key and candidate evaluation coordinate errors 2.3836403162391662e-7. No exact or continuous collision certification.

12 actual Workbench renders (neutral inward, soft outward/up/wide, athletic inward/down; old/new x front/oblique) inspected in montage. Existing concavity/protrusion visible, rim contour changes and new inward opening looks wider/less sharply delineated, surface still angular, stylized rectus remains. Do not claim equivalent visual anatomy or automatic acceptance. EGL_BAD_MATCH startup warning, render exited 0. No rig/pose/engine validation, continuous sliders or production adoption. Future work should assess actual local rim topology and abdominal muscle contours rather than repeated numerical tuning; shift to unresolved chest wall or pose compatibility as appropriate.

Private archive Geometry_Lab_GL_RIG10O_navel_independent_controls_private.zip: 26 entries, CRC passed, 8819190 bytes, SHA256 c6289bd227b06882689c13a2bd4cc1b80d1318d01d28fa1d7ee4ebeac3b64013. Editable BLEND, complete arrays, scripts, native/numeric/readback records, 12 images plus montage, README and internal SHA256SUMS. Prior 10N arrays/BLEND needed to regenerate. Public aggregate record only. Library registration not independently confirmed.
