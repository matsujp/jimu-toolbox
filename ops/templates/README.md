# テンプレート販売（ひとり事業の事務台帳）

- 販売ページ：templates/index.html（/templates/）。価格・購入URL・特商法URLは `_config.yml` の `templates:`。
- 無料版：assets/files/seikyu-daicho-free.xlsx（請求台帳のみ。公開して配布）。
- 完全版（有料）：リポジトリには置かない。Drive「03_収益源/テンプレート販売」に保管。
- 作り直し：`python3 ops/templates/build_ledger.py 完全版.xlsx` ／ `python3 ops/templates/build_ledger.py 無料版.xlsx free`（openpyxl）。
- v1.2（2026-12-13）：「入金予定」シート（支払期日の月ごとの入金予定・入金済・未入金・期日超過、年度の1月〜翌年3月）、確定申告用の「決算書の転記」シート（売上の税込・税抜、源泉徴収税の合計、経費を青色申告決算書の科目順に）、「はじめに」に年度の切り替えを追加。画面の画像 assets/img/templates/daicho-payment.webp・daicho-kessan.webp。
- 画面の画像：LibreOffice で PDF にして `pdftoppm -r 150` で切り出し → assets/img/templates/*.webp。
- 販売開始の条件：特定商取引法に基づく表記を公開し、Stripe の Payment Link（購入後に完全版のダウンロード先へ）を作って `daicho_url` と `tokushoho_url` に入れる。
