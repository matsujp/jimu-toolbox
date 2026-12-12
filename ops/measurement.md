# 計測と検索登録

値を `_config.yml` に入れてマージするだけで有効になる。空のあいだは何も出力しない。

| 設定 | 入れる値 | 取得方法（本人作業・無料） |
|---|---|---|
| `search_console_verification` | Search Console「HTMLタグ」の content の値 | https://search.google.com/search-console → URLプレフィックス `https://matsujp.github.io/jimu-toolbox/` → HTMLタグ |
| `bing_verification` | Bing Webmaster の msvalidate.01 の値 | https://www.bing.com/webmasters（Search Console から取り込みも可） |
| `goatcounter_code` | GoatCounter のサイトコード | https://www.goatcounter.com/signup（無料・Cookieなし） |

- `search_console_verification` という名前にしているのは、jekyll-seo-tag が `google_site_verification` を空でも出力してしまうため。
- GoatCounter を有効にしたら、`privacy.md` の「アクセス解析・広告について」に「GoatCounter（Cookieを使わないアクセス解析）を利用」と追記する。
- 登録後、Search Console で `sitemap.xml` を送信する。
