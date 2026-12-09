# Geometry Lab 人体研究アーカイブ・引き継ぎ

**研究課題・失敗原因から探す：[研究知識逆引き索引](KNOWLEDGE_INDEX.md)**（20項目、A60更新）。最新地点は末尾の差分監査を確認。研究ID別の元記録は以下を使用。

2026-12-06 JST 初回復旧。研究中のブランチを変更しないよう、既存の実行研究系列から復旧専用に分離。対象は、成果を確認できた R40B–R46 の人体関連と GL-RIG の結果。初回カットオフは GL-RIG-07U。衣服のみ・一般形状のみの回は件数外。

| 分類 | 記録 | 新たに復旧した研究ID |
|---|---|---:|
| 断面比較・初期人体ケージ | [R40B・R41](SHAPE_R40B_41.md) | 18 |
| 下半身の造形と照明切り分け | [R42・R43](SHAPE_R42_43.md) | 35 |
| 胴体・骨盤・大腿の造形 | [R44・R45A](SHAPE_R44_45A.md) | 27 |
| 数値的な腕の変形と実機受入準備 | [GL-RIG-05R–05Z](GL_RIG_05R_Z.md) | 9 |
| Blender実機リグ・関節・接地試験 | [GL-RIG-06A–Z](GL_RIG_06.md) | 26 |
| 静的造形・リグ再統合から連続動作試験 | [GL-RIG-07A–U](GL_RIG_07.md) | 21 |
| 合計 | 実物を確認した研究IDで集計。別試行・別ファイルは重複なし。 | **136** |

### 既存記録と未復旧・保留

- [GL_RIG_PLAN.md](../GL_RIG_PLAN.md)：GL-RIG-01〜04、05A〜05Qの21 IDは既存。05N〜05Pはこの復旧で元ZIPを特定できず、既存記録は保持した。
- [別系列の既存README](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md)：R45B〜Z・R46A〜Jの35 IDは既存。各コミットで研究READMEの個別記録を照合。R45Xは既存記録と後続に同梱された同一候補モデルを確認したが、当該回の元ZIPと全再現コードは未発見。
- R42Nは後続の成果に参照があるだけで、元ZIP・独立した報告・評価全体・採否が未復旧。上表の136件には含めず、欠落行として残した。
- 旧一括保管にあったR43HとR44Fは直接の証拠を照合済み。初期の手動編集手順の完全再現は別件で未確認。
- GL-RIG-07U以後は本バックフィルの範囲外で、進行中の研究を打ち切っていない。07Nは静的比較の基準、07R–07Uは試験系列。次の動作研究は平足での片足荷重移動から振り出し・再接地。手指接触、肩甲帯表面、実人体相当の動的精度は未受入。

### コードと再現範囲

- [exact_tri.py](code/exact_tri.py)：GL-RIG-06Cから回収した三角形分離軸検査。人工三角形7条件。
- [contact.py](code/contact.py)：GL-RIG-06Qから回収した支持領域と均一密度重心の幾何ヘルパー。実人体の重心や接地圧を表さない。
- [test_recovered_geometry.py](code/test_recovered_geometry.py)：NumPy環境で `python -m unittest -v test_recovered_geometry`（上2コードと同じディレクトリ）。4テスト合格。
- [connected_bone_refit.py](code/connected_bone_refit.py)：07Gの端点変換の不変条件を検証する人工3骨の回帰テスト。スクリプト先頭のコマンドでBlender 4.3.2を起動し合格を確認。
- 本来の人体試験を再実行したわけではない。元の研究スクリプト群は、私有入力への依存や座標等の混入を考慮し、利用者の非公開コード控えに分離。再現時は該当回の私有原本と同梱手順を照合し、原本を上書きしない。

### 今後の記録の付け方

完了した回ごとに、(1)変更前の基準と目的、(2)変更点、(3)検証環境・条件・対照・数値、(4)失敗・原因、(5)採否、(6)未検証と次の担当が再開する地点、を記録する。私有ZIPを開けた事実と実験の独立再実行を別欄にする。報告だけの回や後続からの間接確認は明示。公開側には人体データ、私有参照、画像、座標などの入力を記録しない。別候補の不採用は研究全体の終了ではない。


## Archive 専任監査 A01 — 2026-12-06 JST

本節は資産管理の差分であり、研究採否や現行研究枝の状態を変更しない。初回バックフィルの136件に重複計上しない。

### 再開入口と監査時点

- [現行研究 README](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/README.md)：監査時点の研究HEADは `4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681`、最新は08G。次回は現行枝HEADを取得して差分のみ照合する。
- 静的比較基準07Nを維持。08G graph18は比較候補であり採用されていない。ゲーム/Unity受入や解剖学的精度は未確定。
- [専用実行環境 README](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ca37c04f43de49ed246686b264bc94b7e36f7b22/research/geometry_lab_runtime/README.md)：専用枝HEAD `ca37c04f43de49ed246686b264bc94b7e36f7b22`。Blender 4.4.3、公式pin・取得・bootstrap・復元手順は現行READMEを優先。転送Artifactは期限付き。今回の監査ではBlender起動・人体実験の再実行なし。

### 07U以後の12研究：実物との対応監査

| 研究記録（監査時点固定） | ZIP実物・CRC | 記録中の外側SHA256 |
|---|---|---|
| [GL-RIG-07V](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_07V_SINGLE_SUPPORT.md) | 確認済・合格 | 記載なし（同一性未確定） |
| [GL-RIG-07W](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_07W_ALTERNATING_SWING.md) | 確認済・合格 | 記載なし（同一性未確定） |
| [GL-RIG-07X](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_07X_TWO_STEP.md) | 確認済・合格 | 一致 |
| [GL-RIG-07Y](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_07Y_HEEL_TO_TOE.md) | 確認済・合格 | 一致 |
| [GL-RIG-07Z](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_07Z_UPPER_BODY.md) | 確認済・合格 | 一致 |
| [GL-RIG-08A](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08A_PERIODIC_WALK.md) | 確認済・合格 | 一致 |
| [GL-RIG-08B](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08B_SUBFRAME_CONTACT.md) | 確認済・合格 | 一致 |
| [GL-RIG-08C](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08C_FASTER_GAIT.md) | 確認済・合格 | 一致 |
| [GL-RIG-08D](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08D_ANATOMY_AUDIT.md) | 確認済・合格 | 一致 |
| [GL-RIG-08E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08E_EXPORT_SKINNING_AUDIT.md) | 確認済・合格 | 一致 |
| [GL-RIG-08F](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08F_CONTOUR_TRIAL.md) | 確認済・合格 | 一致 |
| [GL-RIG-08G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f6e9cfbfe3dfd45164a934fd7c3183b4ac8d681/research/geometry_lab/GL_RIG_08G_GRAPH_CONTOUR.md) | 確認済・合格 | 一致 |

12/12の元ZIP候補を非公開保管先から取得し、全メンバーのCRCを検査。10/12は公開研究記録に記載された外側SHA256と一致、2件は比較対象digest未記載。08D–08GのZIPにはBLENDが含まれないが、監査・比較試験であり、新規BLENDの欠落と自動判定しない。08Gは07Nを別途必要とする。新規12研究の記録またはZIP欠落は今回の範囲では0。独立再実行は0/12。歴史的136+56件と合わせた記録確認数は204 ID（既存集計を継承し、全IDの独立再集計は未実施）。

### 優先欠落5 IDの差分

| ID | 今回確認した実物・根拠 | 未確定・次の扱い |
|---|---|---|
| R42N | 後続R42OのZIP、README・実験コード・候補形状・再測定表を確認。R42N由来の3親条件と追加の派生候補が残る。後続で81新条件と親条件を比較。 | 部分復旧。元回の全探索、独立報告、採否、全コードと元ZIPは未確認。後続評価を元回の実測と混同しない。 |
| R45X | R45YのZIP内に変更前X02比較用モデルと報告を確認。 | 元ZIP・全再現コード未確認。X02の存在はR45X全体の復旧ではない。 |
| GL-RIG-05N | [汎用実験コード](../forearm_twist_synthetic.mjs) の実物をGitHubから取得。計画記録には人工63条件、native gate未達を明記。 | 当時の独立ZIP生成有無は未確認。人体モデル更新なし。再実行は未実施。 |
| GL-RIG-05O | [寸法基準コード](../anatomical_reference.mjs) の実物をGitHubから取得。計画記録には10 JavaScript checks、群平均の比率で個体合否を判定しないと明記。 | 当時の独立ZIP生成有無は未確認。native人体評価なし。再実行は未実施。 |
| GL-RIG-05P | [既存計画記録](../GL_RIG_PLAN.md) と後続05Qの実物を照合。05Pは保存済み05M画像の目視評価で、新規mesh・script・rig・renderは生成しなかったとの当時記録。 | 独立ZIPを生成した根拠なし。元画像の当該評価との個別対応は未監査。元ZIP未発見と成果物未生成を区別する。 |

### 非公開目録と既存コード控えの監査

最新12研究と優先欠落を照合するため、合計16 ZIP（最新12、R42O、R45Y、05Q、既存コード控え）を読み取り専用で取得しCRC検査全件合格。既存コード控えの内部目録は190アーカイブ・186研究系列ID、950 PythonファイルのSHA256照合950/950一致。元ZIP群すべてとの再照合や実行検証ではない。優先欠落5 IDのコードはその控えに収録されていないが、05N/Oの汎用コードは別にGitHubで確認できた。非公開側にZIP外側hash、メンバー名・サイズ・CRCを持つ差分目録を保存した。公開側には非公開資産へのリンク・座標・モデル・画像・私有コードを新規掲載しない。

### 状態の扱いと次回監査

記録の存在、資産の存在（ZIP・コード・画像等の種類別）、出所（直接／後続の間接証拠）、同一性照合、再現手順の存在、独立再実行、採否を別々の軸で管理する。未生成、未発見、未検証を混同しない。研究IDは1件として数え、複数試行や同一hashの複製を増分にしない。母数未確定の全体回収率は算出しない。

次は (1) R42Nの後続親候補の対応・元研究の直接記録、R45Xの前後の比較・元コード、05Pの既存画像の出所を確認する、(2) 07V/Wの既存の非公開保存時digestを探索、(3) 最新HEADの増分記録と非公開目録のみ照合する。既存の研究系列別記録とコード控えを再利用し、既知の136件を再調査しない。非公開原本や現行研究枝・実行環境枝を変更しない。


## Archive 差分監査 A02 — 2026-12-06 JST

### 最新研究の増分
現行研究HEAD `64a4cfa5544ea029cec140aabd55f05355020f04` を確認。08Hは同じ研究IDの下に異なる2実験が存在するため、IDを重複計上しない。
- [08H 局所ウェイト再配分・変換同等性](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/64a4cfa5544ea029cec140aabd55f05355020f04/research/geometry_lab/GL_RIG_08H_WEIGHT_TRANSFORM.md)：ZIP 132 entries、CRC合格、記録SHA256一致。64条件の記録。Chest/UpperThoracicのskin matrix差が腕のみの8姿勢で最大1.5634214e-7となり、当該姿勢では配分先を識別しにくい。体幹運動に一般化しない。
- [08H 前後方向輪郭とウェイトの要因比較](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/64a4cfa5544ea029cec140aabd55f05355020f04/research/geometry_lab/GL_RIG_08H_FOLD_WEIGHT_FACTORIAL.md)：ZIP 68 entries、CRC合格、記録SHA256一致。100条件の記録。rest edge guardを保持しても角張った折れは残り、方向変更・局所ウェイト調整による明確な外観改善なし。候補未採用。
- 2 ZIP/200 members、両方の実物を取得・全CRC検査・記録digest照合済み。新規ID 1、実験2、保存漏れ0（確認範囲）。前回204 IDを基準に205 ID（歴史的集計の独立再検証なし）。07Nを維持。いずれも人体実験の再実行や新規採用を実施していない。

### 欠落資産の精密化
- **R42N**：R42Oの保存ZIP内にN由来のOBJが4点あることを確認。うち3点がR42Oの実験コードで親入力として読まれ、同一実装で再評価されている。残り1点は同梱のみで再測定表の親条件にはない。R42O報告は基準1＋親3＋新81＝85行。後続報告では、親候補は最大面twist約30.3–31.3度、基準M6約25.1度。形状改善とねじれ増大のトレードオフに注意。後続の数値でありR42N当時の値ではない。元ZIP、元の探索全体、直接報告、採否は未発見。
- **R45X**：[既存研究系列README](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md#r45x--lid-margin-and-coupled-skin-transition)の直接記録を照合。W01基準、固定接続の瞼縁単独調整と周囲皮膚・最初の眼窩壁を連動させた調整の比較。6基本監査合格、閉鎖・向き・正体積を確認したとの当時記録。連動候補は下方の暗い隙間と評価後head twistを改善したが、眼球半径縮小が交絡。X02は構造比較のみ、V03顔/S02全身基準を維持。R45Yの保存コードがX02入力名を直接参照し、後続に比較OBJ・GLB 2点・固定視点画像3点が存在。R45Y内部SHA256目録29/29一致。後続コピーと元ファイルのbyte同一性・元R45X ZIP/実装全体は未確認。
- 07V/Wの元保存時外側digestは当該記録・取得できたZIP内部には未確認。現在のdigestを過去のdigestとして扱わない。
- 過去チャットの追加検索でR42Nの直接報告やR45X原本への新たな証拠は得られず。05P画像の個別出所は継続保留。反復探索ではなく、新たな情報源が現れた場合に再調査する。

### 再利用のための判断索引
- 造形・局所平滑化：R42M→R42N（間接）→R42O（上記）。数値最適化だけでは外観採否を決めない。
- 顔・眼周辺：R45X→R45Y。眼球寸法を変えた比較は形状変更の効果と交絡する。固定した比較条件を優先。
- 肩・腋窩・ウェイト：08F→08G→08H（上記2実験）。ウェイト調整前に対象骨の実際の変換差と姿勢セットの識別能力を確認。影響ボーン数の増加と外観改善は別に評価する。
- 実行環境：変更なしとの08H記録。新たなruntime構築・再試験は不要。

非公開側にはA01目録のdigestを親参照とするA02差分目録を保存した。今回の2 ZIP全200メンバーとR42N/R45Xの後続証拠をメンバー単位でSHA256記録。元ZIPの複製、原本変更、非公開資産の公開は行わない。次回は08H以後の増分と、既存研究系列の採否・失敗原因を優先した索引整備を進める。


## Archive 差分監査 A03 — 2026-12-06 JST

- 現行研究HEAD `aa17f28612ff84dbcc9ce990f050c5c5cb45faa1`、[GL-RIG-08I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/GL_RIG_08I_PIVOT_SENSITIVITY.md)。非公開成果ZIP 64 entries、全CRC合格、記録SHA256一致、全64メンバーのSHA256を非公開A03差分目録へ保存。A02の目録digestを親参照とした。研究記録/ZIPの新規欠落0。累計206 ID（既存205に1追加、歴史的母数は独立再集計なし）。
- 08Iでは仮想支点の移動で限定姿勢のBVH候補が減る場合を確認したとの研究記録。鋭い折れの視覚改善なし、候補不採用、07N維持。新規BLENDなしは研究仕様上の結果であり保存漏れではない。再実行・人体精度・Unity受入は今回未検証。実行環境変更なしとの記録。
- [研究知識逆引き索引](KNOWLEDGE_INDEX.md) を追加。造形10・リグ8・検証2項目に、根拠研究、失敗・採否、適用条件、コード入口を整理。既存の6復旧記録と別系列README、最新研究記録を再利用し、全ZIPの再調査を行っていない。20項目は知識の分類数であり20研究の新規復旧ではない。
- R42N/R45Xの原本および05Pの画像対応、07V/Wの過去digestは保留継続。新規資料なしに同じ探索を繰り返さない。次は新しい研究差分の監査、必要なら索引の利用時に判明した欠落・資産対応の改善。現行研究・専用runtime・他チームの枝は無変更。


## Archive 差分監査 A04 — 2026-12-06 JST

- 現行研究HEAD `8a226bbd76322b5d2cf953bc2ea701d752d76e58`、[GL-RIG-08J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8a226bbd76322b5d2cf953bc2ea701d752d76e58/research/geometry_lab/GL_RIG_08J_EDGE_DECOMPOSITION.md)。新規ZIP 39 entries、全CRC・記録SHA256照合合格。07N基準ZIPも取得、49 entriesのCRC合格、08J入力記録とZIPおよび所定BLENDのSHA256が一致。依存資産の実物取得成功。Blender起動・実験の独立再実行は未実施。08Jは候補不採用、07N維持。累計207研究ID（従来集計+1、歴史的全件再集計ではない）、今回新規記録・ZIP保存漏れ0。
- 逆引き索引の既存参照先20/20を確認（相対13は固定treeで存在確認、外部7は内容取得）。08Jの新知見は既存R08に統合し、新しい知識IDは追加しない。
- 非公開A01–A03の目録の親digest 2/2一致。A04差分目録には08J・07Nの全ファイルdigestと依存照合結果を保存。既存形式の違いを吸収する非公開共通検索目録を新設。既存コード控えの190アーカイブ記録、実物照合済みZIP20経路、後続証拠2経路、未確認等3経路を統合（215経路、208検索ラベル）。複合ラベルやコードのみ・間接・未確認も含むため、研究ID累計207とは異なる。原本や旧目録は変更しない。
- 取得経路の実測確認：逆Subdivision（R45L）、connected bone（07G）、支持領域（06Q）の既存コード控えから各1ファイルを取得し保存digest一致3/3。R42N/R45Xは間接証拠として検索できること2/2、08Hの2成果を別ZIPとして引けること1/1。08J→07Nの実物依存照合1/1。これらは検索・取得・同一性の検査であり、人体モデルの再現性や独立した新規チャットでのAIの理解を検証したものではない。
- **引き継ぎ手順**：まず現行研究HEADと採用基準を確認→[研究知識逆引き索引](KNOWLEDGE_INDEX.md)で課題から研究ID・判断条件を取得→非公開Libraryで `Geometry_Lab_Archive_PRIVATE_Lookup` を名前検索し最新の目録を選択→研究IDから元資産名を特定→必要な原本のみ取得し入力記録のdigestを確認。目録内の元ファイル名とLibrary上の目録名の対応は非公開側のsources欄を使う。コード控えは元成果ZIP全体の代替ではない。非公開情報を公開GitHubに転載しない。
- 既知の原本未発見項目に新証拠なし。新しい研究差分または明確な不足がない限り、同じ探索・全件検証を繰り返さない。現行研究・実行環境・採用モデルは変更なし。次回は増分監査を優先し、引き継ぎの実利用で問題が見つかれば限定改善する。


## Archive 差分監査 A05 — 2026-12-06 JST

- 現行研究HEAD `00c8a16152e5d7fa3465ddb388a5f140d5808007`、[GL-RIG-08K](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/00c8a16152e5d7fa3465ddb388a5f140d5808007/research/geometry_lab/GL_RIG_08K_QUAD_FLOW.md)。新規成果ZIPの42 entries全CRC合格、公開研究記録のSHA256一致。全42メンバーのSHA256を非公開差分目録へ保存。研究記録累計208 ID（従来207+1、歴史的全件再集計ではない）。今回の新規研究記録・ZIP欠落0。
- 08Kの依存07N/08Jを取得済み原本から照合。07NのZIP及び所定BLENDは08K入力manifestの期待SHA256と一致。08JのZIP及び必要NPZはA04目録のSHA256と一致し、選択コードが要求する5配列の存在と読込を確認。ただし08K側に当該NPZの期待SHA256記載なし。当時の08K実行時入力との厳密同一性までは保証しない。Blender起動や実験の独立再実行は未実施。
- [研究知識逆引き索引](KNOWLEDGE_INDEX.md) の既存R08項目へ知見を統合。局所2quadの辺回転は200案中1案のみ条件通過。保存5姿勢のraw頂点は不変でもnativeの接続依存補正により頂点移動が発生し、一部指標悪化・外観改善なし。異なる辺の指標改善を実際の頂点変形改善と混同しない。候補未採用、07N維持、実行環境変更なしとの現行記録。
- 非公開共通検索目録を差分更新し、209検索ラベル・216取得経路。08K→07N/08Jの依存関係を記録。旧目録・原本は変更しない。未回収原本への新証拠なし。同一探索・検証の反復や新規管理機能の追加は行わず、次回も新規成果または明確な不足を対象とする。現行研究枝・実行環境枝・採用モデルには変更なし。


## Archive 差分監査 A06 — 2026-12-06 JST

- 現行研究HEAD `7ab28d8e7e12823fab5e588801d07d1ec059f08e`、[GL-RIG-08L](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/7ab28d8e7e12823fab5e588801d07d1ec059f08e/research/geometry_lab/GL_RIG_08L_SURFACE_TRANSFER.md)。成果ZIP 58 entries、全CRC合格、公開記録SHA256一致、全58メンバーのSHA256を非公開A06差分目録に記録。研究記録累計209 ID（従来208+1、歴史的全件再集計ではない）。今回の新規研究記録・ZIP欠落0。
- 入力manifestの07N ZIP・BLEND、および08J private NPZの期待SHA256を取得済み原本と照合し全一致。A05で保留した08K実行時の08J入力digest欠落は遡及的に解消したとは扱わない。08Lについては入力同一性を確認。独立再実行なし。
- 08Lの研究記録では固定接続での表面上再配置と重心座標属性転写を比較、60評価。rest guard通過でも外観改善なし、4超影響数1744→1764、候補不採用、07N維持。元三角面への投影はSubD面保存や全面表面距離の証明ではない。既存R08知識項目を更新し、新規知識IDを増やさない。実行環境変更なしとの記録。
- 非公開共通検索目録を210検索ラベル・217取得経路に更新。08Lの依存2件を登録し、A05目録のdigestを親参照として保持。既存原本・過去目録・現行研究枝・実行環境枝・採用モデルを変更していない。新規研究差分の監査に限定し、未回収原本については新証拠がないため再探索しない。


## Archive 差分監査 A07 — 2026-12-06 JST

- 現行研究HEAD `afdb313d002f107c5efd5b3cd7fd7b768f968894`、[GL-RIG-08M](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/afdb313d002f107c5efd5b3cd7fd7b768f968894/research/geometry_lab/GL_RIG_08M_WEIGHT_SUPPORT_LOOPS.md)。成果ZIP 96 entries、全CRC合格、公開記録SHA256一致、全96メンバーのSHA256を非公開A07差分目録に記録。結果JSON 5種各20行、計100評価分の記録を確認。独立再実行なし。研究記録累計210 ID（従来209+1、歴史的全件再集計ではない）。今回の新規研究記録・ZIP欠落0。
- 07N基準BLEND、08Jのprivate_inputs.npzとweight_delta.npzを既存原本から取得可能で、ZIPおよび3メンバーのSHA256がA04/A06目録に一致。08Jの必要配列キーとgroup名の一致も確認した。ただし08M固有の期待入力digest記録が見当たらないため、08M当時の入力との厳密同一性までは保証しない。
- 08Mではウェイト用支持ループとして160頂点・160四角面を追加。既存頂点とshape keyの座標を維持してもnative補正応答が変化し、既存頂点だけを最適化する08Jを上回らず候補不採用。07N維持。肩の小幅探索を停止し、実質的に異なる設計または明確な必要性が生じた場合のみ再開する判断を既存R08知識項目へ反映。実行環境変更なしとの現行記録。公開側には人体資産を保存していない。
- 非公開共通検索目録を211検索ラベル・218取得経路に更新。A06の目録digestを親参照にし、08Mから07N/08Jの入力依存を登録。現行研究枝、実行環境枝、既存原本、過去目録、採用モデルを変更せず、新規差分監査のみ実施。


## Archive 差分監査 A08 — 2026-12-06 JST

- 現行研究HEAD `e20c800f16f5006936aaec0023e6a3d58a8fb3e9`、[GL-RIG-08N](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/e20c800f16f5006936aaec0023e6a3d58a8fb3e9/research/geometry_lab/GL_RIG_08N_WHOLE_BODY_SCREEN.md)。成果ZIP 41 entries、全CRC合格、公開記録SHA256一致、全41メンバーのSHA256を非公開A08差分目録に記録。metrics.jsonの26評価行を確認。研究記録累計211 ID（従来210+1、歴史的全件再集計ではない）。今回の新規研究記録・ZIP欠落0。
- 07N基準ZIPはA07目録のSHA256と一致、所定BLENDは08N同梱の期待SHA256と一致。入力資産取得可能。独立Blender実行・人体精度検証は実施していない。
- 08Nの限定全身screenは肩の小幅探索から下肢優先への判断。raw股関節90度・膝105度の最小辺比は各 .17778/.17422、nativeは .44032/.40666。領域分類・閾値・姿勢は診断用。解剖学的な品質順位ではない。候補採用なし、07N維持。07O–Q膝研究、08J辺分解を次の研究で再利用する判断を既存R04索引へ反映。実行環境変更なしとの記録。
- 非公開共通検索目録を212検索ラベル・219取得経路に更新。A07目録の保存済みdigestと一致することを確認して親参照とし、08N→07N依存を追加。既存原本・旧目録・現行研究枝・実行環境枝・採用モデルは変更なし。過去の未復旧項目は新証拠なしのため保留。増分監査のみ実施。


## Archive 差分監査 A09 — 2026-12-06 JST

- 現行研究HEAD `87e09f53f0b43e113bdd3a8d70b9cfc39c4bbd38`、[GL-RIG-08O](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/87e09f53f0b43e113bdd3a8d70b9cfc39c4bbd38/research/geometry_lab/GL_RIG_08O_KNEE_GRADIENT.md)。成果ZIP 31 entries、全CRC合格、公開記録SHA256一致、全31メンバーのSHA256を非公開A09差分目録に記録。original/optimized metrics各18行、計36評価の記録を確認。研究記録累計212 ID（従来211+1、歴史的全件再集計ではない）。今回の新規研究記録・ZIP欠落0。
- 07N基準ZIPはA08目録のSHA256と一致、所定BLENDは08O同梱input.sha256の期待値と一致。独立Blender実行・人体精度検証なし。
- 08Oは07O–Qの形状/支点/膝蓋骨試験を反復せず、08JのLBS辺分解・最適化実装と08N評価を再利用したとの現行記録。105度raw最小辺比 .17422→.2773。一方120度では重度圧縮辺102→117、低面積三角形147→155、BVH候補92→100。視覚改善小、不採用、07N維持。深い屈曲の面積・衝突候補保護を既存R04へ反映。実行環境変更なしとの記録。
- 非公開共通検索目録を213検索ラベル・220取得経路に更新。A08目録のdigest照合後に親参照とし、08O→07N依存を追加。旧原本・旧目録・現行研究枝・実行環境枝・採用モデルを変更していない。未復旧原本は新証拠なしのため保留。増分監査のみ実施。


## Archive 差分監査 A10 — 2026-12-06 JST

- 現行研究HEAD `dfa351ec3f90e927c6c18aa09e0a9e76d2c9fe13`、[GL-RIG-08P](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/dfa351ec3f90e927c6c18aa09e0a9e76d2c9fe13/research/geometry_lab/GL_RIG_08P_HIP_BALANCED.md)。成果ZIP 49 entries、全CRC合格、公開記録SHA256一致、全49メンバーのSHA256を非公開A10差分目録に記録。original/compression/balanced metrics各18行、計54評価の記録を確認。研究記録累計213 ID（従来212+1、歴史的全件再集計ではない）。今回の新規研究記録・ZIP欠落0。
- 07N基準ZIPはA09目録のSHA256と一致、所定BLENDは08P同梱input.sha256の期待値と一致。A09目録とLibrary取得版のバイト一致、A09検索目録とLibrary取得版のバイト一致も確認。Blender独立再実行なし。
- 08Pは08J/08Oの実装を再利用し、同一支持領域で圧縮のみと伸長・投影面積を追加した目的関数を比較。raw hip90の最大辺比2.6505→2.0404、低面積面55→35でもBVH候補46→58。native hip105では22→5。深いraw圧縮・重複と外観の問題が残り両案不採用、07N維持。投影面積線形化を衝突防止の証明とせず、統計のみの目的関数掃引を繰り返さない知見をR04へ反映。実行環境変更なしとの記録。
- 非公開共通検索目録を214検索ラベル・221取得経路に更新。A09のdigestを親参照とし、08P→07N依存を追加。既存原本・旧目録・現行研究枝・実行環境枝・採用モデルは変更なし。未復旧原本は新証拠なしのため保留。増分監査のみ実施。


## Archive 差分監査 A11 — 2026-12-06 JST

- A10（08P）は別の監査で完了済みのため再処理せず、現行HEAD `9711b383fc0fcef943b215b478346449d591a8d6` の08Q–08Uを一括照合。5成果ZIP全108 entries、全CRC合格、公開記録の5 SHA256一致。各メンバーのSHA256を非公開A11 batch目録へ記録。保存済み数値行はQ36/R70/S100/T20/U30、計256（Tのsource評価は別行として数えず、Uのauto/manualは同一姿勢行）。研究記録累計218 ID（従来213+5、歴史的全件再集計なし）。新規研究記録・ZIP欠落0。
- 07N基準ZIPは既存目録と一致、BLENDは5成果のinput.sha256と一致。Q→Rの3 hip delta、R→Sの6 right delta、Q→R/R→Sのrest配列は完全一致（配列比較）。Uのdependencies.sha256にあるTのFBX/source、Sのmetricsは3/3一致。TのFBXも公開記録の期待値と一致。S→Tの必要14メンバーは存在確認済みだがT固有の期待digestは未確認。過去実行時の厳密同一性は保証しない。独立Blender再実行なし。
- 08Q–Sの逆LBS・補正キーの独立加算・両側12キー・4影響制限、08Tの限定Blender FBX往復、08Uの較正軸に対する係数抽出を既存R04/V01へ統合。07N維持、人体精度・Unity実機・VRChatの採用確認なし。現行研究と実行環境枝を変更していない。
- 非公開共通検索目録219検索ラベル・226取得経路。A10のLibrary取得版とローカル保存版の同一性・親digestを確認した上でA11差分を追加。原本・旧目録は変更しない。

### 横断観察（初回差分、読み取り専用）
- CBDK-A: [PR #247](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/247) merged、dev `3a1bc832dd32f4c5e333f6158a216d7f9ad11a11` に対するworkflow成功8件（7系統＋archive cache prime）。既存GLBをQuick/Blenderで対照する限定作業。個々の必須ステップ・数値artifactの独立監査は今回行わない。STATEの節目は#244までで、#246/#247の新しい統合・CI結果の反映未確認。受入済みと断定せず、A所有の更新に委ねる。
- CBDK-B/C/D: [#125](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/issues/125) revision35 paused/R31のまま。新規正式割当なし。旧PRの存在を進行中作業と誤認しない。追加CIや再開を要求しない。
- DIL: [PR #115](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/115) head `4e76906257d1fb7ad91611e44835476ec302b622` は前回から変化なし。DIL-14までの研究索引とPR本文の01–12表示の鮮度差は継続。研究成果欠落とは断定せず、再調査・担当文書の上書きなし。永続化の実用監査とDILの限定研究を分離する。
- 横断観察は現行HEAD・正式割当・永続記録の増分を対象とし、権限/採用/CIの省略/開発再開を付与しない。新規変化がなければ終了。担当者所有のSTATE/HANDOFF/PRは無断変更しない。


## Archive 差分監査 A12 — 2026-12-06 JST

- 現行HEAD `7ebef4b4fe4e04cb83318e8dde3124321f98523d` の08V–08Yの新規4成果ZIPを一括照合。全202 entries CRC合格、公開研究記録SHA256 4/4一致、全メンバーのSHA256を非公開A12目録に記録。V/W/X/Yの新規評価行12/12/14/28、計66件の記録を確認（08Nから再利用した基準行は加算しない）。研究記録累計222 ID（218+4、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N基準BLENDの期待SHA256は4/4一致。08N既存ZIPは過去の目録と一致、metrics 26行存在。V/W/X/Yのrest.npzは全てバイト一致、V/Wのbones.jsonも一致。Yの保存deltaは(W delta+X delta)×保存gainと配列完全一致。全再利用入力の当時の期待digestまでは未記録のため、独立再実行の証明ではない。08X比較集計は単発コマンドで独立スクリプト未保存との現行記録。
- ユーザーによる人体造形・ウェイト優先への切替と、上肢の丸め・方向性量感・胸背面・形状とウェイトの統合比較をS04/R03に反映。限定条件では外観・腋窩の折れが解消せず、07N維持、全候補未採用。既存知識20項目を維持。エンジン連携は保留、実行環境変更なしとの研究記録。
- 非公開共通検索目録223検索ラベル・230取得経路。A11目録の保存済みdigest一致を確認し親参照にした。A12差分目録と検索目録を非公開Libraryへ保存。既存原本、現行研究枝、実行環境枝、採用モデルは変更しない。

### 横断観察（A11からの差分）
- CBDK-A: [#248](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/pull/248) の統合HEAD `b478d2e2494b49d003bddd57637b0891ccbbc492`。当該HEADのworkflow成功8件（7系統＋cache prime）。STATEとPROJECT_HANDOFFに#246–247の限定受入および検証dev `3a1bc832dd32` の記載を確認し、A11の鮮度注意を解消扱い。正式版v0.17.0、R32なし。個々のCI stepや数値artifactの独立監査なし。
- B/C/D: #125 revision35 paused/R31変化なし。追加割当・CI要求なし。
- DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の表示に変化なし。既存索引は14まで、PR入口は01–12のまま。注意事項継続、新規成果の喪失とは断定しない。担当文書の変更・再試験なし。
- 全チームで新規の指示・CI実行・正式採用変更を行わず、既存記録の差分観察に限定した。


## Archive 差分監査 A13 — 2026-12-06 JST

- 現行HEAD `8384aaf1b47b8d0dcb99e7a4de0868a0ef3e6023`。新規 [08Z](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ee7f3cab77edd4cd9b7140d92486d072d660873a/research/geometry_lab/GL_RIG_08Z_SHOULDER_LANDMARKS.md)・[09A](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8384aaf1b47b8d0dcb99e7a4de0868a0ef3e6023/research/geometry_lab/GL_RIG_09A_SHOULDER_CHAIN.md) の2成果ZIP、全78 entries CRC合格、公開研究記録SHA256 2/2一致。全メンバーのSHA256を非公開A13目録へ記録。評価記録32+48=80行を確認。研究記録累計224 ID（222+2、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N基準BLENDの期待SHA256は2/2一致、08YのZIPはA12検索目録と一致、08Zのrest.npzは08Yとバイト一致。評価ヘルパーの再利用は研究記録による。全依存の期待digest確認・Blender独立再実行はしていない。
- 08Zの断面ランドマーク試行と09Aの肩甲帯階層・混合回転係数監査を既存S04/R03へ反映。上腕の世界方向を固定しない比較では骨運動とskin変形の効果を分離できない。候補未採用、07N維持。既存知識20項目維持。人体精度・Unity/VRChat未検証。
- 非公開目録225検索ラベル・232取得経路。A12のLibrary取得版とローカル版のバイト一致、親digest一致を確認しA13を追加。既存原本、現行研究枝、実行環境枝、採用モデルは変更しない。

### 横断観察（A12からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。前回確認の受入記録とCIは再検証しない。
- B/C/D: #125 revision35 paused/R31 変更なし。正式割当の追加なし。
- DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` 変更なし。PR表示01–12と索引01–14の鮮度差は継続。新規成果欠落とは断定しない。
- 新規指示・CI実行・正式採用変更なし。変化のない対象への反復検証は行わない。


## Archive 差分監査 A14 — 2026-12-06 JST

- 現行HEAD `39d6d5c669d4302fd8b8423f705ee056aa83e91e` の新規 [09B](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/39d6d5c669d4302fd8b8423f705ee056aa83e91e/research/geometry_lab/GL_RIG_09B_SHOULDER_PIVOT_COUPLING.md) 成果ZIP、全19 entries CRC合格、公開研究記録SHA256一致。全メンバーのSHA256を非公開A14目録に記録。48評価行・条件の一意性、記録上の最大上腕orientation error 0を確認。研究記録累計225 ID（224+1、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N基準ZIPは既存目録と一致、BLENDは09B同梱期待SHA256と一致。09A・08Zの既存ZIPも目録digest一致。評価/レンダーヘルパーの再利用は現行研究記録によるが実行時の厳密な同一性は未確認。独立Blender再実行なし。
- 09Bは上腕方向を保持して肩甲帯と支点を連動する比較。下げ85度で改善した指標がある一方、前方60度の悪化・鎖骨端との隙間・外観の問題が残り未採用。既存R03へ比較条件と次の連動制約を反映。07N維持、人体精度・Unity/VRChat未検証。
- 非公開検索目録226検索ラベル・233取得経路。A13のLibrary取得版とローカル版のバイト一致、親digest一致を確認しA14を追加。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A13からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示に変化なし。前回までの観察結果を維持し、既存CI・研究の反復検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A15 — 2026-12-06 JST

- 現行HEAD `4562c8994552efd1857dce7752edb7302ca82555` の新規 [09C](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4562c8994552efd1857dce7752edb7302ca82555/research/geometry_lab/GL_RIG_09C_CONNECTED_SHOULDER.md) 成果ZIP、全19 entries CRC合格、公開研究記録SHA256一致。全メンバーSHA256を非公開A15目録に記録。60評価行と条件の一意性、記録上の最大orientation error・鎖骨端gap・鎖骨head shift各0、長さ誤差7.8011e-8を確認。研究記録累計226 ID（225+1、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N基準ZIPは既存目録と一致、BLENDは09C同梱期待SHA256と一致。09B既存ZIPはA14目録digestと一致、同梱renderer helperは09Cとバイト一致。評価コード再利用は現行記録による。独立Blender再実行なし。
- 09Cは連結と上腕方向保持を満たしたが下げ85度raw最小辺比悪化・低面積面増加・外観問題残存により不採用。既存R03に連結成立と変形品質の区別、09B改善の非一般化、08K/08Mを再利用して同一探索を避ける方針を記録。07N維持、人体精度・Unity/VRChat未検証。
- 非公開検索目録227検索ラベル・234取得経路。A14のLibrary取得版とローカル版のバイト一致、親digest一致を確認してA15を追加。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A14からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A16 — 2026-12-06 JST

- 現行HEAD `9b9a3a006062e432d6329757e734e174dc8fac13` の新規 [09D](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/9b9a3a006062e432d6329757e734e174dc8fac13/research/geometry_lab/GL_RIG_09D_AXILLARY_PATCH.md) 成果ZIP、全26 entries CRC合格、公開研究記録SHA256一致。全メンバーSHA256を非公開A16目録に記録。既存14姿勢の28 mesh configurationsのmetrics/BVH記録を照合、条件の一意性・対応を確認。新規skin評価0、独立再実行なし。研究記録累計227 ID（226+1、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09C/08Zの3依存ZIPは既存目録digestと一致、09D同梱の期待メンバーSHA256 3/3一致。09C renderer helperもバイト一致。A15目録・検索目録のLibrary取得版とローカル版のバイト一致、親digest一致を確認。
- 09Dは軸方向圧縮の局在診断と既存14姿勢の固定境界ARAP実験。局所指標改善と広域接触悪化を区別し、外観の折れ残存により不採用。既存R03に追加し、局所緩和の反復を避ける判断を記録。07N維持、人体精度・Unity/VRChat未検証。
- 非公開検索目録228検索ラベル・235取得経路。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A15からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A17 — 2026-12-06 JST

- 現行HEAD `e82f4ab1b0ec3f87259c31029786b0cc8dce95d4` の新規 [09E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/e82f4ab1b0ec3f87259c31029786b0cc8dce95d4/research/geometry_lab/GL_RIG_09E_CONTACT_CLEARANCE.md) 成果ZIP、全31 entries CRC合格、公開研究記録SHA256一致。全メンバーSHA256を非公開A17目録に記録。既存20姿勢の40構成のmetrics/BVH記録、20 ray行の対応・一意性を確認。記録上の全身BVH候補集計1042→756を照合。新規skin評価0、独立再実行なし。研究記録累計228 ID（227+1、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09C/08Zの3依存ZIPは既存目録digestと一致、09E同梱の期待メンバーSHA256 3/3一致。09Dのrenderer helperもバイト一致（実行証跡ではない）。A16目録・検索目録のLibrary取得版とローカル版のバイト一致、親digest一致を確認。
- 09Eは全身BVH候補を上腕・前腕・手などに分類し、局所腋窩変形と遠位接触を区別。限定横方向clearance試行で上腕接触候補が減少したが、前腕候補増加・肩の最小辺比不変・外観の折れ残存により未採用。既存R03に反映。07N維持、人体精度・Unity/VRChat未検証。
- 非公開検索目録229検索ラベル・236取得経路。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A16からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A18 — 2026-12-06 JST

- 現行HEAD `797e2d36900f4365b4be03b4b42c4d6dfaa90f57` の新規 [09F](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/797e2d36900f4365b4be03b4b42c4d6dfaa90f57/research/geometry_lab/GL_RIG_09F_BILATERAL_STANCE.md) 成果ZIP、全9 entries CRC合格、公開研究記録SHA256一致。全メンバーSHA256を非公開A18目録に記録。24評価行と条件の一意性を確認。研究記録累計229 ID（228+1、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/08Zの2依存ZIPは既存目録digestと一致、09F同梱の期待メンバーSHA256 2/2一致。09CのZIPも既存目録digestと一致。評価ヘルパーの再利用は研究記録によるが実行時の厳密な同一性は未確認。独立Blender再実行なし。A17目録・検索目録のLibrary取得版とローカル版のバイト一致、親digest一致を確認。
- 09Fの両側姿勢比較ではraw下げ75度BVH候補0でも重度圧縮50辺が残る。85→90度では候補数1004→564と減少する一方、最小辺比悪化、低面積面18→50。比較姿勢と解剖学的な自然立位・可動域を区別する知見を既存R03に反映。07N維持、人体精度・Unity/VRChat未検証。
- 非公開検索目録230検索ラベル・237取得経路。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A17からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A19 — 2026-12-06 JST

- 現行研究HEAD `2735715e9139b8c3c5a4f3170cd0e4d0645e6124`。09G–09Jの新規成果ZIP4件（35/19/23/31 entries）、計108メンバーのCRC合格、公開研究記録のSHA256・サイズ4/4一致。新規skin評価記録24+6+6+27=63行。09Gの再利用基準24行は重複加算しない。独立Blender再実行なし。研究記録累計233 ID（229+4、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/08Z/09F既存ZIPは目録digestに一致。新規4件のsource/input・dependencies期待メンバーdigest計13/13一致（07Nの4照合はうち3件が独立試作に対する基準原本の保全確認であり、形状入力としての利用を意味しない）。09H→09Iの接続・ウェイト配列完全一致、09I→09Jの接続・rest・original weight配列完全一致。09Iの6保存姿勢と09J originalの対応座標配列の最大成分差0。実行時証明ではない。
- [09G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/7bc0e13b784689b1ea006b26a2ba0162f685a2e6/research/geometry_lab/GL_RIG_09G_AXILLARY_FOLDS.md) の固定接続warp停止、[09H](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/d8a8c30ca8b8e9bdb9044cd94eaceb8fb43c86a7/research/geometry_lab/GL_RIG_09H_INDEPENDENT_SHOULDER.md) 独立肩shell、[09I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/90cec736ae6f78b1858e42147a46805f6183a971/research/geometry_lab/GL_RIG_09I_ROUNDED_OPENING.md) 開口丸め、[09J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/2735715e9139b8c3c5a4f3170cd0e4d0645e6124/research/geometry_lab/GL_RIG_09J_DIRECTIONAL_WEIGHTS.md) 方向別weightの知見を既存S04/R08へ反映。独立試作ROIと全身ROIの数値を直接比較しない。採用07N維持、09Iは独立比較基準のみ。人体精度・Unity/VRChat未検証。
- A18のLibrary取得目録digestを検索目録の親参照と照合し、A19非公開目録・検索目録を追加保存。234検索ラベル・241取得経路。今回の4ZIP内にある編集可能な試作BLEND4件を個別digest付きで登録した。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A18からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A20 — 2026-12-06 JST

- 現行研究HEAD `e13c0e1ccac192888c2000d5899a0843b63304f7`。新規 [09K](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/e0ffb0234193b391cffe609656e574635fa0a1a8/research/geometry_lab/GL_RIG_09K_A_POSE_REBIND.md)・[09L](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/e13c0e1ccac192888c2000d5899a0843b63304f7/research/geometry_lab/GL_RIG_09L_REFERENCE_DIRECT_A.md) の2成果ZIP（27/36 entries）、全63メンバーCRC合格、公開記録SHA256・サイズ2/2一致。新規評価記録22+11=33行、姿勢条件11組の対応確認。独立Blender再実行なし。研究記録累計235 ID（233+2、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09I/09J既存ZIPは目録digest一致、09K/09L同梱の期待入力メンバーdigest9/9一致（07Nの2照合は原本保全のみ、独立試作への形状入力ではない）。09Iと09K/09Lの面接続・weight配列完全一致、09Kの基準rest配列も09Iと一致。09KのA35両bind保存姿勢の最大座標成分差2.3842e-7。09L/09Kの11姿勢ラベル対応確認。実行時証明ではない。
- 09Kの共通基準と各bind基準の分母差、非剛体blendの再bind限界、09Lの直接A-pose構築と文献・実測参照の区別を既存S04/R08へ反映。09Lの参照先は研究記録として保存したが本監査では独立閲覧していない。参考mesh未取得・定量fitなし。次は許諾確認済み参考meshの比較を優先し、根拠のないheuristic反復を避ける。採用07N維持、09Iは独立比較基準のみ。人体精度・Unity/VRChat未検証。
- A19のLibrary取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A20の非公開目録・検索目録を追加保存。236検索ラベル・243取得経路。新規の編集可能な試作BLEND2件も個別digest付きで登録した。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A19からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A21 — 2026-12-06 JST

- 現行研究HEAD `4576b1324db85dd74e67a550d9847baa6484b0ec`。新規 [09M](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/dd576aeeeb69bad83a561066820aa4567f731aab/research/geometry_lab/GL_RIG_09M_REFERENCE_SECTIONS.md)・[09N](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4ed14ba978b8a98a6a7d253c32767be2527811c9/research/geometry_lab/GL_RIG_09N_REFERENCE_TOPOLOGY.md)・[09O](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4576b1324db85dd74e67a550d9847baa6484b0ec/research/geometry_lab/GL_RIG_09O_REFERENCE_DERIVED_SHOULDER.md) の3成果ZIP（34/15/33 entries）、全82メンバーCRC合格、公開記録SHA256・サイズ3/3一致。新規skin評価記録11+0+24=35行。09Nは形状比較でありskin評価0。独立Blender再実行なし。研究記録累計238 ID（235+3、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09I/09L既存ZIPは目録digest一致、新規3件の期待入力メンバーdigest9/9一致（07Nの3照合は原本保全のみ）。09L→09M面接続/weight、09N→09O参照面接続と派生面接続、09O参照2種のweight、09N→09O試作crop面接続は完全一致。09N保存符号化cropと復号配列の面接続・座標整数表現（1e-4精度）一致。実行時証明ではない。
- 外部参考資料の由来確認: [MakeHuman固定commitのLICENSE.md](https://github.com/makehumancommunity/makehuman/blob/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/LICENSE.md) blob `5d1a49d31ebdaa46b06c52eae2c005c678a63ffa` と同commitのbase.obj blob `d26635e9326e3cca30778fd7b9c00062b03cce09`（取得テキスト1,749,303文字）をconnectorで再取得。bundled base meshのCC0 1.0及びOBJ headerのCC0表記を確認。コードAGPL・第三者資産の個別条件と区別する。フルOBJをローカル保存せず、元OBJからのcrop/section独立再抽出は未実施。公開枝に人体資産を追加しない。
- 09Mのfit用断面を独立検証と扱わず、09Nの異なるcrop/姿勢/密度を直接品質順位にせず、09Oは実参考から派生したtopologyと明記する知見を既存S04/R08へ反映。元MakeHuman rig/weightの検証ではなく、全身接続・shape key移植・人体精度・Unity/VRChat未検証。採用07N維持。
- A20のLibrary取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A21の非公開目録・検索目録を追加保存。239検索ラベル・246取得経路。新規編集可能なBLEND3件のメンバーdigestを登録。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A20からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A22 — 2026-12-06 JST

- 現行研究HEAD `194c48727333d08e569b0cee384391787b189a0a`。新規 [09P](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4471c9c5b5ea74e9433aa7da53222bb0328aa889/research/geometry_lab/GL_RIG_09P_REFERENCE_WEIGHTS.md)・[09Q](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/06dd6d9aafb2a9ed14ae92dd3984de4d3770d0e1/research/geometry_lab/GL_RIG_09Q_INDIVIDUAL_REFERENCE_RIG.md)・[09R](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/194c48727333d08e569b0cee384391787b189a0a/research/geometry_lab/GL_RIG_09R_BOUNDARY_CORRESPONDENCE.md) の3成果ZIP（33/36/15 entries）、全84メンバーCRC合格、公開記録SHA256・サイズ3/3一致。保存済み姿勢評価24+22+4=50条件確認（09Rは元モデル4姿勢、候補skin評価なし）。研究記録累計241 ID（238+3、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/08Z/09F/09N/09O既存ZIPは目録digest一致。新規3件の期待入力メンバーdigest16/16一致。09N→09P→09Qの参照面接続、09P→09Qのrest座標、09N→09Rの参照面接続は完全一致。09O→09Pの対応8姿勢最大座標成分差2.3842e-7、09P→09Qの対応8姿勢2.2352e-6（改訂guard1e-5以内、初期2e-6を超える）。09Q保存配列の寄与group数14（09P記録13を訂正）、影響数>4の152頂点とhistogram一致、top4最大4影響確認。独立実行の証明ではない。
- MakeHuman固定commit `a8bc2d54ff0ac92e78ff71431b1023eda42bf482` のdefault.mhskel、default_weights.mhw、tpose.bvh、benchmark.bvhを再取得、各公開記録blob4/4一致。rig/weightメタデータCC0、BVH両方Frames:1確認。A21のライセンス確認を継承。外部ソース全文のローカル保存・元MakeHumanアプリの独立実行・モーション連続性の検証なし。09Qではsource roll plane/root未再現、比較guard変更記録あり。
- 09Rの境界対応は50対130・24対40頂点を確認。直接fitの法線反転・面積悪化、BVH候補ゼロでも不採用という判断を既存S04へ、09P/Qのgroup訂正・参照weightの集約と個別復元・影響数制限・単一公式姿勢の限界をR08へ反映。新規候補の統合・既存shape key移植・人体精度・Unity/VRChat未検証。採用07N維持。
- A21 Library取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A22非公開目録・検索目録を追加保存。242検索ラベル・249取得経路。新規編集可能なBLEND3件を個別digest付きで登録。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A21からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A23 — 2026-12-06 JST

- 現行研究HEAD `ca1f3dd6d1e6d62f5fec8700cc11bb427041f722` の新規 [09S](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ca1f3dd6d1e6d62f5fec8700cc11bb427041f722/research/geometry_lab/GL_RIG_09S_STATIC_SEAM.md) 成果ZIP、全16メンバーCRC合格、公開記録SHA256・サイズ一致。全メンバーSHA256を非公開A23目録に記録。静的3候補の記録確認、新規skin評価0。研究記録累計242 ID（241+1、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09N/09Rの既存ZIPは目録digest一致、同梱期待入力メンバーdigest5/5一致。3候補の保存配列から、参照271頂点/234quadの座標と面接続、残存元モデル面接続、元A50姿勢の正規化座標の完全一致を独立照合。全辺の面入射数2、向き整合、Euler2を再計算し3/3一致。Blender独立再実行、BVH・vertex link・dihedralの独立再計算なし。
- 09Sは異なる頂点数の境界をDP三角zipperで閉じる静的試作。接続成立にもかかわらず継ぎ目の急な法線変化・三角形品質の悪化により不採用。幅広1段zipperを繰り返さず、中間ringを持つquad主体遷移と接線・dihedral評価を検討する知見を既存S04に追加。採用07N維持、weight/shape key移植・人体精度・Unity/VRChat未検証。
- A22 Library取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A23非公開目録・検索目録を追加保存。243検索ラベル・250取得経路。編集可能な比較BLEND1件（3候補）を個別digest付きで登録。初回目録uploadはファイル未生成で失敗、生成・検査後に再試行して成功。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A22からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A24 — 2026-12-06 JST

- 現行研究HEAD `9dc8a5d85d7225bd5e1f3b83991400852a7ceab8`。新規 [09T](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/f63281647dd873ca6030ed8373f5cf24f80663e6/research/geometry_lab/GL_RIG_09T_CONTINUOUS_UPPERBODY.md)・[09U](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4560927a449d7e2c098091c144b9f11144c725bf/research/geometry_lab/GL_RIG_09U_CHEST_CONTROLS.md)・[09V](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/9dc8a5d85d7225bd5e1f3b83991400852a7ceab8/research/geometry_lab/GL_RIG_09V_CONTINUOUS_FOREARM.md) の3成果ZIP（26/25/23 entries）、全74メンバーCRC合格、公開記録SHA256・サイズ3/3一致。形状キー評価・readback記録6+8+6=20構成確認、新規skin評価0。研究記録累計245 ID（242+3、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09N/09R既存ZIPは目録digest一致、新規3件の期待入力メンバーdigest10/10一致（07Nの3照合は原本保全）。09T→09Uのrest・面接続・旧4変位配列・旧4キー合成座標完全一致。09U→09Vは旧1776頂点/1706面と7変位配列完全一致、旧7キー合成座標は112成分に非ゼロ差、最大1.1102230246251565e-16。初回の厳密一致assertはこの差を検出したため、差の大きさを別途測定し、完全一致でない数値的一致として記録。配列から辺入射・面向き・Euler -2・4境界loopを再計算、09Uの新3キーと09Vの新2キーの開境界変位0を独立確認。Blender/BVH/vertex linkの独立再実行・元OBJ抽出の独立再現なし。
- 09Tの広域連続設計、09Uの独立胸部形状キー、09Vの前腕連続延長と新2キーを既存S04へ反映。最大形状キー設定には旧胸部の局所歪みが残るため、静的例示を採用済み人体品質や安全な設定範囲と混同しない。ユーザーが指定した女性乳房形状・男性大胸筋形状の別個の研究目標を継承。旧採用07N維持。人体精度・rig/旧shape key移植・肘屈曲/回内・Unity/VRChat未検証。
- A23 Library取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A24非公開目録・検索目録を追加保存。246検索ラベル・253取得経路。新規編集可能なBLEND3件を個別メンバーdigest付きで登録。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A23からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A25 — 2026-12-06 JST

- 現行研究HEAD `8b2d7227b908a48603bff4252e9c0e30b323b01a`。新規 [09W](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/0b73895123d81ccce1c0e336f8e0e1236aaf6e86/research/geometry_lab/GL_RIG_09W_WRIST_PARTIAL_PALM.md)・[09X](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8b2d7227b908a48603bff4252e9c0e30b323b01a/research/geometry_lab/GL_RIG_09X_FULL_HANDS.md) の成果ZIP2件（24/28 entries）、全52メンバーCRC合格、公開記録SHA256・サイズ2/2一致。形状評価記録3+3=6構成、新規skin評価0。研究記録累計247 ID（245+2、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09T/09V既存ZIPは目録digest一致、期待入力21/21一致（外部source ZIPと4ファイルを含む）。09V→09W→09Xの旧頂点・面・9形状変位配列を独立照合し完全一致。3共通設定の旧頂点合成座標も完全一致。新規頂点の9変位0、辺入射・面向き・Eulerと境界loopを再計算し一致。2140→2576→5384頂点、2074→2482→5338四角面。09Xは意図した首/腰2境界のみ（各46頂点）、指・手首に開境界なし。独立Blender/BVH/vertex link再実行、元OBJからの抽出再実行なし。
- 外部参照の取得・永続化：runtime枝のsource-only workflowのrun `47662770100` は成功、head `13724e26856602f71004253e5fddce641e2da5e8`。artifact `15993242847` を独立再取得、785289 bytes、SHA256 `60037f48afa9ab725c9c0cdc7f28bbfe7798227109fd6bc77996e943225a912c` 一致。6メンバーCRC合格、SHA256SUMS 4/4、固定MakeHuman commit `a8bc2d54ff0ac92e78ff71431b1023eda42bf482` の4 Git blob IDを実バイトから再計算して一致、CC0表記確認。artifact期限2026-12-20 14:45:47 UTCのため、同じ原本ZIPを非公開管理下のLibraryへ追加保存し、再取得バイト完全一致確認。検索目録の外部参照欄に取得経路を登録。新たなworkflow起動・公開人体資産の追加なし。
- 既存S04に手首/掌から両手への連続延長・9形状キー継承・source取得障害の解消と保存を反映。09W初回guardの全旧境界条件から手首44頂点への修正を記録。指動作・weight移植・人体精度・Unity/VRChat未検証、採用07N維持。
- A24 Library取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A25非公開目録・検索目録追加保存、248検索ラベル・255研究資産取得経路（外部参照原本1経路は別欄）。新規編集可能BLEND2件を個別digest付きで登録。原本・現行研究枝・実行環境枝・採用モデルを本監査で変更していない。
 
### 横断観察（A24からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A26 — 2026-12-07 JST

- 現行研究HEAD `930a3b7945c2d71da2bc4fb3b570fb0960a34ef1`。新規 [09Y](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/0cc5c3d022d80c94ba72f5c8d595a0276ce266ff/research/geometry_lab/GL_RIG_09Y_CONTINUOUS_PELVIS.md)・[09Z](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/930a3b7945c2d71da2bc4fb3b570fb0960a34ef1/research/geometry_lab/GL_RIG_09Z_CONTINUOUS_LEGS.md) の成果ZIP2件（21/24 entries）、全45メンバーCRC合格、公開記録SHA256・サイズ2/2一致。静的形状評価記録6+6=12構成、新規skin評価0。研究記録累計249 ID（247+2、歴史的全件再集計なし）。今回の新規研究記録・ZIP欠落0。
- 07N/09X既存ZIPとA25で保存した外部参照原本ZIP・全6メンバーのdigest一致。期待入力10/10一致。09X→Y→Zの旧頂点・面接続・9→11形状変位配列・旧キー合成座標を独立照合し完全一致。09Yで旧3変位場の追加領域への延長784/778/784頂点（>1e-6）を確認、他6は0。09Zで追加領域の旧11変位0、新2変位の旧頂点0を確認。新形状キーの開境界変位0。辺入射・面向き・Euler・境界loopの再計算一致。5384→6216→9184頂点、5338→6170→9160四角面、開境界2→3→1、13形状キー。独立Blender/BVH/vertex link再実行・元OBJ抽出再実行なし。
- 既存S04へ連続腹部/骨盤・脚/足拡張と旧形状調整資産の継承を反映。09Zの影無効化比較は研究記録として保持（本監査ではレンダリング再実行なし）。頭頸部・胸部の別個の解剖設計・rig/weight/旧キー移植・人体精度・Unity/VRChat未完、採用07N維持。従来の胸部歪みは未解決。
- A25 Library取得目録・検索目録とローカル版のバイト一致、親digest一致確認。A26非公開目録・検索目録追加保存、250検索ラベル・257研究資産取得経路（外部原本は別欄）。新規編集可能BLEND2件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A25からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A27 — 2026-12-07 JST

- 現行研究HEAD `d9e51138e8f9a13bdddc82e2762dad1cd7d21d34`。前回A26保存済み09Y/09Zは重複監査せず、新規 [10A](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8d6fec5c41e1f2eb71aabdd532aea2726be0c324/research/geometry_lab/GL_RIG_10A_COMPLETE_BODY.md)・[10B](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/6c8baaf9f4697f74d77b5b05bd97a06f232e6e17/research/geometry_lab/GL_RIG_10B_ADULT_CHEST_REFERENCE.md) の成果ZIP2件（21/27 entries）、全48メンバーCRC合格、公開記録SHA256・サイズ2/2一致。静的形状評価記録3+13=16構成、新規skin評価0。[10C](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/d9e51138e8f9a13bdddc82e2762dad1cd7d21d34/research/geometry_lab/GL_RIG_10C_BODY_FORM_RESEARCH_SCOPE.md) は研究範囲・参照10変位場の調査記録のみ、新規候補・ZIPなしは仕様通り。研究記録累計252 ID（249+3、歴史的全件再集計なし）。今回の新規研究記録・期待ZIP欠落0。
- 07N/09Z既存ZIPとA25外部参照原本ZIP・6メンバーのdigest一致。新規2件の期待入力19/19一致（10Bの参照ターゲット10ファイル含む）。09Z→10Aの旧9184頂点/9160面・13変位配列・全13キー合成座標完全一致、追加領域への延長Chest_Ribcage 1402/Back_Volume 501頂点（>1e-6）、他11変位0。10A→10Bの全13380頂点13378面・旧13変位配列完全一致、新8変位配列の非ゼロ頂点数が記録と一致。両候補の全辺2面・面向き整合・Euler2を独立再計算。独立Blender/BVH/vertex link再実行、元OBJ抽出再実行なし。
- 外部参考資産の永続化：source-only workflow commit `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516`、run `47668003715` のartifact `15994694735` を再取得。803048 bytes、SHA256 `02127bfbb890090719620cfb40948ce6aa9637cda23e396474f68ad74ad245e6` 一致、全12メンバーCRC、SHA256SUMS 10/10、固定workflowのGit blob ID 10/10を実バイトから確認、10B記録のSHA256/blobと照合。期限2026-12-20 15:37:03 UTCのため同一ZIPを非公開管理下のLibraryへ保存・読み戻しバイト完全一致。検索目録の外部参照欄に登録。公開枝への人体資産追加・workflow起動なし。
- S04に10A全身ベース（参照由来、眼球/歯/舌/顔rigなし）、10Bの胸部別個設計と親基準/元基準の区別、10Cの臀部・腿・腹筋・臍・方向別形状調整方針を追加。10Bは局所制限でも歪み残存、未採用。10Cの10参照変位場の計算と解剖学資料は独立再検証せず記録のみ保存。既存採用07N・10A/10B候補保持、人体精度・rig・Unity/VRChat未検証。
- A26 Library取得目録・検索目録とローカル版のバイト一致、親digest確認。A27非公開目録・検索目録追加保存、253検索ラベル・260取得経路（10Cは記録のみの1経路、外部参考原本2経路は別欄）。編集可能BLEND2件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデル変更なし。

### 横断観察（A26からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A28 — 2026-12-07 JST

- 現行研究HEAD `fcf124a186c90cbfdb4ea1ab5d7d65b64f90253c`。新規 [10D](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8e9357d62df8cc5aaed4c365789e85a915184cfd/research/geometry_lab/GL_RIG_10D_REFERENCE_COMPOSITION_AUDIT.md)・[10E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/b38130811e31059534f6ca1480dbc4265dbf686e/research/geometry_lab/GL_RIG_10E_LOCAL_NAVEL_COMPOSITION.md) は公開source-space数値実験26/60条件の記録のみ。元10A・10Bの取得失敗とBlender不在を明記。新規モデルZIPなしは仕様通りだが、独立実行可能なJS保存は未確認（10Eは未保存と明記）。独立再計算なし。
- [10F](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/fcf124a186c90cbfdb4ea1ab5d7d65b64f90253c/research/geometry_lab/GL_RIG_10F_RECOVERED_CHEST_CORRECTION.md) の成果ZIPはLibrary一覧・実ファイル取得で存在確認、全6メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 5/5一致。10A/10Bの原本SHA256は10Fスクリプト期待値2/2一致。07N/09Zと外部参考原本2件のdigestも既存目録に一致（補助照合4件、10F実行依存とは区別）。研究記録累計255 ID（252+3、歴史的全件再集計なし）。今回の期待ZIP欠落0。
- 10Fは10A/10B由来の全13380頂点・13378面・21変位配列・source mappingを完全保持。保存補正2場について18条件の辺/面積比・警告数・負normal dot数を独立NumPy再計算、全指標一致（比の最大絶対差0）。seed/ROI 242/452・216/411、ROI外の変更0も独立確認。調和solver再実行・Blender/BVH/レンダリング/姿勢検証なし。S04にsource-spaceと元モデルの違い、局所合成の副作用、10Fの資産回復を反映。
- 取得障害の教訓：10D/Eの意味検索不一致は資産消失の証拠ではなかった。10Fはrecent Library一覧で正確なZIP名を確認し取得。次回は既存非公開検索目録を起点に、正確なファイル名の一覧照合→取得→SHA256照合を優先する。Blender実行環境の復旧は別条件。新しい管理機構を追加しない。
- A27 Library取得目録・検索目録とローカル版のバイト一致、親digest一致。A28非公開目録・検索目録を追加保存、256検索ラベル・263取得経路。10D/Eは記録のみの各1経路。原本・現行研究枝・実行環境枝・採用07Nに変更なし。人体精度・Unity/VRChat未検証。

### 横断観察（A27からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A29 — 2026-12-07 JST

- 現行研究HEAD `4f9054b6f7a6ce9032a0fee91924f14245805cc5`。新規 [10G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/cafc9b6fd39655d72136fc96acbcbfa01ecd3829/research/geometry_lab/GL_RIG_10G_NATIVE_CHEST_VALIDATION.md)・[10H](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4f9054b6f7a6ce9032a0fee91924f14245805cc5/research/geometry_lab/GL_RIG_10H_LOWER_BODY_DIRECTIONAL_FORMS.md) の成果ZIP2件（23/39 entries）、全62メンバーCRC合格、公開記録SHA256・サイズ2/2一致、内部SHA256SUMS 60/60一致。native形状評価記録13+17=30構成、新規skin評価0。研究記録累計257 ID（255+2、歴史的全件再集計なし）。期待ZIP欠落0。
- 10B/10F既存ZIPのdigest一致。10F candidate_arrays.npzのdigestが10G/10H入力記録に一致、10Hの新候補配列digestもnative記録に一致。10B/10G/10Hのrenderer helperバイト完全一致。10Hの旧28配列（13380頂点・13378面・source mapping・23変位場）完全保持、新9変位場追加。17数値設定の比・警告数を独立再計算し最大絶対差7.771561172376096e-16、9場の支持頂点数・軸別二乗比一致。30 native記録の警告数を独立NumPy計算と照合し全一致。native座標自体・BVH・render・BLEND readbackは独立再実行なし。
- 10Gの実行環境復旧を記録。既存固定Blender4.4.3 build802179c51ccc、公式tar.xz digest `8d3be07d2bc412b502c6bfe3cfe3e22195a4164076867da987ce148d73c27946`。継承環境下で--version exit -11、子環境からLD_*/MALLOC*/PYTHON*を除去して起動成功との研究記録。個別変数の原因特定なし。既存run47605261753のartifact15969165855をmetadata確認、363316706 bytes、artifact ZIP digest `4129fc742fc3d90af74d83b6402c23e75d6070f332c9e795d7fcd64db0fb7105`、期限2026-12-20 03:50:40 UTC、未失効。公式tarとartifact ZIPのdigestは別物。再ダウンロード・独立起動・新CIなし。runtime枝HEADは既存source-only transport `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` から変更なし。
- 10Gの補正形状は数値改善でも外観の平坦化や不均一な隆起、10Hの9場は静的警告0でも外観差が弱く、人体精度・筋ランドマーク・等量比較は未確立。既存S04へ制約・研究知見を反映。正式採用07N維持、rig/姿勢/Unity/VRChat未検証。
- A28 Library取得目録・検索目録とローカル版のバイト一致、親digest一致。A29非公開目録・検索目録追加保存、258検索ラベル・265取得経路。新規編集可能BLEND2件をメンバーdigest付きで登録。原本・現行研究枝・実行環境枝・採用モデルに本監査で変更なし。

### 横断観察（A28からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A30 — 2026-12-07 JST

- 現行研究HEAD `6e5285dd37907666859e24e6ec50ae2cf74a7fd0`。新規 [10I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/6e5285dd37907666859e24e6ec50ae2cf74a7fd0/research/geometry_lab/GL_RIG_10I_ABDOMINAL_FORMS.md) の成果ZIP1件、全29メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 28/28一致。native形状評価記録19構成、新規skin評価0。研究記録累計258 ID（257+1、歴史的全件再集計なし）。期待ZIP欠落0。
- 10H原本ZIP・candidate_arrays.npzのdigest一致、renderer helperのバイト完全一致。旧37配列（32変位場を含む）を全件比較し完全一致。13380頂点・13378quad、全辺2面を再計算確認。新9場の支持頂点数一致。19設定の辺/面積比・警告数を独立NumPy再計算し最大絶対差0、native記録の警告数とも一致。16/19警告なし。全19のBVH候補0は研究側記録であり、本監査の独立再実行ではない。
- MakeHuman固定commit `a8bc2d54ff0ac92e78ff71431b1023eda42bf482` のstomach-navel-in/out.targetをconnectorで再取得。記録blob2/2一致、各19非ゼロ行（計38）とbuild.py内の手入力行を完全照合。保存source mappingと記録正規化定数による2変位場の再計算も保存配列と完全一致（最大差0）。原本ファイルのローカル実バイトhashは未実施。10E調和補正は10Iには未適用で、検証済みと扱わない。
- S04へ腹部/臍の独立調整、初期midline不連続修正、手入力資料の検証、3/4対腹筋の排他的設定、臍陥凹/複合条件3件の警告残存と外観評価の限界を追記。既存採用07N維持。Blender/BVH/render/readbackの独立再実行、人体精度、rig、Unity/VRChat、連続slider検証なし。
- A29 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A30非公開目録・検索目録追加保存、259検索ラベル・266取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A29からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A31 — 2026-12-07 JST

- 現行研究HEAD `8b39416fb41d7ce57673660aeda8cd4a6d162764`。新規 [10J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8b39416fb41d7ce57673660aeda8cd4a6d162764/research/geometry_lab/GL_RIG_10J_BODY_COMPOSITION.md) の成果ZIP1件、全33メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 32/32一致。研究記録累計259 ID（258+1、歴史的全件再集計なし）、期待ZIP欠落0。native形状評価記録27設定、再読込4設定、新規skin評価0。
- 10I原本ZIP・candidate_arrays.npzのdigest一致、renderer helperのバイト完全一致。入力BLENDは存在・digest登録済みだが公開記録に期待入力hashがないため実行時入力の一致までは未証明。旧46配列（41変位場を含む）は全件完全一致、新規形状場なし。13380頂点・13378quad、全辺2面を再計算確認。27格子設定の辺長比・面積比・警告数・幾何学的体積比を独立NumPy再計算、最大絶対差0、全27警告0。保存コードの18係数式を公開式と31入力（27格子＋4再読込条件）で独立照合し完全一致。保存native記録の27設定・BVH候補0と18driver、再読込41キー/18driver/中立状態の記録を確認。BLEND実物のdriver・BVH・render・readback独立再実行なし。
- 既存S04へ3入力による18キー連動、非駆動23キーの保持と併用未検証、体積と生物学的質量の区別、上腕/肩・腹部の外観課題を反映。連続入力全域や範囲外書込・人体精度・rig・Unity/VRChat未検証。正式採用07N維持。
- A30 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A31非公開目録・検索目録追加保存、260検索ラベル・267取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A30からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A32 — 2026-12-07 JST

- 現行研究HEAD `46e55fc5de43c7b9ec4695b1c895c2b4d0a12226`。新規 [10K](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/46e55fc5de43c7b9ec4695b1c895c2b4d0a12226/research/geometry_lab/GL_RIG_10K_EQUAL_VOLUME_ARM_FORMS.md) の成果ZIP1件、全27メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 26/26一致。研究記録累計260 ID（259+1、歴史的全件再集計なし）、期待ZIP欠落0。native形状評価記録31設定、再読込4設定、新規skin評価0。
- 10J原本ZIP・candidate_arrays.npzのdigest一致、renderer helperと既存18係数式ファイルのバイト完全一致。入力BLENDは存在・digest登録済みだが期待入力hashがないため実行時入力の一致までは未証明。旧46配列を完全保持、新3変位場追加、全49配列。13380頂点・13378quad、全辺2面を再計算確認。27格子+4等体積設定の辺長比・面積比・警告数・幾何学的体積比、8部位比較（頂点数/RMS/max）、3新変位場の支持数/最大変位を独立NumPy再計算、最大絶対差0。4経路各21点で単調増加、目標体積比との差最大3.9968028886505635e-14。記録上31native設定のBVH候補0、再読込44キー/21driver/4設定を確認。初回監査スクリプトの旧JSON項目名仮定によるKeyErrorは、既存係数式ファイルの直接比較に修正して再実行成功。成果資産の異常ではない。
- S04へ既存3入力を維持する上腕/肩3場の追加、等体積比較による肩・上腕差増加と腹部・腿差減少を反映。幾何学的体積は質量ではなく、部位RMSは外観・人体精度を証明しない。新規外部参照3件は研究記録を保持、独立再取得・計算なし。Blender/BVH/render/driver/readbackの独立再実行なし。連続範囲、rig/姿勢/Unity/VRChat未検証。正式採用07N維持。
- A31 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A32非公開目録・検索目録追加保存、261検索ラベル・268取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A31からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A33 — 2026-12-07 JST

- 現行研究HEAD `ba452d51488addbdb99ba9cae31a08b350614815`。新規 [10L](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ba452d51488addbdb99ba9cae31a08b350614815/research/geometry_lab/GL_RIG_10L_REGIONAL_DISTRIBUTION.md) の成果ZIP1件、全31メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 30/30一致。研究記録累計261 ID（260+1、歴史的全件再集計なし）、期待ZIP欠落0。native形状評価記録11設定、新規skin評価0。
- 10K原本ZIP・candidate_arrays.npzのdigest一致、旧49配列（44変位場含む）のNPZファイル自体がバイト完全一致。renderer helper・既存係数式ファイルもバイト完全一致。入力BLENDは存在・digest登録済みだが実行時入力の期待hashは未記録。13380頂点・13378quad、全辺2面を再計算確認。11設定の形状指標・体積比・231係数・44部位RMSを独立NumPy再計算し最大絶対差0。11経路各21点の単調増加確認、45回二分探索のscale差最大5.684341886080802e-14、目標体積比差最大2.220446049250313e-15。11native記録のBVH候補0、readback記録44キー/21driver/11 profileを確認。Blender/BVH/render/readback独立再実行なし。
- S04に上/中/下の地域配分と各族uniformへの総幾何体積一致を追加。地域別脂肪/筋肉量を保つ実験ではなく、係数の内部再配分。保存BLENDの地域profileは不活性JSONで、試験時driverを一時muteして評価する方式。操作UIや常時稼働する地域制御は未実装。外観差が弱く局所形状の改善を優先、連続範囲・人体精度・rig/Unity/VRChat未検証。正式採用07N維持。
- A32 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A33非公開目録・検索目録追加保存、262検索ラベル・269取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A32からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A34 — 2026-12-07 JST

- 現行研究HEAD `a80b32d9ff3cacb64f9d6c706b6ebb381be7510e`。新規 [10M](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/a80b32d9ff3cacb64f9d6c706b6ebb381be7510e/research/geometry_lab/GL_RIG_10M_ARM_LANDMARKS.md) の成果ZIP1件、全26メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 25/25一致。研究記録累計262 ID（261+1、歴史的全件再集計なし）、期待ZIP欠落0。native形状評価記録10設定、新規skin評価0。
- 10L原本ZIP・candidate_arrays.npzのdigest一致、renderer helperのバイト完全一致。入力BLENDの存在・digest登録済み、期待入力hashは未記録。旧49配列（44変位場含む）完全一致、新3変位場追加、52配列。13380頂点・13378quad、全辺2面を再計算確認。10設定の辺長比・面積比・警告数・体積比、40部位平均投影、3場の支持数/最大変位を独立NumPy再計算、最大絶対差0。21点の単調増加、45回二分探索による係数一致、等体積比残差4.440892098500626e-16。保存native記録10設定のBVH候補0、readback記録47キー/21driver/旧profile保持確認。Blender/BVH/render/readback独立再実行なし。
- S04へ解剖学的参考を用いた三角筋・上腕前後の手動代替場を追加。旧筋形状との重ね合わせ不可、標準driverへの採用なし。遠位外側の平均投影減少は形状指標であり自然さの証明ではない。混合条件は厳密等体積でない。解剖文献の独立再調査なし、人体精度・rig/Unity/VRChat未検証。正式採用07N維持。
- A33 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A34非公開目録・検索目録追加保存、263検索ラベル・270取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A33からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A35 — 2026-12-07 JST

- 現行研究HEAD `d9440372158bfb5c75e6237b66a067b6d8eb3db0`。新規 [10N](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/d9440372158bfb5c75e6237b66a067b6d8eb3db0/research/geometry_lab/GL_RIG_10N_SHOULDER_BASE_FAIRING.md) の成果ZIP1件、全32メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 31/31一致。研究記録累計263 ID（262+1、歴史的全件再集計なし）、期待ZIP欠落0。native形状評価記録10設定、新規skin評価0。
- 10M原本ZIP・candidate_arrays.npzのdigest一致、renderer helperのバイト完全一致、旧numeric.jsonの5設定係数一致。入力BLENDの存在・digest登録済みだが期待入力hashは未記録。旧52配列（47変位場含む）完全一致、新1変位場追加、53配列。13380頂点・13378quad、全辺2面を再計算確認。肩の法線投影Laplacian平滑化を別の近傍和集計で独立再計算、保存変位との最大差9.475926987523309e-17、支持428頂点、gate外変更0。10設定の辺長比・面積比・警告数と固定536辺の面間角度40百分位を独立NumPy再計算し最大絶対差0。保存native記録10設定のBVH候補0、readback記録48キー/21driver/旧profile保持確認。L0/L1の8頂点・面数記録を組合せ計数で照合（L1 53514頂点/53512面）。Blender/BVH/render/readback独立再実行、L1のひずみ・衝突評価なし。
- S04へ角度改善と辺・面積圧縮増加の両立、筋形状状態での改善幅の小ささ、L1は一時表示診断であり保存BLENDへの追加や品質保証ではないことを反映。単純平滑化の反復よりランドマーク・エッジ配置改善を優先。旧基底形状と自動driver変更なし、人体精度・rig/Unity/VRChat未検証。正式採用07N維持。
- A34 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A35非公開目録・検索目録追加保存、264検索ラベル・271取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A34からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A36 — 2026-12-07 JST

- 現行研究HEAD `64e05a35f9fab0e1841509f00eee0437ec6666b6`。新規 [10O](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/64e05a35f9fab0e1841509f00eee0437ec6666b6/research/geometry_lab/GL_RIG_10O_NAVEL_INDEPENDENT_CONTROLS.md) の成果ZIP1件、全26メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 25/25一致。研究記録累計264 ID（263+1、歴史的全件再集計なし）、期待ZIP欠落0。native形状評価記録75設定、新規skin評価0。
- 10N原本ZIP・candidate_arrays.npzのdigest一致、renderer helperのバイト完全一致。入力BLENDの存在・digest登録済みだが期待入力hashは未記録。旧53配列（48変位場含む）完全一致、新4変位場追加、57配列。13380頂点・13378quad、全辺2面を再計算確認。臍深度2場の旧Y成分保持・X/Z除去と上下2場を独立再生成し完全一致。core19頂点の上下移動一様、支持67頂点。背景3・旧36・新36の全75設定の辺長比・面積比・警告数を独立NumPy再計算し最大絶対差0。旧36中12警告なし→新36中36、辺警告延べ20→0、負normal dot延べ37→0、最小辺比.330296513→.660586839、最大辺比2.261827902→1.971518774、最小面積比.347915759→.671365695。保存native記録75設定のBVH候補0、readback記録52キー/21driver/旧profile保持確認。Blender/BVH/render/readback独立再実行なし。
- S04へ深度と上下移動の分離、数値警告改善と輪郭の外観変化を反映。軸分離は法線輸送・10E調和補正ではない。旧新や反対方向の重ね合わせ不可、連続入力・人体精度・rig/Unity/VRChat未検証、正式採用07N維持。
- A35 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A36非公開目録・検索目録追加保存、265検索ラベル・272取得経路。編集可能BLEND1件のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A35からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A37 — 2026-12-07 JST

- 現行研究HEAD `f5dd85cbcfcd66f56d0475a25f93292a59c3ed87`。新規 [10P](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/f5dd85cbcfcd66f56d0475a25f93292a59c3ed87/research/geometry_lab/GL_RIG_10P_FULL_BODY_REFERENCE_RIG.md) の成果ZIP1件、全21メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 20/20一致。研究記録累計265 ID（264+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録24設定。
- 10O原本ZIPとA25で保存したMakeHuman原本ZIPのdigest一致、原本の内部4ファイルのhash照合一致。10O arrays/BLENDの存在・digest登録、renderer helperのバイト一致。入力配列/BLEND個別の期待hashは未記録。旧57配列を依存ZIPから取得。10Pには旧形状配列そのものを再収録していないため、52キー/21driver保持はnative/readback記録の確認であり、BLEND内の全配列の独立比較ではない。
- 固定参照から全13380頂点の対応（188共有midline）、正規化したfull/top4ウェイト、152本のhead/tailと親階層・124有効群を独立再生成。保存値との最大絶対差は全ウェイト0、上位4ウェイト0、ボーン端点0。正規化前和.954–1.063、最大正規化誤差full 3.33e-16/top4 2.22e-16。影響数分布一致、2460頂点で切詰め、除外最大.30/平均.0083233676。固定参照の保存済み原本が実際のリグ研究に再利用された事例。24 native記録の集計full/top4辺警告160/206、面96/101、BVH候補449/453と一致。最大full/top4頂点距離.0377511は研究記録値。姿勢座標・独立LBS・BVH・Blender/render/readbackの再実行なし。
- 既存R08/R04/S04へ参照rigの移植、4影響制限のtradeoff、固定骨格とroll未移植・人工関節回転の限界を反映。既存08/09の知見を活用し関節位置・軸・体型別適合を先に確認する研究方針。自然動作・接地/IK・人体精度・Unity/VRChat未検証、正式採用07N維持。原本・現行研究枝・実行環境枝・採用モデルに変更なし。
- A36 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A37非公開目録・検索目録追加保存、266検索ラベル・273取得経路。編集可能BLEND1件のメンバーdigest登録。

### 横断観察（A36からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A38 — 2026-12-07 JST

- 現行研究HEAD `d4f6f6de3816df3ae24e819e5e7213c463cd291c`。新規 [10Q](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/d4f6f6de3816df3ae24e819e5e7213c463cd291c/research/geometry_lab/GL_RIG_10Q_JOINT_LOCALIZATION.md) 成果ZIP1件、全20メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 19/19一致。研究記録累計266 ID（265+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録64設定。
- 10O/10P原本ZIPのdigest一致、期待入力4メンバー（10O arrays、10P BLEND/weights/bones）のdigest完全一致、renderer helperのバイト完全一致。13380頂点・13378quad、全辺2面を再計算確認。181共有端点と304端点対応を独立確認。全頂点への距離計算・ソートで181x64近傍の距離と指数重みを照合し最大誤差0。64保存姿勢配列から同一体型・同一方式のrest基準辺長/面積比・警告数・関節近接分類を独立NumPy再計算し全一致、比の最大絶対差0。BVH候補は保存記録の地域別集計と総数の一致確認のみ。固定/適応各32条件の辺警告392/396、面238/235、BVH候補876/905。主要12条件では210/212、132/131、582/601。固定reachの候補は4体型ともelbow_onlyと同数、記録上同側肘近傍のみ。readback記録52キー/152bones/21driverを確認。BLEND内部、姿勢生成、LBS、BVH、render/readback独立再実行なし。関節移動量自体は記録値。
- 既存R01/R08/R04に肘屈曲単独の局所化、rest proxy角46.90度と追加55度回転の区別、膝/股の警告差、体型追従位置補正の不採用を反映。近接分類は解剖学的分割ではない。自然動作・連続範囲・人体精度・Unity/VRChat未検証、正式採用07N維持。原本・現行研究枝・実行環境枝・採用モデルに変更なし。
- A37 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A38非公開目録・検索目録追加保存、267検索ラベル・274取得経路。編集可能BLEND1件および64保存姿勢配列のメンバーdigest登録。

### 横断観察（A37からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A39 — 2026-12-07 JST

- 現行研究HEAD `a215e75c1538daf6492c4f45203f1ee84e795261`。新規 [10R](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/a215e75c1538daf6492c4f45203f1ee84e795261/research/geometry_lab/GL_RIG_10R_ELBOW_WEIGHT_CANDIDATE.md) 成果ZIP1件、全29メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 28/28一致。研究記録累計267 ID（266+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録42設定。
- 10O/10P/10Q原本ZIPのdigest一致、期待入力3メンバーと10Qから継承したbones.jsonのdigest計4/4一致、renderer helperのバイト一致。13380頂点・13378quad、全辺2面確認。独立再計算で左右proxy軸ベクトル差0、rest角/軸差の最大誤差2.85e-14度。旧fullウェイト配列完全一致、左右各94頂点による幅推定と各156頂点の局所再配分を再現、保存candidateとの差0、対象外120群完全一致、対象2群の合計保存誤差最大2.22e-16、正規化誤差3.33e-16、非負。42保存姿勢から同方式・同体型rest基準の辺長/面積比・警告数を独立NumPy再計算し最大差0。BVHは保存記録の集計のみ。90度のLBS/DQ/候補の辺/面/BVHは62/42/160、66/51/155、60/42/0。matched 101.1度のLBS/候補は48/40/211、62/68/162。保存readback記録2件の52キー/152bones/21driverを確認。BLEND内部・native姿勢生成・LBS/DQ・BVH・render/readback独立再実行なし。
- 既存R01/R08にproxy絶対角比較、局所ウェイト再配分の90度での候補消失と深屈曲での歪み増加、正式不採用を反映。上位4、軸外、伸展・肩との相互作用、他関節回帰、連続姿勢、人体精度、Unity/VRChat未検証。正式採用07N維持。原本・現行研究枝・実行環境枝・採用モデルに変更なし。
- A38 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A39非公開目録・検索目録追加保存、268検索ラベル・275取得経路。編集可能BLEND2件・42姿勢配列のメンバーdigest登録。

### 横断観察（A38からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A40 — 2026-12-07 JST

- 現行研究HEAD `6b32672e14592e735eac79fa0553a4f30bd4bf37`。新規 [10S](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/6b32672e14592e735eac79fa0553a4f30bd4bf37/research/geometry_lab/GL_RIG_10S_ELBOW_COMPRESSION_RELIEF.md) 成果ZIP1件、全19メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 18/18一致。研究記録累計268 ID（267+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録36設定。
- 10O/10P/10R原本ZIPのdigest一致、README期待入力6メンバーdigest一致、renderer helperバイト一致。13380頂点・13378quad、全辺2面確認。10Rと重複する12保存姿勢の座標完全一致。36保存姿勢の同方式・同体型rest基準辺長/面積比・警告数を独立NumPy再計算し差0。関節gateを独立生成（378支持頂点、最大差4.996e-16）。中立深屈曲の保存座標から60回Jacobi辺圧縮補正をbincount集計で再計算し保存姿勢空間補正との差0、86頂点変位、gate外変位0。補正後のnative訓練姿勢と再計算形状の座標差最大2.132312e-7。逆skin行列によるpre-skin変位の独立生成は未実施。BVHは保存記録の集計のみ。90度の辺/面/BVH警告60/42/0→0/0/9、matched 101.1度62/68/162→0/3/160、110度74/58/212→0/9/224。readback記録53キー/152bones/21driver確認。BLEND内部・native姿勢生成・LBS・BVH・render/readback独立再実行なし。
- 既存R01に圧縮改善と接触候補増加のトレードオフ、単一訓練姿勢と手動補正キーの制約を追加。永続角度driverなし。接触と圧縮を別目的として扱う方針、正式不採用を保持。連続動作・伸展・ねじり・肩相互作用・上位4・人体精度・Unity/VRChat未検証。正式採用07N維持。原本・現行研究枝・実行環境枝・採用モデルに変更なし。
- A39 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A40非公開目録・検索目録追加保存、269検索ラベル・276取得経路。編集可能BLEND1件・36姿勢配列のメンバーdigest登録。

### 横断観察（A39からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A41 — 2026-12-07 JST

- 現行研究HEAD `2582dc33bfc3ba04eaf6c5c09b627ab2da0b68a7`。新規 [10T](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/2582dc33bfc3ba04eaf6c5c09b627ab2da0b68a7/research/geometry_lab/GL_RIG_10T_ELBOW_INTERSECTION_AUDIT.md) 成果ZIP1件、全15メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 14/14一致。研究記録累計269 ID（268+1、歴史的全件再集計なし）、期待ZIP欠落0。既存36姿勢のnative BVH再検査記録、新規skin評価0、新規BLENDなし。
- 10O/10P/10S原本ZIPのdigest一致、期待入力4メンバー（10O arrays、10P bones、10S poses/metrics）のdigest完全一致。13380頂点・13378quad、全辺2面確認。既存36姿勢から左右肘ROI604/606三角面を再生成。全ROI内非共有頂点ペアのAABB候補を独立集計（延べ31727）、ベクトル化したfloat64平面切断区間による横断交差判定を再実装。保存ペア延べ767・固有231と完全一致、曖昧0、不一致0、交差線長最大誤差4.440892098500626e-16。全36設定の記録native/旧BVH件数一致。quad辺グラフ最短距離の固有ペア分布と12角度・方式別集計一致。90度補正後9交差は全1hop、101.1度162→160件だが線長和1.5677347569→1.6552856196、110度212→224件・線長和2.7200020891→2.8209867987。Blender BVH自体・姿勢生成・描画・保存合成テストの独立再実行なし。浮動小数・局所・横断交差限定で、共面・接触・共有頂点・連続衝突は保証しない。
- 既存R01に交差数と線長和の非単調性、グラフ近接の局所折れと広域重なりの区別、90度接触なしの条件を回帰保護する方針を反映。線長和は重複を含み侵入量ではない。新形状/ウェイト/rigの作成なし、正式採用07N維持。原本・現行研究枝・実行環境枝・採用モデルに変更なし。
- A40 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A41非公開目録・検索目録追加保存、270検索ラベル・277取得経路。診断コード・交差ペア・集計・画像のメンバーdigest登録。

### 横断観察（A40からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A42 — 2026-12-07 JST

- 現行研究HEAD `d80f94d778c612b5f7b8bc1cb4112bc324ce98b5`。新規 [10U](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/d80f94d778c612b5f7b8bc1cb4112bc324ce98b5/research/geometry_lab/GL_RIG_10U_ELBOW_PIVOT_OFFSET.md) 成果ZIP1件、全25メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 24/24一致。研究記録累計270 ID（269+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録45設定、新規BLENDなし。
- 10O/P/R/S/T原本ZIPのdigest一致、README期待入力4メンバー・3原本ZIPの7ハッシュ一致。13380頂点・13378quad、全辺2面確認。10Sと対応する固定15姿勢の座標完全一致。45保存姿勢の辺長/面積比・警告数独立再計算差0、左右肘ROI604/606三角面のAABB候補延べ42848から横断交差延べ1116・固有430ペアを独立再現、保存ペア不一致0、曖昧0、線長最大差4.440892098500626e-16。全45条件の研究native BVH件数との一致を確認。監査コードの変数名衝突により目録生成時KeyErrorが一度発生、修正再実行成功。資産異常ではない。
- 90度固定/内/外交差0/0/90、101.1度162/6/211、110度212/157/278。内側offsetは接触を改善するが非接続親子bone間のpose location移動により関節端一致を失う（保存端点検査30件、最大gap .04559368844451779）。R01/R02に関節連続性と交差のtradeoffを反映、正式不採用。解剖学的bind再構成ではない。Blender姿勢生成・BVH・端点検査・描画の独立再実行なし。局所float64横断交差限定、共面・共有頂点・連続衝突、他関節・ねじり・伸展・Unity/VRChat未保証。正式採用07N維持。
- A41 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A42非公開目録・検索目録追加保存、271検索ラベル・278取得経路。45姿勢配列・交差ペア・診断コード・画像のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A41からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A43 — 2026-12-07 JST

- 現行研究HEAD `6e82dc2f4b8ccab5b917e51b18a7bb8bc5aecd5f`。新規 [10V](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/6e82dc2f4b8ccab5b917e51b18a7bb8bc5aecd5f/research/geometry_lab/GL_RIG_10V_CONNECTED_ELBOW.md) 成果ZIP1件、全23メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 22/22一致。研究記録累計271 ID（270+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録36設定。
- 10O/P/R/S/U原本ZIPのdigest一致、期待入力8ハッシュ一致、renderer helperバイト一致。13380頂点・13378quad、全辺2面確認。36保存姿勢の同一体型rest基準の辺長/面積比・警告数を独立NumPy再計算し最大差0。旧10Uとの30姿勢比較値も一致、等追加回転15姿勢の最大座標差9.5367431640625e-7。旧骨端から独立解析したrest proxy角46.902289→42.230107度、保存native新rest角42.230114度との差最大6.595e-6度。等最終角・複合姿勢の保存角度と解析目標角の最大差.000357735度（研究記載.000356度とは目標角算出差を含む）。保存native全36姿勢のgap0。readback記録53キー（Basis含む）/152bones/21driver/weight差0/gap0。BLEND内部・native姿勢生成・BVH・端点・描画・readback独立再実行なし。
- 101.1度ラベルで固定/連結等追加回転/連結等最終proxy角の辺・面・BVH候補は62/68/162、62/46/6、62/51/76。110度等最終角は74/58/212→62/63/203。等追加回転と等最終角を混同しない。複合姿勢6条件は対応baselineなし。R01/R02へ関節連結性の改善と公平な角度比較の重要性を反映。交差判定は保存BVH集計値のみ、独立横断交差再計算なし。人体適合・他関節回帰・連続姿勢・Unity/VRChat未検証。正式採用07N維持。
- A42 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A43非公開目録・検索目録追加保存、272検索ラベル・279取得経路。編集可能BLEND1件・36姿勢配列・コード・画像のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A42からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A44 — 2026-12-07 JST

- 現行研究HEAD `b9cd58a725d2c2b33165917ff5f0920ab7d1b5c1`。新規 [10W](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/b9cd58a725d2c2b33165917ff5f0920ab7d1b5c1/research/geometry_lab/GL_RIG_10W_FOREARM_TWIST_REGRESSION.md) 成果ZIP1件、全18メンバーCRC合格、公開記録SHA256・サイズ一致、内部SHA256SUMS 17/17一致。研究記録累計272 ID（271+1、歴史的全件再集計なし）、期待ZIP欠落0。native skin評価記録78設定、新規BLENDなし。
- 10O/P/R/U/V原本ZIPのdigest一致、README期待入力6ハッシュ一致、renderer helperバイト一致。13380頂点・13378quad、全辺2面確認。10U固定・10V連結の保存rest配列を基準に、78保存姿勢の辺長/面積比・警告数を独立NumPy再計算し最大差0、警告数不一致0。旧18姿勢との座標差最大8.344650268554688e-7、うち15完全一致。保存native全78姿勢の端点gap0、最大proxy角差.1838115464652219度、手首位置差最大固定1.7881393432617188e-7/連結.016103682820027106モデル単位。BVH件数・角度・手首・端点は保存記録の確認のみで独立native再実行なし。
- 90度分配twistの固定/連結辺・面・BVH候補96/77/38→82/39/0、遠位のみ120/84/0→100/36/0。15/30/60度単独と60度twistは警告0。非共線骨の同一回転命令は同一手首姿勢ではなく、解剖学的回内外を保証しない。R01へ比較条件・姿勢の制約、肘係数探索を反復せず他部位へ移る判断を反映。独立BVH/横断交差・連続姿勢・他関節回帰・Unity/VRChat・人体適合未検証、正式採用07N維持。
- A43 Library取得目録・検索目録とローカル版バイト一致、親digest一致。A44非公開目録・検索目録追加保存、273検索ラベル・280取得経路。78姿勢配列・診断コード・画像のメンバーdigest登録。原本・現行研究枝・実行環境枝・採用モデルに変更なし。

### 横断観察（A43からの差分）
- CBDK-A: dev `b478d2e2494b49d003bddd57637b0891ccbbc492` 変更なし。B/C/D: #125 revision35 paused/R31 変更なし。DIL: HEAD `4e76906257d1fb7ad91611e44835476ec302b622` とPR #115の01–12表示変更なし。runtime枝HEAD `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。既存注意事項維持、再検証なし。
- 新規指示・CI実行・正式採用変更なし。


## Archive 差分監査 A45 — 2026-12-08 JST

- 現行研究HEAD `03124f0584849257784b5c999e12dbeede57ff1d`（12W）。A44の10Wから52新規研究記録を固定差分で確認。今回の**実物監査済み範囲は10X〜11Bの5件のみ**。残る11C〜12Wの47件は未監査であり、HEADを全件監査済みカーソルとして扱わない。研究記録確認累計277 ID（272+5、歴史的全件再集計なし）。
- 対象 [10X](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_10X_KNEE_HIP_CANDIDATES.md) / [10Y](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_10Y_KNEE_SURFACE_FORMS.md) / [10Z](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_10Z_KNEE_TRANSLATION.md) / [11A](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11A_KNEE_CONTACT_PLANE.md) / [11B](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11B_KNEE_VERTEX_REDISTRIBUTION.md)。5 ZIPの公開記録SHA256/サイズ・全115メンバーCRC・内部110/110 SHA256SUMS一致。編集可能BLEND3件、10Z/11Aは実験仕様上新規BLENDなし。10O/P/R/V原本4 ZIPの既存digest・CRC、入力5メンバーdigest一致。5 ZIP間renderer helper一致。13380頂点・13378quad・26756辺、全辺2面。保存279姿勢の同variant・同体型rest基準辺長/面積比を独立NumPy再計算、最大差2.420282259052442e-7、警告数不一致0。連続研究の共通LBS保存66姿勢は座標完全一致、共通評価フィールド不一致0。BVH候補・横断交差・端点・ネイティブ再読込は保存研究記録のみ、独立実行なし。
- R04索引へ5件の失敗条件を追記。90度での限定改善と110度悪化、ひずみと交差候補のtradeoff、非連結移動、接続不変の接線再配置を区別。5件いずれも当時正式不採用。採用基準の変更は行わない。
- Library直近2ページの名称照合で52件中51件の対応ZIP候補を確認（このうち5件の実物監査完了）。12Dは公開記録にZIP作成記載あり、今回の一覧と検索では未特定。欠落確定ではない。次回は11C以降を進め、12Dは追加検索で確認する。残り47件のZIP同一性未検証。
- A44目録digestを既存検索目録の親参照と照合。A45非公開目録・検索目録を追加保存し再取得2/2バイト一致。278検索ラベル・285取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。人体資産・私有座標・画像・非公開保存先のリンクは公開しない。

### 横断観察（A44からの差分）
- CBDK-A: 正式開発枝 feature/v0.18-shape-diagnostics `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D: #125 revision35 paused/R31、DIL: `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` を引き継ぎ時取得、変更なし。今回新規CI・指示・統合なし。


## Archive 差分監査 A46 — 2026-12-08 JST

- 固定差分の [11C](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11C_FULL_BODY_POSE_COVERAGE.md) / [11D](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11D_SHOULDER_COORDINATION.md) / [11E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11E_SHOULDER_WEIGHT_TRANSITION.md) / [11F](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11F_POSE_AWARE_FOUR_WEIGHTS.md) / [11G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11G_FULL_BODY_WEIGHT_BUDGET.md) / [11H](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11H_INDEPENDENT_BONE_WEIGHT_BUDGET.md) / [11I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11I_FULL_BODY_BUDGET_VALIDATION.md) の7件を実物監査。研究記録確認累計284 ID（277+7、歴史的全件再集計なし）。旧52件中12件監査済み、11J〜12Wの40件は未監査。12D ZIP未特定の保留を維持。
- 7/7 ZIPの公開記録SHA256・サイズ・全189メンバーCRC・内部182/182 SHA256SUMS一致。編集可能BLEND5件。10O/P/R/V・11B原本5 ZIPの既存目録digest・CRC一致。11F–I inputs.json記載26 hashは取得済みZIPまたはメンバーdigest集合に全一致（同じhashの複製を区別するパス完全照合ではない）。7 ZIPのrenderer helperバイト一致。13380頂点・13378quad・26756辺、全辺2面。
- 保存636姿勢の辺長/面積比・警告数をNumPy再計算。11D–Fに当該rest配列がないため11Cの同体型connected restで代理比較、後続11G–Iのrestとの差最大2.384185791015625e-7モデル単位。初回の完全一致assertは失敗、差を定量化して再計算。ひずみ比最大差4.252004934812703e-7、警告件数不一致0。保存11F–Iの全身RMS再計算差最大4.34e-19。11H→11I共通72姿勢は座標完全一致・記録警告3値一致。11E→F、F→G、G→H継承ウェイト配列一致。非負・正規化最大誤差3.33e-16、11I利用元のfull/fit/eight影響数42026/35663/41530、最大12/4/8。11I全身RMS 0/.00043798979336/.00001682954326、最大距離0/.01675863355/.00172518931。BVHは保存値の集計のみ。Blender、描画、再読込、独立交差、連続運動、エンジン、人体精度の再検証なし。
- R03/R05/R08へ姿勢コマンド軸の識別、肩連動とウェイト平滑化のtradeoff、独立骨変換不足による全身4影響回帰と独立励起による改善を追記。11Iは予算反復を終了し候補を別々に保持、ゲーム適合や正式採用を保証しない。採用変更なし。
- A45目録digestを検索目録と照合。A46非公開目録・検索目録を保存後再取得2/2バイト一致。285検索ラベル・292取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A45からの差分）
- 現行研究HEAD `f438bac7c6403ba305ed1659619bad2be54b9151`、[12X provisional offline pre-screen](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/f438bac7c6403ba305ed1659619bad2be54b9151/docs/geometry_lab/GL_RIG_12X_OFFLINE_PRE_SCREEN_20261208.md) を確認。200オフライン候補評価の記録、Blender実行環境未復旧（DNS・旧artifactなしとの研究報告）、native統合未実施。12Xは上記40件とは別の未監査記録、私有コード/metricsの実物未取得。新規BLENDなしを保存漏れと混同しない。runtime枝は不変だが実行可能性の保証ではない。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` を再取得し変更なし。新規CI・指示・統合なし。次回11J以降、12Dと12Xの資産対応を確認。


## Archive 差分監査 A47 — 2026-12-08 JST

- 固定差分の [11J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11J_AXILLARY_CONTINUITY.md) / [11K](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11K_UPPERARM_SECTION_CONTINUITY.md) / [11L](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11L_SHOULDER_QUAD_RECONNECTION.md) / [11M](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11M_SHOULDER_GRID_PATCH.md) / [11N](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11N_VARIABLE_RESOLUTION_PATCH.md) / [11O](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11O_BRANCHING_PROTOTYPES.md) / [11P](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11P_BRANCHING_ORIENTATION.md) / [11Q](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11Q_POSTERIOR_SHOULDER_ENVELOPES.md) の8件を監査。研究記録確認累計292 ID（284+8、歴史的全件再集計なし）。当初52件中20件監査済み、11R〜12Wの32件は未監査。12D ZIP未特定継続。
- 8 ZIPの公開記録SHA256・サイズ・全169メンバーCRC・内部161/161 SHA256SUMS一致。編集可能BLEND6件、11L/Nは新規native・BLENDなしが仕様。旧10O/P・11E/Iの4 ZIPを取得し目録digest・CRC一致。6 inputs.json計28 digestが取得済みZIPまたはメンバーdigest集合と一致（パス対応や依存実行の保証ではない）。A46目録digestを親検索目録と照合。
- 11J/K/M/Q全身176姿勢および11O/P人工34姿勢の保存座標から各variant・同体型rest基準辺/面比・警告数を独立NumPy再計算し、210/210警告数および保存最大/最小辺比一致。11Jと11K/M/Qの共通baseline各16・計48姿勢の座標完全一致。11M候補は変更後facesを使用。13380頂点・13378quad・26756辺・Euler2、全辺2面・逆向き対応。11N代表2案の全体接続を再構成し13348/13346/26692および13420/13418/26836、Euler2・全辺2面・逆向き対応。11O/Pの6人工構造は各711頂点・668quad・1380辺・意図的境界88・非多様体辺（3面以上）0・Euler-1。開曲面の全辺逆向き対応を要求しない。
- 11L保存候補1310件を再集計、正品質273、motion gain>=1.12は42、静的tradeoffゲート合格0。11N保存80候補中正品質16・静的合格0、追加ring不合格。候補探索・全静的品質計算そのものは再実行なし。11M最大辺比4.672→2.961でも静的品質.275→.0174と悪化した研究記録。R03/R08索引へ狭い腋窩隆起、固定境界retopology、独立人工分岐の適用範囲と失敗条件を追記。全8件の採否変更なし。BVH・Blender・BLEND再読込・描画・人体精度・エンジンは独立再検証なし。
- A47非公開目録・検索目録を追加保存、再取得2/2バイト一致。初回再取得の目録1件が可視性エラー、Library一覧確認後の再取得成功。293検索ラベル・300取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A46からの差分）
- 現行研究HEAD `da4b65be20932c2ff15f9ec5b934afed3c256aee`、[12X native combination](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/da4b65be20932c2ff15f9ec5b934afed3c256aee/docs/geometry_lab/GL_RIG_12X_NATIVE_COMBINATION_20261208.md)。研究記録上、既存runtime transportでBlender 4.4.3 build 802179c51ccc 復旧、12W replay72/72、native統合200状態、8保存候補、追加警告・BVHペア差分0。前回の実行環境blockerは研究報告上解消。artifact期限2026-12-20 03:50 UTC。Archiveでは実行や私有12X ZIP実物を未検証。12Xは当初52件外の追加監査対象、正式採用/人体精度/エンジン受入ではない。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。次回11R以降、12Dと12X資産対応を確認。


## Archive 差分監査 A48 — 2026-12-08 JST

- 固定差分の [11R](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11R_TORSO_CONTOURS.md) / [11S](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11S_TORSO_DISTRIBUTION.md) / [11T](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11T_SIGNED_TORSO_CONTROLS.md) / [11U](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11U_VERTICAL_FULLNESS.md) / [11V](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11V_SOFT_CONTOUR.md) / [11W](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11W_ANCHORED_DROP.md) の6件を実物監査。研究記録確認累計298 ID（292+6、歴史的全件再集計なし）。当初52件中26件監査済み、11X〜12Wの26件は未監査。12D ZIP未特定継続。
- 6/6 ZIPの公開記録SHA256・サイズ・全169メンバーCRC・内部163/163 SHA256SUMS一致。編集可能BLEND6件。既存10O/P・11E/Qの4 ZIP実物を再利用し目録digest・CRC一致。6 inputs.json計36 digestが取得済みZIPまたはメンバーdigest集合に一致（パス完全照合・実行保証ではない）。A47目録digestを親検索目録と照合。
- 518保存姿勢（178 rest）の同variant・同体型rest基準辺/面比・警告数および同体型base rest基準静的警告を独立NumPy再計算し不一致0、保存伸縮比の最大差0。13380頂点・13378quad・26756辺・全辺2面。11U/V/W符号付き閉メッシュ体積の最大絶対再計算差1.7763568394002505e-15、相対変化差3.431567638552402e-16。最大絶対体積変化は.0193152044%/.0036604501%/.0052752340%。連続研究の対応94姿勢座標完全一致（16+40+8+15+15）。11S→11T継承4フィールド完全一致、11T保存104状態の対向キー値が符号付き制御則と一致。11R/S/T保存断面968件を再集計（176+220+572）、11T最大相対断面積差.2400418%。断面交線の再構成やfield solverの再実行なし。
- 11U保存局所化記録は混合体型の大腿下側分布による左膝近傍2候補×4状態、保存ペア集合が全状態で一致。新規交差判定なし。11V/Wは11Uを積層せず11Tから独立分岐する入力digestを確認。S02/S04索引に形状制御の独立性・局所関節回帰・断面積と体積の違い・物理的硬さや重力を意味しないことを追記。外観受入・連続動作・BVH・Blender・BLEND再読込・engineは独立再検証なし。採用変更なし。
- A48非公開目録・検索目録追加保存、再取得2/2バイト一致。299検索ラベル・306取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A47からの差分）
- 現行研究HEAD `c45f673ddfd3201ca4bdfe532bae18fe3d1ea7d4`、[12Y hip articulation](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/c45f673ddfd3201ca4bdfe532bae18fe3d1ea7d4/docs/geometry_lab/GL_RIG_12Y_HIP_ARTICULATION_20261208.md)。研究報告では320 native姿勢、深い屈曲・外転で新規候補増加、局所ウェイト候補は正式不採用。元12Xモデルの4影響超は2748/13380頂点、最大12との記録であり過去の4影響候補から現モデル適合を推論しない。Library一覧で12X offline/nativeおよび12Y ZIP候補3件を確認、実物digest監査未実施。当初52件外の追加対象（12Xは2実験1 ID、12Yは1 ID）。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。次回11X以降、12Dと12X/Y資産対応を確認。


## Archive 差分監査 A49 — 2026-12-08 JST

- 固定差分の [11X](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11X_SKELETAL_PROPORTIONS.md) / [11Y](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11Y_INDEPENDENT_WIDTHS.md) / [11Z](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_11Z_LIMB_RATIOS.md) / [12A](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12A_INTEGRATED_PROPORTIONS.md) / [12B](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12B_TARGET_PROPORTIONS.md) の5件を実物監査。研究記録確認累計303 ID（298+5、歴史的全件再集計なし）。当初52件中31件監査済み、12C〜12Wの21件は未監査。12D ZIP未特定継続。
- 5/5 ZIPの公開記録SHA256・サイズ・全160メンバーCRC・内部155/155 SHA256SUMS一致。編集可能BLEND16件。既存10O/P・11T/Wの4 ZIP実物の目録digest・CRC一致。5 inputs.json計26 digestが取得済みZIPまたはメンバーdigest集合と一致（パス完全照合や実行保証ではない）。A48目録digestを親検索目録と照合。
- 470保存姿勢（11Y追加50含む、rest105）の同variant・同体型rest基準辺/面比・警告数、80同体型base rest基準静的比較を独立NumPy再計算し警告件数不一致0、保存姿勢最大辺比差0、静的比差最大1.2085232481418018e-7。13380頂点・13378quad・26756辺・全辺2面の参照接続。4連続研究間の共通80姿勢の座標完全一致。保存bind proxy・key/weight readback・gapは記録確認でありBLEND再抽出なし。
- 12Bの保存solveおよびbind測定値から5目標比率残差を再計算。旧metadata版の保存native proxy最大残差.7063673727274352%、修正版.000005782337483580528%。修正版の加算のみ最大2.3258658107164414%、係数±1制約最大2.1625245979362915%、±2の計算上最大4.3615940513129724e-12%（実使用最大係数1.2613787532274323）。旧版はmetrics・bind・solve保存、旧80姿勢座標はZIPに含まれず再計算対象外。solver再実行、native再測定、任意目標の実現可能性は未検証。共通座標加算は順序依存を除いても実現比率の独立性を保証せず、正確な目標比率も短脚膝回帰を解消しない。S04/R04へ知見追記。人体精度・BVH・Blender・連続動作・engineの独立再検証なし。採用変更なし。
- A49非公開目録・検索目録追加保存、再取得2/2バイト一致。304検索ラベル・311取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A48からの差分）
- 現行研究HEAD `3e48bed840250c1a575dc00dca347010b5e4bf8c`、[12Z hip pose correctives](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/3e48bed840250c1a575dc00dca347010b5e4bf8c/docs/geometry_lab/GL_RIG_12Z_HIP_POSE_CORRECTIVES_20261208.md)。研究報告では468 native評価（反復対照を含む）、混合補正の集計改善にも新規警告・候補交差が残り正式不採用。Library一覧で12Z ZIP候補確認、実物未監査。当初52件外の追加監査対象12X/Y/Z。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。12BはDILの現行状態鮮度・測定権威に関連する事例としてArchive索引に保持、DIL枝への変更なし。新規CI・指示・統合なし。次回12C以降、12Dと12X/Y/Z資産対応を確認。


## Archive 差分監査 A50 — 2026-12-08 JST

- 対象 [12C](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12C_KNEE_WEIGHT_ADAPTATION.md) / [12D](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12D_CORRECTIVE_SMOOTH.md) / [12E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12E_POSE_CORRECTIVES.md) / [12F](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12F_DISTAL_SIZES.md) / [12G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12G_GENERATION_INTERFACE.md) のうち12C/E/F/Gの4件を実物監査、12Dは公開記録確認のみ。研究記録確認累計307 ID（303+4、歴史的全件再集計なし）。当初52件中35件実物監査、未監査17件（12Dおよび12H〜12W）。12Dのため他の研究監査を停止しない。
- 4/4 ZIPの公開記録SHA256・サイズ・全126メンバーCRC・内部122/122 SHA256SUMS一致。BLEND12ファイル（12G同梱元1件を含む）。既存10O/P・11T・12A/Bの5 ZIP実物を目録digest・CRC照合。12C/E/Fのinputs.json計16 digest中15一致、12Eのbody_12d_short_corrective.blendの1 digestは未取得。12G同梱元BLENDと3依存ファイルは対応する既存原本メンバーSHA256完全一致。依存digest集合の照合は実行保証ではない。
- 512保存姿勢（rest67、12Gのmatched24を含む）の同variant・同体型rest基準辺/面警告数と最大辺比を独立NumPy再計算、不一致0・最大辺比差0。13380頂点・13378quad・26756辺・全辺2面、12G同梱faces一致。既存12B→12Cの40、12C→12E短脚基準40、12A→12F基準20、12F→12G中立基準6、計106対応姿勢の座標完全一致。12D→12E直接比較は未実施。12E保存5体型の補正有無rest完全一致、6フィールドの非零頂点数275〜279・最大変位ノルム保存値一致。12F保存bind proxyから±15%遠位寸法比と手首/足首/足先Z不変を確認。12G保存計測値から近位残差最大.000008442237449977817%、遠位残差最大.000004142488685410228百分率点、4設定の形態値一致を再計算。新規BLEND読取・native・CLI・逆算solver・BVH・連続運動・engine再実行なし。
- 12D期待ZIP Geometry_Lab_GL_RIG12D_corrective_smooth_private.zip、33817555 bytes、SHA256 a5c7547b79199e4aa1bbb8e63eee70bbcbc1de93ebd02cec2be48a435841faf4。Library最新400件（4ページ）と現マウント内に未発見、全Library不存在を意味しない。12E保存資産自体の検証成功と元12D再現依存未確認を区別。非公開検索目録に未解決IDを明示。R04/R05/S04索引へmodifierとキー表現、足寸法と局所変形、生成インターフェースと品質の区別を追記。採用変更なし。
- A49目録digestを親検索目録と照合。A50非公開目録・検索目録保存後2/2バイト一致。308検索ラベル・315取得経路（未解決12Dは別枠）。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A49からの差分）
- 現行研究HEAD `3e3daa5d5e4db752cc20cf4d96d899e68b6c947c`、[13A knee localization](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/3e3daa5d5e4db752cc20cf4d96d899e68b6c947c/docs/geometry_lab/GL_RIG_13A_KNEE_LOCALIZATION_20261208.md)。研究報告では局所化90+膝補正162 native評価、股関節補正後も膝候補498件不変、膝補正で辺・面警告減少してもBVH候補増加、正式不採用。Library一覧で13A ZIP候補確認、実物未監査。追加対象12X/Y/Z/13A。数値は研究報告の読取であり独立検証なし。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。次回12H以降の生成アドオンおよび品質・可視化研究を監査。12Dは新たな手掛かりが得られた場合に再調査。


## Archive 差分監査 A51 — 2026-12-08 JST

- 対象 [12H](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12H_BLENDER_ADDON.md) / [12I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12I_SAMPLED_QUALITY.md) / [12J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12J_INSPECTION_VISUALIZATION.md) / [12K](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12K_REST_PREVIEW.md) の4件を実物監査。研究記録確認累計311 ID（307+4、歴史的全件再集計なし）。当初52件中39件実物監査、未監査13件（12Dおよび12L〜12W）。12Dは新規手掛かりなし、再検索せず未解決維持。
- 研究ZIP4件・install ZIP4件すべて公開記録SHA256・サイズ一致。研究ZIP全142メンバーCRC・内部138/138 SHA256SUMS、install ZIP全46メンバーCRC合格。外部install ZIPと研究内同梱ZIPの4/4バイト完全一致。生成body.blend12件、inspection.blend5件。12G原本ZIPの既存digest・CRC一致、各install ZIPの元BLEND・骨・配列・ウェイト・common/proportions/presets計7メンバー×4=28/28が12G原本とバイト一致。Pythonソース40件AST構文解析合格。12J→Kの共通12メンバー中11一致、差分はUI __init__.py、追加2件はpreview実装。生成・品質・可視化コードは継承。
- 12I/J/Kのquality.json 9件、6姿勢×9=54行（baseline/generated計108 triplet）を12Gの保存metrics・matched記録に照合し全一致。品質集計9/9独立再計算一致、出力body/settings/inspectionおよびpreview settings/imagesのhash参照35/35一致。12I/J4preset全一致、12K mixedと12J mixed一致。base WARNINGS、long/compact/mixed REGRESSION、全presetの5非rest姿勢に警告。12J保存readback24行のcount/new pairとcoords_exact記録を照合（座標実物再評価ではない）。12Kプレビュー8 PNGは320×480・hash一致、4座標digestは保存test結果と一致、比較結果4 trueの記録を確認。生成座標・画像の再生成なし。
- 12I/J/K同梱の純Python品質契約を隔離した一時コピーで実行、正常入力3件・正常inspection2件合格、欠損・hash不一致・complete false・summary矛盾・欠損姿勢・負数・boolean count・新規ペア矛盾の8異常×3とinspection欠損/改変2×2の28件拒否。これは契約関数テストでありBlenderのUI側状態表示・インストール・native評価・BLEND再読込・BVH再計算の実行ではない。生成成功と品質受入、レポート整合と真正性、静止previewと動作保証を区別。S04索引に反映。正式採用変更なし。
- A50目録digestを親検索目録と照合。A51非公開目録・検索目録追加保存、再取得2/2バイト一致。312検索ラベル・323取得経路（4研究に各2 ZIP）。同梱元モデルを含むinstall ZIPは非公開扱い維持。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A50からの差分）
- 現行研究HEAD `2e4872dde79d3aefb477c0caa1ea31e54ff408f9`、[13B knee weight design](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/2e4872dde79d3aefb477c0caa1ea31e54ff408f9/docs/geometry_lab/GL_RIG_13B_KNEE_WEIGHT_DESIGN_20261208.md)。研究報告では210 native状態、局所ウェイト4候補はいずれも新規警告を生じ不採用、接続変更なし。Library一覧で13B ZIP候補確認、実物未監査。追加対象12X/Y/Z/13A/B。研究報告を独立検証済みと扱わない。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。次回12L以降の手指造形・握り研究を監査。


## Archive 差分監査 A52 — 2026-12-08 JST

- 対象 [12L](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12L_FINGER_CONTOURS.md) / [12M](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12M_PALM_CONTOURS.md) / [12N](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12N_THUMB_ROTATION.md) / [12O](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12O_THUMB_WEB.md) / [12P](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12P_HAND_COORDINATION.md) / [12Q](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12Q_SURFACE_GRASP.md) / [12R](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12R_INTEGRATED_WEIGHTS.md) の7件を実物監査。研究記録確認累計318 ID（311+7、歴史的全件再集計なし）。当初52件中46件実物監査、未監査6件（12Dおよび12S〜12W）。12Dは新規手掛かりなし、未解決維持。
- 7/7 ZIPの公開記録SHA256・サイズ・全229メンバーCRC・内部222/222 SHA256SUMS一致。BLEND19ファイル（同梱元・重複含む）。既存11T/12F/Gの3 ZIP実物の目録digest・CRC一致。11T元BLENDと12G同梱元一致。6 ZIPに含まれる元モデル・骨・配列・ウェイト計24/24メンバーが12G同梱元と一致、12P/Q/Rの12O重み候補BLENDも原本一致3/3。12L/M/Nのinputs.json各4参照も一致。
- 585保存姿勢（rest93）の同variant・同体型rest基準辺/面警告数を独立NumPy再計算、不一致0。保存比のある375姿勢で最大/最小辺比差0。55静的比較の警告数一致、比差最大8.359061876017648e-8。参照接続13380頂点・13378quad・26756辺、全辺2面。既存研究との対応159姿勢座標完全一致、4 ZIP同梱参照129配列も元の保存配列と完全一致（重複するため独立評価数に加算しない）。
- 12N/O/P/Q/R保存BVH集合405姿勢、計7684候補出現のtriangle index範囲・共有頂点除外・集合件数とmetrics一致。12Pつまみの追加5/除去110/保持5を保存集合から再集計、12R全40対照の新規pair0、親指単独23→0、複合握り425→402。12O保存フィールド76変更頂点・48境界、重み非負、最大和差4.440892098500626e-16、最大変位.03780103305239989、最大重み差.37508912394373506。native BVH再生成、solver再実行、BLEND再読込、外観・人体・engine受入なし。12O修正前の復元不具合、12Qのproxy最適化失敗、12R限定的統合をR05/S08へ追記。採用変更なし。
- A51目録digestを親検索目録と照合。A52非公開目録・検索目録追加保存、再取得2/2バイト一致。319検索ラベル・330取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A51からの差分）
- 現行研究HEAD `4d905b8be28abf0de4de1adf01e169e8e1f1ae77`、[13C knee structural screen](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/4d905b8be28abf0de4de1adf01e169e8e1f1ae77/docs/geometry_lab/GL_RIG_13C_KNEE_STRUCTURE_20261208.md)。研究報告では150 native姿勢、後方pivotで集計改善するが新規候補486、正式不採用。接続変更なし。Library一覧で13C ZIP候補確認、実物未監査。追加対象12X/Y/Z/13A/B/C。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。次回12S〜12Wの胴体・背面・骨盤研究を監査。


## Archive 差分監査 A53 — 2026-12-08 JST

- 対象 [12S](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12S_NECK_CONTOURS.md) / [12T](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12T_ADAPTIVE_BACK.md) / [12U](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12U_RECTUS_PATTERN.md) / [12V](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12V_REGIONAL_DISTRIBUTION.md) / [12W](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/03124f0584849257784b5c999e12dbeede57ff1d/research/geometry_lab/GL_RIG_12W_LATERAL_HIP.md) の5件を実物監査。研究記録確認累計323 ID（318+5、歴史的全件再集計なし）。当初固定差分52件のうち51件実物監査、12Dのみ未解決。12Wまで一巡したが全件完了とはしない。
- 5/5 ZIPの公開記録SHA256・サイズ・全214メンバーCRC・内部209/209 SHA256SUMS一致。BLEND49ファイル（同梱元・重複含む）。既存12G/12R原本ZIPの目録digest・CRC一致。元11T BLEND・3数値資産・4つの12R BLEND・common/proportions/presets/integration 計12メンバー×5=60/60バイトhash一致。10Lの原本は今回再取得せず、既存A33目録と12V同梱provenanceの範囲に限定。
- 468保存姿勢（rest120）の同variant・同体型rest基準辺/面警告数を独立NumPy再計算し不一致0、120静的比較の比差0。参照接続13380頂点・13378quad・26756辺、全辺2面。保存BVH集合468姿勢・329候補出現のindex範囲・共有頂点除外・件数を照合。304対照の集合完全一致（72+48+96+40+48）。研究間対応88姿勢の座標完全一致、同梱参照112配列一致（重複評価数に含めない）。
- 12T/U保存driver値80設定の独立式再計算最大差1.4865398426100462e-8。12S/T/W保存フィールドsupport 78/64、214、4062一致。12V体積残差最大5.372255529323411e-9相対、12W最大体積差.008702578429540697相対、保存体積相対差の再計算最大誤差3.3306690738754696e-16、12W頂点帯幅比差0。12V較正の保存サンプル単調性とbracket確認、solverは再実行なし。S02/S04へ地域制御・独立分岐・driver互換と体積の意味を追記。Blender・BVH再生成・BLEND再読込・人体外観・連続運動・engine受入なし。監査スクリプトの複合composition名処理KeyErrorを修正後、全件再実行成功。採用変更なし。
- A52目録digestを親検索目録と照合。A53非公開目録・検索目録追加保存、再取得2/2バイト一致。初回検索目録の可視性エラーはLibrary一覧確認後の再取得で解消。324検索ラベル・335取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A52からの差分）
- 現行研究HEAD `965b6f5d8886389f3bbb4e99ca71e3fc614b79e5`、[13D shoulder morphology](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/965b6f5d8886389f3bbb4e99ca71e3fc614b79e5/docs/geometry_lab/GL_RIG_13D_SHOULDER_MORPHOLOGY_20261208.md)。研究報告では既存ゼロ既定値の形状キー再利用、60 native姿勢、追加警告identityなし、候補4保存。Library一覧で13D ZIP候補確認、実物未監査。固定差分外の追加監査対象12X/Y/Z/13A/B/C/Dの7 ID（12Xはoffline/native 2記録）。次回12Xから追加差分を依存順に監査し、12Dは新規手掛かりが得られた場合のみ再調査。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。


## Archive 差分監査 A54 — 2026-12-08 JST

- 追加差分 [12X offline](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/292be7b3979f9ac8d8258abc91863b11402451f8/docs/geometry_lab/GL_RIG_12X_OFFLINE_PRE_SCREEN_20261208.md) / [12X native](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/292be7b3979f9ac8d8258abc91863b11402451f8/docs/geometry_lab/GL_RIG_12X_NATIVE_COMBINATION_20261208.md) / [12Y](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/292be7b3979f9ac8d8258abc91863b11402451f8/docs/geometry_lab/GL_RIG_12Y_HIP_ARTICULATION_20261208.md) / [12Z](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/292be7b3979f9ac8d8258abc91863b11402451f8/docs/geometry_lab/GL_RIG_12Z_HIP_POSE_CORRECTIVES_20261208.md) の3研究ID、4 ZIPを実物監査。研究記録確認累計326 ID（323+3、歴史的全件再集計なし）。当初固定差分52件は51実物監査・12D未解決のまま。追加差分は最新観察13Eまで8 ID中3監査済み、13A〜13Eの5 ID未監査。
- 新規4 ZIPの取得実物サイズ・SHA256を非公開目録に登録。全125メンバーCRC、native 3 ZIP内部119/119 SHA256SUMS一致。offline ZIPは3メンバー・内部manifestなし。公開記録には新規ZIP外側digestが記載されていないため、公開digest一致と称しない。12Y/Z公開エントリ数44/43一致。編集候補BLEND12ファイル。12V/W原本の公開digest・CRC・87内部hash一致。12W→12X native→12Y/Zの同名入力/共通helper各10メンバー計30/30 hash一致。参照接続13380頂点・13378quad・26756辺、全辺2面。
- 12X offline 200条件を元12V/W保存座標から独立再計算し保存数値差0、共通20 baseline座標一致、端点中点最大差4.76837158203125e-7。native保存200姿勢から静的辺/面警告・新規警告identity・体積・加算予測差を独立再計算、数値差最大2.220446049250313e-14、警告不一致0。加算予測差最大9.5367431640625e-7、ゼロ強度40姿勢完全一致、体積差最大.8552620513033737%。保存BVH総出現80、各姿勢の件数を12Vの保存集合と照合、追加/削除0の記録、native側全pair集合は保存されておらず同一identityの独立再計算なし。12W72 replay完全一致は保存報告のみ。
- 12Yのsweep320・weight/control144、12Zの3段階468、計932報告行を再集計。12Yで重み対照48行、12Zで12Y対応baseline90行のtriplet一致。12Y新規pair保存リスト66条件/1528出現の件数・index範囲・共有頂点除外を確認。90度屈曲25度外転の非ゼロ32条件で新規面警告80/BVH854。no-trim候補BVH851→806、新規147/削除192。12Z mixed 1964→1944、新規161/削除181、辺1364→1161・面502→325。いずれも採用変更なし。
- 12Y保存preview54配列、12Z保存preview60配列（段階間重複あり）から辺/面警告を再計算し不一致0。12Yのsweep18配列は同条件保存rest使用、他36配列は変更候補rest未保存のため12Y元rest代理（研究報告のrest差最大2.384185791015625e-7）。12Zは12Xゼロ強度rest使用、12Y元rest6条件は対応12X座標完全一致。12Z段階間の重複baseline12配列完全一致。全native姿勢座標が保存されているわけではなく932報告行すべての独立座標再計算とはしない。12Yの8モデル影響数histを再集計し各2748/13380頂点が4超、最大12、BLEND再抽出なし。12Z保存16補正配列の有限性・形状・非零supportを確認、solverやJacobian再計算なし。
- S02/R04/R08へ限定姿勢での加算予測成立、深屈曲での回帰、集計改善と新規identity、旧ウェイト予算実験と現行モデルの区別を追記。Blender・BVH再生成・BLEND再読込・人体外観・連続運動・engine受入なし。A53目録digestを親検索目録と照合。A54非公開目録・検索目録追加保存、再取得2/2バイト一致。327検索ラベル・339取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A53からの差分）
- 現行研究HEAD `292be7b3979f9ac8d8258abc91863b11402451f8`、[13E deltoid partition](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/292be7b3979f9ac8d8258abc91863b11402451f8/docs/geometry_lab/GL_RIG_13E_DELTOID_PARTITION_20261208.md)。研究報告では128 native姿勢、既存三角筋変位の3分割、同強度再構成差最大3.5762786865234375e-7、静的/新規BVH警告0でも新規辺警告2〜5、元キーと分割キーの同時有効化防止未実装。Library一覧で13E ZIP候補確認、実物未監査。次回13A以降を依存順に監査。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。12Dは新しい手掛かりなし、再検索せず保留。


## Archive 差分監査 A55 — 2026-12-08 JST

- 追加差分 [13A](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/9d1a04cb7ed233469bfd1e4d13141e6d38f2d09d/docs/geometry_lab/GL_RIG_13A_KNEE_LOCALIZATION_20261208.md) / [13B](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/9d1a04cb7ed233469bfd1e4d13141e6d38f2d09d/docs/geometry_lab/GL_RIG_13B_KNEE_WEIGHT_DESIGN_20261208.md) / [13C](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/9d1a04cb7ed233469bfd1e4d13141e6d38f2d09d/docs/geometry_lab/GL_RIG_13C_KNEE_STRUCTURE_20261208.md) の3研究ID/3 ZIPを実物監査。研究記録確認累計329 ID（326+3、歴史的全件再集計なし）。当初固定52件は51監査済み・12D未解決。追加差分13Fまで9 ID中6監査済み、13D/E/Fの3 ID未監査。
- 3 ZIPの公開サイズ・件数一致、全102メンバーCRC、内部99/99 SHA256SUMS一致。公開外側SHA256未記載のため取得digestを非公開目録に登録。編集候補BLEND12件。12X native/12Y/12Z原本3 ZIPのA54目録digest・CRC・内部hash119/119一致。13A←12Z、13B/C←13Aの共通入力・コード等40メンバーhash一致。参照接続13380頂点・13378quad・26756辺、全辺2面。
- 13A局所化90・膝補正162、13B210、13C150の計612保存報告行再集計。12Z→13A42、13A→13B36、13A→13C24の対応基準triplet一致。13A局所化全90行の地域別合計整合、膝単独候補249全て膝同士、複合時の膝同士498は股関節補正後も不変。13A全強度補正で辺1065→735、面369→216、BVH1814→1877、新規144/除去81。13Bの4案すべて新規警告、保存score・選択条件・地域bin/valence集計一致。13C後方pivotはBVH1170→933、新規486/除去723、新規辺15・面24。2.5%節長移動の保存数値一致。dense/sparseは既存頂点移動で新規接続なし。13Cコードの元は13Aであり不採用13Bを積層しない。BLEND内の継承署名は保存記録のみ。
- 保存56配列中52を独立NumPy再計算（13A16、13B30、13C6）、辺/面警告不一致0、対応8座標完全一致。13Aは12Xゼロrest代理、13C pivotは13B baseline rest代理（保存rest driftあり）。13C loop4配列は候補自身のrest未保存のため警告再計算対象外。13A anchor4配列の保存辺/面identity一致、BVH392出現のindex範囲・共有頂点除外・新規/除去集合整合。BVH再生成なし。13A補正可能support283/274に対し実非ゼロ変位31/33、最初の監査assertは両者同一視で失敗、条件修正後全件再実行成功。solver/native/BLEND再読込/外観/連続運動/engine受入なし。R04/R08へ局所化と構造候補の知見追記。正式採用変更なし。
- A54目録digestを親検索目録と照合。A55非公開目録・検索目録保存、再取得2/2バイト一致。330検索ラベル・342取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A54からの差分）
- 現行研究HEAD `9d1a04cb7ed233469bfd1e4d13141e6d38f2d09d`、[13F back contours](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/9d1a04cb7ed233469bfd1e4d13141e6d38f2d09d/docs/geometry_lab/GL_RIG_13F_BACK_CONTOURS_20261208.md)。研究報告では既存12T relief再利用、3追加キー、120 native評価、combined/adaptive各新規辺1出現、外観改善限定。Library一覧で13F ZIP候補確認、実物未監査。次回13D/E/Fの肩・背面研究を依存順に監査。12Dは新規手掛かりなし、保留維持。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。


## Archive 差分監査 A56 — 2026-12-08 JST

- 追加差分 [13D](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ccb33af625c856f96f222e3569f22f9a0f86a993/docs/geometry_lab/GL_RIG_13D_SHOULDER_MORPHOLOGY_20261208.md) / [13E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ccb33af625c856f96f222e3569f22f9a0f86a993/docs/geometry_lab/GL_RIG_13E_DELTOID_PARTITION_20261208.md) / [13F](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ccb33af625c856f96f222e3569f22f9a0f86a993/docs/geometry_lab/GL_RIG_13F_BACK_CONTOURS_20261208.md) の3研究ID/3 ZIPを実物監査。研究記録確認累計332 ID（329+3、歴史的全件再集計なし）。当初固定52件は51監査済み・12D未解決。追加差分13Gまで10 ID中9監査済み、13Gの1 ID未監査。
- 3 ZIPの公開サイズ・件数一致、全129メンバーCRC、内部126/126 SHA256SUMS一致。公開外側SHA256未記載のため取得digestを非公開目録に登録。編集候補BLEND12件。12X native・12T原本2 ZIPの既存目録digest・CRC・内部74/74 hash一致。13D/E←12X、13F←13Eの共通入力/コード各10メンバー計30/30 hash一致。参照接続13380頂点・13378quad・26756辺、全辺2面。BLEND内のキー継承・12T relief移植の署名は保存報告/コード読取であり再抽出なし。
- 13D60、13E128、13F120の計308保存報告行再集計。研究間基準24行、13D fairing→13E old_half 8行のtriplet一致。70保存座標（30+16+24）の各variant固有rest基準辺/面警告および新規辺/面identityを独立NumPy再計算し不一致0。30静的比較の体積百分率差最大2.220446049250313e-14、最大変位差0。研究間対応6座標完全一致。13E等強度分割32対照のtriplet一致、保存再構成差最大1.1920928955078125e-7、姿勢差最大3.5762786865234375e-7。等強度の全配列や分割キー座標は保存されていないため差そのものの独立再計算なし。元キーと分割の同時使用防止未実装。13F地域gain4件の式再計算差0、combined/adaptive各新規辺1。全308行の保存BVH件数0だが独立BVH再生成なし。S02/S04へ再利用・分割・制約の知見追記。Blender・BLEND再読込・人体外観・連続運動・engine受入なし、採用変更なし。
- A55目録digestを親検索目録と照合。A56非公開目録・検索目録保存、再取得2/2バイト一致。333検索ラベル・345取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A55からの差分）
- 現行研究HEAD `ccb33af625c856f96f222e3569f22f9a0f86a993`、[13G torso transition](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ccb33af625c856f96f222e3569f22f9a0f86a993/docs/geometry_lab/GL_RIG_13G_TORSO_TRANSITION_20261208.md)。研究報告では既存driver管理の体型制御2項目を再利用、固定設定の残差1キーを生成、60 native評価、追加警告なしだが視覚改善極小。Library一覧で13G ZIP候補確認、実物未監査。次回13G以降の新規差分を監査。12Dは新規手掛かりなし、保留維持。
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。


## Archive 差分監査 A57 — 2026-12-08 JST

- 追加差分 [13G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/ccb33af625c856f96f222e3569f22f9a0f86a993/docs/geometry_lab/GL_RIG_13G_TORSO_TRANSITION_20261208.md) の1研究ID/1 ZIPを実物監査。研究記録確認累計333 ID（332+1、歴史的全件再集計なし）。固定52件は51監査済み・12D未解決。追加差分13Gまで10/10実物監査。今回最終再取得時の現行研究HEADは13Gと一致。これは現時点の取得可能差分に追いついたという意味であり、歴史的全資産の完全性・全研究の独立再現を保証しない。
- ZIPの公開サイズ32404808 bytes・件数35一致、全35メンバーCRC、内部34/34 SHA256SUMS一致。公開外側SHA256未記載のため取得digestを非公開目録に登録。編集候補BLEND4件。13F原本ZIPのA56目録digest・CRC・内部43/43 hash一致。13G←13F共通入力/コード10/10 hash一致。参照接続13380頂点・13378quad・26756辺、全辺2面。
- 60保存報告行の全条件被覆と集計を検証。base/raw/smoothed辺警告199/198/198、面/BVH0、新規辺/面/BVH報告0。13Fとの共通基準12報告行一致・2保存座標完全一致。12保存姿勢（2体型、3mode、rest/sidebend）を固有rest基準で独立NumPy再計算し辺/面および新規警告不一致0。6静的比較の体積百分率差最大2.220446049250313e-14、raw/smoothed最大変位差の再計算誤差最大1.0743134246787855e-10。保存RMS比から4体型の減少率32.7687–34.1929%を再集計。実際の残差キー座標やゲート、拡散過程は保存されていないため独立再生成なし。固定絶対設定(+.5,-.5)専用残差、driver管理キーの直接代入失敗とobject propertyへの修正、視覚改善極小をS02/S04に追記。残差で追加の警告数改善なし。BLEND再読込・Blender/BVH再実行・人体外観・連続運動・engine受入なし。正式採用変更なし。
- A56目録digestを親検索目録と照合し前回読戻し2件も再確認。A57非公開目録・検索目録保存、再取得2/2バイト一致。334検索ラベル・346取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A56からの差分）
- 現行研究HEAD `ccb33af625c856f96f222e3569f22f9a0f86a993`（13G）変更なし。最新Library一覧にも13H以降の候補を確認せず。CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 再取得し変更なし。新規CI・指示・統合なし。
- 次回は現行HEAD差分確認から開始し、新規研究・新規資産・未解決項目への具体的手掛かりがあるときのみ追加監査。12Dは新規手掛かりなし、既知範囲の反復探索を行わない。差分なしの場合は監査記録の無意味な増殖・原本の反復検証を避け、現状維持とする。


## Archive 差分監査 A58 — 2026-12-08 JST

- A57の研究HEADから現行HEAD `5ca6f8aee008d69412e5212c4a6713de077b6545` への比較で新規公開記録 [13H](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/5ca6f8aee008d69412e5212c4a6713de077b6545/docs/geometry_lab/GL_RIG_13H_TORSO_BASE_20261208.md) の1件を確認し実物監査。研究記録確認累計334 ID（333+1、歴史的全件再集計なし）。固定52件は51実物監査・12D未解決。追加差分は確認した13Hまで11/11実物監査。
- ZIP公開サイズ59208717 bytes・41メンバー一致、CRC・内部40/40 SHA256SUMS一致。公開外側SHA256なし、取得実物digestを非公開目録へ登録。編集候補BLEND8件（両方4・側方のみ4）。13F原本ZIPの既存目録digest・CRC・内部43/43 hash一致。共通9メンバーのhash完全一致。参照接続13380頂点・13378quad・26756辺、全辺2面。
- 保存80報告行の全条件被覆・集計照合。基準/前方/側方/両方の辺警告42/49/42/49、面各14、BVH各0、前方/両方で新規辺各7。13Fとの共通基準12報告行と2保存座標一致。保存16姿勢（2体型×4variant×rest/forward）を固有rest基準で独立NumPy再計算、辺/面・新規identity件数不一致0。8静的比較の体積百分率差最大2.220446049250313e-14、最大変位差0。別inspect restは基準rest一致、追加姿勢に数えない。全4体型の保存記録で両方support825–837、体積+2.262942–2.759445%、側方+1.282819–1.727862%、相対キー変位最大誤差5.960464477539063e-8。相対キー・support・BLEND再読込は保存報告/コードのみ確認、独立再抽出なし。13Hのコードは13Fを入力とし13G残差を積層しない。側方候補は警告増加なしでも個別外観評価未完了、採用変更なし。S02/S04索引へ追記。native Blender/BVH再生成・外観・連続運動・engine受入なし。
- A57目録digestを親検索目録と照合。A58非公開目録・検索目録保存、再取得2/2バイト一致。335検索ラベル・347取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A57からの差分）
- CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。新規CI・指示・統合なし。12Dは新規手掛かりなし、反復探索せず保留。次回もHEAD差分から開始し、新規証拠のみ監査する。


## Archive 差分監査 A59 — 2026-12-08 JST

- A58研究HEADとの差分 [13I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/a696dac43084a9d3426332b469d3a78686f165de/docs/geometry_lab/GL_RIG_13I_LONGITUDINAL_PROFILE_20261208.md) 1件を実物監査。研究記録確認累計335 ID（334+1、歴史的全件再集計なし）。固定52件は51監査済み・12D未解決。追加差分は観察13Iまで12/12実物監査。
- ZIP公開サイズ33331010 bytes・39メンバー一致、全CRC・内部38/38 SHA256SUMS一致。公開外側SHA256なし、取得実物digestを非公開目録へ登録。編集候補BLEND4件。13F/13H依存ZIPの既存目録digest・CRC・内部83/83 hash一致。両親との共通9メンバー×2 hash一致（同一メンバーの対照重複あり）。参照接続13380頂点・13378quad・26756辺、全辺2面。
- 80保存報告行の全条件被覆・集計一致。全4modeで辺42/面14/BVH0、新規警告0。13F共通12行・2座標、13H共通40行・8座標完全一致（対照間重複あり）。16保存姿勢を固有rest基準で独立NumPy再計算、辺/面・新規identity件数不一致0。8静的比較の体積百分率差最大3.3306690738754696e-14、最大変位差0、support一致。
- 保存46×89前面ray grid 16件の縦2階差RMS（既存定義の部分格子）を独立再計算し誤差0。full減少率36.265115–40.949868%、flank減少率6.659532–9.800927%。full support256–258、体積差-0.013334〜-0.011258%、相対キー変位最大誤差2.9802322387695312e-8は保存報告のみ（全4体型）。ray cast・Gaussian filter・残差生成・BLEND再抽出は未実施。13F基準と13H側方候補を比較、棄却前方/両方を積層しない。視覚改善極小、側方輪郭はより明確でも自然さを保証しない。S02/S04に追記。正式採用変更なし。Blender/BVH再生成・外観・連続運動・engine受入なし。
- A58目録digestを親検索目録と照合。A59非公開目録・検索目録保存、再取得2/2バイト一致。336検索ラベル・348取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A58からの差分）
- 現行研究HEAD `a696dac43084a9d3426332b469d3a78686f165de`（13I）。CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。新規CI・指示・統合なし。12Dは新規手掛かりなし、反復探索せず保留。次回もHEAD差分から開始し新規証拠のみ監査する。


## Archive 差分監査 A60 — 2026-12-09 JST

- A59研究HEADとの差分 [13J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/e6e64626cf184ae4ac12630f57300a45e3ad3ce4/docs/geometry_lab/GL_RIG_13J_PROPORTION_SCREEN_20261208.md) 1件を実物監査。研究記録確認累計336 ID（335+1、歴史的全件再集計なし）。固定52件は51監査済み・12D未解決。追加差分は観察13Jまで13/13実物監査。
- ZIP公開サイズ59281660 bytes・41メンバー一致、全CRC・内部40/40 SHA256SUMS一致。公開外側SHA256なし、取得実物digestを非公開目録へ登録。保存候補BLEND8件、4体型評価のうち2体型のみ保存。13F/13I ZIPの既存目録digest・CRC・内部81/81 hash一致。13F/13Iとの共通9メンバー×2 hash一致（同一メンバーの対照重複あり）。13Fが生成依存、13Iは来歴参照。参照接続13380頂点・13378quad・26756辺、全辺2面。
- 80保存報告行の全条件被覆・集計一致。base/smallhead/largehead/longleg/shortlegの辺・面・BVH候補は77/38/4、77/38/4、77/38/12、68/35/0、82/41/14。大頭の新規BVH8、短脚の新規辺5・面3・BVH10。13F/13I共通基準8行×2と2静止座標×2一致（重複対照）。保存20静止配列から全高・最大変位・静的辺/面警告を独立NumPy再計算し差0。非rest60条件は座標なし、報告集計のみ。保存骨格proxy比の算式差0、指定倍率との最大差3.310416007984429e-7。脚span/全高は基準44.948–50.304%、長脚46.703–52.054%、短脚43.049–48.395%。長脚の全高+3.9415–4.3700%、最下端Z変位-.319835〜-.288475 model units。短脚は逆方向、頭部変更でも全高約±.91%。身長と比率、床面アンカーを分離する必要。13Fを元とし13G–I実験形状を積層しないことをコードで確認。bind/key再抽出・BLEND再読込・native/BVH再生成・外観・連続運動・engine受入なし。S04/R04へ知見追記。正式採用変更なし。
- A59目録digestを親検索目録と照合。A60非公開目録・検索目録保存、再取得2/2バイト一致。337検索ラベル・349取得経路。原本・現行研究枝・実行環境枝・採用モデル無変更。

### 横断観察（A59からの差分）
- 観察時の現行研究HEAD `e6e64626cf184ae4ac12630f57300a45e3ad3ce4`（13J）。CBDK-A `b478d2e2494b49d003bddd57637b0891ccbbc492`、B/C/D #125 revision35 paused/R31、DIL `4e76906257d1fb7ad91611e44835476ec302b622`、runtime枝 `8d076bde2d4d8a9cf0cb374a4dd478903ffcd516` 変更なし。新規CI・指示・統合なし。12Dは新規手掛かりなし、反復探索せず保留。次回もHEAD差分から開始し新規証拠のみ監査する。


## 外部ストレージ実運用受入 — A60補足（2026-12-09 JST）

通常の人体研究・採用判断とは別の受入。ドットによる移行台帳の報告は元508件、完全一致4件除外、504資産・4,109,749,161 bytes、65 Drive保存単位の照合、5サンプル再取得。全504件の再ハッシュは行わない。現行研究側の[既存受入記録](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/c65bf4b2d11a9782da88b41da44b92678c99dc12/docs/geometry_lab/GL_STORAGE_DRIVE_ACCEPTANCE_20261209.md)とは独立した追加実証。

- Drive上のprivate research_lookup CSV・migration manifest JSON・READMEを取得。研究ID GL-RIG-13K、13F（再生成入力）、13J（参照）から保存単位を解決。13F/Jは異なる独立volumeから目録指定memberを抽出、13Kはdirect ZIP。2 volumeのSHA256は移行台帳一致、元ZIP3/3のSHA256は研究別目録一致、合計142,573,861 bytes、内部123メンバーCRC合格・展開完了。ChatGPT既存添付は復元入力に使っていない。13K direct行のmember欄には元ファイル名も入っているため、空欄だけで判定せずvolume種別・実体・元digestで直接/入れ子を識別する。13F/J/Kの公開研究記録、依存、ZIP件数・サイズを照合。13Kは[公開記録](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/5883e4b372ce03e60bde98fb547e39441896329e/docs/geometry_lab/GL_RIG_13K_ANCHORED_PROPORTIONS_20261209.md)。
- このセッションにはBlender常設なし、公式サイト直接取得はDNS失敗。既存Actions run 47605261753 artifact 15969165855から公式配布archiveを取得し、SHA256 8d3be07d2bc412b502c6bfe3cfe3e22195a4164076867da987ce148d73c27946、Blender 4.4.3 build 802179c51ccc一致・実起動。取得後一時的な実行環境アクセスエラーを別の実行経路で解消。新規隔離作業ディレクトリでDrive復元物のみをモデル/コード入力とし、runtimeはActionsから取得。--factory-startup --disable-autoexec、隔離config/scripts/datafiles、ライブラリ/Python環境変数除去。公開runtime取得経路は有効期限2026-12-20 03:50 UTCで長期永続化未確認。
- 13F元4モデル・13K保存6モデルの合計10 BLENDをnative読込、13,380頂点・13,378quadの接続、64キー、152骨を確認、各neutral保存座標最大差0。13JはZIPと内容まで復元した参照資料でnative読込対象外。元13Fから13Kのbase_lower_muscle/small_longを既存変換・native変更手法で1条件新規生成、静止座標差0、4姿勢の辺/面/BVH件数はrest 0/0/0、neck_turn 0/0/0、reach 11/4/0、step 6/5/0で保存報告と完全一致。新規モデルを別名保存・再読込し座標、重み、キー、骨bind、driver path/expression署名の一致を確認。足裏最下端Z約-1.3177893443128141e-8。128条件の全面再現、人体/engine/連続接地の受入ではない。
- 新規成果として再生成BLEND・受入probe・native log・JSON証跡・SHA256SUMSを含む6メンバーのprivate acceptance ZIP（6,808,619 bytes）をDriveの既存Index and verificationフォルダへ新規保存。Drive metadataでサイズ・SHA256・parent・shared=false・所有者のみを確認、別ディレクトリへDriveから再取得、外側SHA256・内部5 hash・CRC一致。既存の軽量受入証跡とは別物。研究IDの追加・新候補採用・既存目録の上書きは行わない。

### 今後の保存・復元契約

1. 研究ID→private research_lookup/asset catalog→GitHub固定commit/README→依存閉包（生成入力と来歴参照を区別）→Drive保存単位とmember→元SHA256。directと独立volumeを区別し、連結・同名のみの置換はしない。
2. 新規作業ディレクトリへ復元し、ZIP path安全性・展開・必要入力を確認。固定Blender配布物のhashを確認、autoexec無効で読み込み、必要最小限のnative probeで再開可否を判定。hardcoded path調整は作業コピーのみ。既存保存結果の無意味な全面再検証はしない。
3. 新規研究ZIPは元ファイルを改変せずprivate Research packagesへ新規保存、研究ID/名前/bytes/SHA256/Drive ID/保存単位/member/依存ID/GitHub commitをprivate indexの追記版または差分台帳へ保存。Drive metadataのsize/hash/parent/privacyを確認、重要な節目は新規ダウンロード・展開でreadbackを検証。受入証跡はIndex and verificationへ区別して保存。公開GitHubにprivate URL/ID/geometry/画像/個別private hashを掲載しない。
4. 実証した代表依存鎖では6項目合格。全歴史資産の依存閉包・旧版別のruntime互換・大容量新規アップロード・runtimeの期限後復元は未検証。12D未発見、R42N/R45X間接証拠等の旧保留は維持。元ChatGPTデータの削除・共有変更・正式採用・現行研究枝の編集なし。容量削減済みとは扱わない。将来の削除判断は依存・復元・runtime永続化の確認済み範囲を別途区切る。
