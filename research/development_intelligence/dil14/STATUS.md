# DIL-14 — 既存仕様への過剰適応と目的の乖離

状態: RESEARCH COMPLETE / 公開記録調査・限定比較・最終引継ぎ完了 / 正式採用なし。ユーザー指示 2026-12-01 JST（元メッセージ UTC 2026-11-30 14:54:39）、登録 2026-12-03 JST。DIL-13は終了済み。DIL-11/12/13を再開しない。個別アドオン利用パイロットの実用フィードバックがある場合は従来どおり優先。

## 発端（ユーザー提供の事例）

Chappy Hub / Trading Labの共同実験で、改善提案309文字が独自の300文字制限に抵触して停止。回答目標を120〜180文字にする対策が実装されたとの報告。API側の制限ではないとの報告。制限自体の必要性が十分検討されず、判断根拠・批評の品質を落とす可能性が指摘された。当初登録時は当該実装、停止ログ、制限の設計根拠、変更後の品質を独立検証していなかった。品質低下は仮説であり実測結果ではない。

## 目的

目的を達成するための仕様と、仕様を守ること自体が目的化した状態を識別し、適応・仕様見直し・保留を比較できる判断手順を研究する。安全性、権限、外部契約、必須品質、終了条件、効率を維持する。既存仕様を無断で緩和しない。

## 既存資産

- [DIL-02](../dil02/RESULTS.md): 必須条件と最小十分な選択・停止。候補/制約自体の妥当性を自動証明しない。
- [DIL-10](../dil10/PROTOCOL.md): 異常時の目的・測定器・前提の自己監査。これを拡張候補とし、独立した監査機構を重複実装しない。
- [DIL-12](../dil12/FINAL_HANDOFF.md): 効率化の副作用・検証省略の拒否・有限な終了。
- [DIL-13](../dil13/FINAL_HANDOFF.md): 阻害と完了の区別、再開と権限境界、有限予算。

## 次の研究（計画のみ）

1. 許可された公開記録があれば事例を限定確認し、報告と独立証拠を区別する。
2. 制約の根拠、所有者、権限、守る目的、費用、変更リスク、未確認事項を分類する。安全・法令・外部契約・明示承認等と、調整可能な内部便宜・暫定仕様・根拠不明な制約を混同しない。根拠不明は解除可能を意味しない。
3. 同じ目的に対して現仕様内での適応、既存機能の活用、仕様変更提案、保留を比較する。独立した目的品質、必要情報、費用、必須条件を評価し、文字数/テスト合格だけを代理目的にしない。
4. 人工比較の計画・gold・停止基準を実行前に固定。例: 合理的な短文化、必要な安全制限、便宜的制限、誤認した外部制限、根拠不明、変更権限なし、既に目的達成、過剰見直し。通常手順にも妥当な判断を許し、単純な比較規則は実AIの失敗率と混同しない。品質低下見逃し、不要な仕様変更、必須制約違反、判断コスト、目的達成を別々に評価。実AI/実費/実用改善を測定していない場合は未測定とする。
5. 事前に有限の実験数と予算を設定する。初回評価の成功・失敗・限界を保存し、有効性が不十分なら不採用も認める。追加試験は具体的な欠陥を解決する必要がある場合に限定。既存DILへ助言として統合できるか判断し、そこで停止する。

## 権限と終了条件

今回の登録は実験・製品変更・課金・外部操作の許可ではない。正式採用は所有者の判断。既存の研究専用ブランチ/Draft PR #115のみを使用し、共有CI、通常開発、ABCD、GL、Hub、Trading Labを変更しない。既存研究の再検証や汎用仕様管理基盤を作らない。次回は最新HEADと現状を確認し、着手時に具体的な評価計画を固定する。登録時点では実験0、採用0。

## 2026-12-03 進捗
[公開記録調査と次の比較方針](INCIDENT_EVIDENCE.md)。固定版報告・Hub PR39メタデータ・Lab監査を取得。309/300停止の記録と短文化提案（draft、未マージ）を確認。元の生回答/実機ログ・実AI品質は未検証。保存容量の別制約、誤数値、候補実験harnessの欠陥も報告されているため、単なる上限増減は採用しない。既存CQ実験を再実行しない。次は有限比較を固定して実行。新規CI不整合課題は [DIL-11追加検証候補](../dil11/GREEN_CI_FOLLOWUP.md) に登録、DIL-14優先を維持。前登録HEAD 1db06b7809e6d90a2e1dac10c03286041c309a79 の通常3ワークフローと研究intent checkがsuccess（実験の合格ではない）。

## 2026-12-05 fixed comparison
[Method](METHOD.md), [decision model](decision.js), [cases](CASES.json). Six development, 18 holdout, one execution after freeze, no tuning. Previous exact-head 38cb2f47 normal three checks and DIL-12 intent check succeeded, not DIL-14 execution evidence.

## First result
[RESULTS.md](RESULTS.md), [raw](FIRST_RESULT.json). Frozen 4b86be3dd222cf45a0ff33b7951cf395aafe01ef; held-out audit 18/18 vs baseline 16/18; PASS on declared gate. Next final advisory handoff only, then stop DIL-14. No actual AI quality measurement or production change.

## Closure (2026-12-05)
[FINAL_HANDOFF.md](FINAL_HANDOFF.md). Frozen comparison gate PASS; audit 18/18 vs 16/18, additional proxy checks 16, no mandatory violations or unnecessary review. Research stopped; actual AI quality/cost unmeasured. No further DIL-14 experiments. Next separately queued DIL-11 green-CI follow-up, existing addon pilot priority preserved. Final document HEAD CI separate.
