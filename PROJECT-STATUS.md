# Keyboard40 製造準備状況（Rev E）

**判定は発注保留（CAD・PCB・ファームウェア設計および SLA 薄肉・嵌合対策は完了。残りは工場再見積もり・実部品確認・自宅試作）。** Choc V2 を初号機とする。共用 PCB は組立時に Choc V2 または 5 ピン MX の一方のソケットを選ぶ。ケースとプレートは方式ごとに分ける。

| ゲート | 状態 | 確認結果と未決事項 |
|---|---|---|
| 1 要件・構成 | CAD確定 / 実物待ち | 44 キー、12u×4 段、19.05 mm、Choc V2、2 層 FR-4 1.6 mm、手はんだ、XIAO Plus と保護付き 1S LiPo。0° の一体ケースに USB-C の長円開口 1 箇所。Choc 用 2u スタビとキーキャップは購入型番による適合確認が必要 |
| 2 回路・部品 | 設計完了 / 現物待ち | KiCad ERC はエラー・警告 0。KiCad ネットリストと PCB の 191 端子・59 ネットを照合。認証資料で XIAO nRF52840-Plus の工事設計認証番号 R 222-257139 を確認。購入品現物表示、アンテナ離隔、LiPo の PCM・極性・充電条件、機構部品の在庫と生産状態を確認後に通過 |
| 3 PCB・プレート | 設計完了 / 現物待ち | 2 層 PCB を配線済み（KiCad 9 DRC エラー・警告 0 件、未配線 0 件、Choc プレート DRC 0 件）。Rev E で 4 点の M2 穴を **2.80 × 2.30 mm 横長スロット**へ更新し、配線最小クリアランス 0.788 mm（>0.50 mm）を `verify-design.py` で確認済み。製造に進むにはフットプリントと購入型番の照合、ケーブル固定、KiCad 9 最終 DRC 再確認、電池・RF を含む実装レビューが必要 |
| 4 実寸・SLA 監査 | CAD解消 / 実物待ち | 参考 PG1353 モデル 44 個と PCB・プレートを B-Rep で検査し、共通体積は 44 箇所で 0.0000 mm³、XY 中心差は最大 0.00005 mm。Rev E ケースで Rev D 監査の薄肉箇所（USB-C 縁 0.37–0.42→**1.020 mm**、ボスカラー 0.50→**0.90 mm**、XIAO レール 1.40→**1.80 mm**）と塗装後嵌合不足をすべて解消し、閉じた 1 シェル（4,102 三角形）および 2D マスキング図面を作成済み。JLC3DP 再見積もり（警告ゼロ・2D 承認図）、採用品のソケット・スタビ・キーキャップ・プラグ実寸、全打鍵ストローク、RF を確認後に通過 |
| 5 自宅試作 | 着手可能 | Rev E のレビュー用 STL（`outputs/keyboard40/Keyboard40_Case_RevE_review.stl`）を出力済み。自宅 3DP で組み付け、打鍵、USB プラグ嵌合、塗膜補正、M2 長穴・インサート保持を確認する |
| 6 発注 | 保留 | 仕入先別の数量表と SPINE 同梱比較を作成済み。試作の合否を反映した版で Gerber・STEP・STL を凍結し、JLC3DP 2D 承認図と発送条件を揃えた実見積もりを突き合わせて発注する |

## 形状と充電（Rev E）

- 素地外寸 **239.30 × 86.90 × 21.80 mm**、塗装後公称外寸（片面 0.10 mm 仮定）**239.50 × 87.10 × 22.00 mm**。下段に XIAO と電池。ケース成型時点で傾斜 0°。外側上辺（C1.10）と USB-C（C0.35）を軽く面取り。
- 物理トグル用の開口と底面リセット穴は廃止。内部で電池コネクタを外し、リセット／UF2 復旧はケース分解後に XIAO 本体のパッド／ボタンで操作する。
- 固定は M2 ねじ（平ワッシャー併用推奨）＋防振シリコーンワッシャー（内径 φ5 mm・外径 φ7 mm 級）＋一体圧縮止めカラー（φ5.00 mm・肉厚 0.90 mm・段差 0.45 mm）。PCB 側 H1〜H4 を **2.80 × 2.30 mm 長穴**とし、9600 Resin ±0.3% 収縮（209.50 mm 間で ±0.629 mm）を X 方向 ±0.80 mm・Y 方向 ±0.30 mm で吸収する。XIAO 位置決めリブは幅 1.80 mm へ補強済み。基板下の絶縁材・保持材と配線のストレインリリーフは USB 挿抜荷重をかけて確認する。
- 503048 800 mAh 級の SPINE モデル（50.00 × 30.50 × 5.30 mm）は 66.00 × 38.00 × 5.50 mm の枠に入る（片側余裕 8.00／3.75 mm、厚さ余裕 0.20 mm）。被覆・PCM・配線と厚さ公差を含む納入保証が必要。塗装前の部品座をマスクし、電池に組付け圧を加えない。
- 塗装は片面公称 0.10 mm・最悪 0.20 mm を予算化した。素地内寸 232.80 mm（片側 1.10 mm）により、最悪条件（両面各 0.20 mm 塗装＋−0.3% 収縮＋PCB +0.20 mm）でも幅余裕 **0.902 mm（片側 0.451 mm）**を確保。USB-C スロートは素地 10.40 × 4.40 mm（塗装後公称 10.20 × 4.20 mm、最悪 9.80 × 3.80 mm）、端面陥没素地 0.65 mm（有効嵌合公称 **5.90 mm**、最悪 **5.60 mm ≥ 5.50 mm**）。マスキング範囲と吊り点候補は `case/masking-and-hanger-drawing.svg` に図面化した。

[Seeed XIAO資料](https://wiki.seeedstudio.com/XIAO_BLE/) · [認証証明書のアーカイブ](https://github.com/OxMarco/Quiesco/blob/main/compliance/xiao-nrf52840-plus/certificates/102010672-TELEC.pdf) · [JLC3DP 9600 Resin仕様](https://jlc3dp.com/help/article/photosensitive-9600-resin)

## 成果物

- **PCB・回路・プレート**: `hybrid-route-review.kicad_pcb`（M2 長穴更新済み）、`matrix-study.kicad_sch`、`plate-fit-study.kicad_pcb`、`plate-mx-fit-study.kicad_pcb` は KiCad 9 のレビュー図面。製造用 Gerber / STEP はゲート通過後に出力する。
- **ケース・2D 図面**: `case/review.scad`（Rev E ソース）、`outputs/keyboard40/Keyboard40_Case_RevE_review.stl`（検証済み閉メッシュ）、`case/masking-and-hanger-drawing.svg`（JLC3DP 提出用 2D マスキング・吊り点指示図面）。
- **自動検証**: `verify-design.py`（SLA 薄肉・最悪公差・M2 スロットクリアランス・下段非干渉の総合検証）、`case/verify-mesh.py`（閉メッシュ・USB-C 最小壁厚スキャン）。
- **ファームウェア**: `config/` と `firmware/` は ZMK v0.3.0 用。Fn 層、OS 別レイヤー、BLE 5 スロット切替、ZMK Studio 設定を格納し、XIAO ターゲットの `outputs/keyboard40/Keyboard40_test.uf2` をビルド・検査済み（GitHub Actions 自動ビルド対応）。USB OS 自動判定は未実装。USB/BLE の実機動作は試作時に確認する。
- **調達**: `procurement/` および `outputs/keyboard40/Keyboard40_Procurement.xlsx` は発注数量と見積もり比較。SPINE 同型電池に置き換えた試算は ¥20,044（JLCPCB 追加送料が ¥0 なら ¥19,044）。
