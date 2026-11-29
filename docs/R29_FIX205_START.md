# GL #205 — priority defect repair allocation (candidate)

2026-11-29 JST. User approved priority after R29. This is a corrective round R29-FIX205, not R30 or F022-02. Start only after this allocation is merged, independent seven CI succeed on exact dev, and A publishes Issue #125 rev28 active with this assignment. Until then B/C/D remain paused.

## Verified basis
- R29 code #203 dev a3a126f546728aa41dd209cfbed665cc3ceeb935; independent seven CI and four native environments.
- Milestone #207 dev 220817310229508d4c2dfefb6269ddd56a6cf6a3; independent Python46250632117, Windows46250632150, Blender46250632115, Chromium46250632363, Handoff46250632146, Kit46250632154, Skill46250632140 all success. Notion project mirror updated.
- [GL issue #205](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/issues/205). Research audit pinned at 6d3b5a08d9c234da042214617812109dda708935, research/organic_shape_phase213/silhouette_audit/audit.py (blob 1dbf1ec499f1929fc42e8387a37cb6cda9074d5d). GL reports 4.4.3 three asymmetric box fixtures, eight scene/part groups, 41 views: baseline 8/41, 7788 differing cells, candidate 41/41, zero differing cells, reversed order invariant. Research result is not production proof.
- Actual dev renderer _position_camera writes transform before _projected_extent reads matrix_world; _view_silhouettes reads signature thereafter without explicit update.

## B P1 — minimal correction and regression
1. Reuse pinned GL analytic ray/box oracle and fixtures, preserve attribution. Reproduce actual existing renderer baseline on 4.4.3; do not duplicate research infrastructure. Evaluate two view-layer updates (after transform, after ortho scale); prefer smallest proven safe correction, not optimization.
2. Test all 41 views on 4.4.3/4.5.15/5.2.1, exact oracle agreement, zero mismatches, forward/reverse order, independent direction and scale. Assert meaningful distinct signatures on asymmetric geometry; do not require distinct signatures on symmetric views. Verify actual GLB import/render framing and part-specific/scene signatures through existing native GLB test path, no private inputs.
3. Inspect existing renderer fingerprint metadata/schema consumers and cached/historical evidence. Document affected versus unaffected measurement paths and compatibility; never silently treat old fingerprints as equivalent, invent historical corruption, bulk invalidate or rewrite previous reports. If compatibility requires wider schema or migration, stop that part and ask A for scope.
4. Scope: scripts/blender_glb_render.py, dedicated GLB regression test/fixture/docs only. Shared CI workflow wiring belongs to A; request exact needed command, do not change shared CI, STATE, HANDOFF or other owner files. Use latest dev at start, one draft PR against dev, exact SHA and five mandatory CI incl. Blender three versions; explicit new native marker from each version (not just prior smoke).
5. If existing tests reveal additional camera conventions or evaluated geometry issues outside this bounded fix, report separately; do not expand. No arbitrary mesh correctness claim, private renderer publication, #206, F022-02, automatic adoption, main/release.

## A / C / D
A owns integration, shared CI, evidence review and dispatch. C and D remain idle for this corrective round unless separately assigned; A may ask D for read-only audit after B submission. No separate duplicate implementations. A checks candidate and integrated exact HEAD gates, logs, historical evidence implications; closes #205 only after verified acceptance. #206 stays deferred for bounded review. Formal v0.17.0, 44 requirements/24 NEXT, last_verified and research branches unchanged.
