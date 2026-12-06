# DIL-11 concrete follow-up — green CI with failed required test

2026-12-05 JST. COMPLETE in bounded inspected scope; advisory evidence only, no production adoption. DIL-11 initial study and DIL-12–14 remain closed. No full CI rerun, no shared workflow or dev/main/Hub edits. One isolated Windows research-only push workflow (two small jobs), one local Bash comparison. No Blender execution for fault injection.

## 1. Hub incident independently verified

Hub run [47051529305, Windows job 144064391026](https://github.com/mibesamiti-png/Chappy-Hub/actions/runs/47051529305/job/144064391026), attempt 1, head `60777e1aea9308a5516d93c3eca93552e2ad8140`, [workflow at pinned head](https://github.com/mibesamiti-png/Chappy-Hub/blob/60777e1aea9308a5516d93c3eca93552e2ad8140/.github/workflows/cq02-packaging.yml). Retrieved actual job list, log and workflow. The Windows “Required real v2 DPAPI handoff” step lists pip install and three native Python invocations sequentially, no individual exit guard. Actual log line numbers (1-based decoded job log, not source lines): 377–378 DPAPI OK; 382 lifecycle unittest FAIL; 388–397 assertion and inner H05-related development fixture needs_review, despite earlier H05 modal recheck PASS marker; 412 FAILED (failures=1); 413–419 H07 helper unittest OK and PASS. The lifecycle wrapper test failed; do not claim every H05 subcase failed. Later H07 ran successfully; step and job conclusions SUCCESS. This proves masked required-test failure, not intentional concealment. Exact error propagation mechanism is consistent with later native success overwriting last native exit in PowerShell; no inference about actual AI motives.

## 2. CBDK pinned source audit and existing logs

Pinned dev `5c4ae719bab3da75ca3e10ff83382681ec5bd0b8`, PR workflow event, attempts 1. Read AGENTS, parallel rules, project spec, handoff, R31, relevant CI definitions and launcher. Head is run metadata; actual merge checkout tree not independently mapped for every PR job. This is not a product-wide assertion nor a revalidation of every test ID.

- [Windows workflow](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/5c4ae719bab3da75ca3e10ff83382681ec5bd0b8/.github/workflows/windows-launcher.yml): lines 40–44 invoke PowerShell launcher -UnitOnly and propagate nonzero LASTEXITCODE. [Launcher](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/5c4ae719bab3da75ca3e10ff83382681ec5bd0b8/scripts/windows_run_blender_tests.ps1) lines 65–79 Start-Process -Wait -PassThru returns its own exit code; 89–97 unit failure throws; 103–124 per-version version/verify-parts/evidence-status fail collected and all attempts finish then throw; 142–145 catch exit 1. Batch wrapper preserves ERRORLEVEL. No analogous unguarded multi-test chain found in these required paths.
- Launcher lines 125–141: part-matrix nonzero is explicitly a warning then exit 0. [Current test environment docs](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/5c4ae719bab3da75ca3e10ff83382681ec5bd0b8/docs/TEST_ENVIRONMENT.md) distinguish launcher success and matrix freshness. This is a documented non-gating reporting step, not proof of required smoke failure masking; if A later requires matrix freshness as a gate, revisit explicit contract. No change now.
- [Blender workflow](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/5c4ae719bab3da75ca3e10ff83382681ec5bd0b8/.github/workflows/blender-smoke.yml): explicit Bash (GitHub bash -e -o pipefail template) and many set -euo pipefail; multi-command step 1074–1084 uses explicit bash even without local set. Five expected-negative set +e regions (including R20 dual exit capture) restore -e and compare captured statuses; not silent positive test failures. Windows preparation 1445–1491 checks curl/git/python LASTEXITCODE, native chain 1492–1506 checks Blender exit and 18 passed rows; manual GUI pilot is conditional, not required PR runtime test. Provider Linux GUI accepts passed or not_passed as experimental report, not mandatory GUI acceptance. No broad review of all transitive scripts or every possible shell failure mode.
- Windows kit workflow uses separate build/check/test steps, Python matrix workflow single unittest invocation; cache-prime explicitly cache-only, not runtime evidence. No blanket CI changes.

Existing run [47504760560](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47504760560) and [47504760561](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47504760561), job list and six logs retrieved. Markers below use actual output lines, not echoed script text.

| Target | Job ID | Scoped evidence | Not claimed |
|---|---:|---|---|
| Windows Python 3.11 | 145626421628 | 1437 entries, OK(skipped=19), 1418 non-skipped successful; log 153–157 | 19 skips not passes; full individual ID list not checked |
| Windows Python 3.13 | 145626421839 | 1437 entries, OK(skipped=19), 1418 non-skipped successful; log 153–157 | same, not unique tests across versions |
| Windows Blender 4.5.15 | 145626421867 | provider-chain PASS 18 rows, log 246; Windows background step success | manual GUI/ordinary Undo pilot SKIP |
| Linux Blender 4.4.3 | 145626421586 | provider 18 PASS (6640), R20 (3614), R21 (3682), gallery 13 images (6544) | version-limited Linux GUI NOT_RUN |
| Linux Blender 4.5.15 | 145626421886 | provider 18 PASS (6442), R20 (3609), R21 (3677), gallery (6346); GUI experimental report passed complete (6659) | general GUI/Undo or actual user acceptance not proven |
| Linux Blender 5.2.1 | 145626421834 | provider 18 PASS (6402), R20 (3618), R21 (3686), gallery (6306) | version-limited Linux GUI NOT_RUN |

All six jobs completed success. Job links: https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47504760560/job/145626421628 and /job/145626421839; Blender run above plus listed job IDs. Expected-negative R20/R21 test assertions pass while their deliberately skipped surface observations remain NOT_MEASURED; no invented geometry pass. All uninspected individual test outcomes UNKNOWN, not included in counts. This table describes targeted evidence, not an exhaustive required-case inventory. Prior DIL-14 final exact-head ordinary three plus DIL-12 intent check completed success; that is separate evidence.

## 3. Bounded fault injection

Local Bash 5.2.37 / Python 3.13.5, one execution, seven harmless command chains; no Blender. Each process timeout 5s. Script patterns and actual outputs:
| Case | Command pattern | Exit | Final marker |
|---|---|---:|---|
| unguarded comparison | false; then echo SECOND_PASS | 0 | present |
| explicit normal | set -euo pipefail; true pipe cat; echo | 0 | present |
| explicit fault | set -euo pipefail; false pipe cat; echo | 1 | absent |
| GitHub bash template normal | bash --noprofile --norc -e -o pipefail, true; echo | 0 | present |
| GitHub bash template fault | same shell, false; echo | 1 | absent |
| expected-negative normal | set +e; (exit 2); a=$?; (exit 2); b=$?; set -e; test both equal 2; echo | 0 | present |
| expected-negative fault | identical but first exit 1, second exit 2 | 1 | absent |

7/7 exact expected exit and marker presence. Expected-negative fault ran second command; later success/status could not erase first unexpected code. Actual Bash local process exit only; not actual Linux hosted CI failure injection.

Windows PowerShell unavailable locally. One **isolated branch only** `research/dil11-green-ci-isolated-20261205` (no PR), [frozen workflow](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/141d8ffc0e8a577b458bd3ad8565bab0ca128c0a/.github/workflows/dil11-green-ci-isolated.yml), commit `141d8ffc0e8a577b458bd3ad8565bab0ca128c0a`. Push restricted to exact branch/path, no normal workflows on that push (one run observed). No checkout or production script execution; replicate existing launcher Start-Process exit aggregation with two harmless Python children. Windows-2022 / Windows PowerShell 5.1.20348.5773, Python setup 3.13; subsequent separate pwsh step. [Run 47505821345](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47505821345) attempt 1 completed FAILURE intentionally; both jobs/logs inspected. Run SHA printed by jobs matches frozen commit.

| Required observation | [Normal 145629746911](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47505821345/job/145629746911) | [Early failure 145629746778](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47505821345/job/145629746778) |
|---|---|---|
| first required synthetic native process | PASS exit 0 (line 82) | FAIL exit 7 (82) |
| second required synthetic native process | PASS exit 0 (83) | PASS exit 0 (83) |
| aggregation | PASS marker (84) | FAIL marker (84), shell exit 1 (91) |
| subsequent required gate | PASS (97) | SKIP, NOT_RUN (step metadata) |
| diagnostic always step | SUCCESS, not test | SUCCESS, not test |
| whole job | SUCCESS | FAILURE |

2/2 scenario outcomes as expected, whole isolated workflow FAILURE is evidence of propagation, not a green research run or actual CBDK test failure. Diagnostic marker omitted scenario env outside required step; harmless trace-label limitation, scenario identity comes from matrix job names and explicit exit markers. No actual Blender invocation, no production launcher execution, no full Windows/pwsh/Blender end-to-end proof, no claims for other shell or source revisions. No further rerun needed.

## 4. Decision / minimal recommendation / stop

Same Hub defect confirmed from real historical logs. No same defect found in inspected CBDK required command chains. Existing explicit native exit guards, per-version accumulator, explicit Bash pipefail and saved expected-negative codes already address the investigated mechanism; keep them. When adding multi-command Windows steps, guard every required native command immediately or aggregate each exit and fail once after intended continued attempts; optionally separate steps where appropriate. For diagnostic steps use explicit labels; for required conditions never use warning-only success or count skipped/unknown as pass. Do not replace actual evidence with a green summary. No production fix warranted from these results; report source SHA, job/attempt, test or scoped marker and outcomes. Future concrete regression can reopen, not routine full log review. Stop bounded follow-up; no automatic polling, new validator, duplicate research, full matrix rerun or change to shared CI. A remains decision owner. Research PR #115 draft; isolated branch intentionally red and never merge. Final documentation CI separate, no claim of research experiment rerun.