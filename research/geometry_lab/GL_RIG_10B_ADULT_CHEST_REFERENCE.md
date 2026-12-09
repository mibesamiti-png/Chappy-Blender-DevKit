# GL-RIG-10B — distinct adult chest shape references

2026-12-07 JST. User-requested distinct female breast and male pectoralis form studies. Anatomy-first, engine integration deferred. Reused complete 10A reference-derived body and Blender 4.4.3 build 802179c51ccc. Original 07N and 10A array/BLEND dependencies SHA256 verified before/after.

## Reference evidence
Anatomy, Thorax, Pectoralis Major: https://www.ncbi.nlm.nih.gov/sites/books/NBK525991/ ; Anatomy, Thorax, Breast: https://www.ncbi.nlm.nih.gov/books/NBK519575/ . Distinguish soft tissue over chest wall from fan-shaped pectoralis muscle extending to upper arm. Both structures exist in humans; not a binary biological model.
MakeHuman pinned a8bc2d54ff0ac92e78ff71431b1023eda42bf482, 10 public CC0 hm08 target files: three adult source macro components per sex, adult breast averagecup-maxfirmness, maxcup-averagefirmness, mincup-averagefirmness and torso-muscle-pectoral-incr. Source-only transport workflow commit 8d076bde2d4d8a9cf0cb374a4dd478903ffcd516 on research/organic-r47p-native-acceptance, run 47668003715 successful, artifact 15994694735, local archive SHA256 02127bfbb890090719620cfb40948ce6aa9637cda23e396474f68ad74ad245e6, 803048 bytes. All ten source checksums verified locally; source blob IDs pinned in workflow. Direct raw DNS failed again; no private data uploaded.
## Implementation and evidence
Keep all 13380 vertices/13378 quads and previous 13 displacement fields. Parse actual sparse target index/offset pairs, apply positive-side source correspondence and mirrored negative-side offsets, normalize with existing reference coordinate frame. Midline x offset forced zero. Equal-weight mean of the three adult macro source components per sex is a simplified research preset, not full MakeHuman phenotype runtime or clinically representative population. 8 added keys: two adult macro references, three breast form controls, pectoral reference, two chest-local macro derivatives using smooth bounded spatial mask. Local mask moved 1209 vertices per sex; firmness 280, pectoral 472 (all 280 firmness support vertices within pectoral support, different displacements). Alternative global/local and male/female keys must not be added together. 21 total keys. No actual muscle simulation.

13 actual static Blender evaluations. Baseline mesh.validate unchanged, all edges exactly two incident faces. Below area ratios and corresponding normal dots are relative to each named parent, not cumulative:
| Case | Parent | BVH candidates | min edge | min area | negative normal dot |
|---|---|---:|---:|---:|---:|
| old chest 3 keys | original | 0 | .70022 | .68113 | 0 |
| female global | original | 16 | .13012 | .03028 | 33 |
| female firmness | female global | 16 | .68186 | .58044 | 0 |
| female smaller | female global | 16 | .46265 | .42276 | 0 |
| female larger | female global | 16 | .17186 | .08933 | 26 |
| male global | original | 10 | .22837 | .10036 | 21 |
| male pectoral | male global | 10 | .90403 | .93122 | 0 |
| local female | original | 0 | .33021 | .10400 | 7 |
| local female firmness | local female | 0 | .68186 | .58044 | 0 |
| local female volume half | local female | 0 | .35154 | .39583 | 0 |
| local male | original | 0 | .08896 | .06224 | 33 |
| local male pectoral | local male | 0 | .90403 | .93122 | 0 |

Cumulative corresponding negative normal dots vs original remain 7 for all local female settings and 33 for both local male settings; large global female volume has 64 (31 in chest ROI). Negative normal dot is directional deviation indicator, not proof of topological inversion. BVH nonshared-vertex pair counts are not exact or continuous collision certification. Local restriction eliminates BVH candidates but creates strain; no production adoption. Twelve actual neutral studio cropped comparison renders; initial four global rows reviewed; render framing expanded for final six-row montage; crop boundaries intentional. Separate Blender readback all 13 exact faces, max coordinate error 2.384e-7. No rig, engine test, anatomy acceptance or original edits. Next isolate source macro distortion and inspect anatomically appropriate chest wall support / boundary transition, not repeated gain sweeps; retain independent breast and pectoral controls. 
Private archive Geometry_Lab_GL_RIG10B_chest_form_reference_private.zip: 27 entries CRC verified, 10153556 bytes, SHA256 d1b62cb6d4181e65b0c1a2eed73e912707e08d5b00f6012d9943e2a06e80cdc5. Editable BLEND, arrays, scripts, metrics, source hashes, logs, images and reproduction README; sibling 10A arrays and public targets archive required. Public aggregate record only; no private geometry, images, coordinates, BLEND or private links.
