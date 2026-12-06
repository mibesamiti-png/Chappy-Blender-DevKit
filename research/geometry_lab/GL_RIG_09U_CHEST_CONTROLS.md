# GL-RIG-09U — independent chest shape controls

2026-12-06 JST. User noted improved overall 09T shape but low chest projection. Anatomy-first, no engine work. Reused 09T continuous MakeHuman CC0-derived upper body, exact 1776 vertices / 1706 quads, original four shape keys and dedicated Blender 4.4.3 build 802179c51ccc. Original adopted 07N and 09T dependency SHA256 verified before/after.

Three new symmetric compact-support displacement fields: Chest_Height (vertical transport), Chest_Projection (anterior depth), Chest_Contour (upper/lower redistribution). Independent Blender relative shape keys, 0–1, exactly zero displacement at all open boundaries. Seven total controls, original geometry and connectivity unchanged. Heuristic shape examples, not anatomical targets or volume-conserving morphs.

Eight actual Blender configurations at binary key endpoints (base, 3 individual new, lift+contour, all new, all seven, old combined). New controls affect 412 vertices. All eight zero nonshared-vertex BVH overlap candidates and zero corresponding triangle normal dot below zero. BVH is not exact/continuous collision certification. Fixed first-hit anterior profile ray grid (12 lateral x 70 vertical stations); peak height and mean per-station peak depth in upper-arm-length-normalized coordinates. Excess integral over endpoint chord is a geometric proxy, not physical volume.

| Condition | Peak height | Mean peak depth | Minimum edge ratio | Maximum edge ratio | Minimum triangle area ratio |
|---|---:|---:|---:|---:|---:|
| base | -.65 | .63063 | 1 | 1 | 1 |
| height | -.55 | .63061 | .69560 | 1.58308 | .64967 |
| projection | -.64 | .69090 | .93207 | 1.34336 | .95279 |
| contour | -.60 | .60794 | .84106 | 1.14587 | .79783 |
| height+contour | -.50 | .60880 | .66271 | 1.60949 | .56710 |
| all new | -.49 | .66934 | .70022 | 1.60198 | .68113 |
| all seven | -.44 | .70688 | .64707 | 1.63075 | .62046 |

Nine actual shaded renders inspected: profile peak moves higher, lower contour and central surface remain angular, full-amplitude combination has local strain. Do not treat maximum values as approved production settings. Separate Blender process readback all eight configurations, exact faces and max coordinate error 1.20e-7. No full-body integration, rig migration, anatomy acceptance or formal adoption. Next extend continuous upper-body construction to elbow and forearm rather than repeating chest gain sweeps. Preserve 07N and 09T.

Private archive Geometry_Lab_GL_RIG09U_chest_controls_private.zip: 25 entries, CRC verified, 3529262 bytes, SHA256 f780cb7e64660c9ee32baf222e8f64801f1b00a1cebf97069e24d543c4409104. Includes editable BLEND, scripts, metrics, arrays, logs, comparison images, README and dependency hashes. 09T inputs required for reproduction. Public record aggregate only; no private geometry, coordinates, BLEND, images or asset links.
