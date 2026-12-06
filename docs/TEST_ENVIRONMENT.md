# CBDK 開発キットの利用・実機検証ガイド

## 1. 対象と準備（R31 / F022-03）

本書は開発用チェックアウト／Windows開発キットの手順です。正式版のメタデータは **0.17.0**、開発中の v0.22 は限定機能の検証段階です。キット全体は Blender Extension ではなく、Blender にインストールする ZIP ではありません。正式公開、部品採用、ライセンス適合、再配布は未承認です。信頼済みのCBDK自作fixture・レシピのみを使い、ユーザーの既存モデル、私有アドオン、外部コードを実行しないでください。

| 項目 | 検証対象・注意 |
|---|---|
| Python | 3.11 / 3.12 / 3.13（pyproject.toml は >=3.11,<3.14） |
| Blender | 4.4.3 / 4.5.15 / 5.2.1 の固定版。別版は未保証 |
| Windows | PowerShell 5.1ランチャー、Pythonテスト、背景Blender実測。実GUI保証ではない |
| Python依存 | 通常の固定プレビュー・CLIは既存チェックアウトから実行。glb-quick の追加依存 numpy/trimesh/matplotlib は別機能であり、本手順には不要 |
| Git | 既存キットを解凍して利用するだけなら不要。追跡ファイルからキットを再構築する開発者には必要 |

Aが検証した同一コミットの既存 **CBDK Windows kit package** の成果物をローカルで解凍し、内部の Chappy-Blender-DevKit フォルダへ移動します。正式リリースを取得する手順ではありません。アーカイブにBlender本体・Python本体・研究provider ZIP・私有入力・生成レポートは同梱されません。Python/Blenderは信頼できる公式配布元から別途用意してください。検証済みの作業ディレクトリに解凍し、以前のキットや生成物と混ぜないでください。

以下はWindows PowerShellでキット直下から実行する例です。Blenderの実行ファイルは実際のパスに置き換えてください。各外部コマンドの終了コードが非0なら次の操作に進まず、原因を確認してください。PowerShellの外部コマンドは自動停止しないため例では明示確認します。

```powershell
python --version
$Blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $Blender --version
```

## 2. 既存ランチャーで検証

キット直下の `run_blender_tests_windows.bat` をダブルクリックします。Python単体テスト、検出したBlenderごとの背景実測、証拠鮮度照合、版別一覧を順に実行します。通常は環境変数 CBDK_BLENDER_EXE、PATH、標準インストール先からBlenderを検索します。複数の版を検出した場合はそれぞれ実行するため、検証対象の固定版だけを使いたい場合はパスを指定します。

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows_run_blender_tests.ps1 -BlenderPath "$Blender"
```

Pythonのみの確認（Blender不要）：

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\windows_run_blender_tests.ps1 -UnitOnly
```

ランチャーはPython 3.11〜3.13の python.exe を確認し、なければ py -3.13 / -3.12 / -3.11 を試します。以下の CLI 例で python が別版を指す場合は、実際に対応版を選択して実行してください（例：py -3.13 に置換）。-UnitOnly と -SkipUnitTests は併用不可。通常は省略せず全工程を実行してください。PowerShellの Bypass はこの起動プロセスへの指定であり、システムの永続設定を変更する手順ではありません。

出力先は reports/latest/。python_unit_tests.log、parts_evidence_Blender_*_*.json、blender_parts_Blender_*_*.log、evidence_status_Blender_*_*.log、parts_matrix.json / parts_matrix.md を確認します。既存証拠の再集計は以下です。

```powershell
python -m cbdk part-matrix --evidence-dir reports/latest
```

一覧の警告・非0終了は欠落や古い証拠の可能性があります。ランチャーの実行成功と一覧の証拠鮮度を別に確認します。ランチャーは自作部品の背景実測であり、全CI、R29 provider、R30統合ブラウザ、実GUIの代替ではありません。

## 3. 自作アドオンの固定開発プレビュー

既存の recipes/modular_combined.json はオブジェクト・編集選択の確認用です。次の例は1回ごとに新しいローカルフォルダを作成し、既存ZIPや証拠を上書きしません。生成前に依存関係と互換性を確認します。未承認プレビュー生成には --preview-unapproved が必須です。

```powershell
$Run = "reports/latest/usage-" + [guid]::NewGuid().ToString("N")
New-Item -ItemType Directory -Path $Run -ErrorAction Stop | Out-Null
python -m cbdk addon-plan --recipe recipes/modular_combined.json --target-blender 4.4.3
if ($LASTEXITCODE -ne 0) { throw 'plan failed' }
python -m cbdk build-addon --recipe recipes/modular_combined.json --target-blender 4.4.3 --preview-unapproved --output "$Run/legacy.zip"
if ($LASTEXITCODE -ne 0) { throw 'legacy preview failed' }
python -m cbdk extension-preflight "$Run/legacy.zip" --output "$Run/extension_readiness.json"
if ($LASTEXITCODE -ne 0) { throw 'preflight failed' }
python -m cbdk build-extension-preview --recipe recipes/modular_combined.json --preview-unapproved --output "$Run/extension.zip"
if ($LASTEXITCODE -ne 0) { throw 'extension preview failed' }
```

- addon-plan の対象版指定は生成前の互換性確認。Extension生成CLIには --target-blender オプションがありません。既存の固定manifest範囲に合わない構成は拒否されます。
- legacy.zip は従来形式、extension.zip はローカル検証用のroot manifest付き形式。extension-preflight は静的な準備状況レポートであり、Extension生成・公式validate・インストールを行いません。生成成功も配布許可ではありません。
- Legacyの操作確認を明示的に行う場合は、既存作業と分離した新規のテスト用Blender環境・空の合成シーンを使います。編集 > プリファレンス > アドオン > ディスクからインストール（Legacyの項目）で **legacy.zipだけ** を選び、有効化します。3DビューのNパネル > CBDKで選択情報を確認します。終了時は同じアドオンを無効化し、プリファレンスから削除します。複数のmodular variantは同一package IDを使うため同時インストール禁止。既存の同名アドオンを上書きせず、他のユーザー設定を削除しないでください。この画面手順は利用者の操作案内であって、新規GUI検証済みという主張ではありません。
- ExtensionはR25の固定read/edit/groupedについて、同一ZIPの公式validate・隔離されたnamespaceでの登録/実操作/解除/ハッシュ不変を3版で検証済みです（[R25証拠](R25_A_SAME_ARTIFACT.md)、[独立証拠契約](EXTENSION_R25_STAGE_EVIDENCE.md)）。通常の公式インストーラー経路は未検証、install_authorized=false のためここではインストールしません。隔離実測の登録/解除と配布用インストールを混同しないでください。不要になった未導入ZIPはBlenderを終了した後、自分が作成した当該出力だけを削除できます。
- 普通のCtrl+Z / Ctrl+Shift+Z、クラッシュ時の完全復元、任意ユーザーモデル・任意レシピは保証していません。R25の背景Undo試験は操作別の証拠であり、GUIの代わりではありません。

## 4. R29 固定人工回転関節（開発者向け・別途provider必須）

R29はインストール済み製品の機能ではありません。別途、許可済みの原本CJM v0.4.2 ZIPと凍結GLスナップショットが揃った場合のみ、[既存provider手順](integration_a/USAGE.md) に従います。キットはproviderを含まず自動取得もしません。既存の configure がZIP SHA-256と凍結GLの4ソースを検査します。別のCJMが登録されたBlenderプロセスは使わないでください。

新規合成シーン（Object mode、カーソル原点、単位scale=1、外径5、目標4、軸径2、隙間0.4、Z軸、FREE）で、Blender Pythonコンソールに信頼済みキットの絶対パスを sys.path へ明示追加してから、以下の順に登録します。

```python
from parts.blender import joint_preview, joint_panel_bridge_r29
joint_preview.register()
joint_panel_bridge_r29.register()
```

既存CBDKパネルにローカルのproviderパスを入力してから、R29統合パネルで候補生成・検査を開始します。候補行を確認し、READYかつ現行入力で受入可能な候補のみ明示選択して寸法だけ採用できます。メッシュは確定せず、既存モデルを変更しません。拒否、中断、再試行、復元は既存operatorへ委譲されます。RUNNINGは中断だけ、処理の境界で停止します。FAILED/CANCELLEDは原因確認後の明示再試行、BLOCKEDは変更せず新規合成プロセスで原因調査。採用後は明示的に復元できます。providerのパス変更にはプロセス再起動が必要で、同じパスのファイル置換による再読込は保証しません。実行中は解除せず、停止後に逆順で解除します。

```python
joint_panel_bridge_r29.unregister()
joint_preview.unregister()
```

R29の固定provider連携・実パネル描画呼出・既存operator直接実行は背景実測の範囲です。Linuxの別GUI試験は旧固定関節の限定操作で、R29実パネルクリックやWindows GUIの成功を意味しません。製造公差・強度・連続衝突・印刷可否は未検証です。

## 5. R30 固定GLBのローカル比較

既存GLB-020のCLIで、自作multipartの合成fixtureを作り、比較結果をローカルで開く例です。上の $Run を新しく作成した同じセッションで使うか、別の新規フォルダを用意します。出力フォルダは事前に作らず、既存ファイルを再使用しません。

```powershell
& $Blender --background --factory-startup --disable-autoexec --python-exit-code 7 --python scripts/blender_make_glb_diff_parts_fixture.py -- "$Run/fixture"
if ($LASTEXITCODE -ne 0) { throw 'fixture failed' }
python -m cbdk glb-diff-visualize "$Run/fixture/multipart_reference.glb" "$Run/fixture/multipart_candidate.glb" --blender "$Blender" --output "$Run/shifted" --timeout 180
if ($LASTEXITCODE -ne 0) { throw 'comparison failed' }
python -m cbdk glb-diff-visualize "$Run/fixture/multipart_reference.glb" "$Run/fixture/multipart_reference.glb" --blender "$Blender" --output "$Run/control" --timeout 180
if ($LASTEXITCODE -ne 0) { throw 'control failed' }
```

各出力の compare_viewer.html をローカルブラウザで開くと、既存の左右ビュー・共通カメラ・匿名部品フィルタ・境界/差分表示を確認できます。review.json は集約結果、HTMLと色付きGLBは派生形状を含むためローカル専用です。観測差分なしは形状の完全一致ではありません。既存上限（512三角形/側、64部品/側、viewer 2 MiB）を超えたら拒否・未検証とし、上限を変更しません。

**R30の前/次ナビゲーション付きviewerやBlenderパネルは、上記CLIだけでは自動接続されません。** 開発者の固定ランナーで実際のshifted/control報告とviewerを新規生成し、成功直後に保持したrun ID、集約digest、viewer SHA、元GLB SHAを bind_fixed_review へ渡して同一runを確認する別の接続です。既存の背景統合確認は次の入口を使います。

```powershell
python scripts/glb_review_actual_r30_smoke.py "$Blender"
```

このランナーは一時ディレクトリ内で生成・登録・描画記録・直接operator・独立証拠検査・解除を実行して終了時に削除するため、恒久viewerや利用者用インストーラーを出力するコマンドではありません。実GLBのブラウザ試験は別途CIの既存Chromium依存環境で実施され、通常のローカルコマンドはブラウザ試験を自動有効化しません。

開発者がパネルを明示接続する境界は [R30 UI契約](UI_GLB_REVIEW_PANEL_R30.md) と [B projection](R30_B_REVIEW_NAVIGATION.md) を参照します。初期は未選択、前/次は既存順で端まで、選択はその側だけです。暫定peerは同一性ではなく、明示された既存viewer操作のみ。未取得・古いrun・digest不一致ではunavailableにして操作を止め、空の有効なfocusでは「観測差分なし」と表示します。別runへの差し替えでローカル選択を初期化し、不要になったらclear_reviewとunregister。Blenderから任意パス/ブラウザを開いたり、左右を自動同期したり、修復・採用する機能ではありません。背景実測と実ブラウザ入力は別証拠であり、実Blender GUIクリック・Undoは未検証です。

## 6. 障害時・後片付け

| 症状 | 確認と対応 |
|---|---|
| Python版違い / Blender not found | 対応版を確認。既存ランチャーに -BlenderPath を明示 |
| Python単体・背景実測失敗 | 終了コード、python_unit_tests.log、版別blender_partsログを確認。失敗のまま次に進まない |
| 証拠が古い / output already exists | 旧結果は成功の証拠に再利用せず新規出力先で再試行。古いレポートを無断削除しない |
| preview生成拒否 | 固定レシピ、明示opt-in、依存関係・出力先を確認。制限解除や未知コード実行で回避しない |
| R29 provider missing / hash mismatch / BLOCKED | 既存手順の許可済み原本を確認。復元不能なら変更を止め、別の合成Blenderプロセスで調査 |
| R30 unavailable | 新規固定runで同一報告・viewerの保持digestを確認。古い結果に新しいdigestを付け直さない |

一時生成物を片付ける場合は、Blenderを停止・明示解除してから自分の $Run のみを確認して削除してください。既存の.blend、別プロジェクト、私有原本、既存ログを削除しないでください。共有が必要な場合は実行ID・終了コード・匿名の固定検証結果に限定し、パス、私有入力、derived GLB/HTMLや秘密情報は公開しません。

## 7. 検証証拠の読み方

GitHub Actionsの **CBDK Blender multi-version runtime smoke** は固定公式アーカイブのSHAを照合し、Linux 4.4.3/4.5.15/5.2.1の実Blenderと別Windows provider jobを実行します。既存Python、Windows、Chromium、Handoff、Kit、SkillのCIとは分けて確認します。Artifactsの保持期限内に、同一HEADと必要markerを照合してください。R31開始時の基準は [Blender 46420958896](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46420958896)、[Kit 46420958724](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46420958724) です（基準の成功をR31新HEADの成功に流用しない）。新規ユーザー操作を実機確認したわけではありません。

### 歴史的補足：Windows PowerShell 5.1のstderr誤検知

v0.8.1で、正常な unittest -v の標準エラー出力を失敗と誤認する問題を Start-Process の標準出力/標準エラー別記録とプロセス終了コード確認に変更しました。現行ランチャーもこの方式を利用します。
