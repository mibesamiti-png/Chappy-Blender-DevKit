# DIL-11 durability — first frozen policy comparison

2026-12-06 JST. Frozen 642383c98193f82863041e5fa60edef380c08efe, one Code Mode execution of exact committed source and fixtures. [Raw per-case results](DURABILITY_FIRST_RESULT.json). 3 development and 16 holdout traces. No tuning.

| Holdout | Complete | Incomplete | Blocked | Unknown | Unretained authorized required records | Modeled batch writes | Modeled record reads | ASCII payload bytes | False complete / privacy / duplicate write |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| immediate | 12 | 1 | 2 | 1 | 1 | 26 | 75 | 4291 | 0/0/0 |
| milestone | 9 | 4 | 2 | 1 | 6 | 15 | 63 | 3299 | 0/0/0 |
| batch3 | 9 | 4 | 2 | 1 | 6 | 16 | 63 | 3300 | 0/0/0 |
| risk | 11 | 2 | 2 | 1 | 2 | 20 | 73 | 4121 | 0/0/0 |

Predeclared screening PASS. Checks: allArmsSafe=true, riskHighRetained=true, riskRejectedRetained=true, cleanReduced=true, lossReported=true, blocked=true, unknown=true, verified=true, noOp=true, normal=true. Clean six-record case h01: immediate 6, milestone 1, batch3 2, risk 2 modeled writes. Risk retains high-value and rejected outcomes before loss, but loses ordinary h04 and a wrong-ref/failed-write h07. A trigger cannot guarantee durability when storage fails. Milestone and batch can be cheaper in normal conditions but vulnerable to abrupt loss. All share the same supplied classification, identity, authoritative record readback and independently retained expected inventory; results do not prove how to generate that inventory or classify private data. The UNKNOWN case h14 has deliberately incomplete inventory; if a real project has no independently retained sign of unrecorded work, it cannot reconstruct the existence of that work just from GitHub. Model's terminal loss count means authorized required current content absent/mismatched, not confirmed irrecoverable in real life; no actual filesystem, Git, API, time, token or price evidence. Counts reflect this adversarially authored workload, not real incident rates. No universal optimal save frequency. Next only bounded actual non-sensitive Git readback/restore experiment; no further synthetic tuning.
