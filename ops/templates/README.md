# テンプレート販売（ひとり事業の事務台帳）

- 販売ページ：templates/index.html（/templates/）。価格・購入URL・特商法URLは `_config.yml` の `templates:`。
- 無料版：assets/files/seikyu-daicho-free.xlsx（請求台帳のみ。公開して配布）。
- 完全版（有料）：リポジトリには置かない。Drive「03_収益源/テンプレート販売」に保管。
- 作り直し：`python3 ops/templates/build_ledger.py 完全版.xlsx` ／ `python3 ops/templates/build_ledger.py 無料版.xlsx free`（openpyxl）。
- 画面の画像：LibreOffice で PDF にして `pdftoppm -r 150` で切り出し → assets/img/templates/*.webp。
- 販売開始の条件：特定商取引法に基づく表記を公開し、Stripe の Payment Link（購入後に完全版のダウンロード先へ）を作って `daicho_url` と `tokushoho_url` に入れる。

## 個人教室の月謝・生徒台帳（準備中・2026-12-14 立ち上げ予定）

- 作り直し：`python3 ops/templates/build_gessha.py 完全版.xlsx` ／ `python3 ops/templates/build_gessha.py 無料版.xlsx free`（openpyxl）。
- 完全版：はじめに・設定・コース・生徒名簿（200人）・月謝の入金（生徒×12か月、未納は赤）・振替・欠席・月次集計（グラフ）・生徒別。無料版：生徒名簿と月謝の入金（20人まで）。
- 完全版の xlsx はリポジトリに置かない。Drive「03_収益源/月謝・生徒台帳」に保管。
- 検算（2026-12-13、LibreOffice で再計算）：サンプル5人で年間の月謝 288,000、入金 246,000、期限超過の未納 42,000（6件）。
