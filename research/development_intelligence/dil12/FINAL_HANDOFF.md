# DIL-12 — final result and handoff to Team A

2026-11-30 JST. **Research complete / adoption not authorized.** User agreed to stop expansion; [explicit stop checkpoint](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/115#issuecomment-7269124630). Last experiment completed success: [run 46355141742](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46355141742), job 141637393717, attempt 1, exact experiment head 33305a1ccccbcb88ef55a3d7a60ebed0d2afc3d3. Three ordinary workflows also succeeded. Blender steps skipped as intended. [Actual log projection](PACK_FINAL_RESULT.json). Artifact metadata verified; content not independently downloaded.

## Final Python packing observation

| Workers | Wall seconds | Parent + child CPU seconds | Observed descendant RSS sum KiB |
|---|---:|---:|---:|
| 1 | 162.949 | 164.712 | 272372 |
| 2 | 100.490 | 164.666 | 449232 |
| 3 | 83.344 | 228.961 | 698276 |

Two workers: 38.33% lower wall and -0.028% measured CPU change. Three: 48.85% lower wall and 39.01% more measured CPU. Worktree prep 0.661 s outside arms; Python setup/job overhead excluded. Each of nine invocations: 1415 reported entries, 7 skips, exit 0, 1357 recognized verbose rows identical digest. Remaining 58 rows not individually verified. Combined two packing runs 15 full-suite invocations, 21225 reported entries including 105 skips; not unique tests. Prior result [PACK_RESULTS.md](PACK_RESULTS.md), differing runner/order/environment, not a directly paired comparison across runs. 4 logical/affinity cores; visible non-root cgroup limits max, root unknown. RSS sample sum includes possible shared-page double counting and missed peaks. No measured pressure test; no power or billing inference.

## A-facing decision record

| Candidate | Decision / bounded scope |
|---|---|
| Verification selection and reuse | REJECT first candidate: full 7/7 vs 6/7, erroneous reuse of 2 failures. Keep mandatory checks. |
| Blender independent subprocess concurrency | Candidate: 2 workers resource-efficient, 3 latency-prioritizing for fixed 4 non-timing R20 cases. 120/120 exact matches, four native runs, two versions; see [scaling](NATIVE_SCALING_RESULTS.md). Do not parallelize timing groups or stateful provider chains. |
| Python Linux matrix packing | Candidate: 2 workers within one runner for three version suites when job slots are scarce; 3 only when latency benefit justifies measured CPU/RSS increase. Keep explicit executable and isolated worktree/HOME/TMP/logs. Same-version result counts and recognized rows match, not complete ID proof. |
| Separate jobs | Default for incompatible OS, independent VM requirement, privileged/stateful tasks, unknown dependencies, insufficient memory, incompatible toolchain or missing evidence. |
| 4+ workers / generic scheduler / broad job packing | Not justified by current evidence. Do not pursue in this research. |

Packing could reduce the three Python job slots to one if adopted; no controlled separate-runner counterfactual, no measured account queue improvement, no end-to-end normal CI speedup. Historical R30 PR peak overlap 11, 13 executed jobs, not account-wide. Keep standard GitHub concurrency limits. Do not equate job-slot reduction with speed or billable-minute reduction. Shared OS/Git metadata not independent VMs.

If A chooses to trial adoption in normal development: retain original mandatory check identities or explicitly approved equivalent required check mapping; exact source/environment, fresh outputs, all test cases and separate exit statuses, fail closed on missing results; use original full suites and full independent CI as baseline. Do not treat skipped research steps as fresh evidence. Preserve original CI fallback. Measure complete setup+execution+artifact time, per-job failures, coverage and resource pressure on actual target before changing required gates. A may decline without more DIL work. No modification to shared CI, main/dev, GL, ABCD or other projects.

## Stop gate

Final run checked, results and decision/limitations recorded, A handoff available here and PR discussion. No further experimental commits, 8-worker test, generic scheduler, automatic follow-up or other project implementation. Final documentation commit may run ordinary checks and intent-only research check; this does not constitute a fresh native/packing experiment. Reopen only for concrete adoption blocker with new owner/user direction. DIL-11 stays closed; individual addon pilot stays independent. Keep Draft PR #115 unmerged; research completion is not adoption.
