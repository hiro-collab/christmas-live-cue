# 鐘が当たった瞬間を外部ツールで使う（試作）

鐘の**舌が鐘の内壁に衝突した時だけ**、投影アプリから `bell:strike` を受け取れます。矢印キーを押した時や、閃光ボタンを押した時の通知ではありません。今回の試作は **`experiment/bell-strike` ブランチ限定**です。通常の公開ページと配布ZIPは変えていません。試作用のアプリ本体にも、音声再生・HTTP送信・WebSocketは入っていません。

## 試す：Windowsの別プロセスで鳴らす

このブランチをダウンロード・展開し、フォルダーのルートで実行します。Python 3.9以降とChromeを使用します。追加のPythonパッケージは不要です。

```powershell
py -3 experiments/bell-strike/build-preview.py _bell-preview
py -3 experiments/bell-strike/player.py _bell-preview
```

1. Chromeで、ターミナルに表示された `http://127.0.0.1:8765/` を開きます。
2. **クリスマス版を開く**を押します。開いたアプリで投影窓を開き、**鐘**を選んで投影を開始します。
3. 操作盤で左右の矢印を押します。舌が内壁に当たると、別のPythonプロセスがWindows標準の `winsound` で短い試験音を再生します。ターミナルに受信時刻が出ます。Escで暗転すると新しい衝突通知は止まります。再生済みの音の余韻を止める機能はありません。

手持ちの音に差し替える場合は `--wav "C:\path\to\bell.wav"`（PCM WAV）を付けます。受信だけ見るなら `--dry-run` を付けます。音量はWindows側で調整してください。試作プレイヤーは一音ずつで、次の音が前の余韻を切ることがあります。強さは信号に含めますが、試験音の音量にはまだ反映しません。終了はターミナルで Ctrl+C。ほかのアプリとポートが重なる時は `--port 8766` のように変更できます。

## 連携する人へ：本体の口は1つだけ

アプリを開いた**最初の窓（操作盤になる窓）**で、JavaScript から登録します。下は同一オリジンの親ページで試作版を開いて接続したあと、または自分のビルドに追加したスクリプトから使う例です。投影窓を開き直しても、操作盤が同じなら登録は残ります。操作盤を再読み込みすると再登録が必要です。

```js
const dispose = appWindow.ChristmasLiveCue.onBellStrike(cue => {
  // ここから先は用途別のアダプター。コールバック内では重い処理をしない。
  console.log(cue.sequence, cue.side, cue.impulseNs);
});
// 連携を終えるとき: dispose();
```

| フィールド | 意味 |
| --- | --- |
| `type` / `version` | `"bell:strike"` / `1` |
| `sequence` | 操作盤のセッション内で増える番号。再読込で1に戻る。過去のイベントの再送はしない |
| `simulationTimeSec` | 物理計算で接触を求めた時刻（秒）。演目のリセットで戻る |
| `detectedAtMs` | ブラウザが衝突を検出した時刻（`performance.timeOrigin + performance.now()`、ミリ秒）。実際の投影や発音の時刻ではない |
| `impulseNs` | 衝突の力積（ニュートン秒）。発音の強さへの割り当ては受け取り側で決める |
| `side` | 鐘のローカル座標での `"left"` / `"right"`。投影の反転設定には影響されない |

> [`strike-api.js`](strike-api.js) が本体の入口、[`player.html`](player.html) が任意の送信側、[`player.py`](player.py) が別プロセスの受信側です。サンプルは同じPC内のHTTPで値を渡しますが、これは本体の仕様ではありません。TouchDesigner、OSC、その他の連携は同じ入口から別アダプターに付け替えられます。この試作はTouchDesigner接続を含みません。

試作サーバーは `127.0.0.1` のみで待ち受け、付属のページと試作アプリだけを配信します。別のWebサイトからそのまま使うサーバーではありません。ローカル試作のまま使い、外部に公開しないでください。

## 遅延を確かめる

- ターミナルの `eventToReceiveMs` は、**衝突検出から別プロセスが受信するまで**の参考値です。`playRequestedAtMs` は非同期の Windows API 呼び出しが成功して戻った直後の時刻、`eventToPlayRequestMs` は衝突検出からそこまでの差です。これらのプロセス間の差は壁時計を比較する参考値で、時計の補正や精度の影響を受けます。`playCallDurationMs` は `perf_counter_ns()` で測る API 呼び出し自体の所要時間です。いずれもスピーカーの発音時刻ではなく、音の完了を待つ値でもありません。無音モードの音声関連項目は `null` です。
- 映像とのズレを見るには、観客の位置から投影とスピーカー音を**同じカメラ・マイク**で収録します。複数回鳴らし、映像上の接触フレームと音の立ち上がりの差を見ます。補正の前に、中央値とばらつきを分けて確認します。プロジェクターや音声出力機器によって結果が変わるため、現時点で同期は保証しません。
- 開発用テスト：`python -m pip install playwright` と `python -m playwright install chromium` のあと、`python tests/bell-strike.py`。通常は無音で、矢印操作 → 実際の衝突 → 別プロセスの受信を検証します。Windowsで音も出すテストは `--with-audio`。

Windows の Chrome と可視ポップアップを使い、各イベントと測定結果を保存する例です。テスト専用の一時プロファイルを使用します。`--chrome` を指定した場合、Playwright 用 Chromium の追加ダウンロードは不要です。

```powershell
python tests/bell-strike.py --with-audio --headed --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe" --report output/playwright/bell-windows.json
```

Windows での実行結果と未確認事項は [WINDOWS-VALIDATION.md](WINDOWS-VALIDATION.md) を参照してください。

### 参照

- [Python標準ライブラリ：winsound](https://docs.python.org/3/library/winsound.html)
