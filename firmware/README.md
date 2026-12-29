# Keyboard40 ZMK

ZMK v0.3.0、ターゲットは `seeeduino_xiao_ble`、シールドは `keyboard40`。Plus SKU 102010672のポート番号を明記した `controller_interface.py` と、KiCadと共有する `switch-centers.csv` からシールドを生成する。

```sh
python3 firmware/generate_layout.py
west init -l config
west update
west zephyr-export
west build -s zmk/app -b seeeduino_xiao_ble -S studio-rpc-usb-uart -- -DSHIELD=keyboard40 -DZMK_CONFIG="$PWD/config"
```

`west init` をこのリポジトリのルートで実行すると、依存リポジトリがルートに展開される。GitHub Actionsは同じ設定でビルドする。

| 操作 | 初期割り当て |
|---|---|
| Fn1（右2u） | Esc行に数字、A行にJIS記号、Z・X・Cにカンマ・ピリオド・スラッシュ |
| Fn2（↑の右） | Esc〜BSにF1〜F12。Home/End、PgUp/PgDn、Delete、メディア操作。ZでCaps Word |
| Fn1 + Fn2 | Q〜TでBLEスロット1〜5をWindows設定で選択、Y〜Pで同じ5枠をmacOS設定で選択 |
| Fn1 + Fn2、A／S | USB出力を選択してWindows／macOSへ切替 |
| Fn1 + Fn2、D／F | 出力選択を保ったままWindows／macOSへ切替 |
| Fn1 + Fn2、G | USB経由のZMK Studio編集をアンロック |
| Fn1 + Fn2、H／J／K | 選択中のBLEペアリング情報消去／UF2ブートローダー起動／再起動 |
| 物理の無変換／変換 | Windowsは無変換／変換、macOSは英数／かな。OS側で日本語キーボードを設定 |

BLEのWindowsとmacOS操作は同じ5プロファイルを使う。ホストごとに別スロットでペアリングする。USBのOS自動判定は未実装。ZMK v0.3.0では標準機能が確認できず、USBではA／SとD／Fで操作する。実機で、Studio書込み後の設定保持、USB/BLE両接続、44キー全数、同時押し、IME、充電中のスリープと復帰を確認する。

[ZMKのUSBホストOS判定の議論](https://github.com/zmkfirmware/zmk/issues/2553)

USB判別モジュールの候補も確認した。cormoran版は専用ZMKフォークを要求し、判定閾値は実測キャプチャで検証されていない。rafaelromao版はWindowsの明示判定が未実装。初号機への採用条件は、標準Studioの動作と実際のWindows／macOS端末での接続検証。USBの手動切替は現行キーマップで使用できる構成とした。

[cormoran版](https://github.com/cormoran/zmk-feature-os-detection) · [rafaelromao版](https://github.com/rafaelromao/zmk-os-detection)

最終レビュー版のUF2は `outputs/keyboard40/Keyboard40_test.uf2`。Zephyr 3.5.0／Zephyr SDK 0.16.4でビルドし、nRF52840用UF2ファミリー、開始アドレス0x27000、821ブロックを検査した。USB、BLE 5プロファイル、ZMK Studio、GPIOマトリクスがビルドで有効。設定データはnRF52840内部フラッシュに保存する。SHA-256は `ab3ff4d0fc39d0e1c968637b217e57d0365350322d3dd06343dcf720d07dcd69`。実機動作は試作時に確認する。
