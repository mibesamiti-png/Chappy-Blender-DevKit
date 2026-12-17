# DIL-12 Phase 2b — first real native comparison result

2026-11-30 JST. [Run 46351555304](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46351555304), job 141626035159, attempt 1, exact research head 6fe36fcdcb5b6bc0f8157dd7b47142bdf4901150. Completed success; all three ordinary workflows also succeeded at that head. Actual logs confirm official Blender 4.4.3 cache hit and pinned archive SHA256 pass, R20 original prep pass, six measured arms, 24/24 exact full report matches, artifact upload success. [Artifact 15345953560](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46351555304/artifacts/15345953560) metadata verified, contents not independently downloaded. [Raw marker projection](NATIVE_FIRST_RESULT.json) preserves the actual JSON values from logs.

| Pair | Serial wall s | Two workers wall s | Serial child CPU s | Two workers child CPU s |
|---|---:|---:|---:|---:|
| 1 | 8.785 | 4.572 | 8.913 | 8.911 |
| 2 | 8.867 | 4.537 | 9.002 | 8.943 |
| 3 | 8.893 | 4.555 | 9.029 | 8.941 |

Median serial 8.867 s, two workers 4.555 s: 48.63% lower median elapsed, 1.95x speedup for these four comparisons. All three pairs faster. Paired child CPU ratios 0.9998, 0.9935, 0.9902: essentially unchanged child CPU, not total CPU/power/memory. All 24 reports exactly matched original reports, input hashes preserved and fresh output enforced by harness. This is real Blender, not a synthetic timing surrogate.

## Limits and decision

This is an initial positive bounded experiment: one runner, one version, fixed four non-timing R20 cases, three paired arms; all share the same immutable prepared fixtures. Prep was executed once and excluded from arm timings. Full workflow acceleration, independent fixture generation, peak memory, runner-to-runner variance, fault injection, detailed child phase profiling, and production integration remain unmeasured. No inference that the full CI is twice as fast. No reduction of any mandatory gate or change to the shared workflow. Do not generalize to R20 timing samples or stateful provider runs. Next: validate failure isolation, resource pressure and repeatability across distinct runner/version before widening scope; compare complete R20 baseline/candidate only after preserving preparation and all original assertions. Stop if failure or no repeatable benefit. A approval needed for formal adoption.
