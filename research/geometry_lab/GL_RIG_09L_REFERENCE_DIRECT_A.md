# GL-RIG-09L — reference-informed direct A-pose shoulder pilot

2026-12-06 JST. User requested collecting reference materials before further improvement. Anatomy-first, no Unity/VRChat. Reused existing isolated Blender 4.4.3, 09I generator and CBDK renderer, 09K evaluated comparator arrays. Original 07N digest checked before and after, not loaded or modified.

## Reference evidence and design implications
- Gray's Anatomy surface anatomy indexed excerpt: https://elsevier-elibrary.com/contents/fullcontent/58750/epubcontent_v2/OEBPS/B9780443066849500536.htm (full page inaccessible in this session): deltoid shapes shoulder cap; posterior axillary fold reaches lower on humerus than anterior fold.
- Advanced Anatomy: https://pressbooks.bccampus.ca/advancedanatomy1sted/chapter/special-anatomical-regions/ — concave axillary skin floor and separate anterior/posterior folds.
- Texas Tech anatomy tables: https://anatomy.ttuhscep.edu/musculoskeletal_system/axilla_tables.html — deltoid and latissimus/teres major attachment relationships.
- Thunder Cloud Studio actual game model production article: https://thundercloudstudio.artstation.com/blog/G980G/topology-for-low-poly-game-characters-essential-tips-and-tricks-part-2 — armpit loops accommodate stretch, chest/back flow follows anatomical forms. Does not establish a universal topology or validate this prototype.
- Armin Halac, Japanese edition Blender rigging: https://www.borndigital.co.jp/book/9784862466402/ — public description/contents only; full book not consulted.

No reference mesh acquired or quantitative reference fit performed. Distinguish anatomical references from industry examples.

## Implementation and evidence
Directly generate A35 rest loft with arm sections oriented around authored downward axis, rather than baking T deformation. Posterior-inferior opening shifted downward, posterior fold extends farther distally than anterior fold, superior cap and central recessed floor specified. Heuristic numerical parameters, not measurements from sources. Same 582 vertices, 536 quads, exact face arrays and weights as 09I verified; same joint head and length construction. Three intentional open ends, 94 boundary edges, zero edges with >2 incident faces, Euler -1; mesh.validate unchanged. Min rest double area .00490384 model units squared. 11 new actual Blender pose evaluations and 24 actual rendered views (12 direct, 12 using 09K baked A comparator arrays; common camera bounds). Absolute lowering/forward commands consistent, no independent anatomical motion fit. Ratios to common original T rest; own bind also retained in private metrics. Original transition ROI; BVH candidates exclude shared vertices, not exact intersections or temporal certification.

| Pose | Common min edge baked A / direct A | Low-area triangles | BVH candidates |
|---|---|---|---|
| A35 | .60265/.63616 | 0/0 | 0/0 |
| down60 | .35924/.43809 | 0/0 | 0/0 |
| down75 | .26797/.24859 | 1/3 | 31/0 |
| down85 | .26724/.14579 | 2/15 | 51/43 |
| forward60 | .25792/.22879 | 6/14 | 0/0 |
| down75 forward45 | .33118/.37320 | 6/10 | 54/0 |
| raised20 | .60353/.21030 | 0/6 | 0/0 |

Static and posed images reviewed: some change in axillary contour and reduced contact in sampled down75 and mixed poses, but angular shoulder silhouette and deep folds persist, especially forward. Not anatomical acceptance; not adopted. Editable direct A35 BLEND saved privately. No new edge connectivity or weights; no full body integration. Next acquire a suitable licensed actual anatomical or game-character reference mesh, inspect wireframe and sample sections/landmarks and compare form before new construction. No more heuristic loft or gain sweeps without new evidence. Preserve 07N, 09I and earlier corrective work.

Private archive Geometry_Lab_GL_RIG09L_reference_direct_A_private.zip: 36 files, CRC verified, 4576110 bytes, SHA256 1b87774981f0e664062bf15610d87bbcfbb128bdd660a16fa566c5cc584785a7. Scripts, reference links, private arrays, metrics, renders, editable BLEND, dependency digests and README. Sibling 09I/09K assets required for reproduction. Public record contains aggregate data and general design only, no private geometry, coordinates, images, BLEND or private links.
