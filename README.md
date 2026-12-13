# 事務の道具箱

請求書・見積書の作成と、源泉徴収税・消費税・日割り・支払期日の計算ができる無料ツール集。
公開URL: https://matsujp.github.io/jimu-toolbox/

## 構成
- Jekyll（GitHub Pages、`.github/workflows/pages.yml` で main への push 時に自動デプロイ）
- ツール：`tools/<slug>/index.html`（layout: tool）＋ `assets/js/<slug>.js`。計算はすべてブラウザ内。
- ツール一覧：`_data/tools.yml`（トップ・フッター・「ほかのツール」に自動反映）
- 解説記事：`_guides/<slug>.md`（`/guides/<slug>/`）。front matter に title / description / date（公開日）/ last_modified_at（更新日。内容を変えたら書き換える。サイトマップ・構造化データの更新日になる）/ tool。
- 共通：`assets/js/common.js`（金額整形、端数処理、日本の祝日計算）、`assets/css/site.css`
- OGP画像：`node scripts/make-og.js`（Playwright）。ブランドは `ops/brand/README.md`。

## ローカル確認
```
gem install jekyll jekyll-seo-tag jekyll-sitemap
jekyll build -d /tmp/srv/jimu-toolbox && (cd /tmp/srv && python3 -m http.server 8765)
# http://localhost:8765/jimu-toolbox/
```
