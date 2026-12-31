# Keyboard40

44 キー（12u × 4 段・19.05 mm ピッチ）のワイヤレス／USB-C 両対応 40% カスタムキーボード設計リポジトリです。初号機は **Choc V2** を採用し、共用 2 層 PCB（組立時に Choc V2 または 5 ピン MX のいずれかを実装）、**Seeed XIAO nRF52840 Plus**、保護回路付き 1S LiPo（SPINE 共用 503048 800 mAh 級）、**ZMK v0.3.0** ファームウェア、一体型 SLA＋スプレー塗装ケースで構成しています。

---

## 現在のステータス（Rev E）

- **判定**: **発注保留**（CAD・PCB・ファームウェア設計、および Rev D 監査で特定された SLA 薄肉・塗装後嵌合・M2 公差課題の設計対策は完了。残りは工場再見積もり・実部品確認・自宅試作）
- **最新リビジョン**: **Rev E**
  - ケース素地外寸: `239.30 × 86.90 × 21.80 mm`（塗装後公称 `239.50 × 87.10 × 22.00 mm`、傾斜 `0°`、開口は背面 USB-C の 1 箇所のみ）
  - SLA 薄肉解消: USB-C 背面壁最小 `1.020 mm`（STL 高密度スキャン）、M2 ボス圧縮止めカラー半径方向 `0.90 mm`（φ5.00 / 下穴 φ3.20）、XIAO 位置決めリブ幅 `1.80 mm`（すべて 9600 Resin 推奨 `> 0.80 mm` をクリア）
  - 塗装後嵌合・公差対策: PCB 内壁余裕片側 `1.10 mm`（最悪条件でも全幅 `0.902 mm` 残余）、PCB M2 取付穴 `2.80 × 2.30 mm` 横長スロット化（9600 Resin ±0.3% の ±0.629 mm を吸収）、USB-C 素地 `10.40 × 4.40 mm`・陥没 `0.65 mm`（最悪有効嵌合 `5.60 mm ≥ 5.50 mm`）
  - PCB 配線: KiCad 9 2 層配線済み（191 端子・59 ネット一致、M2 長穴更新後も既存配線最小クリアランス `0.788 mm` > `0.50 mm` ルール）
  - ZMK ファームウェア: `outputs/keyboard40/Keyboard40_test.uf2` ビルド・検査済み（BLE 5 プロファイル・Windows/macOS 切替・ZMK Studio 有効、GitHub Actions 自動ビルド対応）

詳細は [PROJECT-STATUS.md](PROJECT-STATUS.md) および [case/SLA-AUDIT.md](case/SLA-AUDIT.md) を参照してください。

---

## 引き継ぎガイド（次に実施するアクション）

このリポジトリを引き継いで製造・試作へ進めるための手順です。

### 1. ローカル検証の再現（依存最小）

Python 3（標準ライブラリのみ）と OpenSCAD があれば、設計の健全性と成果物をそのまま再検証できます。

```sh
# 1. SLA薄肉・塗装最悪公差・M2スロットクリアランス・下段非干渉の一括検証
python3 verify-design.py

# 2. Rev E ケースSTLの再生成と閉メッシュ・USB-C最小壁厚スキャン
openscad -o outputs/keyboard40/Keyboard40_Case_RevE_review.stl case/review.scad
python3 case/verify-mesh.py outputs/keyboard40/Keyboard40_Case_RevE_review.stl

# 3. JLC3DP提出用 2Dマスキング・吊り点図面の再生成
python3 case/generate-masking-drawing.py
```

### 2. JLC3DP Rev E 再見積もりと 2D 承認図の確認

以下の 2 ファイルを JLC3DP へ提出し、9600 Resin と LEDO 6060 を同条件で比較します（詳細: [case/SLA-AUDIT.md](case/SLA-AUDIT.md), [procurement/REVIEW.md](procurement/REVIEW.md)）。

- 3D メッシュ: [outputs/keyboard40/Keyboard40_Case_RevE_review.stl](outputs/keyboard40/Keyboard40_Case_RevE_review.stl)
- 2D マスキング・吊り点指示図面: [case/masking-and-hanger-drawing.svg](case/masking-and-hanger-drawing.svg)

確認事項：
- Rev D で出ていた薄肉（Thin walls）警告が解消されていること
- マスキング対象（H1〜H4 穴・φ5.00 カラー・φ7.00 座面、USB-C スロート、XIAO/電池座面）の可否と追加費用
- 吊り点位置（第一候補: 内側底面 `X=22..84, Y=18..60 mm`）と未塗装痕の大きさ
- 塗装乾燥膜厚の目安または保証値

### 3. 実部品の確認と自宅 3DP 試作（ゲート 4・5）

- **XIAO nRF52840 Plus（SKU 102010672）**: 現物ラベルの技適番号 `R 222-257139`・版・アンテナ離隔を確認
- **機構部品実測**: Choc V2 スイッチ（Deep Sea Silent Mini 候補）・ソケット・2u スタビ・薄型 MX 軸キャップ・SPINE 503048 LiPo（PCM・被覆・極性・最大厚）・実 USB-C プラグブーツ
- **自宅 3DP 試作**: `outputs/keyboard40/Keyboard40_Case_RevE_review.stl` を出力し、全 44 キーの装着・2u 打鍵ストローク・M2 長穴＋平ワッシャー＋防振シリコーンワッシャー固定・USB 挿抜荷重・ZMK 実機動作（USB/BLE/Studio/充電）を確認
- **KiCad 9 最終確認**: `hybrid-route-review.kicad_pcb` を KiCad 9 で開き、M2 長穴化後の DRC 0 件を最終確認

### 4. 製造データ凍結・発注（ゲート 6）

試作の合否を反映した版で Gerber・STEP・最終 STL を凍結し、[procurement/REVIEW.md](procurement/REVIEW.md) および [outputs/keyboard40/Keyboard40_Procurement.xlsx](outputs/keyboard40/Keyboard40_Procurement.xlsx) に沿って SPINE 同梱条件で発注します。

---

## ドキュメント・リポジトリ構成

### 正本ドキュメント

| ファイル | 役割 |
|---|---|
| [PROJECT-STATUS.md](PROJECT-STATUS.md) | ゲート 1〜6 の進捗、判定、現行 Rev E 仕様と成果物一覧 |
| [case/SLA-AUDIT.md](case/SLA-AUDIT.md) | Rev D→Rev E の SLA 薄肉・塗装後嵌合・M2 公差の再監査結果と工場指示 |
| [case/REQUIREMENTS.md](case/REQUIREMENTS.md) | ケース Rev E の寸法・機構要件・塗装仕様・設計履歴 |
| [case/ASSEMBLY-REVIEW.md](case/ASSEMBLY-REVIEW.md) | Choc V2 全 44 キー B-Rep 組付け監査結果と実物検証チェックリスト |
| [DESIGN-REVIEW.md](DESIGN-REVIEW.md) | SPINE 共用 503048 LiPo、PCB 配線・M2 長穴化、技適確認結果 |
| [DESIGN.md](DESIGN.md) | Rev A〜C の初期設計経緯メモ（末尾に Rev D/E 解消要約あり） |
| [firmware/README.md](firmware/README.md) | ZMK v0.3.0 ビルド手順・キーマップ仕様・UF2 検査結果 |
| [procurement/REVIEW.md](procurement/REVIEW.md) | 調達数量・SPINE 同梱比較・各ベンダー確認事項 |

### 主な設計ソース・成果物・スクリプト

| パス | 内容 |
|---|---|
| `verify-design.py` | SLA 薄肉・最悪公差・M2 スロットクリアランス・下段非干渉の一括検証（標準ライブラリのみ） |
| `.github/workflows/design-audit.yml` | PR・push 時に `verify-design.py`・OpenSCAD STL 閉メッシュ／薄肉・2D 図面同期を自動検証 |
| `case/review.scad` | 一体ケース Rev E OpenSCAD ソース |
| `case/verify-mesh.py` | STL の閉メッシュ・単一シェル・USB-C 最小壁厚（≥ 0.95 mm）自動検証 |
| `case/generate-masking-drawing.py` | `case/review.scad` から 2D 工場図面 `case/masking-and-hanger-drawing.svg` を生成 |
| `case/masking-and-hanger-drawing.svg` | JLC3DP 提出用 2D マスキング・吊り点・断面図面 |
| `outputs/keyboard40/Keyboard40_Case_RevE_review.stl` | Rev E ケース検証済み STL（試作・再見積もり用） |
| `outputs/keyboard40/Keyboard40_RevE_PCB_JLCPCB_Gerbers.zip` | **JLCPCB 発注用 PCB Gerber＋ドリル ZIP**（KiCad 9.0.9 DRC 0件・7層＋PTH/NPTH分離） |
| `outputs/keyboard40/JLCPCB_PCB_ORDER_GUIDE.md` | JLCPCB 単独発注時の設定一覧・検証結果 |
| `export-jlcpcb-pcb.py` | KiCad 9 DRC 付き JLCPCB Gerber＋ドリル ZIP 生成スクリプト |
| `hybrid-route-review.kicad_pcb` | KiCad 9 2 層配線済み PCB（Rev E 2.80 × 2.30 mm M2 長穴・F.Mask/B.Mask 反映済み） |
| `hybrid-common-draft.kicad_pcb` / `hybrid-board.py` | 未配線共用 PCB 下書きと生成スクリプト |
| `matrix-study.kicad_sch` | KiCad 9 回路図（44 キー＋ダイオード＋XIAO＋LiPo＋J2） |
| `plate-fit-study.kicad_pcb` / `plate-mx-fit-study.kicad_pcb` | Choc V2 / 5 ピン MX FR-4 プレート検討データ（生成: `plate-study.py`） |
| `footprints/Keyboard40.pretty/` | カスタムフットプリント群（`M2_clearance.kicad_mod` は 2.80 × 2.30 mm 長穴） |
| `config/` / `firmware/` / `.github/workflows/zmk.yml` | ZMK シールド・キーマップ定義と GitHub Actions 自動ビルド |
| `outputs/keyboard40/Keyboard40_test.uf2` | ビルド・検査済み ZMK テスト用 UF2 ファームウェア |
| `outputs/keyboard40/Keyboard40_Procurement.xlsx` | 調達数量・SPINE 同梱比較ワークブック |
