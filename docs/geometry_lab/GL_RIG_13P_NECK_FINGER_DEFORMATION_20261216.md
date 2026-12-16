# GL-RIG-13P — local neck surface transition and finger skin distribution

Date: 2026-12-16 JST. Status: four verified native research candidates, not production sign-off. Blender 4.4.3 build 802179c51ccc. Reuse GL-RIG-13K helpers and previously independently retrieved GL-RIG-13O full-influence models and palm pose controls. Source manifests verified; prior sources remain unchanged.

## Diagnosis and selection

13O neck collisions concentrated on the anterior/lateral jaw-neck transition rather than the whole neck; in balanced +35° yaw/+20° pitch, 40 contact-candidate vertices concentrated here. Head-owned underside and neighboring neck/jaw-weighted vertices move differently. One connected surface; all edges incident to two faces (balanced).

Captured native positions and linear skin matrices for four presets. Balanced-only screening: 14 neck variants on six training poses and 11 hand variants on three training poses. Compare rest and posed warning counts. Selected bounded local static neck geometry smoothing at 0.003 body-height cap (training BVH candidate pairs 188→0, no new rest warnings), not invasive head/neck weight remap. Selected Gaussian phalanx-center weighting sigma 0.65 mean phalanx length (training edge warnings 60→2 and area 8→0) instead of hand surface smoothing that introduced rest distortion. Preserve each digit's total mass, redistribute only between its three phalanx groups; thumb/non-finger weights unchanged. Locked both settings across four presets before expanded validation.

## Native results

Warnings: edge length ratio <0.5 or >2, triangle area ratio <0.25, relative to each version's own rest; non-shared-vertex BVH candidate overlap pairs, not exact collision certification. Counts sum paired pose occurrences, not unique anatomical sites.

| Test | Paired conditions | 13O | 13P |
|---|---:|---:|---:|
| Neck BVH pairs | 72 | 1528 | 120 |
| Neck edge warnings | 72 | 0 | 4 |
| Neck area warnings | 72 | 19 | 1 |
| Hand edge warnings | 16 | 232 | 10 |
| Hand area warnings | 16 | 35 | 0 |
| Hand BVH pairs | 16 | 0 | 0 |
| Isolated index curl edge warnings | 4 | 10 | 0 |
| Shoulder raise + curl edge warnings | 4 | 145 | 113 |
| Shoulder raise + curl area warnings | 4 | 2 | 0 |
| Jaw -20° BVH pairs | 4 | 1401 | 1368 |
| Jaw -15° with yaw +30° and pitch +10° BVH pairs | 4 | 1183 | 1112 |

- Neck yaw ±20/35/45°, pitch 0/10/20°; hand curl .5/.75/1/1.25. 72 + 16 main paired tests, plus 24 supplementary paired tests covering jaw, jaw+yaw, sidebend, isolated index, shoulder+curl and combined upper/lower body pose. Sidebend and combined-body counts unchanged.
- Neck candidate total reductions 92.1% BVH and 94.7% area, BUT 120 remaining candidate-pair occurrences are new identities compared with baseline; four new edge-warning occurrences and one new area-warning occurrence. Lower_power and tall_athletic each add one compression warning at signed 20° yaw/+20° pitch. New collisions not ruled out. Jaw pose still has substantial distortion; isolated jaw rotation has 18 new candidate-pair occurrences and combined jaw+yaw area 72→75. Reject a complete head/face quality claim.
- Hand edge warnings down 95.7%; no new edge warning identities in the main paired conditions, area and BVH counts zero. Weight changes up to 0.4272, 2396 affected vertices/preset; 8 non-thumb finger chains. Sampled fingertip maximum position difference 0.00909 model units relative to 13O. Same joint angles, unchanged hand rest geometry.
- Additive manual neck rest shape key GL_13P_Neck_Transition default 1, toggle 0–1. 409–487 affected vertices per preset; cap 0.3% height, max displacement 0.023714 model units. Zero static edge/area/BVH warnings relative to source rest on all four. Basis, original shape-key coordinates, driver expressions, topology, original bone binds preserved. Finger weights changed; full-influence source retained separately. Existing 13O shoulder manual keys retained. Native prediction error <1.66e-6 model units, save/reopen exact signatures and rest coordinates.
- Actual evaluated fixed-camera renders inspected; differences are local. Finger surface and jaw/mouth shape remain imperfect. Full facial suite, arbitrary shape values, animated GLB and game/VRChat testing not done. Max skin influences 12. 13N fit4 profile guard is no longer compatible with 13P changed weights; re-fit only after geometry/weights stabilize.

## Private preservation and restore

Filename: `Geometry_Lab_GL_RIG13P_neck_and_finger_deformation_private.zip`
- 8,469,282 bytes; SHA-256 `3148a81d816880855e312e6791553f55b4612e9d37827a3d9e617facf76d670b`
- 29 ZIP members: 4 .blend candidates, reproduction scripts, diagnosis/screen/validation/native metrics and logs, comparison and eight rendered views, README, SHA256SUMS. Large intermediate position/matrix captures regenerate from dependencies and are omitted.
- Uploaded to designated non-shared Geometry Lab Drive, metadata checksum and independent downloaded ZIP byte comparison matched, all 28 internal hashes passed. All four downloaded blends opened and evaluated in Blender 4.4.3 (13,380 vertices, 13,378 faces; finite coordinates).
- Restore via private research-ID lookup and asset catalog, GL-RIG-13P; acquire 13K and 13O for reproduction, verify manifests, run scripts from package README with auto-execution disabled. No private links, raw model data or pictures published to GitHub. No reliance on ChatGPT attachments.

## Next

Jaw/mouth motion and facial weight/surface design are now the dominant unaddressed head issue. Evaluate independently of neck shape. Further refine finger joint geometry and thumb/opposition; defer full game profile re-fit until improvements stabilize.
