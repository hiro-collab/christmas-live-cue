# 公開前の確認

GitHub Actions は配布 ZIP の中のアプリを展開して、盤面・主要キー・Esc 暗転・再接続の回帰テストと、投影反転の操作ファジングを実行します。ファジングは固定シードで操作の順番を変えます。失敗ログのシードと操作列から再現できます。 CI の表示レイアウト検査は Linux Chrome の 1440 px ウィンドウで実施します。狭い画面の文字の見切れやフォント差は別途確認します。 現行版で確認済みの差は、Linux CI で鐘の T（切替順送り）の英語ラベルが枠を超えることです。この既知項目だけ警告にし、T キー自体の動作とほかのキーの見切れは引き続きテストします。

GitHub Pages には **main で両テストが成功したときだけ**、検証したファイルそのものを公開します。PR と `ci/**` ブランチではテストだけを実施し、公開ページには触れません。テストはブラウザ上の操作を確認するもので、プロジェクター実機と音声の同期は対象外です。

Chromium の自動操作をローカルで再確認する場合：

```sh
python -m pip install playwright==1.62.0
python -m playwright install chromium
python tests/orientation-fuzz.py Christmas-Live-Cue.zip
```

失敗したシードだけを試す場合は、たとえば `--seeds 831 --screens test-evidence` を追加します。既存の演目操作のテストは `node tests/keyboard-layout.cjs <組み立て済みアプリの file:// または https:// URL>` で走らせます。

## Versioning the distribution

The first explicitly numbered ZIP is `1.0.0`. For a new release, bump the
`christmas-live-cue-version` meta value in the packaged `Start.html` and
regenerate the adjacent `VERSION.txt` from it (just the number and a newline).
The launch and operator badges use that meta value; no badge is drawn in the
projection. The Pages staging check rejects a ZIP whose two identifiers differ.
Use the same version for a Git tag if publishing a release on GitHub.
