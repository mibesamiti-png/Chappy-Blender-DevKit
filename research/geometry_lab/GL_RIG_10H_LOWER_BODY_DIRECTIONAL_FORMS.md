# GL-RIG-10H — lower-body directional form pilot

2026-12-07 JST. Continued 10G. Reused recovered private 10F candidate arrays (SHA256 fd1309777d4be7d2281944fdf02b5ac3ca1e2b2d595969ec95495060d86f7a64) and 10G dedicated Blender 4.4.3 build 802179c51ccc. Existing 10F/10G ZIP SHA256 unchanged. All 28 original arrays (mesh, mapping, 23 displacement fields) exactly preserved. Added 9 independent fields, 32 total. No private geometry published. Anatomy-inspired heuristic shapes, not physical tissue modeling, measured anthropometry, or direct transfer of MakeHuman lower-body target data. 10C reference rationale retained; no new external anatomy source acquired in this round. Raw source DNS remained unavailable. Prior chest candidates and limitations remain.

## Method
Use actual recovered body coordinate frame, bilateral smoothstep masks, separate posterior glute lobes, upper/lower contour displacement, and reference-section-derived thigh center and radii sampled on seven approximate horizontal levels. Use angular masks for anterior/posterior/medial/lateral thigh form and smooth longitudinal taper; fixed manually chosen amplitudes. No gain sweeps. Do not mix new alternative thigh soft-volume with legacy Thigh_Volume; preserve alternatives. No inferred sex-exclusive controls.
| Field | Support vertices (>1e-7) | Squared displacement share lateral/depth/vertical % |
|---|---:|---|
| Glute soft volume |348|13.9/86.1/0|
| Glute muscle form |376|8.5/86.3/5.1|
| Glute lower contour |292|0/17.9/82.1|
| Glute upper contour |376|0/14.8/85.2|
| Thigh soft volume |618|53.6/46.4/0|
| Thigh quadriceps |296|1.4/98.6/0|
| Thigh hamstrings |302|1.3/98.7/0|
| Thigh adductors |308|99.1/.9/0|
| Thigh lateral form |290|98.9/1.1/0|
Axis shares do not measure tissue mass or actual volume; upper/lower fields have opposite predominant vertical directions. Shape differences not compared at equal volume.

## Actual native results
13380 vertices, 13378 quads, mesh.validate unchanged, two faces per edge. 17 static cases (base, legacy thigh, 9 new individual fields, 6 combinations); NumPy and actual Blender depsgraph comparison, max absolute coordinate discrepancy 2.838161e-7. All 17 zero edge/area/negative-normal warning counts and zero nonshared-vertex BVH overlap candidates. Same screening criteria as 10D–G, not exact collision, continuous slider or anatomy acceptance.
| Combination | Min edge | Max edge | Min area |
|---|---:|---:|---:|
| Soft |.908870|1.286511|.898929|
| Athletic |.971382|1.419872|.976686|
| Mixed |.973552|1.349342|.979657|
| Lower contour |.878655|1.250103|.880314|
| Upper contour |.965037|1.222527|.978116|
| Wide pelvis + soft |.955039|1.298966|.965791|

Independent native readback of saved neutral editable BLEND: exact face indices, 32 shape keys plus Basis, all zero weights, max coordinate discrepancy 2.383640e-7. 24 final actual Workbench renders (base, soft, athletic, mixed, lower contour, upper contour; front/side/back/oblique) inspected in montage. Initial 18 renders showed cropped hand fragments; corrected crop excludes those, final 24 kept. Preview cuts intentionally open; full mesh closed. Runtime emitted EGL_BAD_MATCH but finished successfully. Modest distinct form changes visible, but soft/athletic silhouette separation remains weak; upper/lower contour changes subtle and no verified muscle-specific landmarks or fold mechanics. Do not adopt solely on numeric scores. Next compare at equal body-volume change, improve anatomy-informed transition and distinct distributions, and continue abdominal/navel transfer and chest-wall research. No rig/pose/engine validation.

Private archive Geometry_Lab_GL_RIG10H_lower_body_forms_private.zip: 39 entries, CRC passed, 8652472 bytes, SHA256 d5a4a3cc116244b403ef889ecb84cd89163b6fa2aa927ac729ac35abcb7b285f. Editable BLEND, complete arrays, 24 final renders and comparison montage, build/validation/readback scripts, settings, numerical/native metrics, logs, README and internal SHA256SUMS. Reproducible from sibling 10F arrays and pinned runtime; source generation script included. Public aggregate record only. Library registration not independently confirmed.
