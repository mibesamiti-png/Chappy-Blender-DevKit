# CBDK Geometry Research Lab — R21

曲面接合・自己交差の検出/回避を人工データで比較する独立研究環境。CBDK本体へ自動登録しない。レビュー用、製品採用未承認。

## 引き継ぎ時に最初に読む — Blender実行環境・復元経路

人体・造形のnative研究を再開する前に、研究結果だけでなく最後に使用した実行環境も引き継ぐ。環境を新設する前に既存のCBDK資産とGeometry Lab専用環境を優先する。過去の成功は現チャットでの実行可能性を保証しない。

### 固定された既存実行環境

- 専用環境の実装枝: `research/organic-r47p-native-acceptance`。確認済み参照コミット `be1360bf06acc3bb5c67f738754036ad60e059ed`。本研究枝とは分離したまま利用する。
- [専用runtime README](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/be1360bf06acc3bb5c67f738754036ad60e059ed/research/geometry_lab_runtime/README.md)、[bootstrap.sh](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/be1360bf06acc3bb5c67f738754036ad60e059ed/research/geometry_lab_runtime/bootstrap.sh)、[実機受入・復旧履歴](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/be1360bf06acc3bb5c67f738754036ad60e059ed/research/geometry_lab_runtime/ACCEPTANCE.md) を最初に読む。環境更新時は実装枝の新しいHEADも確認する。
- Linux x64、公式 Blender 4.4.3、アーカイブ `blender-4.4.3-linux-x64.tar.xz`、SHA256 `8d3be07d2bc412b502c6bfe3cfe3e22195a4164076867da987ce148d73c27946`。既存CBDKのpinを再利用する。設定/スクリプト/datafilesは専用セッションへ隔離。レンダリングが必要なら既存CBDKレンダラーを優先。
- 実証済み経路: 専用CIの検証済み公式アーカイブをArtifactでprivate実行環境へ転送、SHA256確認・隔離展開後、native Blenderで実行。専用CI受入 [46876748679](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46876748679)、offline復元 [46878345064](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46878345064)、過去の転送 [46880055150](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/46880055150)。旧転送Artifactは失効済み。2026-12-06の復元では[転送workflow更新 ca37c04](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/commit/ca37c04f43de49ed246686b264bc94b7e36f7b22)により保持14日・workflow_dispatch設定を追加し、push経由で[run 47605261753](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/actions/runs/47605261753)成功。Artifact ID 15969165855、363316706 bytes、有効期限2026-12-20 03:50:40 UTC、ZIP SHA256 `4129fc742fc3d90af74d83b6402c23e75d6070f332c9e795d7fcd64db0fb7105`。当該ZIPをconnector取得し、CRC・外側SHA256・内側公式pinを現環境で照合。bootstrap Git blob `c724f2a9490bc034b85606df3f39b4a6e4a02f45` をオフライン実行して隔離展開、Blender 4.4.3 build `802179c51ccc` のversion/bpy smoke成功。転送直後の一時ClientErrorは単独pwd再試行後に解消（原因不明）。07N採用BLENDと08E private ZIPをLibraryから回復し、CRC確認・07N native readback (21506V/21504Q/62 bones) 成功。今回のセッションでの実行証拠であり、将来の保存を保証しない。
- 2026-12-06時点の直近研究記録 [GL-RIG-08E](GL_RIG_08E_EXPORT_SKINNING_AUDIT.md) はnative Blender 4.4.3を使用。08Eの正確な取得経路・当時からの実行ファイル直接継承は未確認（今回の再取得・復元は上記で確認済み）。過去の復旧成功と区別する。

### 新規チャット／実行環境変更時の復元順序

1. 本節と上記runtime README/ACCEPTANCE、最新研究記録を読む。現環境のshell/Python、`BLENDER_PATH`、PATH、既存専用runtime・CBDKキャッシュ、private checkpointの利用可能性を確認する。見つからない場合だけ取得へ進む。
2. 既存の公式アーカイブが利用可能なら固定SHA256を照合し、既存bootstrapへ渡す。信頼できる実装checkoutで `GL_RUNTIME_ROOT` を指定し、その `archives/` に検証済みアーカイブを用意する。offline復元例:
   ```bash
   export GL_RUNTIME_OFFLINE=1
   env_file="$(bash research/geometry_lab_runtime/bootstrap.sh)" || exit 1
   source "$env_file"
   "$BLENDER_PATH" --version
   "$BLENDER_PATH" --background --factory-startup --disable-autoexec --python-exit-code 7 --python-expr "import bpy; assert bpy.app.version == (4,4,3); print(bpy.app.version_string)"
   ```
   現環境で公式配布元へ到達できる場合は同bootstrapの通常取得経路を使用する。新規ダウンロード/展開コードを重複作成しない。
3. 直接取得不可なら既存の[専用runtime workflow](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/be1360bf06acc3bb5c67f738754036ad60e059ed/.github/workflows/geometry-lab-dedicated-runtime.yml)と[転送workflow](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ca37c04f43de49ed246686b264bc94b7e36f7b22/.github/workflows/geometry-lab-runtime-transport.yml)を利用可能な権限・最新状態に応じて再利用する。転送workflowは当該枝のworkflow変更pushに加えworkflow_dispatchを宣言する。今回の実証はpush起動のみで、default branch側の定義やconnectorの手動起動権限は未検証。利用可能なら再利用し、不要なworkflow変更を繰り返さない。Artifactの存在/期限/取得可否を確認し、受領後に内側の公式アーカイブの固定SHA256を検証する。キャッシュやArtifactを永続ストレージと仮定しない。転送できない場合は理由を記録し、反復ダウンロードや無関係な代替実験を行わない。
4. 現環境で実際にversionとbpy smokeを実行し、必要な場合だけ保存・再読込・レンダリングを最小限検証する。前回同一セッションの確認済み証拠を再利用し、毎研究段階で環境の全回帰を繰り返さない。実行失敗・環境消失時は再確認する。
5. 人体研究のprivate入力/チェックポイントは別途復元し、正確な入力版を確認する。公開CI/キャッシュ/Artifact/GitHubへ人体メッシュ、画像、BLEND、非公開座標、秘密情報を送らない。公開CI成功、privateローカル実行成功、private入力復元を別状態として扱う。

### 実行経路の変更時だけ更新する運用

- 新規チャット開始・環境/実行経路変更時にこの節を読み直す。通常の「続けて」や定例研究報告ごとに環境説明を繰り返さない。
- 実行経路を新設・変更・復旧したときは、その時点で本節の最新情報またはリンク先の環境記録を更新し、GitHubに保存・読み戻し確認する。変更がない場合は既存記録を再利用する。
- 記録項目: 確認日時、OS/アーキテクチャ、Blender版・build、取得元/方式（既存実行ファイル・キャッシュ・公式取得・CI/Artifact等）、固定hash、bootstrap/レンダラーの参照コミット、設定隔離方法、再現コマンド、依存、実行証拠/run ID、再取得可否/期限、既知の制約。セッション固有のprivateパスや資産識別情報はprivate checkpoint側へ残す。
- GitHub記録だけで実行環境やprivate資産の現物が永続化されたとは判断しない。環境未確認/復元不能ならその旨を示し、native実行済みと報告しない。ユーザーへの報告は経路変更・復元失敗など研究継続に影響する場合のみでよい。
- CBDK本体・他チームの枝・共有CIは変更しない。実行環境の新規設計や本体への統合は必要性が確認された場合に限る。

## 起点と所有範囲

- ユーザー依頼に基づく独立研究。Task `RESEARCH-GEOM-001`。
- 起点: `feature/v0.18-shape-diagnostics` @ `8665a3c136ae81efbd28a820e7de50ef6ee59332`。
- 枝: `research/geometry-lab-20261110`、Draft PR baseは同開発ブランチ。
- R1の変更は `research/geometry_lab/**` のみ。R2ではユーザーの研究専用CI指示に基づき、独立した `.github/workflows/geometry-lab.yml` のみ追加。既存共有workflowは無変更。共有STATE/HANDOFF/PROGRESS、既存CI、catalog、cbdk、parts、他チームの枝を編集しない。ユーザー指定を優先し、このREADME/結果を研究の引き継ぎに使う。
- main確認時 `c5b63ba`、正式版0.17.0。mainにはv0.18シルエット回帰まで。devはR13統合済み/R14割当済み。7部品・5機能・6レシピ、GLBの形状/表面/仮説レビューが既存。本体に汎用接合/CCDは見つからなかった。
- 確認した進行中PR: B #107、C #108、D #106、A速度改善 #109、私有mesh準備 #112、知識収集 #113。内容を取り込まず独立。
- 並行ルール: docs/PARALLEL_DEVELOPMENT.md、PARALLEL_ROLLING_QUEUE.mdのR14末尾、AGENTS.md、PROJECT_SPEC、STATE/HANDOFF、catalog/partsを確認。mainマージや正式公開は今回の作業に含めない。

## 再現

Python 3.11+、NumPyが必要。ホストで動作確認した版はresults参照。仮想環境に `pip install -r requirements.txt`（Python 3.11+）で研究依存を隔離。Blender内は同梱NumPyを使用する。

```bash
cd research/geometry_lab
python -m unittest discover -s tests -v
python benchmark.py --output runs/new-python.json
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python blender_benchmark.py -- --output runs/new-blender.json
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python probe_rotated.py
```

出力は新規ファイルのみ。既存結果がある場合は別名を使う。rotated probeは `runs/rotated.json` 固定なので再試験は既存結果を保管してから行う。既存共有CIは無変更。R2追加の専用CIはPython3.12・CGAL oracle・研究unittestとpair benchmarkを実行する。Blender benchmarkは専用CIには未配線。

## API

- `Mesh(vertices, faces)`: detached三角形mesh。NaN/Inf、退化、index不正、2万面/6万頂点超過を拒否。
- `detect(mesh, method='sweep'|'brute')`: status、pairs、tested、adjacent_tests、certified=false。予算超過のpairsはNone（交差なしとは異なる）。
- `guarded_step(mesh, displacement)`: 最大512面の独立triangle soupのみ。accepted/blocked/initial_collision、採用alpha、新meshを返す。元を変更しない。一般の接続meshは明示拒否。
- `quality(mesh)`: 辺次数、連結成分、volume、最小三角形品質。閉じた一貫方向meshでのみvolumeを物理量として利用する。辺次数だけではvertex manifoldや向きを保証しない。
- `cbdk_geometry.blender_backend.join(a,b, method, voxel_size)`: Blender依存を遅延import。Exact union / voxelを一時データで評価しコピーを返す。mesh/material/UVの保全機能ではない。

`RESEARCH.md`に出典と比較、`RESULTS.md`に実測、`results/*.json`に人工データの集計と実行ソースhashを保存する。私有モデルを読むCLIは設けていない。

## 明示的限界

SATは浮動小数点近似。隣接面は1e-7 insetで共有境界を除外するため微小重複の見逃しがあり得る。hitも接触/丸め由来候補で、実交差確定ではない。FP/FN=0という記録は限定した解析fixtureについてのみ。sweepとbruteは同じnarrow phaseであり独立oracleではない。

swept-AABBは保守的で、初期から箱が重なる非交差meshを拒否し得る。線形軌跡の異なる面の衝突をガードする実験で、連結meshや三角形内部の反転防止、IPC/完全CCDの保証ではない。

ローカルBlender 4.3.2は既存CI対象4.4.3/4.5.15/5.2.1の代替証拠ではない。GUI・Undo・実ユーザーモデル・ライセンス許諾・製品統合は未検証。

## 現在の進捗 — R2

[研究選定・根拠](cycles/r2/RESEARCH.md) / [比較結果](cycles/r2/RESULTS.md) / [状態](cycles/r2/STATUS.json) / [APIメタデータ](algorithms.json) / [次サイクル手順](cycles/README.md)。旧R1の結果は履歴として保持し、R2で偽判定を確認した部分は新結果を優先する。

新API `from cbdk_geometry.exact import classify_pair, detect_exact` はbinary64値の有理数clippingで共有simplex外を判定する。最大2048面、全ペア走査数と時間の予算がある。上限時はpairs=null。旧SAT既定API・motion guard・接合APIは変更していない。

```bash
# 研究ディレクトリ内、任意の専用venvへ
python -m pip install -r requirements-oracle.txt
python -m unittest discover -s tests -v
# Linux/macOSのtimeout相当で各プロセス300秒まで
python -m cycles.r2.benchmark --output runs/new-r2.json
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python cycles/r2/export_blender.py
python -m cycles.r2.recheck_blender
```

Blender exporterはruns/r2_meshes.json、再評価はruns/r2_blender.jsonを新規作成する。再実行時は既存のruns出力を別の場所へ保管してから実行する。人工mesh snapshotはruns内にだけ置き、コミットする結果は数値・ペアID・hashのみ。CGALはGPL系の検証専用依存で、ライブラリruntime requirementsには入れない。Blender PythonへCGAL wheelを直接importしない。

## R3: 高速化とR1全候補の再評価

[選定・停止条件](cycles/r3/RESEARCH.md)、[結果](cycles/r3/RESULTS.md)、[状態](cycles/r3/STATUS.json)。新APIは `cbdk_geometry.accelerated.detect_accelerated(mesh, shortcuts=True)`。`shortcuts=False`でcacheだけの比較ができる。R2/R1 APIは変更しない。独立研究CIはR2とR3を両方実行する。

```bash
python -m cycles.r3.benchmark --output runs/new-r3.json
# R2人工snapshotがある場合だけ --include-blender を追加（保存hash一致必須）
blender --background --factory-startup --disable-autoexec --python-exit-code 1 \
  --python cycles/r3/export_joins.py
python -m cycles.r3.reevaluate
```

再評価のsnapshot/結果はruns/r3_join_meshes.json、runs/r3_reevaluation.jsonへ新規作成。再実行前は旧runsを別名で保管する。公開結果は集計だけ。CGALの判定でR1を再評価するので、新検出器が自分の出力を合格にする構造ではない。


## R4: 検出から形状生成の評価へ

[研究選定・出典](cycles/r4/RESEARCH.md) / [実測・失敗・再現](cycles/r4/RESULTS.md)。
境界ループ接続API `cbdk_geometry.bridge.bridge_loops(a,b,method="dp",seconds=10)` を追加。
順序付きNx3/Mx3配列（各3..48頂点）から入力を変更せずdetached三角形帯を返す。
戻り値はmesh/objective/shift/reverse/trials/approved=false。`method`はindex/phase/dp。
無効入力・非退化候補なしはValueError、予算はTimeoutError。自動採用/scene編集なし。

未使用6ケースの合格はindex0、phase2、DP3、Blender標準4。
DPは標準より遅く、置換不採用。4.3.2/4.4.3で全40出力一致、他版・実作品は未検証。
R1〜R3の検出改善を制作能力改善とは混同しない。次候補は形状保存制約付き接続。


## R5: 元境界の保存を優先したRadial Loft

[実験設計](cycles/r5/RESEARCH.md) / [初回実測と失敗](cycles/r5/RESULTS.md) / [状態](cycles/r5/STATUS.json)。
`cbdk_geometry.radial_loft.radial_loft(a,b,cuts=3)`はXY平面上のstar-shaped輪郭専用。入力境界の頂点・辺を変えず、3本の中間輪郭を補間する。独立した三角形meshを返す（approved=false）。Blender sceneは触らない。

R4の既知6ケースで5/6、R5の新規人工holdout5ケースで4/5。後者のphaseは3/5。CGAL交差0。横ずれ楕円では最小三角品質0.0634で不合格、R4 lowpolyでは形状誤差で不合格。Blender GUI版Bridgeの中間cut/補間とは未比較であり、CBDK本体へは未採用。

```bash
python -m pip install -r requirements-oracle.txt
python -m unittest discover -s tests -v
python -m cycles.r5.run --output runs/my-r5-result.json
```

専用CIでR1〜R4の既存回帰とR5を別々に実行し、R5出力JSONのhash・測定値をartifactに保存。実作品・私有モデルは読まない。


## R6 — Blender標準のcuts/interpolationとR5の公平比較

[研究事前設計](cycles/r6/RESEARCH.md) / [R6の全結果・失敗](cycles/r6/RESULTS.md) / [状態](cycles/r6/STATUS.json)。

公式Blender 4.4.3で`bpy.ops.mesh.bridge_edge_loops` の0-cuts PATH、3-cuts LINEAR/PATH/SURFACEと、凍結R5 radial loftを同一人工meshで比較。20形状×5方式=100出力、3反復とCGAL検証。新5ケースは**R5 5/5、native best 3/5**（LINEAR）、旧15ケースはR5 13/15、native best 11/15。速度値はAPI経路が異なるため直接比較しない。低ポリゴンのR5不合格・標準成功もある。非平面・実作品・第三者データ未検証。

研究専用CIがBlender正規アーカイブをSHA256照合して実際のnative operatorを実行。R6完了、研究ゲート達成。ただしA司令塔承認までCBDKへ実装せず、`approved=false`。


## R7: 非平面境界への限定拡張

[事前合格条件](cycles/r7/RESEARCH.md) / [R7比較実測・失敗](cycles/r7/RESULTS.md) / [最新状態](cycles/r7/STATUS.json)。

`cbdk_geometry.warped_loft.warped_radial_loft` を研究用に追加。XY投影がstar-shapedで、上下Z包絡が分離した軽度非平面ループだけをサポート。元境界頂点/辺を保持するが、一般的な3D接合やUV・法線保存を保証しない。

公式Blender4.4.3で10人工形状×3方式=30生成＋CGAL独立評価、新規6ケースで研究R7 5/6、標準3-cuts Linear 4/6、標準no-cuts 4/6。細長い横ずれケースでは全方式不合格、R7 min quality=0.06183で標準より悪い。研究ゲート達成、製品未承認（`approved=false`）。AレビューまでCBDK本体へ反映しない。R8は自動開始しない。


## R8: 中間リング密度を段階変化し、細長い三角形を減らす実験

[事前登録条件](cycles/r8/RESEARCH.md) / [R8実測・不合格・限界](cycles/r8/RESULTS.md) / [最新状態](cycles/r8/STATUS.json)。

従来R7が内部中間輪郭で均一な頂点数`max(n,m,12)`を使っていたのに対して、R8 `cbdk_geometry.tapered_loft.tapered_radial_loft` は中間の頂点数を上下に合わせて変化。入力境界の頂点・エッジは変えず、非平面ながらXY star-shapedでZが分離した輪郭のみに対応。CGALで正式に評価した人工R7既知10ケースでR8 10/10（旧R7 9/10）、新6ケースでR8 **5/6**、R7 **3/6**、Blender標準3-cuts **3/6**。新6ケースのすべてで最小三角形品質が改善。唯一の失敗`r8_slender_opposite`は最小品質0.0786で不合格。

平均面数はR8 189 < R7 248 < Blender3-cut 331（新6ケース）、一方でR8の処理時間・解析形状RMSは旧R7より悪化。実モデル/UV/任意方向境界・人手作業は未検証。製品採用承認ではなく`approved=false`、PR Draft維持。R9は自動開始しない。


## R9: 元境界・面数を変えず局所の三角形品質を改善

[実験事前条件](cycles/r9/RESEARCH.md) / [R9全結果・失敗・速度](cycles/r9/RESULTS.md) / [最新状態](cycles/r9/STATUS.json)。

R8の `tapered_radial_loft` を凍結したまま、研究専用 `cbdk_geometry.flip_loft.conservative_flip_loft` を追加。上下の境界頂点・全頂点座標・面数を変えず、内部対角線を条件付きで最大3パス反転する。CGAL独立検証を必須とする（局所の法線検査だけでは交差ゼロを保証しない）。

旧R7/R8既知16件でR9 **16/16**（R8 15/16）。未使用人工holdout6件でR9 **5/6**、R8 **4/6**、Blender標準3-cuts **2/6**。既知逆スレンダー品質0.0786→0.1272で全条件合格。ただし未知reverse_narrow品質0.08078はまだ不合格。R9 median約90.9msはR8約7.26msと高コスト。製品採用を意味せず `approved=false`。Aレビュー待ち・R10自動開始なし。


## R10: 品質が足りないときだけR9の内部エッジ補正を実行

[事前計画](cycles/r10/RESEARCH.md) / [全120出力と速度実測](cycles/r10/RESULTS.md) / [状態](cycles/r10/STATUS.json)。

R8を一度生成して最小三角形品質が0.1以上なら即採用、未満ならR9の凍結内部エッジ反転コアを最大3パス実行する研究用ルーター。**別CGAL検証が必須**。新規人工8ケースでR10 **8/8**、R9常時補正8/8、R8補正なし6/8、Blender標準4/8。6件は補正を省略し、2件を救済。R10新8ケースの平均処理34.6ms、R9の68.9msの**約50.2%**。ただしR8単独6.86msより高コストで、R9の追加品質改善をスキップする場合もある。既知22件でR9と同一合否21/22、未解決 `r9_reverse_narrow` は残る。

研究ゲートと速度ゲートを達成したが、実モデル/UV/法線/Blender一般形状は未検証。本体統合はA司令塔審査が必要。PR #114はDraft/未マージ、`approved=false`。R11は自動開始しない。


## R11: Blender Edit Modeによる元面・UV・材質・法線の実装監査

[事前検証条件](cycles/r11/RESEARCH.md) / [Blender+CGAL全結果](cycles/r11/RESULTS.md) / [研究状態](cycles/r11/STATUS.json)。

公式Blender4.4.3の**編集モードBMesh**上で、元面UV/材質を持つ二つの研究用カラー（人工生成）へR10帯を接続する試作。元面の頂点・UV・材質は**14/14条件で完全保持**。新規人工6形状も6/6属性監査に合格。割当なしの対照は14/14で不正検出。接続後全体を別環境CGALで評価し28出力で交差0。Blender sceneも元に復帰。

**ただしUV島の不連続は残り、意図的な分割UVは新面と最大差0.25。** 新規形状の面法線の接合最大角差約56.35°、既知形状で66.93°。実モデルのUV/法線が自然につながることを保証しない。テスト用カラーはR10の生成境界から作った有利な条件で、実ファイルではない。本体未統合・`approved=false`・A最終判断まで保留。R12は自動開始しない。


## R12 — Blender元境界UVを保護し、内部UVシームとして移す限定研究

研究概要: cycles/r12/RESEARCH.md、数値・失敗/未解決: cycles/r12/RESULTS.md、状態: cycles/r12/STATUS.json。元のBlender UVコーナー値を読み取る方式で新しい面のチャートを自動割当し、元面のUV・材質・座標は維持。既知4/4＋新規8/8合格、Blender4.4.3と独立CGALで24接合メッシュ交差0。R11で分割UVの境界差0.20〜0.25がR12では最大6e-8以下。ただしUVシームは新面内部に残り最大126辺（41.4%）であり、自動シーム最適化や実モデルのテクスチャ自然接続ではない。研究のみ approved=false、PR#114 Draft維持、R13自動開始なし。


## R13 — UVシーム数と3Dシーム長を同時に削減するグラフ研究

[事前登録](cycles/r13/RESEARCH.md) / [実測結果と制約](cycles/r13/RESULTS.md) / [機械可読状態](cycles/r13/STATUS.json)。

研究用 `cbdk_geometry.seam_opt.optimize_uv_charts` はR12で一致させた元の境界UVを固定し、新面のUVチャート割当だけを最適化。2種類のUVでは制約付き最小カット、多ラベルでは40反復までの局所改善。シーム数も3D総長も悪化する候補は採用しない。公式Blender4.4.3・CGALで既知4/4と新規8/8の研究監査合格、24接合メッシュCGAL交差0。新規分割UV5ケース総計ではR12の**506辺→R13の309辺（約39%減）**、総長148.053→91.019（約39%短縮）。連続UVは0シームのまま。**UVシームは残り、実テクスチャの見た目・法線・一般実モデル品質は未検証。** 本体未統合・`approved=false`・PR#114 Draft維持。R14は自動開始しない。

## R14 — 独立UV・法線監査（修復なし）

[測定定義](cycles/r14/RESEARCH.md) / [実測](cycles/r14/RESULTS.md) / [状態](cycles/r14/STATUS.json)。過去の人工Blender出力48件でUV重なり・混合巻き方向を全件検出。R13の同一UV島内重なり組数はR12比1814→4765。法線76件を再計算、R11の旧Blender計測値と最大5.3e-6度以内で一致。9分析対照合格。製品未承認、UV修復・実モデル評価は未実施。R15自動開始なし。

## R15 — U折り返しの原因診断と厳密境界の拒否

[診断結果](cycles/r15/RESULTS.md) / [状態](cycles/r15/STATUS.json)。既知48出力で整数Uリフトを比較。境界制約を外すと重なり29799→4917、混合巻き方向48→0。ただし全48が元境界UV不一致。元UV固定では7件が元から不一致、41件が短いU幅を満たせず拒否。全件に広幅境界辺2本、修復採用0件。製品未承認、R16自動開始なし。

## R16 — 独立境界UVと一つのシームによる調和展開

[事前条件](cycles/r16/RESEARCH.md) / [実測結果](cycles/r16/RESULTS.md) / [状態](cycles/r16/STATUS.json)。既存入力輪郭から独立に定義した長方形UV境界を固定し、R10接合帯を一つのシームで開く。既知4/4、新規8/8、異常境界4/4拒否。新規重なり3710→0、シーム666→32、境界誤差0、接合帯CGAL交差0。比較は新境界を固定した素朴な角度UVでありR13ではない。歪みp95は5/8悪化、Blender実機・実モデル未検証。approved=false、R17自動開始なし。

## R17 — 境界・シーム固定のUV異方性低減

[事前条件](cycles/r17/RESEARCH.md) / [実測結果](cycles/r17/RESULTS.md) / [状態](cycles/r17/STATUS.json)。R16を初期値として自由UVのみ補正。既知4/4、新規8/8。新規全8件p95改善5%以上、平均24.4%減。全12件境界・シーム固定、UV重なり0、CGAL交差0。密度指標は新規1件悪化。Blender実機・実モデル未検証。approved=false、R18自動開始なし。

## R18 — Blender編集モードでの接合全体UV監査

[事前条件](cycles/r18/RESEARCH.md) / [実測](cycles/r18/RESULTS.md) / [状態](cycles/r18/STATUS.json)。既知12形状×R16/R17の24出力すべて合格。元面保持、シーム設定一致、全体UV重なり・CGAL交差0。新規holdoutではない。実チェッカー画像・任意UV・法線補正未検証。旧R12ダウンロード403は別問題。approved=false、R19自動開始なし。

## R19 — 境界法線の改善（研究ゲート未達）

[条件](cycles/r19/RESEARCH.md) / [結果](cycles/r19/RESULTS.md) / [状態](cycles/r19/STATUS.json)。既知12形状で安全条件12/12、法線p95改善5%以上は1/12（必要6/12）。11件は元形状へ戻す。UV異方性の増加が主な拒否理由。研究候補不採用、approved=false、R20自動開始なし。

## R20 — 形状・内部UVの連携最適化（限定研究ゲート達成）

[条件](cycles/r20/RESEARCH.md) / [結果](cycles/r20/RESULTS.md) / [状態](cycles/r20/STATUS.json)。既知12形状で安全12/12、法線p95改善5%以上9/12（必要6/12）。UV救済68/133、8形状で内部UV再最適化を採用、3件元形状維持。未使用形状・Blender実機再検証は未実施、approved=false、R21自動開始なし。

## R21 — 新規8形状・Blender実機での連携最適化検証

[条件](cycles/r21/RESEARCH.md) / [結果](cycles/r21/RESULTS.md) / [状態](cycles/r21/STATUS.json)。新規の同系統人工8形状で安全8/8、法線p95改善5%以上5/8（必要4/8）、全体UV重なり・CGAL交差0、元面・シーム・UV保持、実機roundtrip一致。3件は元形状維持。実作品・レンダリング未検証、approved=false、R22自動開始なし。

## R22 — 第一段階の区切り

[実測](cycles/r22/RESULTS.md) / [状態](cycles/r22/STATUS.json)。修正版96/96画像、白飛び指標64/64、fallback18組一致。実画像2組を確認、見た目の優位は未確定。R19未達維持、製品承認なし。次は[限定実践研究](APPLIED_MODELING_PILOT.md)、DILの既存方針を使う。新組織・R23自動開始なし。

## Applied 01 — 限定実践研究の完了

[結果](applied01/RESULTS.md) / [状態](applied01/STATUS.json)。人工7部品×2状態の実機・接続・自己交差・部品内UV検証合格。UV補正14/14、形状保持、右カップ・右肩紐のみ変化。見た目・ゲーム適性・フィット・部品間厚み干渉は未確定。approved=false、次の実践課題やR23の自動開始なし。

## Applied 02 — 非破壊メガネ・領域別生成

[結果](applied02/RESULTS.md) / [状態](applied02/STATUS.json)。INK 02B: 281頂点＋11制御点、評価5656三角面、直線3断面左右誤差0、自己交差11/11、回転22/22、別9部品完全一致。開閉接触は元版・Bとも48/84姿勢、機構未成立。限定課題終了、approved=false、次課題自動開始なし。
