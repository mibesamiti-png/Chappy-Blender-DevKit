# DIL-13 first experiment — observed result

Frozen commit 927ef4d780305c6b78f3dbe8944f4ee063f394a0. Executed once in Code Mode JS from exact committed model and cases (8 development +16 held-out); no post-result tuning. [Raw per-case results](FIRST_RESULT.json). Same author created rules and gold; not independent or real multi-agent trial.

| Held-out | Correct action /16 | Exact action + read /16 | Mock reads | Missed actionable | Wrong resume | Extra actions |
|---|---:|---:|---:|---:|---:|---:|
| targeted | 16 | 16 | 14 | 0 | 0 | 0 |
| staleStop | 9 | 2 | 0 | 3 | 0 | 0 |
| eager | 2 | 1 | 0 | 2 | 14 | 14 |
| refreshAll | 16 | 14 | 16 | 0 | 0 | 0 |

Predeclared gate PASS. Targeted has one read maximum per event; compared with generous unconditional refresh (same logic, extra reads), saves 2 mock reads. Stale stop and eager are intentionally simple baselines, not actual Hub/ABCD failure rates. No actual authority, user intervention, API/token costs, end-to-end resumption or multi-agent liveness measured. Read-only incident audit confirms new Lab comment after J4 stopped, not actual Hub internal trace. Model assumes valid task/rev/role/permission/assignment/attempt flags are provided by trusted input; no authentication, CAS or actual API implementation. Does not prove repeated-event idempotence, ownership recovery or failure detection. Next bounded sequential trace with persistent assignment/attempt identifiers and finite event budget, if useful; no extra snapshot tuning or production change. DIL-12 remains closed.
