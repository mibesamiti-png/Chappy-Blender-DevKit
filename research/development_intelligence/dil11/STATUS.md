# DIL-11 — current status

2026-11-29 JST. Owner-directed independent research, PR #115 draft. Latest previous DIL-10 HEAD 70fb5701d65449839bcccacffd0d55d0afcf27a9 ordinary CI 3/3. No ABCD/GL assignment. GL incident report is user-supplied, not reconstructed; actual cause of behavior drift unknown.

- [Method, relation to DIL-01–10 and roadmap](METHOD.md): frozen at 7f8908b755d3ec25ac0ea518300f910163e2f097.
- Phase 1 actual Code Mode JS replay [results](FIRST_RESULT.json): E 24/24 matches, 13/13 detections, 0/11 false alarms, 50 rule checks +4 mock lookups vs A 24 checks. All seven narrow gates passed.
- Phase 2a [method](MINI_METHOD.md), [results](MINI_FIRST_RESULT.json): frozen 3cd534e16c158c04e599870ee1b63d4265dae1c2; E 6/6 valid miniature artifacts vs A 3/6, 1/1 required block preserved, duplicate new paths 0 vs 1, additional computations 5 vs 2, checks 15 vs 7. All four narrow gates passed.
- [Evaluation, failure cases and limitations](RESULTS.md). Both authored/scripted comparisons; no measured LLM behavioral or speed gains. Actual task trial, real tool/cost/user data and safe cross-session comparison remain unmeasured. No production adoption, permissions or additional shared CI.

Phase 2b [actual source evidence scoping](FIELD_RESULTS.md): 14 authored claims on pinned actual public records, scoped 14/14 with 6 unknowns; forced-binary comparator 8/14. No independent raw-text extraction or agent behavior trial; old-session reports not verified. Previous exact-head ordinary CI 3/3 (46243290500, 46243290555, 46243290584).

Phase 2c [raw job signal extraction](RAW_RESULTS.md): 8/8 stage matches, 4/4 unknown controls, 4 actual job-list reads. Prior head bed3174a ordinary CI 3/3. No behavioral evidence or automatic restart.

Phase 3a [bounded real DIL task](REAL_TASK_PILOT.md): actual missing replay entry point repaired using unchanged extractor. Node v22.16.0 projected 8 records + 4 controls pass; 4 mutation checks rejected; full original archive replayed separately in Code Mode. No causal LLM comparison. Prior head 8ad2fe24 ordinary CI 3/3.

Phase 3b [operational exception audit](OPERATIONAL_AUDIT.md): two healthy snapshots, one actual historical same-head retry; direct attempt/job evidence and targeted HTTP403 log confirm recovered dependency failure. Normal anomaly screen required no extra job/log requests. Previous exact-head CI 3/3. No change to other teams.

Initial investigation closed as provisional advisory candidate. Actual paired model behavior, total costs and safe session exchange remain unmeasured. Resume only on genuinely comparable independent task/context or new observed operational evidence; no more scripted accuracy expansion. Reuse DIL-09/10 and GL-owned inventory references; no mandatory A work or deployment. Refresh live PR/HEAD/CI on resumption; final commit CI status must be checked separately.

## Deferred concrete incident (2026-12-03)
[Green job / failed required test follow-up](GREEN_CI_FOLLOWUP.md), user relayed Dot report. COMPLETE in bounded scope after DIL-14; initial research stays closed. No CBDK defect presumed; actual incident and scoped audit/injection completed. Reuse existing evidence scoping and CI resources; no full matrix rerun or shared CI change.

## Green-CI follow-up closure (2026-12-05)
[Result and evidence](GREEN_CI_RESULTS.md). Hub masking verified, CBDK same defect not observed in scoped audit; Bash 7/7 expected, Windows 2/2 expected on isolated intentionally red workflow. No shared CI change. Stop, no new automatic research. Individual addon pilot remains feedback-dependent.

## Deferred concrete incident (2026-12-06)
[Research durability / missing records follow-up](DURABILITY_FOLLOWUP.md). QUEUED, registration only. Existing DIL-11 public-safe save lag and completion-contract research extended using DIL-03/09/13/14. User reports GL-RIG-07U and missing post-Nov-30 public records; not independently verified, no causal claim. Dot owns recovery and recurring audit. DIL research will compare bounded prevention policies and evidence/readback, not duplicate recovery. Initial DIL-11 and green-CI follow-up stay closed; addon pilot priority unchanged. No experiments, production edits or new automation.

## Durability progress (2026-12-06)
Active: scoped public ref audit complete; sanitized archive observed, recovery completeness and cause unknown. [Incident](DURABILITY_INCIDENT.md), [frozen method](DURABILITY_METHOD.md). Next one fixed comparison and bounded actual non-sensitive readback test; no GL edits or recovery.

Phase 1 frozen result PASS: [comparison](DURABILITY_RESULTS.md), no post-result tuning. Next isolated non-sensitive actual readback test and final advisory handoff; no GL recovery.

## Durability closure (2026-12-06)
[DURABILITY_FINAL_HANDOFF.md](DURABILITY_FINAL_HANDOFF.md): phase 1 gate PASS; actual local Git 7/7 classification after workspace loss, only 3/7 authoritative records verified by design. No actual GL restoration, host-loss/ACL or production proof. Research closed, owner adoption separate; addon feedback remains independent. Final docs CI separate.
