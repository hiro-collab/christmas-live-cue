# 投影Webアプリの共通仕様 / Projection Web App Baseline

演目は作品ごとに作り、起動・操作・配布の仕組みは使い回す。次の作品は白紙から作らず、[ハロウィン](https://github.com/hiro-collab/halloween-projection)と[クリスマス](https://github.com/hiro-collab/christmas-live-cue)の公開実装を出発点にする。

| 共通にする部分 | 作品ごとに作る部分 |
| --- | --- |
| 起動画面、日英切替、操作盤と投影の分離、本番用の黒待機、停止・再開、画質、配布ZIPとPC試用リンク | 演目の絵、素材、動き、照明、パラメーター、観客に見せたい演出とキーの組み合わせ |
| Start.html、同一URL内での日本語／English、見えるキー図、入力・フォーカスの扱い | シーン切替や暗転の安全を保ったうえで、その演目に必要な操作名・プリセット |

## 操作盤

- 「再生・暗転 → 現在の演出とキー図 → 折りたたんだ詳細設定」。詳細を開かなくても演奏でき、入力を受け付けた瞬間・現在の値・次に使う切替方式は混同しない。入力中には演奏キーを止め、入力欄にいても緊急暗転できるようにする。
- 本番で見せ場を作る機能だけを上のキー図に載せる。キーの表示名、物理キー、クリック操作、選択状態を一致させる。枠が足りないときは、録画・視点・細かい調整などをマウス専用にし、下段だけにショートカットを隠さない。通常のTab・Enter操作は維持する。
- ハロウィンの上から動き・色・文字、下に微調整という整理を参考にする。既存作品のキーは無断で一律に置き換えず、新作では共通操作を揃えてから空きキーに演目固有の見せ場を置く。
- ハロウィンの `web/i18n.js`、`web/window-safety.js`、`web/keyboard-performance.js`、`web/performance-api.js` は共通化の参照実装。APIの差や、作品ごとのEscの意味は確認してから取り込む。旧作の素材は土台に入れない。

## 出す前に確かめる

1. 入口と操作盤で日本語／Englishが見つかり、同じURLで切り替えられる。本番中に出力を止める操作には確認が出る。
2. Windows版Chromeで操作盤と投影窓が分かれ、黒待機から開始できる。再生、一時停止、暗転、復帰を両言語で試す。
3. 各演目で、代表的なキーを物理入力とキー図のクリックの両方から使う。下だけのマウス操作に演奏キーが残っていないこと、入力中やフォーカス離脱時の安全も確認する。
4. 公開ページは配布ZIPと同じビルドから生成する。ZIPは展開後にネットなしで起動でき、第三者の素材と権利表記を確認できる。
5. 実際に試した環境（PC、ブラウザ、プロジェクター実機の有無）を区別して記録する。

This is the shared release checklist, not a multi-app portal or a shared runtime yet. Test the actual distributable and browser entry point, not just the scene's developer preview.


## 同梱版を確認するテスト

クリスマスの操作盤にはブラウザで実際の入力を試す [回帰テスト](tests/keyboard-layout.cjs) があります。Windows版ChromeとNode.js 22以降で、展開した `Start.html` の完全な `file:///` URL、またはブラウザ配信の `https://` URLを引数にして `node tests/keyboard-layout.cjs URL` を実行します。起動後に別の検証用Chromeを使い、日英切替、各演目の上のキーと下の調整、暗転を確かめます。次の作品では同じ流れで演目ごとの期待値を差し替えてください。

## 配布版のソースを読む

`python tools/extract-source.py Christmas-Live-Cue.zip review-source` で、ZIPに埋め込まれたJavaScript・HTML・CSSを素材と分けて取り出せます。既存のファイルは上書きしません。

- `operator-window.js`：手元の操作盤、キー図、状態表示、投影窓へのキー入力の中継。
- `suite.js`：演目の読み込みと切替、再生・暗転、両窓の共通操作。読み込み中の入力も切替先のキー配置に従います。
- `scenes/winter/`：雪とヒイラギの描画・動き。`scenes/bell/`：鐘の描画・揺れ・光。
- `tests/keyboard-layout.cjs`：実際の投影窓を使い、キーとクリック、詳細表示、読み出した描画状態を照合。

現在はオフライン配布用にまとめたZIPが公開版の原本です。操作盤のテンプレート・スタイル・キー定義はまだ大きな1ファイルにあり、次に構成を見直すならここを分割するのが優先です。
