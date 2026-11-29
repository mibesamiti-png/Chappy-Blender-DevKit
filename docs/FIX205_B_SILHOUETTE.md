# FIX205 B — synchronize renderer camera before reading projection

## Scope and provenance

Official dev 01fb426473d369e84bff181bf6ee4040db34bc75; #125 revision 28
active, independent seven CI passed. GL #205 and GL research oracle pinned
6d3b5a08d9c234da042214617812109dda708935, audit.py blob
1dbf1ec499f1929fc42e8387a37cb6cda9074d5d. Reuse its exact three fixtures
and ray/slab oracle, direction/scale checks, decoding and comparison.
Original production renderer Git blob ec3cf01810743c628abbbb41c44bab390b1d567d.
GL observed 8/41 exact views, 7788 mismatched cells, one signature per group
on 4.4.3. That is research evidence, not B's candidate run.

Production changes only two explicit view-layer updates in _position_camera
(after transform, after setting orthographic scale) and additive metadata
silhouette_camera_revision="view_layer_sync_v1". No change to raster math,
view conventions, scale factor, renderer API, scene/part enumeration, mesh
data, or other scripts. Second update establishes evaluated camera state before
both actual render and silhouette consumers; diagnostic one-update comparison
is recorded but not a production optimization claim.

## Native gate requested from A

Shared CI is A-owned. Add one step to the existing Linux Blender matrix
(after EGL/OpenGL setup; can follow existing deterministic GLB visual fixture):
```bash
set -euo pipefail
mkdir -p reports/ci
"$BLENDER_PATH" --background --factory-startup --python-exit-code 7 \
  --python scripts/blender_glb_fix205_smoke.py \
  2>&1 | tee reports/ci/glb_fix205.log
grep -F 'CBDK_FIX205_NATIVE_PASS ' reports/ci/glb_fix205.log
```
Retain reports/ci/glb_fix205/audit.json, log and fixed preview files in
existing CI artifact rules if not already covered. Fresh output folder
required; no reuse of prior results. A must wire the B candidate and return
exact new head/run/job IDs; normal five CI alone do not satisfy the new gate.
B has not edited shared workflow. Script reconstructs exact prior renderer
bytes by removing only the known changes, checks pinned Git blob identity
before loading; no arbitrary input or user code. On 4.4.3 asserts historical
baseline reproduction 8/41, 7788 cells. Tests actual fixed production path:
8 groups, 41 views, exact zero-cell differences, reversed order full
signature equality, meaningful distinct views per asymmetric group. Records
one-update diagnostic separately. Fixed synthetic offset_pair exported to
GLB then invokes actual renderer main (import, studio, camera, seven
renders, two thumbnails, scene/part silhouettes, metadata). Checks 24
camera placements with independent projected extent and no clipping of
fixture bounds, 15 analytic masks, nine PNG headers/dimensions, imported
bounds, scene/part variation and unchanged GLB/source. PNG header and
camera bounds checks are not a pixel-by-pixel rendering oracle. New marker
only after all checks. No arbitrary mesh/roll/evaluated modifier claims.

## Historical compatibility and scope boundary

- Affected: ortho_scale/framing from _projected_extent, actual rendered
  scene images and object thumbnails potentially framed using stale prior
  transform; _view_silhouettes and _object_silhouettes camera matrix reads
  can yield stale/repeated view-specific masks, filled_cells, bbox and
  centroid. Existing images may differ even though render itself evaluates
  transforms; not proof all old images are wrong.
- Unaffected by this specific camera path: pre-camera imported object
  rows, world bounds, counts, original material names, transforms, GLB
  static inspection, and independent mesh/surface/R26/R27/R28 native
  metrics that do not consume renderer silhouettes. Bounds/topology
  calculations in glb_compare remain separate from silhouette scores.
- Existing schema_version=4 and binary grid shape unchanged; new additive
  provenance distinguishes newly generated metadata from unmarked old
  metadata. cbdk/glb_render.py accepts the kind/count/views/thumbnails
  and ignores this extra field. cbdk/glb_compare.py _load checks kind,
  _silhouette_map/_silhouette_iou check grid/payload but no camera
  provenance. Thus current reader is structurally compatible, not
  semantically safe for old/new silhouette comparison. Even a same-grid
  self-compare cannot prove camera correctness.
- CLI glb-preview emits scene metadata paths; glb-compare consumes those
  files and glb-diagnose turns scene/object silhouette differences into
  hypotheses. glb_debug_focus/glb_visual_experiment_review/glb_experiment_triage
  bind report digests; digest binding identifies bytes, not camera validity.
  Downstream conclusions relying on old masks need case-specific review.
  No claim of universal historic corruption or bulk invalidation; preserve
  source evidence and hashes. For a new silhouette comparison regenerate
  both sides with the same verified renderer/provenance and original GLBs
  where available, otherwise mark silhouette evidence unavailable/unverified.
  Do not silently mix marked/unmarked metadata. Do not overwrite historical
  reports or fabricate old revisions. Existing compare CLI does not enforce
  this boundary; A must decide scoped consumer provenance gate/schema
  migration before normal acceptance (separate authorization required by
  allocation; B stops this portion here).
- No cache migration, historical evidence rewrite, private assets, #206,
  R30 or F022-02. New provenance alone is not acceptance. B CI/new native
  measurements pending.


## A-authorized consumer guard (PR #209 comments 7255123998 / 7255256776)

Wired HEAD 04129d8e8545f7df17926283bd5e64606ae76921 passed all five CI:
Python46257326668, Windows46257326700, Chromium46257326644,
Handoff46257326643, Blender46257326662. Native jobs 141328923077 (4.4.3),
141328923284 (4.5.15), 141328923265 (5.2.1) each reproduced old 8/41 and
7788 cells; fixed 41/41 and zero, order invariant, direction/scale checked.
Each real GLB: 24 placements, 15 masks exact, 9 PNG headers, source unchanged.
Renderer SHA cc14900f278c0377bb39a69a40f82d190398dd7103c6f526d0e9f6866b7d90d1.
One-update diagnostic also zero in these fixtures; keep two updates, no
optimization requested. Tee/grep duplicate markers are not separate runs.

A authorized minimal comparator/test/docs scope after native gate. Comparator
now refuses explicit unknown or invalid revision values, and any nonempty
scene/part silhouette map unless BOTH inputs declare view_layer_sync_v1.
This includes unavailable-only nonempty maps conservatively. Two genuinely
bounds-only legacy inputs still compare using existing bounds/topology; no
silhouette scores or revision claim. Mixed revision with neither input
containing masks is likewise bounds-only. Output evidence has additive
silhouette_camera_revision (known revision for nonempty matching maps, null
for bounds-only). Availability and score flags still distinguish missing
masks; revision is a format/provenance declaration, not authenticity proof.
No change to IoU calculation, thresholds, matching, schemas, source GLBs or
past reports. A failed file comparison does not overwrite existing output.
Synthetic compare fixtures with masks explicitly declare the corrected
revision; legacy bounds-only fixtures stay unmarked. Five added tests cover
legacy bounds-only, legacy/mixed scene and part masks, unknown and one-sided
inputs, valid corrected/unavailable masks, and historical file preservation.

Existing diagnosis/linked review accepts old comparison reports; not a
migration or historical validity proof. Do not interpret an old stored report
as newly verified. New comparisons are guarded at source metadata boundary;
wider stored-report provenance enforcement is outside this authorized fix.
Final exact-head five CI and all three new native markers pending.


## Final candidate fixture compatibility correction

HEAD 0fa8858799773ad1e9218680162a827d2ddc46a9: Python46259024981 and
Windows46259024917 failed. Python 3.13 exact log job141334253535:
1395 tests, 36 errors, all the same missing/mixed camera provenance error.
All five new FIX205 comparator controls passed. The failing R14/R15/R16
and GLB regression cases share test_glb_evidence_triage_r14.authored_case,
which constructs fresh artificial mask data using the scene test helper.
It was still using the legacy unmarked test fixture default. Mark ONLY
that common newly authored synthetic metadata as corrected via the existing
test helper argument; no old report, real measurement, production guard,
test expectation, or unrelated module changed. This is not relabeling
historical renderer evidence. The R15/R16/GLB tests need no individual
changes. Full exact-head 5CI and new native markers must be rechecked.
