# GL-RIG-08E — Market listing pilot and export-oriented skinning audit

2026-12-06 JST. Applies user directives 757696571204e0eb0662614305b47a7e936634c4 and d77e246de404c52550f5827a06105fcc448e8716. No physical gait work. Original adopted 07N unchanged.

## Market evidence (public vendor listings, accessed 2026-12-06)
Purposeful nonrepresentative sample; not downloaded assets, independently measured data, or usage statistics. Model count and body-only count kept separate. "Polygon" without explicit triangle notation is not presumed a comparable triangle count.

| Example | Reported model count | Reported body count | Source |
|---|---:|---:|---|
| ARCHI_XX | 10742 triangles | 6854 triangles | https://booth.pm/ja/items/7823177 |
| Maya | 69117 polygon unspecified | unknown | https://booth.pm/ja/items/3390957 |
| MAE | 102482 triangles | unknown | https://booth.pm/ja/items/5967571 |
| Kikyo | 108686 polygon unspecified | unknown | https://booth.pm/ja/items/3681787 |
| Manuka | 117236 triangle notation | unknown | https://booth.pm/ja/items/5058077 |
| Shinano | 137438 polygon unspecified | unknown | https://booth.pm/ja/items/6106863 |
| Minimuni | unknown | 12520 triangles | https://booth.pm/ja/items/7985146 |
| Amon | unknown | 66452 triangles | https://booth.pm/ko/items/8685811 |

Body scope (head etc.) and options differ. Amon is nonhuman male, not a same-style baseline. No population averages or actual performance-rank inference. Official reference https://creators.vrchat.com/avatars/avatar-performance-ranking-system/ is a separate axis. Do not fix budget based on this pilot. 07N 43008 triangles before modifiers remains a research baseline.

Qualitative shoulder topology references: https://thundercloudstudio.artstation.com/blog/G980G/topology-for-low-poly-game-characters-essential-tips-and-tricks-part-2 ; https://www.renderosity.com/forums/threads/2748028 ; https://polycount.com/discussion/230004/please-tell-me-if-my-shoulder-deforms-are-ok-im-going-crazy . Illustrate continuous chest/back-to-arm flow and weight gradients, not validated commercial rig assets. Unity four-weight standard is a comparison condition, not universal hard limit: https://docs.unity.cn/2023.3/Documentation/ScriptReference/ModelImporterSkinWeights.html .

## Actual Blender 4.4.3 experiment
07N original hip_candidate.blend; reuse 08D pose and BVH audit. Five modes x six poses (neutral, down75, down85, raise60, forward60, down60+forward20+elbow90+twist60), 30 conditions. Modes: native preserve-volume + corrective smooth + driven shapes; linear with correctives; linear with corrective smooth disabled; linear trimmed to four deform influences above 1e-8; latter with shape drivers muted and shape values zero. Bone drivers remain active in all modes, so this is an export-oriented approximation, not Unity/FBX runtime validation.

Deform influences: 1744/21506 vertices above four (8.109%); maximum 13; max discarded weight .02084281, mean .000119013. Keep top four and renormalize (modifier mask groups untouched). For down75/down85/compound, max vertex displacement attributable to trimming vs untrimmed linear raw .00020845/.00023546/.00016350 model units. Tiny influences below cutoff not separately stripped. No significant improvement or degradation from trimming in tested shoulder poses.

Down75 regional min edge ratios native .65125, linear+smooth .624 approx, linear raw .3369, linear four/no shapes .3369. Down85 native .62225, linear+smooth .578 approx, raw .24037, four/no shapes .24037. Down85 BVH nonshared triangle candidates 470/478/502/502/502 respectively; other five poses zero in all modes. Forward60 min ratio native .649 vs raw four/no shapes .3975. Six Blender renders confirm angular axilla collapse in raw linear mode, with EGL warning. The native pipeline hides a substantial underlying deformation problem. No geometry change, no modified BLEND saved. Local edge ratios are compression indicators, not anatomical acceptance thresholds.

## Next
Prioritize shoulder/axilla rest contour and edge-flow changes plus linear-skinning weights, compare raw linear and native modes jointly. Avoid adding corrective dependence before investigating basic geometry/weights. Keep 07N unchanged pending actual improvement. Test hips, elbows, knees and fingers separately before any export compatibility claim. Unity import and in-game test not performed. No visual evidence of real-world installed avatar prevalence from this sample.

Private archive Geometry_Lab_GL_RIG08E_export_skinning_private.zip: 30 entries, CRC verified, 8426639 bytes, SHA256 cfc88455b139936ec1ab4d5baf94b4c31e7a1ace508c6acb23b9cb465e5006a7. Contains actual scripts, JSON, arrays, renders and logs; original 07N input required. No private assets uploaded.
