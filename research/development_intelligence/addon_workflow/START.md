# CBDK 個別アドオン開発 — AI用スタートガイド（試行版 v0.1）

2026-11-30 JST。DIL研究PR #115 の利用候補。**CBDK本体の開発指示ではない。** 本体の正式採用、部品の権利承認、配布、私有ソース実行、GitHubからの自動インストール/更新は別途必要な許可を維持する。CBDKを使うという指示だけではこれらを許可しない。

## 開始時に読むもの
1. 個別アドオンの依頼、既存ソース・開発先、最新revision、実際の完成条件を確認する。対象が未指定なら勝手に新規リポジトリを作らない。
2. CBDKの最新の適用可能なリビジョン・現行仕様・関連するコード/テストだけを確認する。以下は検証した参照点 95117011924588a7b57758a4d26d7564859539bd のリンクであり、現在のリリース・最新HEAD・採用済みという意味ではない。実利用ではmain/正式版と開発候補を区別し、選択したSHAを記録する。
3. 目的に合う入口を下表から選ぶ。既存部品の検索・比較は新規ヘルパー実装前に一度。必要な機能が見つからなければ限定検索→適合確認→最小の追加実装。検索漏れを不存在と断定しない。全リポジトリや全研究を毎回読む必要はない。

## 機能別の入口（確認済み参照先）
| 目的 | 利用範囲と注意点 | 参照先 |
|---|---|---|
| 既存処理・部品を探す | parts/ と catalog/ を先に確認。許可済みローカル原本だけ AST scan/search。採用・ライセンス・実行証拠は別確認。 | [catalog/authored_parts.json](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/catalog/authored_parts.json) / [catalog/addon_features.json](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/catalog/addon_features.json) / [.agents/skills/chappy-blender-devkit/references/WORKFLOW.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/.agents/skills/chappy-blender-devkit/references/WORKFLOW.md) |
| UI・アドオンの構成・ZIP | 固定の許可済み機能のみ feature-list / addon-plan / build-addon --preview-unapproved。任意アドオン用ビルダーではない。 | [docs/ADDON_BUILDER.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/ADDON_BUILDER.md) / [docs/EXTENSION_PREFLIGHT.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/EXTENSION_PREFLIGHT.md) |
| Blender実機・デバッグ | 既存WindowsランナーとBlender smokeを参照。verify-parts/basic はCBDK固定対象。個別アドオンには独自の信頼済みfixtureとテストが必要。 | [docs/TEST_ENVIRONMENT.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/TEST_ENVIRONMENT.md) / [cbdk/blender_test.py](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/cbdk/blender_test.py) / [scripts/blender_generated_addon_smoke.py](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/scripts/blender_generated_addon_smoke.py) / [.github/workflows/blender-smoke.yml](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/.github/workflows/blender-smoke.yml) |
| GLB・モデルの見た目と形状差分 | 現行CLI helpと対象制限を確認。サンプル距離は完全一致の証明ではない。私有データ・派生HTML/GLBはローカル限定。 | [cbdk/glb_quick_render.py](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/cbdk/glb_quick_render.py) / [cbdk/glb_render.py](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/cbdk/glb_render.py) / [docs/GLB_DIFF_VISUALIZATION.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/GLB_DIFF_VISUALIZATION.md) / [docs/GLB_DEBUG_TRIAGE.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/GLB_DEBUG_TRIAGE.md) |
| AIの開発手順・引き継ぎ | 既存スキルは参考。個別アドオンの対象リポジトリと権限を優先し、CBDK本体のABCD割当として扱わない。 | [.agents/skills/chappy-blender-devkit/SKILL.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/.agents/skills/chappy-blender-devkit/SKILL.md) / [docs/SKILL_SETUP.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/SKILL_SETUP.md) / [docs/PROJECT_SPEC.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/docs/PROJECT_SPEC.md) / [AGENTS.md](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/95117011924588a7b57758a4d26d7564859539bd/AGENTS.md) |

GL研究資産は [PR #114](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/114) の最新状態と必要な成果だけ確認。研究の合格を任意モデル・製品の合格としない。DILの [方法監査](../dil10/PROTOCOL.md) と [例外監督](../dil11/OPERATIONAL_AUDIT.md) は異常時の参考。通常時の追加監査は不要。

## 小さな開発ループ
- [個別アドオン用1枚テンプレート](ADDON_TEMPLATE.md) を対象プロジェクト側で使う。1ファイルの小規模アドオンなら記録は1枚で十分。大きい場合のみ独立したsrc/tests/状態管理へ。CBDKのABCD/7系統CIや巨大な台帳をそのままコピーしない。
- 実装前に候補の入出力、context、Blender版、依存、ライセンス、テスト、作用範囲を比較。採用許可済みの部品だけ固定SHA/版と出典を記録して同梱または利用する。CBDK本体を実行時必須依存にしないことを原則とする。研究・未承認部品は比較/許可された隔離プレビューまで。
- Python静的/単体 → 信頼済みの自作fixtureを用いる別プロセスBlender検証 → 必要な実GUI/印刷実測 → バージョン/成果物/証拠を保存。対象アドオン固有の成功条件を検査する。CBDKの固定スモークが緑でも個別アドオンの成功にしない。
- 普段の修正は関連テストとローカル実機を優先。既存プロジェクトの必須CIは省かず、正式配布・統合や複数版確認には必要な独立検証を残す。CI利用のために私有コード/.blend/GLB/派生資料を公開しない。
- デバッグ報告は対象版/SHA、Blender版、OS、再現手順、期待/実際、テスト結果、必要最小限のエラー、未検証項目。ユーザーが確認した範囲の内容だけコピー/共有。認証情報、個人パス、原本やモデル情報を無断送信しない。共通のワンクリック・クリップボード出力は初回実用時の候補で、現時点では汎用機能未実装。
- 完成時または再利用価値がある失敗が生じた時だけ [知識還元テンプレート](KNOWLEDGE_TEMPLATE.md) を記録。候補と採用済みを分け、CBDK本体の台帳への自動登録・コードコピー・mergeは行わない。

## 利用者からの短い依頼例
「CBDKを利用してこのBlenderアドオンを開発して。研究PR #115 の research/development_intelligence/addon_workflow/START.md を入口に、必要な既存技術と実機デバッグ手段を確認してから進めて。個別アドオンとして独立させ、再利用価値のあるノウハウは候補として保存して。」

この文言で本体の所有権や実行権は変わらない。AIがリンクを読むだけでツールがインストールされたり、任意のPCを操作できるわけではない。
