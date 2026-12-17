# DIL-12 runner packing — first measured result

2026-11-30 JST. [Run 46354371467](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46354371467), job 141634922984, exact head f6a7033429927229691f5b2e263dc6d3372cd8f1, ordinary CI 3/3 and packing research job success. Native Blender steps correctly skipped (no Blender proof for this head). [Actual marker projection](PACK_FIRST_RESULT.json); artifact metadata available, contents not independently downloaded. Four logical/affinity CPUs.

| Arm | Wall s | Child CPU s |
|---|---:|---:|
| Serial | 110.504 | 103.031 |
| 3 workers | 47.371 | 135.692 |

57.13% lower wall time, 31.70% more child CPU. Each of six full unittest invocations reported 1415 tests, OK (skipped=7), exit zero. 1356 recognizable verbose rows per invocation, identical digests; 59 rows not independently matched, so not complete per-test-ID proof. 8490 total reported test entries including 42 skips, not unique test cases. Separate worktrees/HOME/TMP/logs; OS and Git metadata shared. Previous interpreter explicit path verified but inherited PATH/setup-python environment of final version could affect child commands. No claim of full VM isolation or actual separate-runner speed/queue/cost savings. Historical R30 test jobs 56/65/42 s on other runners not a controlled counterfactual.

## Next bounded comparison

Measure 3,2,1 workers in one round on same 4-core-class runner; reverse prior order, nine full suites, nine fresh worktrees. No additional runner matrix. Reuse native_compare MemorySampler, resource_context and self_cpu; record sampled descendant RSS (shared pages counted, short peaks missed), parent/child CPU and worktree preparation separately. Preserve exact unittest CLI; separate stdout/stderr to improve observable verbose coverage, still report projection coverage explicitly. Isolate version-specific PATH, library and pkgconfig paths and verify PATH interpreter; same environment rules all arms. This is one round, not a statistical benchmark; differences in runner or measurement conditions prevent direct attribution across runs. Prior result remains unchanged. Evaluate 2-worker tradeoff rather than insist on 3 workers. No production check changes or automatic adoption. Trigger existing DIL-only job with explicit packing intent; no Blender repetition.
