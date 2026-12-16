# GL-RIG-11K — upper-arm section continuity pilot
2026-12-07 JST. Continued 11J. Native Blender 4.4.3 build 802179c51ccc. Verified source 11E unlimited BLEND SHA256 9d1dfcbfe3a6729a6a6f56e96136f7e653206383e84f290e7ff797a3f27d08d9, 10O arrays 2b1399ac729bd1ccbff82d80cdd93e99d8f0388c17da89bf490ef896b19754b8, 10P bones 9d5ee0394dd6da791dfcf11de6304d27ffec73152833b4cbf02ed3c0700b7e89, weights 3b91c7290e643021a286f697359e18c9ec2d960670af26c05a5a4cfd036d16c6, 11J archive 66962a0ea37aa8891b811c0d1fea5e680e1fcf55507882a1c72c0b62fe1bfeb5. No private geometry published.

## Method
Intersect triangulated surface with planes perpendicular to original upperarm proxy, reconstruct closed loops from shared intersected edges, select near-axis independent arm loop with fixed center/radius criteria. For all four evaluated body presets first accepted section is .25 on .05 grid in model units (original upperarm proxy length approximately 1). Proximal sections fail independent-arm criteria; no exact continuous separation boundary claimed. Fit angular radial Fourier orders 0–2 with approximate arc-length weights to neutral sections, cubic axial regression; apply half-step radial correction with smooth axial/radial gate to bilateral upperarm. 314 vertices moved, maximum displacement .007730919. One new manual key, default zero; no new bind, weights or topology. No gain sweep or anatomical data fitting. Separate analysis of actual native rest surfaces: mean section radial residual to independently fitted low harmonics over nine sections .35–.75:
| Body | Base | Candidate |
|---|---|---|
| Neutral | .004675625 | .002794835 |
| Soft | .005268465 | .003474939 |
| Athletic | .010014095 | .008312968 |
| Frame | .004677309 | .002796503 |
Maximum absolute relative cross-sectional area change across these 36 section/body comparisons .746844%. These are regularity measurements, not anatomical accuracy or conserved volume.

## Native evaluation
Four body presets x four poses x two variants =32 actual states. Baseline 16/16 metric dictionaries exactly reproduce 11J base. Four-body sums of same-variant rest-relative edge/area/BVH:
| Pose | Base | Section |
|---|---|---|
| Rest |0/0/0|0/0/0|
| Reach |40/8/0|40/8/0|
| Coordinated60 |73/0/0|73/0/0|
| Coordinated95 |137/0/0|136/0/0|
No new rest-relative-to-original edge or area warnings, all BVH candidates zero. Maximum edge ratio unchanged 4.671734018. Six native Workbench crops inspected: very subtle visual differences, shoulder/axillary shape remains unresolved; open cut boundaries intentional. Independent native reopen verifies exact topology (13380 vertices,13378 quads), all 53 original key blocks and weights coordinate/value identical, 54 keys including Basis, 152 bones, 21 valid drivers, athletic95 candidate replay error zero. Numeric subprocess unrelated spreadsheet warmup traceback, exit 0. No anatomy acceptance, continuous movement, exact collision certification or Unity/VRChat validation.

## Decision
Keep optional candidate, not adopted. Independent upperarm section smoothing cannot repair proximal torso-arm branching. Next investigate connected shoulder/axillary surface edge flow and cross-sectional branching geometry, or use existing anatomical landmarks to design a broad transition; do not repeat radial smoothing gains. Preserve unlimited reference.

Private archive Geometry_Lab_GL_RIG11K_upperarm_section_continuity_private.zip, 27 entries, CRC passed, 10530289 bytes, SHA256 90421d3bbf73fa3d7bb5a4e5fc6fdf425edbe3485549383e05bf876e09c592b2. Editable BLEND, field, section analyses, 32 native pose arrays, six renders/montage, scripts, logs, README, dependency and internal hashes. Sibling inputs required for regeneration. Public aggregate record only; library registration not independently confirmed.
