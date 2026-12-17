# DIL-12 Phase 2b — native experiment boundary and next candidate

2026-11-30 JST. Starting DIL head 78ee8ca3119ad27c91d0ff63e32ee07ba1ab1672; ordinary CI 3/3 (46346795429, 46346795433, 46346795413). R30 source pinned at 95117011924588a7b57758a4d26d7564859539bd. Research only. Phase 1 rejection unchanged.

## New source audit (not a runtime measurement)
Read scripts/blender_surface_inventory_smoke.py lines 376–588 and 675–739; cbdk/glb_surface_pipeline.py 67–151; scripts/blender_glb_surface_review.py 32–184; scripts/blender_joint_integration_smoke.py 110–230; workflow 1370–1425. Previously recorded source blobs still identify these sources.

| Group | R20 calls | R21 calls |
|---|---:|---:|
| Warmup and timed samples | 12 | 4 |
| Legacy parity | 1 | 0 |
| Same/retessellation, cut, over, old-cap | 4 | 0 |
| Dense work-budget control | 1 | 0 |
| Closed and tie | 0 | 2 |
| Part cap, face cap, global budget | 0 | 3 |
| Total | 18 | 9 |

27 nominal separate native child launches and 54 GLB import attempts if all comparisons reach both reads; 16 launches in the four warmup/measurement groups. Static count, not observed successful imports or elapsed savings. Dense separately reports elapsed time; it also remains serial. Each child uses factory startup, disable-autoexec and python-exit-code; each input has its own factory reset and import. No same-path deduplication. Parent validates marker, exit status, strict report schema and timeout, and input hashes are checked by calling tests. Retain all of these.

R20 dense files feed R21 global budget. R20 parity uses prior result; R21 closed and tie share closed_a; R21 face cap reads large_a. Fixture generation mutates the parent Blender scene via factory reset: do not run bpy exports concurrently in one process. Provider chain has adopt/restore/cancel/fault sequences and a separate evidence contract; do not parallelize its stateful operations. Workflow also checks exact provider snapshot and has a version-specific GUI phase; no shortcut.

## Bounded next native experiment (not yet executed)
Select the single R20 2048 non-timing group same, cut, over, old_cap. It is after the four timed comparisons for 2048. Keep all original cases, assertions and names. Prepare synthetic fixtures serially in the parent using original source, then call unchanged trusted run_glb_surface_review with the same per-case profiles and fresh unique JSON targets. Baseline serial; candidate at most two worker threads waiting on independent Blender child processes (no bpy calls inside threads). All tasks must complete and each original assertion run; any error is a failed trial, no historical result is accepted. Preserve each input pre/post hash and output uniqueness, reject partial/extra results. Only read-only input files can be shared. Dense, parity, timing repetitions and R21 remain serial. A new clean checkout/output directory per arm, no edits to shared CI or source in repository. First isolate and profile one pair before changing scheduling. No attempt to replace all CI.

Native measurement plan: record clean parent command, exact source/executable/fixture hashes, Blender/Python/OS and available cores/memory; baseline parent roundtrip and child-process elapsed with one instrumented copy in isolation for startup/import/geometry/report phases (instrumented timings diagnostic, not optimization timings); retain original strict launcher/child semantics. For wall-clock comparison alternate serial/candidate order for three pairs on the same runner; no overlapping arms, no competing measured samples. Compare exact full report fields where deterministic (any timing fields documented in advance, never exclude status/work/coverage/safety), original assertions, complete case IDs, input hashes. Report per-arm elapsed, child elapsed sum separately from CPU, peak memory/CPU only when actually measured; parallelism can increase contention and resources. Any failure, mismatch, timeout, changed input, or invalid independence stops candidate. If no repeatable improvement or added complexity/resources outweigh benefit, keep serial. A positive isolated trial does not authorize shared CI changes. Full regression and A approval remain separate.

## Runtime gate
Current container checked: no blender executable on PATH; Python importlib find_spec('bpy') returned None; network git ls-remote failed DNS. CPU affinity 5 with cgroup quota 4 cores, not the target CI runner. No native execution or timing was possible. Existing shared CI cannot be modified by DIL, and no isolated native runner is established in this session. Do not fabricate a benchmark from synthetic sleeps or replace the actual workload with a toy. Stop at BLOCKED_NATIVE_RUNTIME; resume only when an authorized isolated trusted Blender runtime is available. The concrete experiment is scoped here so no user manual intervention or A review obligation is introduced. No ordinary or mandatory gate changed, no savings claimed, no DIL-11 reopening.
