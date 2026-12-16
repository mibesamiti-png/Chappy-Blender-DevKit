# GL-RIG-10N — shoulder base fairing and subdivision comparison

2026-12-07 JST. Continued 10M at a80b32d9ff3cacb64f9d6c706b6ebb381be7510e. Reused actual 10M candidate arrays SHA256 c45796fd8b2b878011a2951c2843101e4a43dff7870801109fb92b0ee5cb3a76 and prior editable BLEND. 10M archive SHA256 21f5814d2b17f7eda93afc4cf92765581b3e86ede5fc0151ced16a5bdf729b20 verified. All 52 original arrays exactly equal, 47 existing shape fields retained. One manual alternate base-fairing key (48 total), no new macro drivers, same 13380 vertices/13378 quads and 21 existing drivers. No public geometry upload.

## Method
Reuse 10M proxy arm axis and bilateral smoothstep shoulder gate. One fixed normal-projected umbrella Laplacian step: uniform mean of original quad-edge neighbors minus vertex position, projected onto area-weighted original vertex normal, multiplied by .5 and smooth gate. 428 nonzero moved vertices, max displacement .0133594445 model units; zero displacement outside gate. Base remains unchanged, correction is optional shape key. Fixed 536 shoulder edges with both endpoint gate values >.5; angle between adjacent quad normals (cross of diagonals), percentile over fixed edges. Not a biological target or curvature acceptance threshold. No gain sweep or topology change.
| State | P95 angle before/after (degrees) | Min edge before/after | Min area before/after |
|---|---|---|---|
| Neutral |29.47352/26.43320|1/.94557|1/.91431|
| Old matched |32.66813/30.36941|.95546/.94893|.95343/.92375|
| New matched |33.98897/33.50236|.94456/.94391|.93408/.92013|
| New full |38.58046/37.57307|.92194/.92071|.89999/.89702|
| New mixed |33.59003/33.10502|.92913/.92367|.90425/.90157|
All 10 L0 numeric states zero edge/area/negative-normal warnings with 10D screens; all 10 native Blender 4.4.3 build 802179c51ccc states zero nonshared-vertex BVH overlap candidates. Max native coordinate error 2.4440812e-7. Independent reopen exact faces, 48 keys plus Basis, all neutral, 21 original active drivers, prior inert regional profile text retained, max key and new matched plus fairing evaluation coordinate errors 2.3836404e-7. BVH candidate screen not exact or continuous collision certification.

## Render comparison
16 actual Workbench renders: neutral/new matched with/without fairing x L0/L1 temporary Catmull-Clark subdivision x front/oblique. Fixed crop and framing; full mesh retained. L0 13380 vertices/13378 quads, L1 53514/53512 in all four states. Native process exited 0 despite EGL_BAD_MATCH startup messages. Montage inspected. L1 visibly reduces angular shoulder apex more than fairing; fairing subtle on neutral and weaker in muscular state; muscle boundaries remain soft and anatomical transition unresolved. P95 improves but min edge/area decline, so do not adopt solely by angle. L1 is only temporary preview, not included in saved BLEND; L1 numerical strain and BVH not evaluated. No rig, pose, engine, anatomical acceptance or new external reference. Next prioritize actual landmark/edge-flow redistribution or unresolved chest/navel/lower-body form, not additional smoothing sweeps. Preserve independent candidate and original controls.

Private archive Geometry_Lab_GL_RIG10N_shoulder_base_fairing_private.zip: 32 entries, CRC passed, 9125551 bytes, SHA256 79011193b9c24e3ed41d59969fb94b14f85c554cbbfa058f0973ab475e1ae8b5. Editable BLEND, full arrays, 16 renders/montage, numeric/native/readback scripts, logs, metrics, README and internal hashes. Prior 10M arrays, numeric.json and BLEND needed for regeneration. Library registration not independently confirmed. Public aggregate record only.
