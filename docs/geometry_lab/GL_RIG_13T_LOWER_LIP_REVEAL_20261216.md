# GL-RIG-13T — Opening-dependent lower-lip reveal corrective (experimental)
Date: 2026-12-16 JST. **Native deformation verification PASS; visual promotion HOLD.**

## Objective and method
Continue 13S (commit 1e8dd91589b927d7749b206a847b8fea4c2be8fa), retaining its local oral floor weights, oral mesh geometry and 20% residual mandibular mount translation. Restore the private 13R/13S archives from Drive, check manifest hashes, and restore Blender 4.4.3 build 802179c51ccc. In an earlier preliminary capture the preinstalled 4.3.2 warned of newer-file compatibility; no candidate was saved from that version. All final capture, pilot, validation, saves and readback use 4.4.3.

Develop an opening-driven pre-armature local lip corrective. The lower-lip/labial-vestibule field is gated by jaw-family weights and spatial taper. A smoothstep driver starts above 12° and reaches full influence at 30°. Direct displacement grid (81 cases) introduced new strain warnings; multi-preset adaptive attenuation (8 fields) selected adaptive_6 using no new edge/area/self-BVH or oral overlap and best aggregate visibility. 436–453 changed vertices per preset. Peak key delta 0.0216–0.0256 model units. Existing weights, bone binds, existing shape-key coordinates and body driver expressions preserved; evaluated closed rest exact. All oral object evaluated coordinates and unaffected body vertices unchanged vs 13S across the native test cases.

## Native results
4 body presets × 16 conditions = 64 at guarded positive 0–30° jaw angles, including intermediate angles and combined neck/head poses.

| Measure | 13S | 13T |
|---|---:|---:|
| Maximum helper translation (model units) | 0.00788128 | 0.00788128 |
| Body edge-ratio flag events | 643 | 564 |
| Body area-ratio flag events | 23 | 23 |
| New edge/area flag identities | 0 | 0 |
| New nonshared-vertex self-BVH pair events | 0 | 0 |
| Oral/body candidate BVH pair events | 0 | 0 |
| Majority-inside samples | 0 | 0 |

Unintended oral/oral pairs 0; intentional same-arch gum attachment preserved. Three-ray majority inside 0 sampled in all 64 and full vertices in 20 conditions; 3 sampled and 4 full disagreements (not additive unique events). Finite sampled tests, not a continuous collision guarantee.

## Visual gate
Frontal body-only lower-tooth vertex line-of-sight proxy (582 vertices per preset, summed over four presets; not pixel coverage):
| Opening | 13R | 13S | 13T |
|---|---:|---:|---:|
| 15° | 88 | 20 | 30 |
| 20° | 802 | 79 | 280 |
| 25° | 1396 | 183 | 669 |
| 30° | 1714 | 181 | 708 |

30° visibility proxy 3.91× 13S but only 41.3% of 13R. Actual Workbench preview shows some lower tooth tips revealed; the lower lip remains angular and the lower incisors still too obscured. Do not promote as natural visible baseline; retain 13R and 13S alongside 13T. Next: smooth lower-lip rim shape and coupled lip/mandibular alignment, with explicit visibility vs strain gates; avoid over-optimizing the ray proxy alone. Independent lip expression combinations, all morph combinations, export and animation/runtime remain unverified.

## Artifact and retrieval
- Filename: Geometry_Lab_GL_RIG13T_lower_lip_reveal_experimental_private.zip
- Bytes: 10024593
- SHA-256: f51f2761f7d5484ac71205b8f85e1155883780e0b0ccb2be0617bb5204e24005
- 31 manifested files plus SHA256SUMS; 4 native .blend files, reproducible scripts/field, pilot and native metrics and private Workbench previews. Dependencies by research ID GL-RIG-13R and GL-RIG-13S.
- Private Google Drive upload verified by provider checksum, independent raw ZIP download, exact byte comparison, extraction, all 31 manifest hashes and Blender 4.4.3 re-open 4/4 with independent 0/20/30° driver and overlap checks. Locate using GL-RIG-13T in the private research lookup. Public record contains no private drive link, geometry or render. Source assets remain untouched.
