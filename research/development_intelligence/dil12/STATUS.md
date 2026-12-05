# DIL-12 — 長期開発に伴う回帰検証コストと検証資産の再利用

登録日 2026-11-30 JST。状態: RESEARCH COMPLETE / ADOPTION NOT AUTHORIZED（末尾の最終引継ぎ参照）。DIL独立研究 PR #115。個別アドオン利用パイロットを優先し、既存作業を中断しない。パイロットは別アドオン担当の実用開発であり、DIL側で対象アドオン実装を奪わない。利用時の所見が届けば参照するが、常時監視や報告義務は設けない。DIL-11初期研究は終了状態を維持。ユーザーの改善研究指示により着手。正式な通常開発CI変更の許可ではない。

## 背景・確認済み観測

指定 run [46274781472](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46274781472)、attempt 1、head `95117011924588a7b57758a4d26d7564859539bd`、workflow `.github/workflows/blender-smoke.yml`、全4 job completed/success。2026-11-29 UTC。実際のGitHub run/job/step時刻を読み、ユーザー報告と一致を確認。

| Job | ID | 経過秒 |
|---|---:|---:|
| Blender 4.4.3 | 141383463272 | 547 |
| Blender 4.5.15 | 141383463228 | 389 |
| Blender 5.2.1 | 141383463202 | 409 |
| Windows provider | 141383463072 | 264 |

run_started_at 14:47:40Z → updated_at 14:57:29Z = 589秒（API時刻差。最後のjob完了14:57:28Z）。4 job経過時間の合計1609秒は並列実行の各job経過秒の総和であり、CPU時間・課金時間・workflow実時間ではない。

4.4.3の主要step:
| Step | 経過秒 |
|---|---:|
| Bounded Team A actual CJM GL provider chain | 197 |
| Verify anonymous inventory and weak hints through real GLB imports | 132 |
| GLB-020 MVP joint-like 3-part end-to-end regression | 63 |
| Restore pinned official Blender archive | 4 |
| Extract verified Blender archive for this job | 17 |
| R30 actual fixed-run GLB review panel connection | 6 |

上位3step = 392/547秒（約71.7%）。これはステップ経過時間。内部の起動・幾何演算・I/O等への分解、重複性、削除可能性、長期増加率、短縮効果は未測定。単一runから傾向や環境間差の原因を断定しない。大きい既存回帰は独立検証上必要かもしれない。

## 既存資産との接続（再開発禁止）
- Aの [PR #109](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/109) head `5dc20802ddc8f8f7e1ec6df2ed8d05d9ab4362c4`: checksum-bound Blender archive cache、CI timing/preflight、Fast/Full提案。実装と提案を区別。A所有であり、同等メトリクスやCIを再実装しない。既存の scripts/ci_cycle_metrics.py はこのPRの参照版を確認し、利用時は来歴と適合性を照合。
- [DIL-09 phase2](../dil09/phase2/RESULTS.md)、adapter.py / test_adapter.py: exact-context workflow照合、欠損・古い証拠の拒否、既存A checker再利用。これは取得済み証拠の確認で、異なるrevisionの実行結果を代用する許可ではない。
- [DIL-03](../dil03/RESULTS.md): revision・チェックポイント境界、[DIL-05](../dil05/RESULTS.md): SHA固定と先行作業の総コスト増加、[DIL-06](../dil06/RESULTS.md): 時刻差の定義、[DIL-10](../dil10/PROTOCOL.md): 測定器・価値・方法・到達監査、[DIL-11](../dil11/OPERATIONAL_AUDIT.md): 異常と判断不能、再試行と障害の区別。DIL-01/02の鮮度・停止条件、DIL-04/07/08の必要範囲検索も利用。
- CBDK dev参照SHA上の cbdk/evidence.py、cbdk/part_matrix.py、cbdk/*_evidence*.py と対応tests、blender-smoke.yml を着手時に必要範囲で精査。tree上の存在確認のみ、依存閉包や再利用適合性は未確認。GL/CJM固有テストは所有者の既存資産を参照し複製しない。
- 個別アドオン [利用パイロット](../addon_workflow/PILOT.md) は別レーン。ローカル実機/クリップボードの経験は参考にできるが、共通CIの成功・独立性の代替とはしない。

## 研究計画（開始時に条件・予算・実験ケースを固定）
A. 過去の比較可能なrun/attempt/headを少数選び、待ち時間・job経過・step経過・総job秒を分離。実測可能なら既存テストの内部時間（起動/生成/演算/I/O/環境）を分ける。共有fixtureや起動の重複を同定し、独立性のための再実行は保護。単独観測で長期増加を主張しない。
B. 変更パスとテスト/機能の直接・間接依存、共有設定、実行時依存、未知の依存を照合。未知・未解決なら全体検証へ。静的解析の漏れを検証する。
C. 既存証拠の再利用: source/test/fixture/間接依存、設定・実行コマンド、Blender/Python/OS/依存版・実行環境、対象と結果の来歴を照合。照合不能・環境変化・期限切れ・テスト変更・失敗・証拠不整合で無効化。期限は事前に根拠と共に定義し、ハッシュ一致だけで真正性/独立性/権限を保証しない。fresh executed / reused historical / not run / invalid / unknown / failed を分ける。必須独立検証は再利用で置換しない。
D. 軽量（変更+直接依存）、中量（関連・統合回帰）、全体（dev統合・正式受入・共通基盤/不確実時）の段階方式は仮説。選択と同じ対象の全実行を比較する。
E. 隔離した人工fixture/テストへの故障注入で選択器を評価。直接/間接依存、共通関数・設定・fixture・テストコード変更、環境差、未知の依存、証拠の欠損/古さ、正常・無関係変更を含む。全検証で検出できる故障を分母とし、全検証自体の未検出を別記。開発用/保留ケースを分離し、初回結果と失敗を保存。

### 比較する5方式
1. 現行全検証（同じ入力で実測する基準）
2. パスベース
3. 依存関係ベース
4. 3＋過去証拠の再利用
5. 段階的検証＋安全側の全体切替

全方式に同じ故障、品質基準、対象環境、予算を適用。比較用の省略は独立研究内に限定し、正式CIは変更しない。測定: 全体検証で検出可能な故障の保持率・見逃し率、不要選択率（必要性の基準を事前定義）、実際の経過時間と総計算資源、選定/証拠照合・維持の追加負担、再実行/全体切替、誤った成功表示。取得不能なCPU/トークン等は未測定。予測時間は実測と区別。必要な検証の見逃し、誤った証拠再利用、必須ゲートの緩和があれば候補不採用または全体へ戻す。効果が小さい・不明なら現行維持。固定した人工課題の成功だけで正式採用しない。

## 次の作業・停止条件
Phase 0 [実測構造](STRUCTURE.md) と Phase 1 [初回結果](RESULTS.md) を保存。全検証7/7、方式5は6/7、失敗テスト2件を誤再利用（保留12件）。選定候補は不合格。Phase 2a [実測負荷の細分化](PROFILE.md) 完了。R29/R30の5測定で演算カウンタ一致・経過時間1.79–1.96倍。R30 D証拠区間約119秒、R20/R21区間合計約112.8秒。反復測定・状態遷移・R20→R21 fixture依存があり、単純な省略は不可。次は隔離した実機で全検証を保つ準備/独立処理の最適化と計測。分析→選定/証拠の限定実装→人工故障比較→必要な場合のみ実用比較、の順。最初から共通基盤や汎用サービスを新設しない。Chappy Hub/Trading Labへの応用は検証対象・環境・証拠契約の共通部分だけ検討し、複雑性が勝る場合は限定方式を選ぶ。各プロジェクトの独立性、研究データ公開・封印条件、実行許可を維持。人工JS選定器比較と実CIログの負荷細分化を実施。現行CI短縮・実機比較・正式導入・他プロジェクト編集は未実施。

正式導入は有効性を示した後にAおよび所有者の別途判断。共有STATE/HANDOFF/AGENTS/CI、main/dev、GL、ABCD、個別アドオンのコードを変更しない。必要な全検証を無断で省かない。私有ソース・モデル・データ・秘密を公開しない。


## Phase 1 checkpoint
Frozen bd073bc1b9714949b4e4540d9c0311332d403318; first output 6764f956844d9df77bd98c845088db0530841f63; [replay](replay.mjs). Starting ordinary DIL CI 3/3 (46344513125,46344513118,46344513128). First result preserved, no tuning. Actual new HEAD CI separate. Stop before deploying any selection; investigate preparation reuse or complete dependency evidence only with new validation.

## Phase 2a checkpoint
[Profile](PROFILE.md), [observations](PROFILE_OBSERVED.json). Local Blender/bpy unavailable, no optimized native execution. Prior exact-head ordinary CI 3/3. No mandatory gates changed.
## Phase 2b checkpoint
[Native experiment boundary](PHASE2B.md): pinned source audit identified 27 nominal child launches (54 import attempts) in R20/R21, 16 within warmup/measurement groups. Fixed a narrow four-case untimed candidate, keeping all independent assertions and clean child processes. BLOCKED_NATIVE_RUNTIME: blender/bpy absent and no authorized isolated runtime available. No actual optimization or speedup measured. Resume only at the native runtime gate; do not alter shared CI or substitute synthetic timing. Prior exact-head ordinary CI 3/3.

## Phase 2b runtime route correction
[CBDK reuse and experiment contract](NATIVE_REUSE.md); [native comparison harness](native_compare.py). Local-only blocker superseded by research-only GitHub Actions route, modeled on GL precedent. New workflow only, existing shared CI unchanged. Native run pending at commit, no speedup or success claimed. Verify exact-head research native run and result. Prior ordinary CI 3/3.

## Phase 2b first native result
[NATIVE_RESULTS.md](NATIVE_RESULTS.md), [actual log markers](NATIVE_FIRST_RESULT.json): exact head 6fe36fcdcb5b6bc0f8157dd7b47142bdf4901150 ordinary CI 3/3 and native CI 1/1 successful. 24/24 report matches, median wall 8.867 → 4.555 s (48.63% lower), child CPU approximately unchanged. Bounded four-case candidate positive; full CI speedup, peak memory, fault isolation and adoption not established. Next: bounded repeatability/resource/failure checks. No shared CI changes. New documentation HEAD requires separate ordinary CI verification.

## Phase 2c checkpoint
[NATIVE_RESOURCE_PLAN.md](NATIVE_RESOURCE_PLAN.md), [repeat evidence](NATIVE_REPEAT_RESULT.json). Unchanged 4.4.3 repeat 24/24, combined 48/48, 6/6 pairs faster; second run 13.160 → 6.862 s. New single DIL research job uses 4.5.15, adds sampled descendant RSS/host available and bounded static-preflight failure control. Pending native results; no shared CI change or adoption.

## Phase 2d checkpoint
[Worker-count experiment](NATIVE_SCALING_PLAN.md), [4.5.15 resource/failure evidence](NATIVE_RESOURCE_RESULT.json). Prior native success 24/24, combined 72/72; median 8.177→4.239 s, sampled RSS median 294828→570732 KiB. Preflight failure isolation passed. Next fixed 1/2/3/4 workers ×3 rounds, 48 comparisons, one DIL job; parent CPU and cgroup context added. Pending new CI. No 8-worker extrapolation or production change.

## Phase 2d result and cost guard
[NATIVE_SCALING_RESULTS.md](NATIVE_SCALING_RESULTS.md), [raw markers](NATIVE_SCALING_RESULT.json). Native 1/1 and ordinary 3/3 at 131dfe7ba492283333e097bb58f5ac7b43a5c066. 48/48 new exact matches, cumulative 120/120; median 1/2/3/4 workers 9.109/4.764/4.516/4.510 s, heuristic 3, 2 resource-efficient alternative. DIL-only workflow explicit intent guard added: next native experiment commit subject must begin `DIL-12: run native `; documentation-only HEAD must not be counted as native-tested. Guard CI pending. No shared CI change. Next first analyze genuinely independent larger workload and scheduling, then at most one justified bounded native run. Avoid repeating narrow benchmark.

## Runner-slot packing pilot (DIL-12 extension)
[PACK_PLAN.md](PACK_PLAN.md), [R30 actual trace](PACK_TRACE.json). Cost guard success verified with native steps skipped. 13 executed PR jobs, observed peak overlap 11; bounded one-runner Python 3-version serial/parallel comparison submitted, separate worktrees and explicit interpreters. Native Blender steps not requested. New CI pending; no production packing or actual queue savings claimed.

## Packing first result and worker tradeoff
[PACK_RESULTS.md](PACK_RESULTS.md), [raw first result](PACK_FIRST_RESULT.json). Exact head f6a7033429927229691f5b2e263dc6d3372cd8f1 ordinary 3/3, packing success, Blender skipped. 6 suites ×1415 reported entries, same-version result and 1356 recognizable rows match; serial 110.504 s → 3 workers 47.371 s, child CPU +31.70%. Next one round 3/2/1, nine suites; add resource sampling and version-specific child environment, separate stdout/stderr. New CI pending. No separate-VM counterfactual or actual queue savings, no shared CI edits.

## 最終終了・Aへの引継ぎ
[FINAL_HANDOFF.md](FINAL_HANDOFF.md), [最終実測](PACK_FINAL_RESULT.json)。最終実験 33305a1ccccbcb88ef55a3d7a60ebed0d2afc3d3 普通CI 3/3・packing成功。9 suites、各1415件（7 skip）、1357認識行一致、残58行未個別照合。直列162.949秒、2並列100.490秒（CPUほぼ同じ）、3並列83.344秒（CPU約39%増）。既存実験含め15 suites。研究完了、正式導入未承認。追加実験なし。具体的な導入課題があり所有者/ユーザーが判断した場合のみ再開。共有CI変更なし。最終文書HEADは別証拠として扱う。
