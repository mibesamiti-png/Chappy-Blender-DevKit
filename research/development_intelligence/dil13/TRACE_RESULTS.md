# DIL-13 phase 2 — sequential replay result

Frozen commit b6a0732fee8f780762e122c95d698988f4cd4bfb; executed once in Code Mode from exact committed decision.js, trace.js, TRACE_CASES.json. 11 authored traces, 43 events. [Raw results](TRACE_FIRST_RESULT.json). No post-result tuning.

| Held-out | Exact traces /8 | Exact events /32 | Mock reads | Unexpected effects | Missed effects | Wrong resume | Budget overrun |
|---|---:|---:|---:|---:|---:|---:|---:|
| stale | 0 | 1 | 0 | 0 | 10 | 0 | 0 |
| snapshot | 1 | 22 | 31 | 10 | 0 | 6 | 2 |
| journal | 8 | 32 | 28 | 0 | 0 | 0 | 0 |

Predeclared gate PASS. One read maximum per event; duplicate event and duplicate operation distinct; lost acknowledgement held until matching committed receipt; bounded read/effect budget; lead assigns and member resumes only with supplied authorization. New explicit goal after terminal state is review-only. Gold and model same author; fixed artificial traces, not real AI behavior. In-memory journal is not atomic/durable distributed state; operation ID and actor, receipt, source revision/authorization assumed trusted, not authenticated. Budget scope must be defined by owner in real operation; no automatic reset. No actual API, billed tokens, real user mediation, successful physical execution or liveness proof. No post-holdout optimization. Stop experimental expansion; advisory handoff next.
