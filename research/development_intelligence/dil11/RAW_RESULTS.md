# Phase 2c — first raw job extraction result

Frozen 9f4a6ca47925427a2da380ff7dfd73d47ff806e4. Executed the same JS function in Code Mode after freeze on actual API job records (projected fields preserved in RAW_RESULT.json). No Node CLI claim. 8/8 expected stages matched, replay 5/5 and prospective 3/3, status-only 3/8, unknown 0/8, derived negative controls 4/4. Actual job-list API reads 4; no job-log requests. Gate PASS (narrow); no tuning. Historical questions are based on known reports, not blind. See all first outputs below; failure to recognize a name is not evidence of successful geometry or failed AI.

- 45702576557/139516220847: expected acquisition_failed, actual acquisition_failed; Acquire publisher-checksum-verified Blender 4.4.3
- 45702576557/139516221626: expected acquisition_failed, actual acquisition_failed; Acquire publisher-checksum-verified Blender 4.4.3
- 45702576557/139516754511: expected research_step_failed, actual research_step_failed; Run python -m cycles.r19.run --input runs/r19-input/ci-r18-raw.json --output runs/ci-r19.json
- 45702576557/139516833261: expected skipped, actual skipped; no failed step evidence
- 45702576557/139516902319: expected job_passed, actual job_passed; no failed step evidence
- 45532851996/138932184536: expected acquisition_failed, actual acquisition_failed; Acquire publisher-checksum-verified Blender 4.4.3
- 45520668308/138891772333: expected research_step_failed, actual research_step_failed; Run python -m cycles.r19.run --input runs/r19-input/ci-r18-raw.json --output runs/ci-r19.json
- 45524132560/138903546091: expected job_passed, actual job_passed; no failed step evidence

Only stage extraction; no root cause, no behavior detection, no whole-workflow success or actual task quality/cost measurement. A passed job does not mean an entire workflow or product passed. A failed research stage could be intended threshold rejection or runtime failure; targeted logs and specific research acceptance evidence required before deciding. These names are specific to CBDK; other workflows may abstain. Reuse DIL-09 summary and exact identity for selection. No additional detector training or CI changes. Next: use in bounded real task or separate-context trial if available; do not manufacture more synthetic accuracy or infer old-session drift from CI.