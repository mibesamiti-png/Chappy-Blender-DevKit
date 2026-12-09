# GL-RIG-08X — chest, ribcage and shoulder contour trial

2026-12-06 JST. Continue user-directed static anatomy and weights review before game-engine integration. Existing isolated local Blender 4.4.3 build 802179c51ccc reused; original adopted 07N SHA256 verified before/after. Independent candidate from original, not combined with 08W. Reuse 08W rest arrays, validation code and CBDK render helper, 08N baseline. No gait/export work.

## Design and section inspection
Localized smooth bilateral displacement redistributes anterior torso fullness from lower chest toward upper-lateral chest, adds subtle posterior scapular-region relief and a central posterior channel, and adjusts superior shoulder transition. Smooth spatial taper, fixed connectivity, same displacement added to all existing shape blocks; existing bones and weights unchanged. Parameters heuristic, not calibrated anatomy or scan fitting. Gain constrained by rest edge ratio [.8,1.2], triangle area ratio >=.65 and normal dot >=.90. Selected gain .678021, 3030 vertices changed, max displacement .069981 model units, rest edge ratios .891054–1.200000, min area ratio .866514, min normal dot .955544.

Six horizontal and three sagittal sections use strict plane/triangle crossing on triangulated cage; through-vertex degeneracies omitted; sagittal planes shifted slightly to avoid exact zero-plane coincidence. Fourteen actual Blender render outputs: paired front/back/side/oblique upper torso and shoulder crops plus rear-oblique/underside/side views of anterior face extraction. Same original face set and combined view bounds. Cutout exposes reverse side of a display shell, not internal anatomy. Visual review: anterior fullness moves upward, back gets somewhat clearer contours; shoulder-arm separation remains weak. No independent anatomical acceptance. Section extrema relative to original: anterior extent at lower sampled chest reduced by about .035 model units, upper sampled level increased by .0475. Not a target anthropometric measurement.

## Weight audit and pose evaluation
Static spatial torso ROI (not anatomical segmentation): 1902 vertices, max weight sum error 7.04749e-8, neighbor L1 weight difference p95 .450936, max .589731, 24 vertices above four influences at 1e-8 threshold. Existing weights unchanged; no claim that normalization implies natural deformation.

14 new actual Blender evaluations: seven poses in native/raw modes, matching 08N baseline reused. Raw disables preserve-volume, downstream modifiers and driven keys. Edge ratios normalized to each mode/variant neutral; fixed spatial torso ROI measured separately from dominant shoulder/forearm group ROI. Whole-mesh BVH pairs are candidates, not exact/continuous intersection certification.

| Pose/mode | Torso min edge ratio original/trial | Whole-mesh BVH original/trial |
|---|---|---|
| shoulder85 native | .622252/.624345 | 470/466 |
| shoulder85 raw | .240369/.240371 | 502/502 |
| compound raw | .416474/.418286 | 0/0 |
| spine bend native | .588930/.593049 | 0/0 |
| spine bend raw | .587195/.590068 | 0/0 |
| spine twist raw | .884154/.883428 | 0/0 |

Elbow and twist minimum shoulder/forearm edge ratios unchanged; all other tested poses zero BVH candidates. Raw shoulder85 torso severe edges 25→24, compound 13→11. No meaningful resolution of axillary compression; modest static contour changes. No modified BLEND saved, no candidate promoted. Preserve 07N, retain 08W and 08X independent candidates. Next assess shoulder/chest transition with anatomy-informed weight distribution and coherent arm/chest candidate rather than repeating contour gain sweeps. UV, exact anatomical shape, full driver equivalence and Unity/VRChat not evaluated.

Private archive Geometry_Lab_GL_RIG08X_chest_shoulder_private.zip: 45 entries, CRC verified, 11846616 bytes, SHA256 2956adb9d40b5c5acbb93ab83f3ac813331ffd69a639d31db5464eff9fdd5a58. Contains private design/validation/render scripts, rest arrays, candidate delta, logs, metrics, section and cutout images. Full independent reproduction requires 07N and 08N baseline separately; comparison summary was produced by an ad hoc Python command, not preserved as a standalone script. Public record contains aggregate evidence only; no private geometry, coordinates, images, BLEND or asset links.
