# 時短ラボ（無料の事務ツール）

請求書・見積書の作成と、源泉徴収税・消費税・日割り・支払期日の計算ができる無料ツール集。
公開URL: https://matsujp.github.io/jimu-toolbox/

登録なし・ブラウザだけで使えます。入力した内容はサーバーに送られず、計算はすべてブラウザの中で行います。

## ツール一覧

| ツール | できること |
|---|---|
| [請求書・見積書・領収書の作成](https://matsujp.github.io/jimu-toolbox/tools/invoice/) | インボイス制度の記載事項に対応。PDFで保存・印刷。 |
| [源泉徴収税の計算](https://matsujp.github.io/jimu-toolbox/tools/withholding/) | 報酬から源泉徴収税額と手取りを計算。逆算も。 |
| [消費税の計算](https://matsujp.github.io/jimu-toolbox/tools/consumption-tax/) | 税込⇔税抜、10%・8%、端数処理を選べます。 |
| [日割り計算](https://matsujp.github.io/jimu-toolbox/tools/prorate/) | 月額の家賃・報酬・料金を日数で按分。 |
| [支払期日の計算](https://matsujp.github.io/jimu-toolbox/tools/due-date/) | 「月末締め翌月末払い」から期日を出す。土日祝に対応。 |
| [収入印紙の判定](https://matsujp.github.io/jimu-toolbox/tools/stamp-duty/) | 領収書の印紙はいくら？税抜判定・PDF・カード払いに対応。 |
| [営業日の計算](https://matsujp.github.io/jimu-toolbox/tools/business-days/) | 「5営業日後」の日付や期間の営業日数。土日祝・年末年始を除外。 |
| [和暦・西暦の変換](https://matsujp.github.io/jimu-toolbox/tools/wareki/) | 令和・平成・昭和と西暦を変換。年齢・干支の早見表つき。 |
| [単価の計算](https://matsujp.github.io/jimu-toolbox/tools/rate/) | 目標の手取りと経費から、時給・日単価・月単価を逆算。 |
| [家事按分の計算](https://matsujp.github.io/jimu-toolbox/tools/kaji-anbun/) | 家賃・電気代・スマホ代などの経費にできる額を、面積・時間の割合から計算。 |

- [事務の解説一覧](https://matsujp.github.io/jimu-toolbox/guides/)：請求書・見積書・領収書の書き方、源泉徴収、収入印紙、支払条件の読み方など
- [請求管理のExcelテンプレート](https://matsujp.github.io/jimu-toolbox/templates/)：請求台帳の無料版をダウンロードできます
- [時短ラボのブログ](https://matsujp.github.io/jitan-lab/)：ひとり社長の仕事を速くする、コピーして使えるプロンプトとメール文例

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
