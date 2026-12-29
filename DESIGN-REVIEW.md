# 共用LiPo・Choc V2 設計レビュー

## SPINEと共通化する電池

候補はSPINE Rev1.5b Variant Cの保護回路付き503048、3.7 V単セル、800 mAh級。SPINEの3D監査が使う上限モデルは50.00 × 30.50 × 5.30 mm。キーボードの66.00 × 38.00 × 5.50 mmの収納枠に置くと、部品を中央に寄せた場合に長手片側8.00 mm、短手片側3.75 mm、厚さの差0.20 mm。購入仕様として保証された最大寸法ではないため、届く品の被覆・PCM・端子の出張りを含めて照合する。Variant B用403048も寸法候補にできるが、注文時はSPINE側が実際に使う型番・2線の仕様に合わせ、各機器に1個ずつ使う。

- ケースの外寸は Rev E 塗装後公称 239.50 × 87.10 × 22.00 mm（素地 239.30 × 86.90 × 21.80 mm）、電池室の形状・寸法（66.00 × 38.00 × 5.50 mm）は維持。電池はマスキング済み座面への薄い固定材でずれを止め、ケーブルは PCB の突起と電池袋を避ける。ケーブルの長さとコネクタは購入品に合わせる。
- 電池下の床と固定材を含めた高さ3.90 mm、PCB下面12.80 mm。5.30 mmの503048で上面とPCB下面の公称間隔は3.60 mm。0.50 mmの余裕を引くと、上に重なるソケット・はんだが下へ突出できる寸法は3.10 mmまで。
- 1SのPCM付き電池をXIAOのBAT端子につなぐ回路。回路図のJ1-1が正極、J1-2がGND。購入してある機器と同じ色・ハウジングでも、実物の極性と最大充電電流を確認する。XIAOの内蔵充電はSeeed資料の約50 mA設定を基本候補とする。
- 台帳の503048/403048の商品代記録は¥694。キーボード旧予算の¥1,000との差は¥306。まとめて買う場合に電池の配送が別便に分かれるかはカート確認が必要。
- 1,200 mAh級の候補も収納枠に残る。モデル内の表示を変えて比較できる。

[SPINE Rev1.5b仕様](https://github.com/laft222/spine-hardware) · [SPINEの寸法監査ソース](https://github.com/laft222/spine-hardware/blob/main/cad/rev15b/audit_full_assembly.py) · [Seeed XIAO回路・充電設定](https://wiki.seeedstudio.com/XIAO_BLE/)

## 設計変更と確認結果（Rev D 初期配置 → 全配線完了）

- Choc V2 側だけ端子と補助ピンの左右を修正した。代表 SW1 を含む 44 箇所の中心の最大差は 0.00005 mm。全 44 箇所（Space / Fn1 の 90° 回転を含む）の PG1353 参考モデルで、PCB 基材および FR-4 プレートとの共通体積は各 0.0000 mm³。キャップ下面と採用品の位置は別途照合する。
- Choc の 2u スタビは OEM ねじ止め式の公開寸法を参考に、プレートと PCB に加工案を入れた（180° 反転配置）。Choc プレート DRC は 0 件。MX プレート／MX スタビ実寸整合は別途検証する。
- PCB の M2 穴 4 箇所を支持ボス位置に再配置し、支持ボスの円形包絡（φ7.00 mm）と裏面 SMD ランドに平面重なりがないことを確認した（最小クリアランス 0.255 mm）。
- KiCad 回路図（`matrix-study.kicad_sch`）に U1 の XIAO Plus と J1 の保護回路付き電池インターフェース、J2 の 15 端子ハーネスを追加した。
- 国内購入候補の XIAO Plus はスイッチサイエンスの SEEED-102010672、調査時 ¥1,944、在庫 100 個以上。認証証明書の確認結果は下節のとおり。

[Choc V2スタビ参考寸法](https://github.com/ymkn/ymknlibs/blob/784212ad0d6e44aef718399ea2340075690c043d/Switch/ymknlib_Switch_ChocV2.pretty/STAB_choc_2u_Screw.kicad_mod) · [XIAO Plus国内販売ページ](https://www.switch-science.com/products/10468)

## 配線・認証資料・Rev E 公差対策の更新（現行状態）

- J2 の 15 端子で XIAO Plus と PCB を接続する（14 マトリクス信号と GND。USB-C と充電回路は XIAO 本体を使用）。2 層配線済み PCB（`hybrid-route-review.kicad_pcb`）は KiCad 9 で **ERC 0 件、PCB DRC 0 件、未配線 0 件**を達成し、回路図 XML ネットリストと 191 端子・59 ネットが一致した（初期未配線段階のライブラリ参照警告 96 件・未配線 206 件は解消済み）。
- **Rev E 公差対策（M2 長穴化）**: JLC3DP 9600 Resin の ±0.3% 公差（左右ボス間 209.50 mm で ±0.629 mm）を吸収するため、H1〜H4 の M2 穴を φ2.20 mm 丸穴から **2.80 × 2.30 mm 横長 NPTH スロット**へ更新した（`footprints/Keyboard40.pretty/M2_clearance.kicad_mod`, `hybrid-board.py`, `hybrid-common-draft.kicad_pcb`, `hybrid-route-review.kicad_pcb`）。既存 1,135 配線への最小クリアランスは **0.788 mm**（厳格ルール 0.50 mm 以上）、87 ビアへは **1.391 mm**、基板端へは **0.350 mm** を `verify-design.py` で検証済み。ねじ頭下には M2 平ワッシャー併用を推奨する。
- 認証証明書では XIAO nRF52840-Plus、HW V1.0、SW 2025.02.13、R 222-257139、2,402〜2,480 MHz、10 mW、内蔵セラミックアンテナ 2.09 dBi を確認した。販売ページの SKU は 102010672。入手時に現物ラベルと版を照合し、認証条件内のモジュールを使う。ケース内の無線性能は完成組立で別途確認する。
- JLCPCB が公開する NPTH と配線間の最小値は 0.20 mm。KiCad 検査では外形および NPTH に厳しい側の 0.50 mm の銅箔クリアランスを適用した。配線の再生成に使う `route-clearances.py` は FreeRouting への Specctra 入力で穴・切り欠き・外形の禁止範囲を拡張する。KiCad で定義した穴寸法と外形は変えない。

[認証証明書](https://github.com/OxMarco/Quiesco/blob/main/compliance/xiao-nrf52840-plus/certificates/102010672-TELEC.pdf) · [JLCPCB製造能力](https://jlcpcb.com/capabilities/pcb-capabilities)

## 発注前に残る条件

現行は発注保留。CAD 上の干渉・配線・SLA 薄肉・塗装後公差は Rev E で解決済みだが、以下の実物・工場確認が残る。

1. XIAO 購入ロット現物の技適ラベル（R 222-257139）とリビジョン照合
2. 採用する電池・スイッチ／ソケット／2u スタビ／キーキャップ・USB プラグの実寸と全ストローク確認
3. JLC3DP への Rev E STL および 2D マスキング図面（`case/masking-and-hanger-drawing.svg`）再提出による薄肉警告ゼロ確認と 2D 承認図確定
4. 自宅 3DP 試作および実塗装ケースでの組付け・基板下配線保持・M2 固定・BLE/USB 実機動作検証
5. SPINE 同梱見積もりの確定と、試作結果を反映した Gerber / STEP / STL の製造データ凍結

公開されている参考モデルの結果を実物の承認には使わない。
