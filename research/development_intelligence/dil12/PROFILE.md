# DIL-12 Phase 2a — native regression cost localization (observational)

2026-11-30 JST. Previous DIL exact head c0f6e08d1d8130ea17e056952a8ec38b6f46c2d4 ordinary CI 3/3 (46345196568,46345196618,46345196541). No selection deployment; preserve Phase 1 failure. Read actual R29/R30 Blender 4.4.3 logs and exact run/job metadata. Sources: [R29 job](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46086343335/job/140796691236) / [R30 job](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46274781472/job/141383463272). Both attempt 1, completed success. [Projected observation](PROFILE_OBSERVED.json) preserves actual log marker timestamps, emitted timing values and common work counters; manually extracted, not a new general log parser. The numeric interval/ratio calculations ran in Code Mode JS. No full logs stored.

| Reported native parent roundtrip | R29 ms | R30 ms | R30/R29 |
|---|---:|---:|---:|
| 512 | 975.702 | 1747.538 | 1.791 |
| 1024 | 1623.257 | 3032.298 | 1.868 |
| 2048 | 3063.261 | 5786.68 | 1.889 |
| dense | 4862.142 | 9226.797 | 1.898 |
| 64_parts | 4371.819 | 8566.377 | 1.959 |

The 512/1024/2048 and 64-part values are medians of three measured repetitions after warmup; dense is one elapsed time, not a median. All corresponding emitted work counters match exactly across the two runs, including dense 4,000,000 triangle evaluations and 64-part 128 BVH builds. This establishes equal observed counters, not identical CPU work, complete environment or unchanged code; runtime contention/runner variation are hypotheses. Do not interpret two snapshots as a long-term trend.

| Marker interval (seconds, log timestamps) | R29 | R30 |
|---|---:|---:|
| Boundary multipart pass → R20 expanded pass | 35.744 | 66.555 |
| R20 pass → R21 part review pass | 24.298 | 46.241 |
| R21 pass → inventory pass | 10.211 | 15.431 |
| Provider step start → inner stub pass | 30.287 | 54.333 |
| Inner stub pass → bridge pass | 12.871 | 23.607 |
| Bridge pass → D native evidence pass | 64.235 | 119.030 |
| D evidence pass → provider pass | 0.130 | 0.104 |

Approximate intervals include intervening operations, setup and reporting; timestamps are logged output, may be buffered, step start has second resolution. Not per-function CPU timings. R30 inventory R20+R21 intervals total ~112.8 s of 132 s step, provider D evidence interval ~119 s of 197 s step. Not a measured opportunity to remove those seconds.

## Source inspection, pinned R30 head 95117011924588a7b57758a4d26d7564859539bd

- `scripts/blender_surface_inventory_smoke.py` blob 6bdf3e0da7cb62c7b661a5344eb58e754e8b2d66: R20 three mesh sizes, each four actual compare runs (one warmup and three timing samples), additional parity/retessellation/cut/limit/dense controls. R21 repeats 64-part comparison four times, plus closed/tie/part-limit/face-limit/global-budget controls. The dense input from R20 is consumed by R21; do not parallelize these whole functions as if independent. Existing input files are already reused in timing repetitions; repeated independent measurements are intentional, not duplicated preparation that can be deleted. Parent roundtrip time includes subprocess.
- `cbdk/glb_surface_pipeline.py` blob e14d5f8f8178da500b4e49ead6a32c56aa43ac93 and `scripts/blender_glb_surface_review.py` blob c3211d2e29f3a9191f46e68ffeb14be7fe055c: every review launches a clean factory-startup Blender subprocess; each side reads factory settings and imports GLB, then real geometry processing. Strict preflight, status, schema, output and failure handling must remain. Same-path inputs are intentionally read on both sides; avoid reusing measurement outputs or bypassing clean import.
- `scripts/blender_joint_integration_smoke.py` blob ed9762c7b7679b432bf6d2aebdf26afa7e6c8ac4; bridge blob 7108decc31ba858aa3b1ab8512aee72c4561a127; native evidence blob dd392e5b15ad92f825d98a99265d2a579b3db911. The inner actual provider run checks real generation/adopt/restore, cancellation, failure and budget. Bridge checks actual panel bindings with native operations; D evidence checks seven separate scenario histories, native/callback/iterator observations, lifecycle and two independent reads around shared operation returns. Resetting state and rerunning providers is part of behavioral coverage, not proven redundant. Replacing one scenario by cached results would defeat the test. Do not deduplicate reads solely because their values agree.

## Candidate decision

1. Do not pursue blanket caching of prior success or repeated stateful operations. Do not reduce repetitions that define the performance metric.
2. Highest next bounded candidate: profile the actual provider calls and GLB parent subprocess on one isolated pinned workload. Measure preparation/import, calculation, assertions and output separately; compare clean independent baseline with an optimization that preserves all fixture/test cases and independent assertions. A possible candidate is isolated worker parallelism for truly independent comparisons, retaining fresh processes, unique outputs and dependencies; leave repeated timing samples serial to avoid contention distortion. Compare total resources and wall-clock, record failures and input hashes. Do not replace the source scripts or shared CI.
3. Real Blender/bpy not present in this local container (checked); no optimized native trial was executed. A separate authorized isolated Blender runner experiment is needed. No prediction of saved minutes; no production change. If runtime unavailable, preserve results and stop rather than claim optimization.

This is a real diagnostic step, not a demonstrated CI speedup. Previous five-policy selection rejection unchanged. No ABCD/GL/CJM ownership changes; individual add-on pilot unaffected.
