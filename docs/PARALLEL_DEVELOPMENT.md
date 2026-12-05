# CBDK AI並行開発チーム運用マニュアル

> GitHubを唯一の開発状態の正本にする。Notionは確認用の節目ミラー。複数のChatGPT会話は互いに直接同期されず、GitHubのブランチ・PR・CIが受け渡しの仕組みになる。

## 1. 適用範囲・権限

- 対象リポジトリ: https://github.com/mibesamiti-png/Chappy-Blender-DevKit
- v0.18開発基点: `feature/v0.18-shape-diagnostics`、ドラフトPR [#25](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/25) → `main`。
- 最優先は `AGENTS.md`、`docs/project/STATE.json`、`docs/PROJECT_HANDOFF.md`、`docs/V018_COMPLETION_GATES.md`、既存 [Codexスキル](../.agents/skills/chappy-blender-devkit/SKILL.md)。本書はチーム間の調整方法。古いHEAD/タスク数を真実扱いしない。
- 専門チャットには **専用作業ブランチへのコミットとドラフトPRの提出**を許す。司令塔Aは個別PRをレビューし、統合候補の作成と実測検証、統合方針を決める。
- `main`へのマージ、正式リリース、正式Extension公開、権利/ライセンス決定、未承認ソース/私有アドオンの実行・採用・公開、保留されたGitHub→Blender直接インストールには**別途明示承認が必要**。CI成功はこの承認ではない。
- 現行v0.18の自動化可能ゲートが未達の間、v0.19〜0.22は承認済みだが未有効。実データ/GUI/権利ブロッカーをタスク完了に書き換えない。

## 2. 担当表と編集境界

| 担当 | 開発範囲 | ブランチ例 | 主な所有コード | 共通ファイル |
| --- | --- | --- | --- | --- |
| **A: 司令塔（ChatGPT）** | タスク整理、依存関係、統合PR、正本更新、Notion節目同期 | `feature/v0.18-shape-diagnostics`; 検証用は `work/v018-integration-*` | `docs/project/STATE.json`, `docs/PROJECT_HANDOFF.md`, `docs/PROGRESS.md`, 共通CI | Aが管理 |
| **B: GLB解析** | 形状差分、部品対応、数値的トポロジー、合成GLBテスト | `work/v018-glb-analysis` | `cbdk/glb_*`, GLB専用テスト・文書・smoke | 直接変更しない |
| **C: UI・アドオン生成** | `UI-001`、`BUILD-001`、宣言UI、登録・解除・復元 | `work/v018-ui-builder` | `cbdk/ui_layout.py`, `cbdk/modular_builder.py`, `templates/modular_preview/`, UI専用テスト | 直接変更しない |
| **D: Extensions・品質** | `EXT-001`、ZIP安全性、マニフェスト診断、公式合成validator | `work/v018-extension-quality` | `cbdk/extension_*`, Extensions専用テスト・文書 | 直接変更しない |
| **Codex: 任意の追加戦力** | 大規模実装、難しいデバッグ、反復負荷測定・CI修正、統合不具合 | 専用ブランチ/worktree | Aが割り当てた**限定領域だけ** | 単独で正本変更・統合しない |

**ファイル所有権の競合に注意:** `cbdk/__main__.py`, `catalog/`, `scripts/` の一部、`.github/workflows/` は共同依存になりやすい。どの担当が編集するか、着手前にPR/タスク票でAが決定する。必要なら「共通ファイルの変更要求」をAへ渡す。担当外ファイルを上書きしない。

## 3. 1サイクルの実行手順

1. **Aが現状を確認**: 現行開発HEAD、PR #25、個別PR、`STATE.json`、CI結果、前回のブランチ所有者を確認。作業をB/C/Dへ振り、編集可能パス・テスト・受け入れ条件・私有データ禁止を明示する。
2. **B/C/Dが独立して作業**: 読み込み元の基点SHAを記録し、個別ブランチだけ変更。小さく焦点を絞った実装と回帰テストを加え、実際の実行環境と「未検証」を区別する。完了したらv0.18開発ブランチ向け**ドラフトPR**を提出する。
3. **AがPRを比較**: PRのhead SHA、変更ファイル一覧、現在のbase SHA、CI、衝突・共通API依存を比較。未解決なら担当へ修正を依頼。ファイル非重複でも動作の依存衝突は起こりうる。
4. **統合検証**: 原PRを改変せず必要に応じ `work/v018-integration-*` 上でコードを合わせ、**統合後の正確なcommit SHAで**Python/Windows/Blender 4.4.3・4.5.15・5.2.1/Chromiumなど影響するCIを確認する。旧PRの成功を統合CI成功と取り違えない。
5. **統合ゲート**: 統合テストが緑でも、変更内容/安全境界/未検証項目をレビューしてからAが統合判断を行う。取り込み手順と承認に従ってv0.18開発ブランチへ移す。**`main`や正式リリースへ自動マージしない。**
6. **Aが正本を更新**: `STATE.json`、`docs/PROJECT_HANDOFF.md`（`python scripts/project_handoff.py --write` と `--check`）、関係仕様・`docs/PROGRESS.md`を実測で更新し、節目だけ既存Notionへ安全な要約を同期。Notion失敗は成功扱いしない。
7. **第2ラウンド**: 統合済みSHAを次の共通基点にして担当を再割当。前回PRに未統合変更がある間、古い基点から同じ修正を重複作成しない。

### 開始前のタスク票（Issue またはPR説明に記録）

```text
Task ID:
担当 / PR / 開発ブランチ:
基点SHA:
編集可能ファイル:
編集してはいけない共有ファイル:
依存PR・先に統合すべき変更:
目的・受け入れ条件:
検証コマンド・必要なBlender版:
未検証（GUI/実ユーザーデータ/権利など）:
Codexが必要な条件 / Codexなしの代替:
完了時の成果物（コミット、PR、CI、次アクション）:
```

## 4. Codexは**任意**：上限・障害・未接続でも開発を継続

**重要: Codexが利用上限や通信エラーで使えなくても、開発停止の条件にしない。** ChatGPT専門チームB/C/Dと司令塔Aだけで開発可能な範囲を進める。Codexの枠が復活する時刻・量を推測しない。

| 状況 | 実行する方針 |
| --- | --- |
| Codex利用可能 | 大量のファイルにまたがる修正、負荷試験の整理、大きなリファクタ、統合後の複雑な不具合など**独立した高価値タスク**を依頼。担当ブランチ・対象パス・完了条件を指定 |
| Codexの利用上限・障害 | B/C/Dは担当範囲の小規模実装・静的検査・回帰テスト・文書化・CIの結果分析を継続。AはPRレビューと組合せ検証を進める |
| 変更が大きすぎる | `Codex候補`としてIssue/タスク票に入力例、再現条件、対象ファイル、未確認事項、受け入れ条件を記録。安全な小単位に分割できる部分はB/C/Dが担当 |
| 手元でBlenderやWindowsの実測不可 | CIが実行できればその結果を使い、できなければ `blocked/needs-runtime` として正確な実行コマンドを保存。テスト成功を偽装しない |
| 並行開発が混雑 | B/C/Dの作業数を減らす。競合率・レビュー待ち・CI待ちが改善するか測る。並列数を増やすこと自体を成果にしない |

**再開手順:** Codexが使える状態になったら、まず最新GitHub/PR/CIを読み、以前の未着手タスク票が現状に適合するか再確認。すでにB/C/Dが解決したタスクを繰り返さない。Codexに古いHEADを強制pushさせない。

## 5. CI・品質・プライバシー

- CIを約束したのではなく、**実測した成功/失敗/取消/未実行**を必ず分ける。head SHA一致と各matrix jobの完了を確認。必要なら差分を統合ブランチで再テスト。
- 合成モデルでの成功を任意ユーザーGLB精度と混同しない。ヘッドレスBlender UIとWindows GUI/Undoショートカットは別の証拠。公式validatorの合成例は実部品のライセンス/Extension配布許可を証明しない。
- 自作合成GLB/PNGは許可範囲でCIへ。私有GLB、派生HTML/画像、`input_sources_private/`、元コード/私有レポート、資格情報は公開GitHub・Actions artifact・Notionへ送らない。
- PRの個別CIが成功しても統合後のテストは必要。スキル/Kit workflowが未起動なら成功数に算入しない。
- 統合後に履歴を残す。不要なrebase/force pushで他チームの作業を破壊しない。

## 6. 初回運用実績（2026-11-08 JST時点のスナップショット）

- [Team C PR #26](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/26): UIの混合モード表示・後片付け復旧。基準SHA `c9163fa39e30`。
- [Team B PR #27](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/27): 数値的境界/非多様体エッジ差分の保守的な候補判定。SHA `606fd99c622b`。
- [Team D PR #28](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/28): ZIP安全監査・公式ログの厳格検査。SHA `e0ad30d2f525`。
- [Team A統合候補 PR #29](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/29): 変更17ファイルが重複せず、合体SHA `e445b12c9a66541ba13bfb10ee6bc0007078c24b`。
- 統合候補の[Python](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/42395028094) は859件×Python3版、[Windows](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/42395028160)、[Blender 3版](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/42395028123)、[Chromium](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/42395028146)、[Handoff](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/42395028095)の5系統を全て成功確認。Skill/Kitはこの統合候補に対する実行証拠がないため5系統に算入しない。
- この時点で**個別/統合PRはドラフト・未マージ**。検証済みでも、統合許可やmainマージではない。進捗/次期移行の判定は最新`STATE.json`を再読して確定する。

## Notionの閲覧用マニュアル

- [CBDK — AI並行開発チーム運用マニュアル](https://app.notion.com/p/411948b7493781c49de4f175ac0b9ee6)（GitHub正本の人間向けミラー。コード/CIはGitHubを優先）
- 次ラウンドの作業票は [PARALLEL_ROUND_002.md](PARALLEL_ROUND_002.md) を参照。

## 7. 継続観測と改善

1サイクルごとに、独立PR数、統合時に実際に衝突したファイル数、CI再試行数、実装・レビューに費やした所要時間（分かる場合）、人間確認待ち件数を残す。**単純なコミット/テスト数はスピードの代理指標にしない。**初回の「編集ファイル重複0」は成功だが、今後の運用でも同じと仮定しない。

## 8. 別チャットの再開指示

「`AGENTS.md` と `docs/PARALLEL_DEVELOPMENT.md`、最新`STATE.json`、自分の担当PRを読んで、統合済み基点SHAと所有ファイルを確認。Codexが利用不可でも安全な実装を続け、未実測のCIは未実測と記録。担当ブランチのドラフトPRを提出し、共有台帳/Notionは司令塔Aへ報告。main/リリースは変更しない。」


## Notion運用マニュアル（節目同期先）

[CBDK — AI並行開発チーム運用マニュアル](https://app.notion.com/p/411948b749378108a044c697db6163d5) は本ファイルを読める形に要約した子ページ。GitHubを運用ルールの正本とし、Notionは手動の節目ミラー。Codex利用上限時でもA/B/C/Dは開発を継続する。

## 9. ローリング開発方式（Aの統合待ちを減らす）

**狙い:** B/C/Dが作業を終えた瞬間からAの「統合→次のプロンプト」を全員で待たないこと。AはB/C/Dが現ラウンドを実装中に次の指示・担当パス・負例・受け入れ条件を [ローリング作業キュー](PARALLEL_ROLLING_QUEUE.md) に準備する。

### 二つの並行レーン

- **専門チームの実装レーン:** B/C/Dは担当PRのコードを仕上げ、対象CIが赤ならまず原因を直す。成功したらPRに実測SHA・未確認事項を残す。次の既知タスクがキューにあり安全な場合、Aの全体統合を待たずに**同じ担当内で次に進める**。
- **Aの統合・準備レーン:** AはPRが出るたびに差分・CI・所有境界を調査し、まだ作業中の他チームを待たずに独立したレビューを始める。同時に翌ラウンドの作業票・プロンプトをキューに用意する。全員の作業が揃ったときには「何を指示するか」を考え始める状態を避ける。
- **Codexは任意:** 使えないときもA/B/C/DとActionsで進める。重い未解決のみ後で委任する。

### 次のタスクに入る条件（重要）

1. **現在のPRの必須テストが成功**し、PRに正確なHEAD SHA・成果・未確認が記載済み。意図的なTDD red phaseは「完了」ではない。失敗中は修正優先で、新しい改修PRを積まない。
2. 次の仕事が[キュー](PARALLEL_ROLLING_QUEUE.md)で担当・変更パス・受け入れ条件・依存先まで決まっている。Aが所有する共有ファイルへは触らない。
3. 新ブランチを**自身の完了済みPR HEAD**から分岐させ、追加のドラフトPRを**自分の直前PRのブランチ宛て**に出す（stacked PR）。例: `work/v018-glb-analysis-r3` → PR base `work/v018-glb-analysis-r2`。他チームのHEADは勝手に取り込まない。
4. 1担当あたり**最大1件の未統合追加PR**まで。基点のPRが差し戻し/変更されたら積んだPRを再検査。古いSHAでの強制push、PRを複数重複マージすることは禁止。
5. 次のタスクが未設計・依存衝突・権利/実環境ブロッカーなら無理に実装せず、合成fixtureと失敗条件の設計を先行してAへ連絡する。**安全な停止は失敗ではない**。

### Aが積み重なったPRを取り込む方法

- Aは現在の**統合候補ブランチを安易に動かさない**。他チームのPRがそのSHAを基点としている場合は固定し、新しい統合検証ブランチ（例 `work/v018-integration-r2`）を作成する。
- greenの専門PRから順に統合候補へ差分を取り込み、変更ファイル/API/実行時の衝突をレビュー。各PRの個別CIと**組み合わせたコードSHA**での必要CIを区別する。
- 先行R2が正式に開発ブランチへ反映された後、スタックされたR3 PRのbaseを新しい統合ブランチへ変更/リベースするのはAと当該担当で調整する。R2変更をR3で二重に取り込まない。
- `main`・正式公開・未承認の私有ソース/実データ採用は従来通り別途承認。統合候補への検証目的の反映も検証済みと明記し、未実測をgreenにしない。

### 途切れを測定する

各チームの「担当PRが成功完了 → 次のタスクの**最初のコミット**」の待機時間、Aの「PR提出 → 統合候補のCI開始」、未統合PR数、CI再試行・競合を記録する。各チームのチャットは自律的にバックグラウンドで実行し続けるわけではないので、次のチャットターンが必要なときは、**キューにある次タスクを明示して、その場で一度の指示にまとめる**。これで毎回Aがゼロからプロンプトを書き直さなくて済む。


## DIL研究成果の運用採用（2026-11-30 JST）

**適用範囲:** A/B/C/Dおよび一時E/G/F、今後の正式割当・チャット引継ぎに共通。Aが判断・管理し、既存の担当境界/必須CI/権限を維持する。本節の運用採用は研究コードやCI変更の承認ではない。研究は独立Draft [#115](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/115) のまま。

### 根拠と採否（固定研究SHA）
- [DIL-12最終報告](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/43a0ff486bac0f620d9ef4a35ea588a136ef0895/research/development_intelligence/dil12/FINAL_HANDOFF.md) / [DIL-01〜12索引](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/43a0ff486bac0f620d9ef4a35ea588a136ef0895/research/development_intelligence/README.md)。DIL-02の判断停止、DIL-09/10の再開・自己監査、DIL-11の限定証拠/異常時詳細化は運用上の参考。人工評価を実AIの効果とみなさない。
- **採用（運用のみ）:** 最新の正式割当・HEAD・PR・CIを必要範囲で照合、完了済み成果と既存実装を先に確認、Aのみ共有CIを管理、開始時に目的/所有/受入/終了/予算を定義。必須条件を満たしたら終了、意味のある未完了がなければ新課題を発明しない。提案と採用を分け、逸脱・効果低下・不明な依存は停止/再評価。正常時は既存の要約で足りるなら重複取得をしない。異常/証拠不足時のみ実ジョブ・ログまで調べる。失敗・棄却理由と実測SHAを既存PR/文書に保存。
- **保留（限定試行候補）:** 独立した非計時Blender subprocessの同一runner内2並列。DIL固定R20の4ケースで1/2/3/4 workerの壁時計9.109/4.764/4.516/4.510秒、CPU9.340/9.361/10.050/10.098秒、観測RSS約288/552/830/1055 MiB。4 native run・2版・120/120報告一致（120固有ケースではない）。3並列は速度の利益が明確な場合のみ候補。現行3版/Windows/独立CI全体の高速化は未証明。
- **保留（限定試行候補）:** Python Linux 3.11/3.12/3.13の1 runner内2 worker。1/2/3 workerで壁時計162.949/100.490/83.344秒、CPU164.712/164.666/228.961秒、観測RSS約266/439/682 MiB。2 workerは壁時計38.33%減・CPUほぼ同じ。9 invocation各1415報告・7 skip・exit0、認識1357個別行一致、残り58行未照合。3→1 job枠は可能性、別runner対照・セットアップ込み効果・待ち時間・課金改善は未証明。RSSは共有ページ重複/ピーク見逃し得る、実メモリ圧迫試験なし。
- **不採用:** DIL-12初回の検証選択/証拠再利用は全検証7/7に対して6/7検出、失敗2件の誤再利用。必須検証省略や古い成功の昇格を禁止。4+ worker、汎用scheduler、全面packing、研究コードの丸ごと移植、常駐監視も根拠不足/対象外。過去証拠は参考・比較元として保存し、現HEAD実測とは区別する。

### 既存資産の再利用とAの判断
- [固定公式アーカイブキャッシュ](BLENDER_OFFICIAL_ARCHIVE_CACHE.md)（#109/#136/#137以降）：完全一致SHA、展開前照合、cache hitは検証成功ではない。既存concurrency・superseded PR取消・失敗job限定再試行・必須CIは維持。
- [Aの既存実測/重複dispatch反省](ASTRA_COORDINATOR_R11_R12_BENCHMARK.md)、[既存の役割掲示板](ROLE_DISPATCH_PILOT.md) と scripts/role_dispatch.py、既存PR比較/担当境界/事前検査を使う。新しい監督・収集基盤を作らない。自動起動済みrunを確認し不要なdispatchをしない。
- R30独立CI [46274781472](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46274781472) exact dev 95117011924588a7b57758a4d26d7564859539bd: 4.4.3 547秒、4.5.15 389秒、5.2.1 409秒、Windows 264秒。4.4.3上位3工程197/132/63秒（71.7%）、R30新規接続6秒。キャッシュ4秒/解凍17秒。step壁時計でCPU内訳ではない。CJM/GL provider chainは状態依存、GLB-020適応探索は逐次依存、inventory smokeには計時・多段依存が混在するため一括並列化しない。
- 今回は文書運用のみ。既存のR30受入PR #216にまとめ、独立した追加CIサイクルを作らない（旧候補6成功を新HEAD成功には流用しない）。次の通常開発を優先し、実益が明確な具体的ボトルネックが出た場合だけAが最大1件の限定試行を割り当てる。現在の専門PRを中断/変更させない。

### 同一runner内の試行・採用条件
1. Aが独立性、CPU affinity/cgroup等の可視範囲、メモリ余裕、対象fixture・出力/依存を確認し、2 workerを初期候補とする。3は実測上の利益が十分な場合のみ。未知/状態依存/計時群/異なるOS・独立VM必須/互換性なし/資源不足なら逐次または別jobを維持。共有OSを独立VMと呼ばない。
2. 子プロセスごとに明示実行ファイル・固定版/依存、fresh worktree/HOME/TMP/Blender設定・出力・ログ、終了コード・timeoutと後片付けを分離。共通元データは読取専用、上書きや共有状態競合なし。処理の失敗・取消・欠落・未実行を個別に保持し、1件でも必要結果が欠けたら全体成功にしない。失敗時は従来方式へ復帰可能にする。
3. 原方式を同じ入力/環境で対照とし、全期待ID/個別結果/件数/skip理由/exit/証拠を完全照合、失敗注入・欠落・timeout/cleanupも確認。セットアップから成果物保存までの壁時計、queue proxy、job合計、CPU、RSS/資源圧力、job枠、保守負担を別々に測定。未測定値を推定成功にしない。差異・証拠欠落・資源逼迫・利益不足なら不採用/停止。
4. 既存必須check identityを維持（変更が必要なら別途明示承認・同等mapping）。専門5/統合候補5/dev独立7、3 Blender版・Windows/GUI等の固有条件を無断緩和しない。必要な実機比較が全て通るまで通常CIの実装・合格判定を変えない。試行結果が不十分なら原方式のまま終了。

### ABCD担当と再開
- A: 共通方針・CI・計測・依存/所有・採否・停止を統括。既存の正式割当書に必要な範囲/受入/終了/停止を明示し、本節を参照させる。将来のDIL成果も固定SHA/実測/限界を照合し採用・保留・不採用を本節または既存節目記録に追記。毎回全面研究レビューは不要。
- B: 独立モデル/GLB比較のみ検討、既存解析/fixtureを再利用。計時条件や幾何精度を変更しない。状態依存は並列化しない。
- C: 独立生成/構成検査のみ検討、既存UI/生成/実機資産を再利用。作業領域、生成物、ログ、Blender状態分離。
- D: 期待ID・個別結果・失敗・完全性・環境独立性・資源を照合。不一致・省略は採用拒否。研究専用コード/共通基盤を各担当で新設しない。
- すべての新チャット/「続けて」は最新AGENTS、本節、#125、正式割当、最新devと必要CIを読む。#125の補助は1 revision 1件のみ。現ラウンド終了時は次の既存の正式作業に復帰、未割当なら待機。研究を再開・監視・追加課題発行しない。R31/F022-03は正式割当ゲートまで未着手。
