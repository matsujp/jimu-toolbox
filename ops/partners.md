# 紹介（アフィリエイト）枠の運用

- 設定：`_data/partners.yml`。`enabled: false` のあいだはどのページにも出ない。
- 表示場所：front matter に `partner: billing` があるページ（請求書ツール、請求書・印紙・支払条件の解説）。ツールは `_layouts/tool.html`、解説は `_layouts/guide.html` から `_includes/partner-box.html` を読み込む。
- 有効にする手順（提携承認後）
  1. `items` に name／desc／url を入れる（desc は提携先の公式情報で確認できることだけ。誇大表現・根拠のない数字は書かない）。
  2. `enabled: true` にする。
  3. `privacy.md` の「アクセス解析・広告について」に、参加している紹介プログラム名を書く。
  4. PC 1280px／スマホ 390px で表示を撮影して確認してからマージ。
- 「広告」ラベルと注記は景品表示法（ステマ規制）のため消さない。リンクには rel="sponsored" が付く。
- 候補：freee（公式パートナー・アフィリエイト）、マネーフォワード クラウド、Misoca など。登録はけいさん本人（無料・口座情報が必要）。
