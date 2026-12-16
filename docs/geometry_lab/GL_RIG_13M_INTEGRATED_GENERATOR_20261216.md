# GL-RIG-13M — integrated generator and control isolation
2026-12-16 JST. Blender 4.4.3 build 802179c51ccc. Reused exact private Drive-origin 13F native profiles and 13K proportion/pose implementation with hash-verified inputs; 13L is prior diagnostic reference. No legacy ChatGPT attachments.

## Integrated prototype
Validated JSON input for discrete skeletal profile, relative target height, head and leg scales, shoulder and hip adjustments, fat/muscle/frame, thorax and waist, global or regional fat/muscle, and optional manual contours. Generates a new .blend without overwriting source or outputs. Height normalization also scales absolute widths. Subsequent live shape edits can change dimensions. Four presets generated (balanced, compact_soft, tall_athletic, lower_power). Eight poses per profile, including hands and coordinated shoulder raise; 64 source/candidate evaluations per screen.

Initial integrated candidate screen revealed 620 new hand-pose BVH candidate occurrences in compact_soft and lower_power. Targeted ablation identified unintended upper-limb support of the existing lateral hip shape key and additional width-map effects; head/leg and uniform scale alone did not explain the increase. Corrected that key with a smooth upper-limb skin-weight gate and restricted hip width spatial support using source separation bands. Distal shoulder width adjustment uses uniform lateral translation in the sampled hand region. Other shape-key identities, skin weights, topology and drivers preserved. All four final native blends save/reopen with exact evaluated rest coordinates, key-coordinate/weight/bone signatures and driver fingerprints.

| Preset | Initial new BVH | Final new BVH | Final new edge | Final new area |
|---|---:|---:|---:|---:|
| balanced | 0 | 0 | 0 | 0 |
| compact_soft | 314 | 6 | 1 | 2 |
| tall_athletic | 0 | 0 | 1 | 2 |
| lower_power | 312 | 0 | 1 | 0 |
| Total | 626 | 6 | 3 | 4 |

Zero new static flags and zero new hand-pose flags after correction. Existing hand-pose BVH candidate counts 98, 212, 0, 142 remain. The six compact_soft new pairs are four neck and two knee occurrences; edge/area flags remain at shoulders/elbows. These are sampled nonadjacent triangle BVH candidates, not exact intersection proof. Max target height error 8.52e-7 model units and max rest minimum-Z error 9.74e-7. Twelve actual orthographic Workbench renders show the distinct silhouettes, but chest/shoulder/arm and hand contours remain coarse. No formal anatomy/animation acceptance.

## Game export observations
Each native model: 13,380 vertices, 13,378 quads (26,756 triangles), 152 bones, 64 shape keys (63 relative morphs), 25 drivers. No boundary/nonmanifold edges, loose or unweighted vertices. Weight sum max error 4.64e-8. 2,748 vertices have more than four influences, max 12. No UV layers or materials. Export/reimport balanced as GLB with four influences: one skin/152 joints/63 morph targets, 13,380 imported body vertices/26,756 faces, nearest-point rest error max 7.86e-6. Export warned about armature parent relationship and truncating >4 influences. Driver expressions not exported. No animated equivalence, Unity or VRChat acceptance. Next: investigate export-ready skin weights using native pose comparisons and hierarchy, retain full-weight native sources.

## Storage
New private ZIP Geometry_Lab_GL_RIG13M_integrated_generator_private.zip: 39 files, 11,094,556 bytes, SHA-256 b537c09116c96c8d76423fc971d5934d3831feb8cb5c0617ebb26a03f3b19ba7. Includes four final blends, JSON presets, scripts, GLB probe, initial/final and ablation evidence, comparison and individual renders. Direct local-file upload to private Drive, expected parent/shared=false/size/digest matched. Actual fresh download byte-identical, ZIP extracted, internal checksums verified, four blends read in Blender 4.4.3 with finite evaluated geometry. Private index registration follows. No private links, geometry or images published on GitHub.
