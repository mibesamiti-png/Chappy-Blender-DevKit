# GL-RIG-10F — recovered 10A/10B chest correction pilot

2026-12-07 JST. Continued 10E. Successful recovery via recent library file listing (title semantic searches previously yielded no results). Materialized five existing ZIPs, all CRC passed. Original 10A SHA256 8bdf9e8b720630716ed17b83b5944a9dcc6ad49e92d999d6604ad6daa14ecd29 and 10B d1b62cb6d4181e65b0c1a2eed73e912707e08d5b00f6012d9943e2a06e80cdc5 exactly match original records. Public chest source archive SHA256 02127bfbb890090719620cfb40948ce6aa9637cda23e396474f68ad74ad245e6; public base archive and 09Z also recovered. Actual private numeric arrays and original BLEND bytes recovered; no Blender executable or bpy available in current runtime, BLEND not opened this round. 10A/10B base vertex arrays, faces and 13 inherited shape fields exactly equal. 13380 vertices, 13378 quads. All 21 existing 10B fields retained, with original source mappings.

## Method
Python/NumPy/SciPy on actual recovered arrays, not public substitute. Same fixed quad triangulation and edge ratios as 10D/10E. On each original local adult chest displacement, flag endpoints of edges with ratio <.5 or >2, vertices of triangles with area ratio <.25 or corresponding negative normal dot. ROI = union of flagged vertices plus one edge ring. Solve inverse original-edge-length weighted Dirichlet harmonic extension of displacement in ROI, exterior fixed, using sparse direct solve. One fixed method; no gain sweep. Female 242 seed/452 ROI, male 216/411; exterior displacement changes 0 for both; residual <=3.56e-14; relative displacement field change .174543/.121902. Overlap of ROI with firmness 170 vertices and pectoral 178: shape intent must be checked visually before adoption. Existing details not altered. Large volume paired coefficient .5 as original 10B local test; all other coefficients 1. No competing adult alternatives stacked.

## Results
18 static numeric evaluations. Global ratios relative to original 10A (not parent), same warning semantics as 10D. Values rounded.
| Candidate | Min edge | Max edge | Min area | Edge warnings | Area warnings | Negative normal dots |
|---|---:|---:|---:|---:|---:|---:|
| Firmness only |.754276|1.313298|.666607|0|0|0|
| Larger volume only |.312783|6.968175|.178794|154|3|25|
| Smaller volume only |.624262|2.206101|.404980|6|0|5|
| Pectoral only |.890162|1.501089|.908894|0|0|0|
| Female local |.330210|3.724744|.104000|114|20|7|
| Female corrected |.337232|2.104762|.174587|4|1|0|
| Female local+firmness |.315681|3.521217|.104000|126|22|7|
| Female corrected+firmness |.337232|2.104762|.174587|8|1|0|
| Female local+larger half |.224055|4.954861|.104000|164|30|7|
| Female corrected+larger half |.317081|4.473339|.174587|60|5|0|
| Female local+smaller |.293950|2.674517|.104000|102|24|6|
| Female corrected+smaller |.337232|2.093251|.174587|8|1|4|
| Male local |.088960|2.928510|.062235|100|72|33|
| Male corrected |.358682|2.080784|.224761|28|1|0|
| Male local+pectoral |.088960|3.067032|.062235|102|72|33|
| Male corrected+pectoral |.368695|2.097153|.270779|21|0|0|
| Female global |.130115|3.755717|.030278|488|80|33|
| Male global |.228365|3.663329|.100349|222|7|21|

Independent firmness and pectoral details have no warnings on this base, whereas large breast volume is itself a severe strain source and needs a different anatomically appropriate support field. Corrected male/female local presets eliminate corresponding negative normal dots alone, but edge/area warnings remain; female smaller composition still 4 negative normal dots. No collision, anatomy, rendering, pose, Blender or production acceptance. Avoid repeated scalar optimization; next prioritize actual visual evaluation/runtime recovery and separate chest wall and volume support design; retain abdomen/navel pilot for actual 10A transfer. No original edits.

Private archive Geometry_Lab_GL_RIG10F_chest_local_correction_private.zip: 6 entries, CRC passed, 786426 bytes, SHA256 5cfcd10ec862e53e1350e7f961058491d042e84b95db951e43ee78765b9f5e67. Includes reproducible Python script, metrics, complete candidate arrays with 21 preserved fields + 2 new alternative corrections and source mapping, README, run log, internal checksums. Private geometry not uploaded to GitHub. Archive produced in current session, durable library registration not independently confirmed.
