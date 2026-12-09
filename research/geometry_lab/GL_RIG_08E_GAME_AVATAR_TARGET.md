# Geometry Lab — Game/VRChat avatar target and practical tradeoffs

2026-12-06 JST. User-directed clarification after 08D; supersedes anatomy-as-end-goal interpretation. Research direction and source review only, no new mesh or runtime validation.

## Goal
Produce a practical human-shaped base mesh and rig suitable for game characters and VRChat avatars, with visually convincing proportions and deformation, not a medical simulation. Anatomy is explanatory evidence, not an obligation to reproduce every muscle. Investigate real game/avatar reference images, wireframes, shaded silhouettes and posed examples; distinguish artistic style choices from deformation defects. Search references as each region is researched. Do not copy proprietary geometry or publish private human assets.

## Platform research
- VRChat quality guidelines: https://creators.vrchat.com/avatars/avatar-quality-guidelines/
- Performance ranks: https://creators.vrchat.com/avatars/avatar-performance-ranking-system/
- Rig requirements (explicitly marked outdated; verify against current SDK): https://creators.vrchat.com/avatars/rig-requirements/
- Current Unity version: https://creators.vrchat.com/sdk/upgrade/current-unity-version/ (official page states 2022.3.22f1 at review)
- Unity rig importer: https://docs.unity3d.com/ja/current/Manual/FBXImporter-Rig.html ; skin renderer: https://docs.unity3d.com/ja/2022.2/Manual/class-SkinnedMeshRenderer.html
- Visual topology references, qualitative examples rather than universal standards: https://polycount.com/discussion/221153/wip-character-topology ; https://blender.stackexchange.com/questions/139497/do-we-need-corrective-shape-for-shoulder-deformation-when-arm-stretch ; https://thundercloudstudio.artstation.com/blog/G980G/topology-for-low-poly-game-characters-essential-tips-and-tricks-part-2

VRChat PC triangle thresholds Excellent 32000, Good/Medium/Poor 70000; mobile 7500/10000/15000/20000 respectively. Bone thresholds PC 75/150/256/400; mobile 75/90/150/150. These are rank thresholds, not universal upload caps; all avatar components count and overall rank depends on more than triangles and bones. Recheck before release. 08D research baseline has 21504 quads (~43008 triangles before modifiers), 62 bones. This is not an actual exported avatar rank; hair, garments, accessories, subdivision, materials and other components need budget. Prefer PC research baseline initially, consider separate reduced mobile output without degrading source. No user-mandated numeric budget yet.

## Acceptance and compromise
- Silhouette: credible front/side/back and three-quarter views, stylization allowed; compare practical references. Preserve characteristic shape, avoid unnecessary muscle detail.
- Topology: allocate loops to shoulder/axilla, elbow, hip/groin, knee, fingers and face where deformation warrants. Quads useful for authoring; exported triangles acceptable. Compare lower-poly alternatives rather than blindly subdividing.
- Rig: Unity Humanoid mapping, hierarchy, axes, rest/reference T-pose, hands/feet/head and finger mappings; test retargeted common poses and full-body tracking considerations. Preserve research rig separately from export rig. No assumption Blender drivers, constraints, corrective smooth or preserve-volume deformation transfer through FBX; test plain exported skin and explicitly supported runtime corrections. Unity standard four bone influences is an export comparison target, not a universal VRChat hard limit.
- Weights: normalized, local and smooth as intended, avoid unrelated motion, compare four-influence reduction and ordinary linear skinning to research baseline; add twist bones or shape keys only when visible gains justify runtime complexity. Check actual Unity import and SDK validation when available; do not claim compatibility from Blender alone.
- Pose set: neutral, arms down, arms raised/forward, elbows bent, forearm twist, fist, seated/squat, hip/knee flexion, combined poses; check silhouette, folds, volume, clipping and clothing clearance. Small hidden imperfections may be acceptable; conspicuous collapse, clipping, or broken retargeting not acceptable. No arbitrary numerical pass threshold without visual evidence. Walking physics parked; reuse past pose assets only as helpful.

## Next
08E: compare visual references for shoulder/chest/axilla and practical arm-down clearance; inspect current neutral mesh and skeletal landmarks, distinguish rest shape vs pose/weight issues. Compare local shape or topology changes and exported skin approximation before repeating broad weight sweeps. Record alternatives, visual evidence, costs and adoption decisions. Preserve private artifacts and verify public record, per existing policy.
