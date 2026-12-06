# GL-RIG-10I — abdominal form and independent navel controls

2026-12-07 JST. Continued 10H at 4f9054b6f7a6ce9032a0fee91924f14245805cc5. Reused 10H private candidate arrays SHA256 9b6af4d46603efde64e5efd7800b22dcf5ac1fdab2c377c2203684bde8e2e27f and existing pinned Blender 4.4.3 build 802179c51ccc, CBDK renderer helper unchanged. All 37 old arrays (32 morphs + mesh/mapping) exactly preserved. 9 new fields, 41 total. No private geometry published.

## Method
Seven heuristic controls: superficial abdomen envelope (242 moved vertices), rectus three-pair (68), four-pair (82), oblique form (158), navel up/down (41 each), width (32). Reference navel support from 19 original source indices mapped into 10A topology. Smooth longitudinal/lateral masks and navel protection for rectus; distinct 3/4-pair alternatives must not be stacked. Soft preset uses manually attenuated muscle coefficient, not automatic fat occlusion or physical tissue simulation. Initial envelope lateral offset used sign(x), creating midline discontinuity (2 edge warnings); replaced with continuous clipped x factor, standalone warnings 0. No gain sweep.
Actual nonzero source rows for navel in/out obtained from pinned MakeHuman a8bc2d54ff0ac92e78ff71431b1023eda42bf482, blob IDs 4b714163d117cad164f6ecdb73980cbdc16b4d19 and c52320cce65fb666ebc0929434aea9a0b1c4ce3f matched connector output. Manually transcribed 19 rows each into reproducible script, transferred using 10B coordinate and source-index mapping, 19 nonzero body vertices each; full raw files not saved or independently hashed locally. 10E harmonic method not applied this round; do not claim it was validated on 10A. Anatomy-inspired, no new anatomy source or measured biological parameters.

## Native evaluation
13380 vertices, 13378 quads, mesh.validate unchanged, every edge incident to 2 faces. 19 actual depsgraph states (base, 9 individual fields, 9 combinations), coordinate discrepancy vs NumPy <=2.383641e-7. All 19 zero nonshared-vertex BVH overlap candidates; not exact/continuous collision certification. 16/19 have zero edge, area and negative-normal warnings. Warning thresholds as 10D. Global min edge/area relative to base:
| State | Min edge | Min area | Edge/area/negative-normal warnings |
|---|---:|---:|---|
| Soft |.960516|.972578|0/0/0|
| Athletic 3-pair |.976421|.968329|0/0/0|
| Four pairs |.980891|.975537|0/0/0|
| Mixed |.973858|.972524|0/0/0|
| Soft+out+up |.330298|.347917|1/0/0|
| Athletic+in+down |.586094|.657615|1/0/5|
| Wide navel + out |.543560|.650174|0/0/0|
| Whole abdomen/lower soft |.955039|.965789|0/0/0|
| Whole abdomen/lower athletic |.976421|.968329|0/0/0|
Navel-in alone 1/0/5 warnings, NumPy min edge .741824, max edge 2.058820, min area .665950; navel-out alone 0/0/0. Directional warning not proof of inversion. Whole combinations do not include chest. Native separate readback exact faces, 41 keys plus Basis, all neutral, max coordinate error 2.3836403162391662e-7. 14 actual Workbench images (seven states x front/oblique), inspected montage; cropped abdomen intentional, irregular cut edges not full-mesh holes. Soft and athletic visible differences, segmented muscle contours artificial and 4-pair definition weak; navel detail abrupt in some states. EGL_BAD_MATCH logged but exit 0 and all renders saved. No rig, pose, engine, anatomy acceptance, continuous controls or formal adoption. Next improve abdominal anatomical landmark/skin envelope relationship and transfer 10E correction on actual source-mapped base, while prioritizing distinct equal-volume lower-body forms and chest-wall support. Do not keep adding sliders without eventual simple composition interface.

Private archive Geometry_Lab_GL_RIG10I_abdominal_forms_private.zip, 29 entries, CRC passed, 7582688 bytes, SHA256 fb2ca0a03aa13e7257366b78f5c711f3b16e73e89a82c9d295c5aad160322b63. Editable BLEND, complete arrays, 14 renders and comparison montage, build/validation/readback scripts, settings, metrics/logs, README and internal SHA256SUMS. Sibling 10H arrays required for regeneration. Public aggregate record only; library registration not independently confirmed.
