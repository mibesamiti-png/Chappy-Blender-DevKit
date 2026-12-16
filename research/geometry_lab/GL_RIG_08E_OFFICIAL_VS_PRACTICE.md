# Geometry Lab — Official specifications versus actual avatar practice

2026-12-06 JST. User-directed clarification supplementing GL_RIG_08E_GAME_AVATAR_TARGET.md (757696571204e0eb0662614305b47a7e936634c4). Policy update only, not a completed market survey.

## Independent evidence categories
1. Official technical requirements: upload/runtime restrictions, SDK and Unity compatibility, required humanoid mappings. Distinguish hard limits from recommendations and performance rank thresholds; distinguish PC and mobile.
2. Observed production practice: actual distributed game/VRChat avatars and base meshes, including commercial and openly licensed examples. Gather product specifications, wireframes, demonstrations and independently measurable assets where authorized. Popularity or availability does not establish technical quality.
3. Visual and deformation quality: silhouette, anatomy/stylization, edge flow, weight locality, joint deformation, clipping, corrective shapes and compatibility with clothing and common gestures.
4. Practical costs: rendering/runtime performance, editability, retargeting, clothing interoperability, export and platform constraints.

## Evidence and sampling procedure
- Record source URL, access date, asset/version, target platform, style, distribution type and whether a value is vendor-reported, directly measured, inferred or unavailable.
- Distinguish complete avatar from base body; clothed and unclothed configurations, optional meshes, LODs, triangles versus quads, applied modifiers, Blender source versus Unity import, all bones versus deform bones, and total avatar versus component metrics. Never infer actual performance rank from a partial specification.
- Seek diverse examples and clearly report sample size, selection bias, missing data and ranges/medians only when comparable. Public listing samples do not establish population-wide averages or active usage. Separate distributed assets from independently demonstrated in-use assets. Do not treat marketing images as proof of rig weights or topology; inspect actual assets only when legitimately available and permitted.
- Compare official thresholds, empirical distributions and Geometry Lab candidates separately. Do not optimize blindly to Excellent, copy inefficient commercial conventions, or treat a high triangle count as visual quality. Use measurable visual/runtime tradeoffs and document reasons for adopting or rejecting simplifications.
- No proprietary model redistribution or private mesh, BLEND, coordinate arrays or private renders on public GitHub. Record links, aggregate measurements and reusable generic methods only.

## Application
Before choosing numerical budgets or broad retopology targets, collect a comparable reference sample. Evaluate shoulder/axilla, hips, elbows, knees, hands and facial topology using actual production reference images and pose tests; validate Unity/VRChat compatibility separately. Preserve 07N research baseline and earlier walking experiments as optional deformation tests. Physical walking remains parked. No specific numeric target is mandated by this clarification.
