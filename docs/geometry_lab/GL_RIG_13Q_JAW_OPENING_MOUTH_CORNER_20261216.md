# GL-RIG-13Q — signed jaw opening and local mouth-corner skin gradient

Date: 2026-12-16 JST. Four native full-influence research candidates. Blender 4.4.3 build 802179c51ccc. Dependencies GL-RIG-13K measurement/topology helpers and verified private GL-RIG-13P source; manifests verified, originals retained.

## Correction to 13P interpretation

The raw negative-X jaw rotation from the neutral closed rest in this particular rig is overclosure, not opening. The model faces -Y with +Z up: +20° shifts balanced jaw tail down 0.06921 model units, -20° shifts up 0.10785. Native rendered motion confirms positive opening versus compressed/overlapping face on negative angle. Prior 13P jaw-open label was misleading; preserve historical raw counts but correct interpretation. Correct positive opening already had zero BVH candidate pairs, so do not attribute that to the new skin weights. Raw negative pose stays an unsupported diagnostic.

## Diagnosis and selection

Worst local edge stretch near bilateral oral commissures, including extremely short inner-corner edges with abrupt jaw descendant weight gradients. Actual mouth does open; interior remains simplified. Balanced screen 11 variants in four training pose conditions: inverse-rest-edge-length weighted smoothing, gradient projection, corner mass blend. Corrected an initial weighted-degree ordering mistake in graph averaging before selecting; final screen logs and metrics are the corrected versions. Locked 96 smoothing iterations (training edge warnings 351→37, area/BVH zero) for expanded tests, without per-preset retuning.

Tapered local commissure mask protects center lip. Smooth total jaw-descendant mass, transfer only between jaw and stationary face/head groups while retaining each vertex's original family total, relative family proportions (or rigid parent for originally absent family), and all other groups. Bound jaw-mass adjustment to 0.35 times mask. Actual maximum individual weight shift 0.16678; 506–508 affected vertices per preset. No geometry, topology, shape-key coordinates or rig changes; rest max evaluation delta <4.88e-7 model units. All untouched weights exactly preserved. Previous neck and hand work and shoulder keys retained. Max skin influences 12.

## Native paired results

Metrics: edge length ratio <0.5 or >2, triangle area ratio <0.25 relative to each version's own rest; non-shared-vertex BVH triangle candidate pairs (not exact intersection proof). Sum pose occurrences. Four presets, 48 valid positive opening + 16 unsupported negative raw diagnostics + 8 jaw-zero neck probes + 20 small facial expression probes = 92 native paired conditions.

| Test | Conditions | 13P | 13Q |
|---|---:|---:|---:|
| Positive opening edge warnings | 48 | 3877 | 537 |
| Positive opening area warnings | 48 | 21 | 21 |
| Positive opening BVH candidates | 48 | 0 | 0 |
| Worst positive opening edge ratio | 48 | 13.2877 | 3.0034 |
| Negative diagnostic BVH candidates | 16 | 4126 | 4120 |
| Jaw-zero neck warning counts edge/area/BVH | 8 | 0/0/0 | 0/0/0 |
| Limited closed-jaw facial probes edge/area/BVH | 12 | 0/0/0 | 0/0/0 |
| +20° jaw with upper lip or corner movement edge | 8 | 740 | 62 |
| +20° jaw with upper lip or corner movement area/BVH | 8 | 0/0 | 0/0 |

Positive pure yaw-free jaw 5/10/15/20/25/30°, plus 10/20/30° with jaw yaw inherited from neck ±30° and head pitch +10°. Edge total decreased 86.15%, none of 48 conditions had increased total edge count, but 30 new individual warning occurrences; area totals unchanged. All three sampled central lip positions and two-vertex vertical gape exactly unchanged in all 72 main signed/zero-jaw conditions. This is not an unchanged whole lip silhouette: actual compact_soft render shows more angular/pointed gape contour in 13Q compared to the rounded 13P. Major visual refinement remains. Negative diagnostic still has heavy intersection candidates, including 2344 new pair occurrences, and is not a valid opening test. Facial probes use small bone translations only; not complete face/expression/vocalization coverage. Rest edge/area/BVH flags zero; native prediction error <6.17e-7 model units and save/reopen checked exact signatures and rest coordinates.

New manual helper jaw_control.py sets absolute 0..30° opening relative to closed rest, matches positive-X native pose; rejects negative/overrange/nonfinite angle. No automatic driver, comprehensive jaw kinematics, teeth/tongue or inner-mouth anatomy sign-off, arbitrary morph coverage, GLB export or game test. Prior 13N fit4 guard does not apply to changed weights.

## Private archive, restoration and record

Filename: `Geometry_Lab_GL_RIG13Q_jaw_opening_and_mouth_corner_private.zip`
- 8,969,371 bytes; SHA-256 `2a682b827a9a605f9d8632646ab81ddc86623f673a49539a9efef38cff71741e`
- 31 ZIP members: four native candidate blends, diagnosis/screens and native logs/JSON, signed-pose montage and sagittal section, eight evaluated mesh views and comparison, reproduction scripts and guarded jaw helper, README, SHA256SUMS.
- Private Drive designated folder confirmed non-shared; provider hash, independent downloaded byte comparison, extraction and all 30 internal hashes passed. All four retrieved models opened and evaluated in Blender 4.4.3, each 13,380 vertices, 13,378 faces, finite coordinates.
- Restore via private research-ID lookup and catalog GL-RIG-13Q. Acquire 13K/13P for reproducibility, verify manifests, follow package README. Large intermediate pose arrays regenerate and redundant baseline PNGs omitted; private models, links and renders not published here. No ChatGPT attachment dependency.

## Next

Study oral cavity form and less angular lip/commissure silhouette as well as separate visible teeth/tongue components. Validate these against valid opening and facial expressions. Preserve neutral appearance and preceding rig/hand/neck work. Re-fit game influence profile only after geometry/weights mature.
