# GL-RIG-13R — original oral component prototype and fitted lower mount

Date: 2026-12-16 JST. Four private native full-influence research candidates; Blender 4.4.3 build 802179c51ccc. Reuse verified GL-RIG-13K measurement helpers and restored GL-RIG-13Q models and positive jaw control. Prior source manifests verified; original assets preserved.

## Geometry

Native ray sampling confirms the source has usable oral space already; balanced neutral sagittal sample at 0.10 model units behind lip has floor/roof relative to lip -0.090/+0.124, and center sampled space persists at 0.26 behind lip. No cavity topology surgery in this phase.
- Original 28 simplified crowns (14 upper / 14 lower, excluding wisdom teeth), upper and lower gum ribbon, and tongue. Five meshes, 31 closed components, 2,760 vertices / 2,330 polygons; each generated edge manifold and face nondegenerate; separate materials. Different stylized tooth categories; no dental root, clinical bite/occlusion or final anatomy claim.
- Rigid head attachment for upper parts and rigid single-weight helper bone `GL_13R_OralSupport` for lower parts; one new bone child of jaw. All same-arch crowns intentionally contact their gum ribbon. All 28 crowns maintained contact in tested conditions. Teeth and other oral components remain separate editable geometry, not merged into body.
- Body mesh 13,380 vertices / 13,378 polygons, original weights, topology, rest, preexisting keys, body drivers, all old bone matrices and parents unchanged. Evaluated body arrays exactly equal 13Q for all 64 final native conditions. New child may alter bone sequence order; compare by original names.

## Fitting and visual iteration

Simple rigid jaw attachment penetrated stylized lower oral floor at high opening, since oral floor tissue is not fully jaw rigid. Independent fit correction: whole lower rigid mount local superior translation via simple quaternion-w drivers, zero <=12°, smoothstep to 0.038 normalized units at 30°, max scaled offset 0.039406 model units. This is an explicit **non-anatomical fit workaround** preserving rigid tooth relative distances, not mandibular translation anatomy. Drivers work with auto-execution disabled using existing 13Q quaternion opening control (0..30°). Unsupported negative angle, other rotation mode and unrestricted motions not certified.
Balanced initial selection from five geometry variants and seven angles × eight offsets, locked lower fit. 44 paired four-preset initial placement measurements: uncorrected body BVH candidate pairs 3153 -> 0, sampled body-inside classifications 613 -> 0. This comparison is for initial fitted geometry; final upper geometry adjusted separately.
Initial native renders hid upper incisors. Compared five upper variants and actual images of front drop 0.014/0.020; final larger, more forward upper arch and gradual 0.020 downward front placement improves visibility. Cross-preset audit detected tall_athletic upper-gum collisions; narrowed upper gum height/width factors 0.72. Single-ray ambiguity at one upper crown during head yaw triggered three-ray audit, not discarded. Final upper refinement verified on all presets. Intermediate binary copies excluded from archive.

## Final native Blender evaluation

Four presets × 16 conditions (seven 0–30° opens, 15/30° with neck yaw ±30° and head pitch 10°, five intermediate angles) = 64.
- Body/added component BVH candidate pairs 0; inter-tooth, opposing tooth/gum and tongue vs teeth/gums pairs 0. Intended same-arch tooth/gum contact excluded, verified 14 attached crowns per arch each pose.
- Three-ray parity majority: 59,008 sampled oral vertex occurrences and 55,200 all-vertex occurrences from 20 selected poses (overlapping sets); zero body-inside majority. 3 disagreements in sampled checks and 3 in full checks, not necessarily unique points. BVH candidate and sampled ray parity are diagnostic, not exact continuous collision proof. 
- Body exact equality to 13Q at each pose. Oral component native vs analytical rigid transform error <1.684e-6 model units; native save/reopen 30° error <1.222e-6. All 4 final .blend files restored and evaluated with driver active. Actual front/three-quarter and isolated oral part views at 0,20,30° inspected. Upper incisors now visible, but tooth spacing and crowns, gum shape, angular lip contour, tongue and gray inner cavity are simplified. Full face morph/phoneme suite, realistic bite/chewing, tongue articulation, continuous collision, new GLB/game/VRChat exports and fit4 not tested.

## Private archive and restoration

Filename: `Geometry_Lab_GL_RIG13R_oral_components_and_mandibular_fit_private.zip`
- 12,424,668 bytes; SHA-256 `f2c9e6a8dd3f9c6c05487d460c39798e7a1d509ab1b634f6632da8e0d8318044`
- 55 ZIP members: four final .blend models, analytic mesh generation and fitting scripts, independent readback probe, final and intermediate diagnostic metrics/logs, evaluated mesh views and comparisons, README, manifest. Initial duplicate models and regenerable large intermediate grid excluded.
- Uploaded designated non-shared Google Drive folder. Provider hash and separately retrieved full ZIP byte comparison matched; all 54 internal manifest entries passed, extraction successful. Independent Blender readback probe opened all four retrieved blends, finite body and all five oral meshes, correct vertex/polygon counts and one influence per oral vertex, and jaw 0/30° driver and rigid motion verified with autoexec disabled.
- Restore with private lookup/catalog via GL-RIG-13R; 13K/13Q dependencies for reproduction. Follow package README and use 13Q jaw control. No private links, binaries or render data on GitHub; no ChatGPT Library attachment dependency.

## Next

Improve inner floor/roof and corner anatomy, palate and material boundaries; replace the non-anatomical lower oral helper offset with correct jaw-coupled inner surface deformation if possible. Improve crown spacing/geometry and independent tongue shape/motion. Preserve prior body and neck/hand improvements; only re-fit game profile once geometry stabilizes.
