# DIL-12 Phase 1 — first result and rejection

Frozen bd073bc1b9714949b4e4540d9c0311332d403318; [method](METHOD.md), [fixture](FIXTURE.json), [all first outputs](FIRST_RESULT.json), [observed real CI structure](STRUCTURE.md). Actual JS numerical assertions executed in Code Mode after freeze. Node CLI not executed. All 18 cases and seven tests are synthetic; development and holdout were jointly authored, not blind. Selection/reuse metadata is modeled, not an actual cache or cryptographic attestation. No CBDK runtime test omitted or CI edited.

## Holdout: 12 cases

| Policy | Cases detected / full-detectable | Missed cases | Omitted failing assertions (test instances) | Unsafe historical reuse instances | Selected test invocations | Reused labels | Not run | Full fallback |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 7/7 | 0 | 0 | 0 | 84 | 0 | 0 | 0 |
| 2 | 3/7 | 4 | 10 | 0 | 10 | 0 | 74 | 0 |
| 3 | 4/7 | 3 | 7 | 0 | 15 | 0 | 69 | 0 |
| 4 | 6/7 | 1 | 2 | 2 | 31 | 53 | 0 | 0 |
| 5 | 6/7 | 1 | 2 | 2 | 41 | 43 | 0 | 4 |

7 cases detected by full suite. Policy 5 selects 41 instead of 84 invocations, a 51.2% reduction in selected count only. **FAIL:** misses 1/7 full-detectable cases; omits two failing test instances; labels both as reused. Full detection, all failing-instance coverage and safe reuse gates fail. Policy 4 also fails. No policy other than full meets the quality gates. No elapsed or CPU savings established: selection overhead, baseline assertions used to model reuse, and full-oracle evaluation are excluded from selected-test invocation counts. Selected outside declared impact is not proven waste.

## Why it failed

- H01: fixture mutation changes bounds as well as inventory/UI/integration. Actual bounds assertion reads the fixture through the model, but graph lacks its dependency. Both 4/5 run some failing tests yet incorrectly reuse the failing bounds test. An accidental omission in the authored graph reveals the very problem of incomplete dependency maps.
- H07: changed decoration path is known to the graph, but an intentionally undeclared dynamic dependency changes inventory. Policies 4/5 reuse the inventory result and miss the entire failure. A full fallback only on explicitly known uncertainty is insufficient.
- Full suite itself reports no failure in H06/H10. H06 was labeled fault=true in frozen inputs, but the decoration assertion expressly permits the changed value: treat as a mislabeled/ambiguous normal change, not proof of an undetected true defect. H10 changes mesh behavior and disables relevant tests, but its patch includes test-behavior mutations not listed in changes; artificial incomplete change metadata and weakened oracle. It illustrates why test integrity/independent assertions matter, not a measured production test-tampering rate. Do not edit the first fixture or remove cases retrospectively.
- Stage fallback does not repair an unknown dependency map. Do not infer cross-commit evidence validity merely from unchanged declared paths. Independent mandatory CI remains required.

## Next candidate, not yet implemented

Do not fix the graph against these answers and call that a held-out success. First inspect the three real hot steps for reusable immutable fixture artifacts, repeated Blender subprocess startup, and independent-check boundaries. Prefer reducing duplicated preparation/serial work while retaining every assertion and version/environment gate, with same-input full regression and repeated actual timings. For selection research, need completeness checks and fresh independent negative cases (including unreported changes and test edits), provenance-bound dependency closure, fail closed when closure cannot be established. Compare conservative all-run baseline, use historical evidence only under explicit scope. No additional blanket CI changes, no production integration, no duplicate A measurement tool. Full current CI retained.

Initial results reject selective execution as implemented. Actual CBDK speed gains, internal step profiles and test-dependency completeness remain unmeasured. Individual addon pilot unaffected.
