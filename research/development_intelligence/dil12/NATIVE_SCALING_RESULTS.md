# DIL-12 Phase 2d — measured worker saturation

2026-11-30 JST. [Native run 46353208874](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46353208874), job 141631211446, attempt 1, exact head 131dfe7ba492283333e097bb58f5ac7b43a5c066. Native success and ordinary CI 3/3 (46353208860,46353208920,46353208945). [Log marker projection](NATIVE_SCALING_RESULT.json), 12 arms, 48/48 exact report matches, prior original R20 prep pass, bounded malformed-GLB preflight control passed, artifact uploaded. Artifact metadata verified, not independently downloaded. Combined 120 report matches across four native runs (not 120 unique cases).

| Workers | Median wall s | Median measured parent + child CPU s | Median sampled descendant RSS sum KiB |
|---|---:|---:|---:|
| 1 | 9.109 | 9.340 | 294956 |
| 2 | 4.764 | 9.361 | 564964 |
| 3 | 4.516 | 10.050 | 849572 |
| 4 | 4.510 | 10.098 | 1080472 |

4 logical CPUs/affinity, visible non-root cgroup v2 cpu.max and memory.max 'max'; root fields missing, not proof of no resource limits. One sample reported five descendants with three workers; this metric counts descendant PIDs, not active Blender processes; possible descendants/sampling race, not proof of worker cap violation. RSS is sampled summed resident pages, shared pages possibly repeated, not unique peak. Resource context captured before arms, not a dynamic enforcement guard.

Predeclared heuristic selected 3 workers (smallest within 5% of fastest eligible median, CPU <= 115% of serial). 4 versus 3: 0.135% lower wall, 225.5 MiB higher sampled RSS. 2 versus 3: 5.49% longer wall but lower CPU and memory. 2 workers is a plausible resource-prioritizing alternative; no automatic adoption. 3 versus 4 difference smaller than between-round variability; no claim of statistical superiority. Scope: four distinct untimed R20 cases, two heavy and two short. No full CI speedup, power, memory pressure, or 8-worker evidence. Native crash/timeout still untested.

## Next research decision

Avoid repeating this same narrow experiment. User emphasized CI cost. Use cost-aware explicit native-run intent in DIL-only workflow: documentation-only updates run only a small intent check rather than replaying expensive native comparisons; skip is not native success. Preserve prior exact-head evidence. For next meaningful comparison, first examine a larger genuinely independent set of existing untimed cases, preserve all data dependencies, fresh output, original assertions and serial timing groups. Use measured case durations to reason about critical path and work ordering; any scheduling simulation is not native timing. Choose at most one bounded native experiment only if a clear new hypothesis and independent workload justify the runner cost. Do not duplicate cases merely to fill workers. No shared workflow or CBDK code changes, no general scheduler or approved deployment.
