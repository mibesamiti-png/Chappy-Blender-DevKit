# GL-RIG-08S — bilateral hip/knee correction with four deform influences

2026-12-06 JST. Reused existing local dedicated Blender 4.4.3, original 07N source SHA256 verified before and after. Reuse 08R code and six right hip/knee delta arrays; compare to freshly computed anchors (max difference required <2e-5). Independently derive six left-side deltas with the same inverse LBS formula. No base geometry or skeleton edits; no gait work. Keys added in memory only, no modified BLEND saved. No original driven shape key active above 1e-6 in these 20 poses.

## Method
20 lower-body poses x 5 modes (native, raw, corrected, raw with four weights, corrected with four weights) = 100 actual Blender evaluations. Neutral, 12 single-side anchors (hip45/75/105, knee45/90/120 each side), seven combined holdouts including unilateral, bilateral, asymmetrical abduction and foot angle. Raw modes disable volume preservation, downstream modifiers and driven keys. Twelve corrective keys driven by manually assigned piecewise linear angle coefficients. Same morphs before and after weight trimming, no refitting. Stable descending weight sort, retain four largest positive deform influences, normalize retained weights to original stored total. 1758 vertices affected (strictly positive definition, differs from 1744 at 1e-8 threshold in 08J); max discarded normalized mass .02084277, actual max influences 4, stored total change <=4.151e-8. Actual evaluated position difference from untrimmed raw or corrected <=2.385e-7 model units across tested lower-body poses, max RMS difference 4.599e-9. This is limited to selected poses, not whole-body trimming validation. Lower-body ROI union of dominant pelvis/thigh/shin edge groups, not anatomical segmentation; ratio to same-mode neutral. BVH candidates exclude shared vertex triangles, not exact/continuous collision certification.

| Pose | Min edge ratio raw4 / corrected4 / native | BVH raw4 / corrected4 / native | Low-area triangles raw4 / corrected4 / native | RMS reduction vs native |
|---|---|---|---|---:|
| unilateral hip100+knee90 (each side) | .12358/.38552/.38398 | 185/0/0 | 55/22/20 | 98.05% |
| bilateral hip75+knee90 | .25815/.48823/.48824 | 26/0/0 | 72/4/4 | 99.74% |
| bilateral hip90+knee105 | .17422/.42673/.40666 | 92/0/0 | 222/18/24 | 94.33% |
| asymmetric hip85/abd15/knee70 + hip65/knee75 | .28282/.45861/.48305 | 22/0/0 | 65/2/1 | 84.68% |
| bilateral hip105+knee120 | .09604/.32538/.32538 | 588/44/44 | 404/64/64 | 99.73% |
| left hip65/abd10/knee80/foot-10 | .35190/.55306/.54446 | 0/0/0 | 4/0/0 | 87.32% |

20 pose aggregate BVH raw4 1712, corrected4 88, native 88; 17/20 corrected poses zero candidates. Remaining 22 each unilateral hip105 and 44 bilateral deep. Anchor max vertex error vs native <=9.984e-6. Nine actual cropped renders (three combined poses, raw4/corrected4/native) reviewed: corrected contours closer to native, but deep hip crease and stylized shape persist. No anatomy acceptance, export, engine or runtime driver test. No adoption; retain 07N. Next investigate actual FBX roundtrip with a safe private export copy, compare mesh/morph/skin persistence and distinguish Blender import from Unity runtime validation. Do not repeat scalar weight sweeps or assume FBX carries driver logic.

Private archive Geometry_Lab_GL_RIG08S_bilateral_four_weights_private.zip: 32 entries, CRC verified, 21824119 bytes, SHA256 ab499bbe80d5629463401530135641f71905b02a60d269923e8f5c77afd6570a. Includes scripts, arrays, 12 deltas, logs, metrics and comparison renders; original 07N and 08R private assets required separately. Public record contains aggregate evidence only; no private geometry, coordinates, images, BLEND or links.
