# Geometry Lab — 研究知識逆引き索引 A08

2026-12-06 JST。履歴の置換ではなく研究課題から根拠へ到達するための索引。20項目（造形10、リグ8、検証2）。元の研究ID・採否を変更しない。既存復旧記録6ページ、別系列README、最新研究記録を参照。過去の報告からの要約であり、人体実験の独立再実行なし。非公開データや固有座標なし。

## 読み方

課題のキーワードで該当行を選び、元の研究IDと検証条件・不採用理由を確認する。候補・暫定対照・採用・不採用を区別する。数値や手法を新しい入力にそのまま適用しない。元研究の条件が異なる場合は再評価する。現在の研究地点は[Archive README](README.md)から確認する。

| 知識ID | 課題・検索語 | 元研究 | 根拠 | 当時の知見・判断 | 再利用時の条件 |
|---|---|---|---|---|---|
| S01 | 骨盤・大腿・分岐／エッジフロー | R41C/O/Q, R44O/X/Y/Z | [R40B–41](SHAPE_R40B_41.md) / [R44–45A](SHAPE_R44_45A.md) | 追加支持ループ・辺回転・格子変更だけでは折れを改善せず、R44Oの同座標辺回転でSubD2最大ねじれ14.08→42.87°。R44Zは数値改善でも後方のくぼみにより不採用。 | 位置・間隔・接続を共同設計し、ケージと評価面を分離。元境界を固定した対照を用意する。 |
| S02 | 局所平滑化／量感・輪郭 | R42C/F/Q/R/T/U, R43C/M | [R42–43](SHAPE_R42_43.md) | 断面誤差や合成スコア改善が面ねじれ・暗い遷移の悪化と両立した。R42T/Uは多数試行でも視覚改善なし。 | 局所ねじれ・外形・独立視覚条件を併用。既知の探索範囲を理由なく反復しない。 |
| S03 | 照明と造形の切り分け | R43H | [R42–43](SHAPE_R42_43.md) | 同一形状で照明変更により平均輝度119.9→170.4。対角方向だけの平均画像差0.0144階調。 | 固定カメラ・固定照明で候補比較。形状を変えない照明対照を別に置く。MatCap実機は別検証。 |
| S04 | 部位の独立構成・接続 | R44G–J/P/S/U/V | [R44–45A](SHAPE_R44_45A.md) | 独立断面・場融合・ロフトにより形状候補を作れたが、位相成立後も絞り・ねじれ・陰影が残った。 | 連結・境界・Eulerだけを採用条件にしない。側面と前後特徴線、遷移面を評価。 |
| S05 | 手作業の知識とループ除去 | R45F–H | [R45B–46J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md) | 過去のループ挿入・緩和コード再利用と閉ループ除去を比較。後方の折れ改善後、側方量感回復G02を暫定対照とした。元の手操作順は未復旧。 | 既存手順をまず取得し、除去と追加を比較。残存座標固定の対照から量感を戻す。 |
| S06 | 逆Subdivision／輪郭制御 | R45K–Q | [R45B–46J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md) | 線形Subdivision影響列を独立摂動で検証し、境界つき正則化逆問題に利用。Q02の肩腕連成は同じガイド誤差を約90%減らした。 | 隣接領域も制御に含める。活性最小値の変化、拘束、同じガイドへの適合と外部精度を区別。 |
| S07 | 制御点密度と特徴量 | R45N/T, R46D–F | [R45B–46J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md) | 既存リングで改善できる場合があり、追加密度の利益は限定。R46Eは2ピークと同ガイド誤差改善を達成しても遷移のねじれ・筋状隆起で不採用。 | 密度増加前に現制御空間を試す。合成fixtureで表現能力を調べ、実モデルの全域不可能とは推論しない。 |
| S08 | 手指分岐／局所フレーム | R45R | [R45B–46J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md) | 急な側枝フレーム回転は大きな折れを発生。曲がった中心線に沿い徐々に断面フレームを回転すると局所ねじれが減少。 | 断面フレームの輸送を連続化。接続成立と見た目・親指の解剖学を別確認。 |
| S09 | 顔・眼・口／局所パッチ | R45U–Z, R46A–H | [R45B–46J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md) | 特徴ループ単独では角の凹み、直接ガイドはねじれ、眼球縮小はR45X比較の交絡。R46Hは遷移帯を残した独立チャートを比較候補に保持。 | 固定サイズ・同カメラで対照。局所極値・断面・遷移帯を評価。局所調整が停滞すれば広い特徴チャートへ。 |
| S10 | 頭部・全身／接続帯 | R45S, R46I/J | [R45B–46J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/research/geometry-lab-infrastructure-20261129/research/organic_shape_phase213/README.md) | 閉鎖・向き・正体積が成立しても交差なしではない。R46Jの幅広接続帯は評価面seam角度を改善したが顎下の筋とケージねじれにより不採用。 | 元ケージ保持と評価後接続を別検査。seamの対応と子辺を追跡し、視覚も確認。 |
| R01 | 前腕・肘／ねじりと屈曲 | 05T–W, 06B–D | [05R–Z](GL_RIG_05R_Z.md) / [06](GL_RIG_06.md) | 肘中心線平滑化だけでは末端がずれる（05U）。端点拘束、DQと局所補正で改善した限定試験あり。DQサンプル増加単独では圧縮改善なし。 | 手・胴のアンカーを固定し、ねじりと屈曲の役割を分離。補正キーの有効姿勢と補間を検証。 |
| R02 | ボーン再適合／connected bone | 07G | [07A–U](GL_RIG_07.md) / [人工回帰コード](code/connected_bone_refit.py) | 親tailと子headの連動により端点変換が二重適用。旧記録は30本ずれ、10本反転、修正後62本整合。 | 更新前の端点を保存し一貫して変換。階層・接続・軸向き・再読込を別検査。 |
| R03 | 肩甲帯・鎖骨・階層 | 06G–I/L/Y, 07M | [06](GL_RIG_06.md) / [07A–U](GL_RIG_07.md) | 鎖骨自動化は限定基準に残るが、肩甲骨代理・強い移管は表面変形悪化。親付け替え漏れで伸びが増大。 | 目標方向の補償だけで採用しない。依存グラフ評価、親変更回帰、肩形状と変形を確認。 |
| R04 | 股関節・膝・足首／ウェイト | 06J/K/R/S/T, 07N–Q, 08N | [06](GL_RIG_06.md) / [07A–U](GL_RIG_07.md) / [08N](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/e20c800f16f5006936aaec0023e6a3d58a8fb3e9/research/geometry_lab/GL_RIG_08N_WHOLE_BODY_SCREEN.md) | 支点だけの移動・狭すぎる移行・過剰移管は悪化することがある。07Nの控えめな調整を静的比較基準。膝補正の断面改善は圧縮・伸長悪化と両立。08N全身screenの限定13姿勢ではraw最小辺比が股関節90度 .17778、膝105度 .17422、nativeでも各 .44032/.40666。次の優先部位として下肢を選定（候補採用なし、07N維持）。 | 支点/ウェイト/形状を分離し、外転・屈曲・左右・複合動作を評価。断面指標を体積と呼ばない。07O–Qの既存膝研究とR08の08J辺分解を再利用し、同一候補掃引を反復しない。最大ウェイトで割り当てた領域・閾値・直接回転は診断用であり解剖学的境界/ROM/品質順位ではない。 |
| R05 | 手首・指／ウェイトと接触 | 06V/W, 07F/H–L | [06](GL_RIG_06.md) / [07A–U](GL_RIG_07.md) | 離散的割当は極端な伸び。滑らかな割当と親指保護は限定改善。指先距離を減らしても指腹接触とは限らない。 | 指間漏れ、深い屈曲、局所体積、指腹接触を別検証。 |
| R06 | FK/IK／初期姿勢と拒否 | 06N/O | [06](GL_RIG_06.md) | 中立から直接切替で膝面反転、曲げたFK初期値で限定成功。細すぎる膝面・逆向き・許容差外は拒否と復元。 | 到達性・ポール・姿勢連続性と状態復元を確認。静止試験をGUIや連続動作受入としない。 |
| R07 | 接地・支持／幾何と物理 | 06P/Q, 07R–U | [06](GL_RIG_06.md) / [07A–U](GL_RIG_07.md) / [支持領域コード](code/contact.py) | 支持凸包と一様密度重心は幾何近似。足先拘束・骨盤連動で限定改善したが食い込みとずれが残る。 | 静止・整数フレーム・サブフレーム・動力学を区別。実荷重/摩擦/足圧を保証しない。 |
| R08 | 肩のウェイト識別・支点感度 | 08G, 08H(2試行), 08I/J/K/L/M | [08G](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/GL_RIG_08G_GRAPH_CONTOUR.md) / [08H-1](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/GL_RIG_08H_WEIGHT_TRANSFORM.md) / [08H-2](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/GL_RIG_08H_FOLD_WEIGHT_FACTORIAL.md) / [08I](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/GL_RIG_08I_PIVOT_SENSITIVITY.md) / [08J](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/8a226bbd76322b5d2cf953bc2ea701d752d76e58/research/geometry_lab/GL_RIG_08J_EDGE_DECOMPOSITION.md) / [08K](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/00c8a16152e5d7fa3465ddb388a5f140d5808007/research/geometry_lab/GL_RIG_08K_QUAD_FLOW.md) / [08L](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/7ab28d8e7e12823fab5e588801d07d1ec059f08e/research/geometry_lab/GL_RIG_08L_SURFACE_TRANSFER.md) / [08M](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/afdb313d002f107c5efd5b3cd7fd7b768f968894/research/geometry_lab/GL_RIG_08M_WEIGHT_SUPPORT_LOOPS.md) | 腕のみの姿勢で対象2骨のskin matrixがほぼ同一。仮想支点下方移動はBVH候補を減らすが、鋭い折れは解消しない。08Jの正規化LBS辺分解では限定243 severe edge-pose instancesでウェイト差項の投影が変換項に逆向き。右側の有界最適化はraw down85最小辺比を改善したがnative最小比はわずかに悪化、BVH総数不変、視覚改善小。08Kは局所2quadの辺回転200案中1案のみ条件通過。保存5姿勢のraw頂点は不変だがnativeでは接続依存補正により頂点が移動し、一部指標悪化、外観改善なし。08Lでは元三角面への投影と全shape key・ウェイトの重心座標補間を比較。rest guardを通過してもraw圧縮や外観の実質改善なし、影響数が増加。08Mの追加160頂点/quadによる支持ループは元頂点とshape keyを保持したがnativeの補正応答を変え、既存頂点だけの08J最適化より優位でなく不採用。 | 変換差・姿勢の識別力・辺のウェイト勾配の寄与を先に調査。辺の変換項・ウェイト差項を分離する。ただし分解は代数的診断であり独立形状やトポロジー無関係の証明でない。raw改善をnative/外観改善と混同しない。異なる辺の比率比較を頂点変形の改善と混同せず、接続依存モディファイアも検査。単独辺回転・小幅平滑化を繰り返す根拠なし。三角面上の点への投影は双方向表面距離やSubD極限面の保存証明でない。属性転写の対象・除外項目（UV等）を記録。追加頂点の指標と旧辺の端点間距離を分離し、補正の回帰を確認。肩の小幅探索は停止し、異なるpatch/rest-form/weight共同設計または明確な必要性がある場合に再開。候補未採用。 |
| V01 | 実機・独自数値・ゲーム互換 | 05R/X–Z, 06A/B, 08D/E | [05R–Z](GL_RIG_05R_Z.md) / [06](GL_RIG_06.md) / [08E](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/GL_RIG_08E_EXPORT_SKINNING_AUDIT.md) | 独自Catmull–Clark、模擬API、実機Blender、Unity実機は異なる証拠。補正/体積維持を切ったraw LBSもUnity受入そのものではない。 | 評価モードと依存・実機版を固定。公式基準と実際のモデル慣行、影響数と外観を分ける。 |
| V02 | 交差・再現性・採用判定 | 06C, 07E/G, 08I | [06](GL_RIG_06.md) / [07A–U](GL_RIG_07.md) / [限定SATコード](code/exact_tri.py) | 限定SAT/BVHの候補数、CRC、再読込一致は互いに別。候補0でも連続衝突、全領域、人体精度、外観の保証なし。 | 手法・除外条件・姿勢・評価領域・独立再実行を記録し、数値合格で採否を自動決定しない。 |

## 再利用コードの入口

- [汎用コード控え（公開側）](code/)：exact_tri.py、contact.py、test_recovered_geometry.py、connected_bone_refit.py。適用範囲・依存・実行手順は各ファイルとArchive READMEに従う。
- [前腕人工実験](../forearm_twist_synthetic.mjs) / [寸法基準](../anatomical_reference.mjs)：人工対照・記述統計であり、実人体の関節軸や採否を直接決めない。
- [現行研究のREADME](https://github.com/mibesamiti-png/Chappy-Blender-DevKit/blob/aa17f28612ff84dbcc9ce990f050c5c5cb45faa1/research/geometry_lab/README.md)：既存Blender runtime復元経路、研究進行と現行制約の入口。
- 元の人体研究スクリプト群は非公開側の研究ID別共通検索目録を検索。コード控え、実物照合済みZIP、後続由来証拠、未確認を区別し、記載された元ファイル名で保管先を探す。元ZIPや私有コードを新規公開しない。

## 更新条件

新しい知見、失敗理由、適用条件が既存行を変更する場合のみ追記・修正。新しい実験が旧知見を支持しただけなら研究記録側を参照し、同じ教訓を増殖させない。索引を一括読込する必要はない。検索語→知識ID→根拠研究→必要な資産の順に取得する。
