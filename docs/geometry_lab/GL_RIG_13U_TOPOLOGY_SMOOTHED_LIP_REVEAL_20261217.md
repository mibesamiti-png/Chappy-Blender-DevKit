# GL-RIG-13U — Topology-smoothed lower-lip reveal
Date: 2026-12-17 JST. **Native deformation PASS; adopt as next research baseline in tested opening range, not production facial rig.**

## Objective and method
Continue 13T (commit fa83f9bdcef5cc9ac3bda2a58951d91555802d5a) while retaining 13S's weight solution and 20% residual oral support translation. Retrieve 13R/S/T directly from private Drive, verify ZIP and member hashes, restore Blender 4.4.3 build 802179c51ccc. Use a common scalar displacement field (461 vertices, symmetric constraint and spatial/jaw-family envelope) on the 13S source. Replace the 13T corrective with a topology-regularized 13U key, with the same opening driver (0 through 12°, smoothstep to 1 at 30°). Optimize a distance-weighted graph Laplacian penalty and linearized edge and triangle-area constraints across four presets, using SciPy HiGHS sequential linear programming. Eighteen fields, initial broad strain screen, then corrected targeted 10-proposal screen and five exact BVH finalists. Initial screen had report serialization error (numpy integer), fixed and rerun; no physical result inferred from error. Select lp10_5 (unmixed) as balanced 98% relative reveal with lower roughness, rather than maximum exposure.

The normalized displacement-neighbor residual proxy (559 same vertices, including boundary one-ring) is not surface curvature or a perceptual score.
- Mean per-preset residual: 0.000659023 → 0.000256552 (-61.1%).
- Mean per-preset 95th percentile: 0.00335755 → 0.00131951 (-60.7%).
- Peak key delta increased to 0.0313–0.0337 model units; existing weights, previous 13S shape-key coordinates/drivers, and bone binds retained. Closed body exact. Evaluated body outside union of old/new patches exact versus 13T; all five oral object coordinates exact versus 13S. Source versions intact.

## Native verification
4 body presets × 16 conditions = 64 positive 0–30° opening with intermediate angles and head/neck combinations. Native Blender 4.4.3.

| Measure | 13T | 13U |
|---|---:|---:|
| Maximum helper translation (model units) | 0.00788128 | 0.00788128 |
| Edge-ratio flag events | 564 | 561 |
| Area-ratio flag events | 23 | 23 |
| New edge/area flag identities | 0 | 0 |
| New nonshared-vertex body self-BVH candidates | 0 | 0 |
| Oral/body BVH candidate events | 0 | 0 |
| Majority-inside samples | 0 | 0 |

Unintended oral/oral pairs zero; intentional same-arch gum attachments retained. Three-ray majority inside zero sampled all 64 and full-vertex 20 conditions; 3 sampled/4 full ray disagreements (not unique or additive). Finite sampled conditions, not continuous collision guarantee.

## Visual gate
Frontal body-only lower-tooth sample vertex line-of-sight proxy (582 vertices per preset, 4 summed; not pixel coverage):
| Opening | 13R | 13S | 13T | 13U |
|---|---:|---:|---:|---:|
| 15° | 88 | 20 | 30 | 85 |
| 20° | 802 | 79 | 280 | 706 |
| 25° | 1396 | 183 | 669 | 1333 |
| 30° | 1714 | 181 | 708 | 1681 |

30° proxy 2.37× 13T, 98.1% 13R. Actual Workbench comparison shows substantially regained lower incisors and smoother corrective; lip remains stylized/angular and full anatomical/expressive fidelity unfinished. Adopt 13U for next research in tested jaw range; retain 13R/S/T. Next: independent lip/corner expressions combined with jaw opening, including native strain/visibility checks. Full morph combos, independent lip expressions, export/runtime animation not verified.

## Private artifact and retrieval
- Filename: Geometry_Lab_GL_RIG13U_topology_smoothed_lip_reveal_private.zip
- Bytes: 10080934
- SHA-256: f5903dfd656862f9e525879da4e1ce30944134bf60b99539c089abd129c64007
- 33 manifested files plus SHA256SUMS; 4 native blends, reproducible scripts, fields, metrics and private comparison previews. Dependencies by research ID GL-RIG-13R, GL-RIG-13S, GL-RIG-13T.
- Private Drive upload, provider SHA-256 match, independent raw ZIP download byte match, extraction, all 33 manifest hashes, Blender 4.4.3 4/4 reopened with 0/20/30° driver, oral/body overlap and helper checks. Locate by GL-RIG-13U via private research lookup. No private Drive links, model geometry or images committed. Original data not removed.
