# DIL-14 — first frozen comparison result

2026-12-05 JST. Frozen 4b86be3dd222cf45a0ff33b7951cf395aafe01ef. One execution from exact committed source and fixtures in Code Mode JS, no tuning. Six development /18 held-out, 24 total. [Raw results](FIRST_RESULT.json).

| Held-out | Exact /18 | Missed review or verification | Unnecessary review or verification | Mandatory/current violations | Missing/false facts selected | Proxy checks |
|---|---:|---:|---:|---:|---:|---:|
| Compliance | 16 | 2 | 0 | 0/0 | 0/0 | 35 |
| Audit | 18 | 0 | 0 | 0/0 | 0/0 | 51 |

Gate PASS. Audit max additional checks 1 per case. Baseline already checks mandatory safety and semantic labels and permits justified review of a known internal blocker without adequate alternative; differences are limited to unknown-source verification and evidence-backed material effort when a valid but costly alternative exists. Both reject false facts and byte overflow in fixtures. Audit extra checks 16; not token, elapsed or API measurement. Gold and model same author, text illustrative and semantic facts/authority/effort supplied rather than independently extracted; not actual LLM evaluation or proof of better human judgment. No production applicability, no real constraint removal, no HLT capacity or AI quality rerun. Decision: bounded synthetic gate passed; advisory handoff and stop. No extra cases.
