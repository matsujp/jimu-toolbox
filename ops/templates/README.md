# テンプレート販売（ひとり事業の事務台帳）

- 販売ページ：templates/index.html（/templates/）。価格・購入URL・特商法URLは `_config.yml` の `templates:`。
- 無料版：assets/files/seikyu-daicho-free.xlsx（請求台帳のみ。公開して配布）。
- 完全版（有料）：リポジトリには置かない。Drive「03_収益源/テンプレート販売」に保管。
- 作り直し：`python3 ops/templates/build_ledger.py 完全版.xlsx` ／ `python3 ops/templates/build_ledger.py 無料版.xlsx free`（openpyxl）。
- v1.2（2026-12-13）：「入金予定」シート（支払期日の月ごとの入金予定・入金済・未入金・期日超過、年度の1月〜翌年3月）、確定申告用の「決算書の転記」シート（売上の税込・税抜、源泉徴収税の合計、経費を青色申告決算書の科目順に）、「はじめに」に年度の切り替えを追加。画面の画像 assets/img/templates/daicho-payment.webp・daicho-kessan.webp。
- 画面の画像：LibreOffice で PDF にして `pdftoppm -r 150` で切り出し → assets/img/templates/*.webp。
- 2026-12-15：Stripe は利用停止となり再開しないため、下の Stripe での販売開始の条件は使わない。販売は note（daicho_note_url・gessha_note_url）に一本化。別の決済は、売上が出て独自ドメインと特商法表記を整えてから検討する。
- （旧）販売開始の条件：特定商取引法に基づく表記を公開し、Stripe の Payment Link（購入後に完全版のダウンロード先へ）を作って `daicho_url` と `tokushoho_url` に入れる。

## 個人教室の月謝・生徒台帳（準備中・2026-12-14 立ち上げ予定）

- 作り直し：`python3 ops/templates/build_gessha.py 完全版.xlsx` ／ `python3 ops/templates/build_gessha.py 無料版.xlsx free`（openpyxl）。
- 完全版：はじめに・設定・コース・生徒名簿（200人）・月謝の入金（生徒×12か月、未納は赤）・振替・欠席・月次集計（グラフ）・生徒別。無料版：生徒名簿と月謝の入金（20人まで）。
- 完全版の xlsx はリポジトリに置かない。Drive「03_収益源/月謝・生徒台帳」に保管。
- v1.2（2026-12-27）：生徒名簿に「入会月の月謝」「退会月の月謝」（M・N列）を追加。日割りの月の差額が未納として出なくなった。差引は「月謝の入金」の非表示の V・W 列で計算。検算は通常のサンプル（下と同じ結果）と、日割り4件・同じ月の入退会・初月無料で確認。無料版（このリポジトリ）と note の完全版は同時に差し替える（片方だけだと、買った人の方が機能が少なくなる）。
- v1.2 に追加（2026-12-28）：「設定」の年度が今年と違うとき、「月謝の入金」の表の上に赤字の案内を出す（年明けに年度を変え忘れると、入金が前の年の表に入るため）。初期値の年度は2026のまま（サンプルの入金が2026年分のため）。`build_gessha.py 出力.xlsx free 2025` のように3つ目の引数で年度を変えて確かめられる。
- 検算（2026-12-13、LibreOffice で再計算）：サンプル5人で年間の月謝 288,000、入金 246,000、期限超過の未納 42,000（6件）。
