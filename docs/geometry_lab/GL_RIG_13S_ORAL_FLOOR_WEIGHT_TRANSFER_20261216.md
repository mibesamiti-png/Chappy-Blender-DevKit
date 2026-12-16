# GL-RIG-13S — Oral-floor weight transfer (experimental)
Date: 2026-12-16 JST. Status: **deformation prototype PASS; visual promotion HOLD**.

## Objective and method
Continue GL-RIG-13R (record commit f5ccfc94f776f07f2a48d2e71985376d958e9d8e) without changing the separate oral component geometry or body topology. Restore the private source from Drive and verify source manifests. Capture actual poses and cavity-floor ray hits; lower oral contact vertices lie on the sampled floor. Use the mirrored union of 45 contact seeds and a bounded, tapering geodesic field. Transfer a portion of nonjaw weights to jaw, preserve existing jaw-family contributions, and adaptively limit local strength against edge and area warnings. A direct strong transfer removed collisions in the balanced pilot but introduced strain flags; it was not selected. Lock 61 cavity vertices, radius 0.06 in normalized model units, initial transfer fraction 0.50 and adaptive reduction; scale 13R's residual lower-oral offset curve to 0.20.

## Native verification
Blender 4.4.3 build 802179c51ccc; 4 body presets × 16 conditions = 64. Positive jaw opening 0–30°, including intermediate angles and combined neck/head poses. Topology 13,380 vertices / 13,378 quads and oral meshes (2,760 vertices), previous shape-key data, body drivers and bone bind transforms preserved. Outside selected weight field the evaluated coordinates and weight entries are exact. Rest component-coordinate residual <=4.77e-7 model units. Weight sum drift <1e-7.

| Measure | 13R | 13S |
|---|---:|---:|
| Maximum helper translation (model units) | 0.039406 | 0.007881 |
| Edge-ratio flag events | 643 | 643 |
| Area-ratio flag events | 23 | 23 |
| Nonshared-vertex body BVH pair events | 0 | 0 |
| Oral/body BVH candidate pairs | 0 | 0 |
| Majority-inside samples | 0 | 0 |

New edge/area flag identities and new self-BVH pairs: 0. Oral unintended intercomponent pairs: 0. Intentional same-arch gum attachment maintained. Three-ray majority inside 0; 3 sampled ray disagreements and 4 full-vertex disagreements (not additive unique events). Full vertices checked on 20 selected conditions. The helper is still needed; zero translation not certified.

## Visual countercheck — NOT promoted
At 30 degrees, front-view lower-tooth body-only line-of-sight proxy (582 selected vertices per preset) dropped from 1714 to 181 summed over 4 presets. This is a ray visibility proxy, not pixel area or dental accuracy. Actual Blender Workbench comparison confirms lower teeth become much more obscured by the lower lip. Even coefficient 0.80 yielded 1283 in the analytical proxy. Keep 13R as the last visible baseline; retain 13S for deformation research, not as a replacement. Next stage: jointly adjust lower-lip/mandibular tooth placement and cavity shape with explicit visibility and strain gates; do not optimize BVH counts alone.

Independent lip-expression combinations, all morph combinations, full animation and export/runtime use have not been verified. No exact anatomical dental claim or continuous collision guarantee.

## Private artifact and retrieval
- Package: Geometry_Lab_GL_RIG13S_oral_floor_weights_experimental_private.zip
- Bytes: 10022247
- SHA-256: f14269b1e743ddf42be1ac304d148be456662a4d95a242a635b21227560d1c09
- 38 manifested files plus SHA256SUMS; 4 native blends, reproducible scripts, metrics and private comparison previews. Dependencies by research ID: GL-RIG-13K, GL-RIG-13Q, GL-RIG-13R.
- Saved to private Google Drive research packages; provider checksum and local archive bytes matched. Downloaded the new Drive ZIP independently, extracted, verified all 38 hashes and reopened 4/4 native blends in Blender, checking 0° and 30° for body/teeth/gum/tongue, rigid attachment, offset and oral/body candidate pairs. Find by GL-RIG-13S in the private research-ID lookup. No private Drive URLs, private meshes or images committed here. Keep originals intact, and use a fresh restoration from Drive for subsequent work.
