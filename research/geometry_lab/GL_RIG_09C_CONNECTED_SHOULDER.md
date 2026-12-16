# GL-RIG-09C — connected shoulder-girdle sensitivity pilot

2026-12-06 JST. Continue anatomy-first direction. Reused existing dedicated local Blender 4.4.3 build 802179c51ccc, 09B evaluation and CBDK renderer. Original adopted 07N SHA256 verified before and after. No rest geometry, weights, rest bone hierarchy or original BLEND changes; no engine work.

## Method
Compare original, connected_lower, connected_directional. Preserve original driver-produced arm orientation. After reading original pose, mute clavicle, upper arm and scapular proxy quaternion drivers in memory. Transport rest upper-arm head through scapular proxy deformation, take midpoint of original head and virtual glenoid, project onto sphere centered at original clavicle head with original clavicle length. Rotate clavicle to projected point and counter-rotate upper arm in parent/rest-local frame to match original orientation. Do not translate bones or change length. Lowering proxy rotates around rest-converted model Y by .2*down; directional adds model Z rotation by -.2*forward. This is a heuristic sensitivity probe, not anatomical scapulohumeral rhythm or clinical linkage.

Three variants x ten poses x native/raw = 60 actual Blender evaluations. Raw disables preserve volume, downstream modifiers and driven shape keys. Dominant shoulder/forearm ROI, own-neutral ratios. BVH pairs exclude shared vertices; not exact or continuous collision certification. Maximum measured clavicle-upper-arm endpoint gap 0, clavicle head shift 0, clavicle length error 7.8011e-8 model units, upper arm quaternion difference reported 0 degrees. Max joint head shift .02767484 model units across candidates.

| Pose/mode | Minimum edge ratio original / connected_lower / connected_directional | BVH original / lower / directional |
|---|---|---|
| down60 raw | .48075/.46085/.46085 | 0/0/0 |
| down85 native | .62225/.62991/.62991 | 470/434/434 |
| down85 raw | .24037/.21061/.21061 | 502/470/470 |
| forward60 raw | .39750/.37921/.40407 | 0/0/0 |
| down45 forward35 raw | .45989/.43983/.45940 | 0/0/0 |
| down65 forward20 raw | .41647/.39350/.39748 | 0/0/0 |
| down75 forward45 raw | .40991/.39378/.39020 | 70/72/62 |
| down15 forward45 raw | .47545/.45197/.48189 | 0/0/0 |
| down50 forward60 raw | .41353/.40341/.41517 | 0/0/0 |

Down85 raw severe ROI edges 30/30/30, low-area triangles 9/15/15. Eight actual cropped Blender renders reviewed: original and directional variant, native/raw, down85 front and forward60 oblique. Shared bounds; open display shell boundaries are crop edges, not new mesh holes. Persistent axillary fold and unnatural shoulder silhouette. Fixed connection successful but not sufficient for deformation quality; 09B unconstrained displacement benefit does not transfer to this constrained design. No anatomical acceptance, no adoption, no modified BLEND saved. Preserve 07N. Next inspect axillary loop layout and actual compressed-face distribution, use prior 08K/08M findings to avoid repeating local retiling/support-loop sweeps, and consider a distinctly different local patch with anatomical landmarks. Do not repeat proxy gain sweeps. Unity/VRChat remain deferred.

Private archive Geometry_Lab_GL_RIG09C_connected_shoulder_private.zip: 19 entries, CRC verified, 14626533 bytes, SHA256 27e4df3303e5084d7ae76e794f9180262a14f7c387e1bf30e839bee0d13fef45. Scripts, logs, pose arrays, metrics, renders, README, input manifest; original 07N separately required. Public record contains aggregate evidence only, no private geometry, coordinates, images, BLEND or asset links.
