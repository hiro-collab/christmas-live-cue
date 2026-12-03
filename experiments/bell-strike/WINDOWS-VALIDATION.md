# Windows のポップアップ入口と別プロセス音声の確認

2026-12-03 UTC、`experiment/bell-strike` の `ffac8d17c9d493e7b3c6c9b087a891dba85cb4e4` を起点として実施。**Windows の別 Python プロセスから `winsound.PlaySound` へ短い PCM WAV の非同期再生要求を渡し、3回とも例外なく戻ることを確認した。スピーカーから実際に聞こえたかと、投影との同期は未確認。**

## 実行環境と入口

- Windows 11、ビルド 26300、Python 3.14.10、Playwright 1.65.3、Google Chrome 158.0.8127.107。
- 試験専用の仮想環境と Chrome の一時プロファイルを使用。既存の Chrome プロファイル・通常設定・音量設定は変更していない。
- `player.py` は別 OS プロセス。`127.0.0.1` の動的ポートで起動。試験音は同スクリプト生成の 0.5 秒、22050 Hz、モノラル、16-bit PCM WAV。
- 可視 Chrome で親ページの「クリスマス版を開く」をクリック → 開いたアプリで黒待機を選択 → 投影窓を開く → 鐘を選択 → 再生 → 左右の矢印キー → 実際の物理衝突 → 本体の購読コールバック → 任意の親ページから HTTP → 別 Python プロセス → `winsound.PlaySound`。再生に成功した3件はすべてこの経路で発生し、人工的な衝突通知や再生用 POST をテストから直接注入していない。
- テストの描画は SwiftShader を使用。実際のプロジェクター・本番 GPU 構成の試験ではない。

## 成功した確認

- 初期の黒待機中の矢印、静止からの投影開始では通知しない。
- 矢印操作後、実際の衝突だけが通知される。左右を変えると衝突側も変わる。
- 衝突データは凍結済みで力積は正、通し番号は受信側でも 1、2、3 と連続する。
- Esc で操作盤が `blackout`、投影窓の黒幕が表示される。黒待機中の矢印操作後も 650 ms の間、購読件数と親ページの受信件数が増えない。
- 購読を解除したテスト用コールバックだけが止まり、親ページの別の購読は引き続き受信する。
- 別プロセスの3件すべてが `play-requested`。`SND_FILENAME | SND_ASYNC | SND_NODEFAULT` で API 呼び出しが成功し、親ページにも HTTP 204 が返った。最終試験音には、暗転後に 650 ms の待機を設けている。暗転は新規信号を止めるもので、音の余韻を止める機能ではない。
- 別オリジンからの POST は 403。無音の回帰試験も成功し、音声の測定項目は `null`。

## ソフトウェアで測った区間

最終の可視ポップアップ・音声付き試験の結果。単位は ms。3件の短い動作確認であり、性能保証や多数回の遅延分布ではない。

| 区間 | 件数 | 最小 | 中央値 | 最大 |
| --- | ---: | ---: | ---: | ---: |
| 衝突検出 → テスト用購読コールバック | 2 | 0.60 | 0.65 | 0.70 |
| 衝突検出 → 別プロセスの JSON 検証後の受信時刻 | 3 | 1.06 | 1.18 | 1.32 |
| 衝突検出 → Windows API の成功復帰直後 | 3 | 1.24 | 1.62 | 4.05 |
| `PlaySound` 呼び出し自体 | 3 | 0.17 | 0.29 | 2.86 |

購読コールバックは解除前の2件、受信側は解除後も含む3件。プロセス間の値はブラウザーの `performance.timeOrigin + performance.now()` と Python の `time.time_ns()` による参考値。API 自体だけは単調時計 `perf_counter_ns()` で計測している。最初の API 呼び出しが最も長かったが、要因の特定はしていない。

生のイベント・環境バージョン・集計は [音声付き JSON](evidence/windows-audio-20261203.json) と [無音 JSON](evidence/windows-dry-run-20261203.json) に保存した。開始 URL、認証トークン、ローカル個人パスは含めていない。

## 再実行

Python と Playwright を用意したブランチのルートで実行する。

```powershell
python tests/bell-strike.py --with-audio --headed --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe" --report output/playwright/bell-windows.json
python tests/bell-strike.py --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe" --report output/playwright/bell-dry-run.json
```

今回の PC では `py -3` が Python を検出しなかったため、既存の Python 3.14 の絶対パスで試験専用 `.venv` を作り、その Python で実行した。システムの Python 登録は変更していない。隔離実行では受信プロセスの起動が完了せず、当該試験プロセスだけを終了して通常のユーザー実行環境で再実行すると成功した。待機の根本原因は未特定。

## 未確認と変更範囲

`PlaySound` の非同期呼び出し成功は、スピーカーの発音、可聴音量、音声出力先、波形の立ち上がり時刻を証明しない。音声収録や聴取確認はしていない。投影画面と実音の差、プロジェクターと音声機器の遅延、負荷や長時間動作のばらつきも未測定。TouchDesigner 接続も今回の確認対象には含めていない。

補足は検討用ブランチの別プロセスの計測、テスト、ガイド、試験証跡に限定。本体の衝突通知 API とビルド挿入ロジックには手を加えていない。本体への音声・通信・WebSocket・TouchDesigner の追加はなく、`main`、公開ページ、通常配布 ZIP に変更はない。
