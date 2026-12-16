# GL-RIG-12I — automatic sampled generation quality
2026-12-08 JST. Continued 12H. Actual Blender 4.4.3 Linux x64 build 802179c51ccc. Verified prior research ZIP dfa592505ff300ad487ed7d9a70d317bab47d3ddf06dd1b9d03981425d7ab9a4 and install ZIP c2b758b43a1fe9a7e7e355510504dbfe924b8e2048868f34efac5f101f30e4ba. Public aggregate only.

## Implementation
Version 0.12.9 extends existing background generator, no new deformation algorithm. Save output first, reopen generated BLEND and compare six synthetic static commands against original skeleton with matched five morphology properties. Each model's own rest reference; thresholds edge ratio outside [.5,2], triangle double area ratio below .25; nonshared-vertex BVH candidate identities compared on common topology. Atomic quality.json carries complete flag, counts, summary, SHA256 of output and settings. Foreground status separately verifies report coverage, count types, summary and hashes; REGRESSION for count increase or new pair, WARNINGS for nonzero remaining counts without regression, NO_WARNINGS_IN_SAMPLE for zero counts, UNVERIFIED for invalid/missing report. Not authenticity signature or continuous revalidation. Do not discard generated models merely because warnings occur. Existing foreground scene and bundled source unchanged.

## Native tests
Two full runs, four presets x six commands x two skeletons =96 native evaluations, 48 final. First run reapplied morphology to generated inspection copy; improved final run instead verifies saved morphology matches config within 1e-6 and evaluates saved values. All pose metrics unchanged between runs. All 24 final generated count triplets match 12G selected morphology records.
| Preset | Status | Regression poses | Max new BVH pairs |
|---|---|---|---|
| Base | WARNINGS | none |0|
| Long/wide | REGRESSION | grip |0|
| Compact | REGRESSION | combined, step, reach, grip, toe bend |4|
| Mixed | REGRESSION | toe bend |0|
All four generated models retain warnings in five non-rest commands. Five fault injections (missing report, body hash mismatch, incomplete flag, inconsistent summary, missing pose) correctly show UNVERIFIED without discarding existing output. Native register/unregister and isolated final ZIP install/enable/disable succeeded; both final native and install processes exit zero. No new GUI screenshot or manual interaction test. Windows/macOS untested. This is sampled diagnostic gate, not exact collision, anatomical acceptance, continuous/deep flexion, FBX or engine certification. No independent collision localization in this round.

## Decision
Retain research add-on, keep generation and quality separate. Next prioritize practical preview or inspection visualization of warning locations rather than repetitive knee tuning. Avoid claiming clean or production-ready because generation succeeds. Existing source and private assets unchanged.

Install ZIP Geometry_Lab_Generator_12I_addon.zip: 11 entries, CRC passed, 7267114 bytes, SHA256 201498193ef485f535279eef21b338f1fd301c2d1177e651e1b176b62861b0e7. Private research ZIP Geometry_Lab_GL_RIG12I_sampled_quality_private.zip: 30 entries, CRC passed, 30391952 bytes, SHA256 77316ee216a78f8cf348e62b0b3d463c720fdc2cb8ddf7136e4c10e5f19f8f33. Contains install ZIP with bundled source, four generated BLENDs, JSON settings/reports, logs, tests, README, hashes. Blender executable omitted. No private geometry published; library registration not independently confirmed.
