# GL-RIG-13O — hand pose axes and localized shoulder correction

Date: 2026-12-16 (JST). Status: native research candidates verified and privately archived; not production sign-off. Dependencies: GL-RIG-13K measurement and pose helpers, GL-RIG-13M integrated four body presets, GL-RIG-13N shared fit4 profile. Source manifests verified. Blender 4.4.3 build 802179c51ccc.

## Measurements

Existing metrics: edge ratio <0.5 or >2.0 relative to same-preset rest pose, triangle area ratio <0.25, BVH triangle overlaps excluding shared vertices. Counts are summed over pose occurrences, not unique sites; BVH pairs are candidates, not exact collision certification.

| Experiment | Paired conditions | Before | After |
|---|---:|---:|---:|
| Hand curl: BVH pairs | 16 | 2324 | 0 |
| Hand curl: edge warnings | 16 | 338 | 232 |
| Hand curl: area warnings | 16 | 96 | 35 |
| Neck yaw: BVH pairs | 24 | 184 | 204 |
| Shoulder raise: edge warnings | 52 | 2076 | 1452 |
| Shoulder raise: area warnings | 52 | 3 | 3 |
| Shoulder raise: BVH pairs | 52 | 0 | 0 |
| Shoulder raise 120° subset: edge warnings | 8 | 390 | 226 |

- Four body presets (balanced, compact_soft, tall_athletic, lower_power). Four curl amplitudes 0.5/0.75/1.0/1.25, both hands, elbow 60°, wrist 15°. Replace global Y direction with rest palm normal, retaining the existing joint bend magnitudes and excluding the thumb. At most 1.46e-6 rad joint angle difference. Residual edge and area warnings and individual new warning identities remain. This is a pose-control improvement, not hand mesh redesign.
- Six signed yaw angles ±10/20/35° with pitch 10°, single neck02 versus 25/45/30% distributed yaw across three neck bones. Final head orientation matched to measured precision; maximum head shift 0.004803 model units. More BVH candidates; reject distributed variant.
- Per-side shoulder correction is generated using bounded local iterative edge projection at coordinated 120° and inverse linear blend skinning. Two added manual shape keys per preset, zero by default; smoothstep strength from 60° to 120°, clamp thereafter. Pose displacement cap 1.2% of height during optimization; existing topology, rest coordinates, weight matrix, bone binds, existing keys and drivers preserved and verified on save/reopen. Native predicted vs actual maximum correction error <1e-6 model units. Each side tested at 60/75/90/105/120/135°, plus alternate bilateral 96° per preset. No condition increased total edge warnings, but two new individual edge-warning occurrences appeared. Worst edge ratio over all tests 5.8940 → 4.4951; 120° subset 5.4673 → 3.9255. Local surface changes are visually subtle; residual stretch remains.
- Separate compact_soft fit4 candidate: prior 13N weight application compatibility guards passed; max four influences. Manual pose helper checked against original audit implementation (curl error <1.2e-6 model units, shoulder exact). Curl 1.0/1.25 and shoulder 90/120° retain benefits; maximum native vs fit4 deviation 0.01122 model units; rest max 5.01e-7. No new GLB export or engine validation in 13O.

## Private archive and restoration

Archive filename: `Geometry_Lab_GL_RIG13O_pose_and_shoulder_correction_private.zip`

- Size: 9,327,355 bytes
- SHA-256: `cb52e555b5f614b6417052bf3688be3e435a1259a631323d06778f3c337184ba`
- 28 ZIP members, including SHA256SUMS, four native full-influence blends and one separate fit4 blend, source scripts, logs, JSON and actual evaluated mesh views.
- Uploaded to designated non-shared Geometry Lab Drive folder. Provider checksum matched local ZIP; independent download, byte comparison, extraction and all 27 internal manifest entries passed. All five downloaded blends opened and evaluated with Blender 4.4.3, each 13,380 vertices and 13,378 faces; finite vertex coordinates.
- Restore via private research-ID lookup and asset catalog using GL-RIG-13O; acquire 13K/13M/13N dependencies if reproducing. Run ZIP/member checks, use Blender with auto-execution disabled and follow package README. Prefer full-weight blend for further research. No private link, binary, render or raw private data published here.
- Do not rely on earlier ChatGPT attachments. No Library copy or deletion needed for this new package.

## Limits and next step

Manual keys are not automatic drivers; tested only four fixed presets and specified raise commands. No arbitrary morph or rotation, exact intersection, complete grip, or runtime/VRChat claim. Investigate neck/jaw contact and hand joint geometry, then residual shoulder deformation. Keep distributed neck variant rejected unless new evidence supports it.
