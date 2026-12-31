# JLCPCB PCB 単独発注ガイド（Keyboard40 Rev E）

このディレクトリの `Keyboard40_RevE_PCB_JLCPCB_Gerbers.zip` をそのまま JLCPCB にアップロードして発注できます。

## アップロードファイル

- **`outputs/keyboard40/Keyboard40_RevE_PCB_JLCPCB_Gerbers.zip`**（54 KB・全 9 ファイル）
  - 銅箔: `F_Cu.gtl`, `B_Cu.gbl`
  - レジスト（ソルダーマスク）: `F_Mask.gts`, `B_Mask.gbs`
  - シルク: `F_Silkscreen.gto`, `B_Silkscreen.gbo`
  - 外形・スタビ切り欠き: `Edge_Cuts.gm1`
  - ドリル（PTH / NPTH 分離・長穴ルートコマンド対応）: `PTH.drl`, `NPTH.drl`

## JLCPCB 推奨発注設定（最安・手はんだ前提）

| 項目 | 設定値 |
|---|---|
| Base Material | FR-4 |
| Layers | 2 |
| Dimensions | `230.6 × 78.2 mm`（自動認識値を確認） |
| PCB Qty | 5（最小ロット） |
| Product Type | Industrial / Consumer electronics |
| Different Design | 1 |
| Delivery Format | Single PCB |
| PCB Thickness | **1.6 mm** |
| PCB Color | 任意（最安は Green） |
| Surface Finish | HASL (with lead) または LeadFree HASL（手はんだしやすい） |
| Outer Copper Weight | 1 oz |
| Confirm Production file | No（または必要に応じ Yes） |
| PCB Assembly (PCBA) | **OFF**（全手はんだのため不要） |
| Stencil | **OFF**（ペースト開口なし・手はんだ） |

## 事前検証済み項目（KiCad 9.0.9）

- **KiCad 9 DRC（厳格モード）**: エラー **0 件**・警告 **0 件**・未配線 **0 件**
- **回路図ネットリスト照合（`check-netlist.py`）**: 191 端子・59 ネット **100% 一致**
- **ソルダーマスク層**: `F.Mask` / `B.Mask` 両面出力済み（ダイオード D1〜D44・44 キー Choc/MX パッド・J2 15 端子すべて開口）
- **Rev E M2 取付長穴（H1〜H4）**: `2.80 × 2.30 mm` NPTH 長穴（`NPTH.drl` 内にルート加工コマンド出力済み、既存配線クリアランス最小 `0.788 mm`）
- **ビア仕様**: 87 箇所すべて `φ0.30 mm`（JLCPCB 標準追加料金なし）

## 再生成コマンド

```sh
python3 export-jlcpcb-pcb.py
```
