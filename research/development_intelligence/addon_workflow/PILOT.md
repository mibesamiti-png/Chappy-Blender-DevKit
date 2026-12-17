# 個別アドオン利用パイロット — 状態と終了条件

ユーザーが方針を了承（2026-11-30 JST）。DIL独立研究として入口、最小開発メモ、知識候補メモのみ作成。本体の開発ルール・CI・機能カタログは変更しない。既存DIL-11の初期研究は終了状態のまま。

## 今回の確認
CBDK参照 dev 95117011924588a7b57758a4d26d7564859539bd のGit tree（truncated=false）、現行PROJECT_SPEC、AGENTS、既存スキル/CLI手順、カタログ、GLB/実機資料を取得。部品カタログは7件、機能カタログは6件を確認（文書の古い5件表記は現行数として採用しない）。全17の入口リンク対象は同じSHAのtreeに存在。下記は存在確認と文書確認であってコマンド実行・適合性・品質・配布承認ではない。
- `catalog/authored_parts.json` — blob `8acafab81cdb6aa27e88d192d2ce02fecab8c0bf`
- `catalog/addon_features.json` — blob `328cf5e71d5ab1f1cda04b8c9bd3bf180060143d`
- `.agents/skills/chappy-blender-devkit/references/WORKFLOW.md` — blob `9bba6de442fb43c034ec0aff49afde660eb5b566`
- `docs/ADDON_BUILDER.md` — blob `e0e7260f1acf89aa0b7cd9412462432d1bec81e9`
- `docs/EXTENSION_PREFLIGHT.md` — blob `b3bf2a419971d5a4992264f343f1a18d13d5317b`
- `docs/TEST_ENVIRONMENT.md` — blob `d4fd6245f04aef8062d12dc3b0c3d3d5db17d109`
- `cbdk/blender_test.py` — blob `e70aa6519e6e46e7270e87528b37203213570836`
- `scripts/blender_generated_addon_smoke.py` — blob `6a77379a8eae7f246f6208e07014a158eb0f7b0c`
- `.github/workflows/blender-smoke.yml` — blob `c27717b146fd4762fbbf9a97f79f5f7484f28c8a`
- `cbdk/glb_quick_render.py` — blob `5ebec0dbfc7bd49e955428cac7b628882ff3ba4a`
- `cbdk/glb_render.py` — blob `f7b77ddb3b81aa94ac3570c77f57569f0d8fbffa`
- `docs/GLB_DIFF_VISUALIZATION.md` — blob `bbad066ed52b4c3421ef558ef4f46c75e833d2dd`
- `docs/GLB_DEBUG_TRIAGE.md` — blob `b52fcf3228e9c3648bed58224dc93217bc030a27`
- `.agents/skills/chappy-blender-devkit/SKILL.md` — blob `4628bb0a1585002e793ce57510fe72e5492c7828`
- `docs/SKILL_SETUP.md` — blob `949f68fa9868d4aaa6c2142934c6d2a7b37cba01`
- `docs/PROJECT_SPEC.md` — blob `802b97940cc30b2cf11709a2e0a05ac5476a5022`
- `AGENTS.md` — blob `b36e5bb815bf3a1a6af3642bbb1cdca3ce5fb02e`

## 次の実際のアドオン1件で行うこと
1. ユーザーの次の具体的なアドオン開発依頼を選ぶ。対象未指定のため架空の製品や新規repoを作らない。
2. [入口](START.md) と [最小テンプレート](ADDON_TEMPLATE.md) から開始。既存資産を1件以上比較する（適合候補なしなら理由記録）。対象のデバッグ用fixture、実際に使える成果物と確認手段を用意する。
3. 既存テスト/実機ランナーを可能な範囲で再利用。汎用アドオンの自動実行や自動更新は既存の許可済み固定ランナーで代替できない場合があるので別設計。特に外部取得・インストールは現行保留を維持する。更新候補は固定リポジトリ/版、完全性と信頼性、隔離テスト、復旧、安全なタイミング、明示的な許可を要する。
4. 成果の品質、既存資産の使用可否、実際のツール操作/ユーザー負担・時間（取得可能なもののみ）、知識還元価値を記録。比較対象がなければ削減率は計算しない。知識候補は [テンプレート](KNOWLEDGE_TEMPLATE.md) を用い、価値がなければ新規登録なし。
5. 目的達成後に停止。役に立った機能だけ共通デバッグ/クリップボード報告/検索入口に整備を検討する。不要な管理を増やさない。Aレビュー前の本体正式採用、別プロジェクトへの一斉展開、未承認配布なし。

今回の実機・個別アドオン実装・自動更新・共通クリップボードUIは未実施。前回DIL-11終了HEAD 4a22dbeb581f4c6dbe436db47ff7ff33c6cb6a9d は通常CI 3/3成功（46246510531,46246510635,46246510524）。今回の最終HEAD CIは別途確認。