# テンプレート販売（ひとり事業の事務台帳）

- 販売ページ：templates/index.html（/templates/）。価格・購入URL・特商法URLは `_config.yml` の `templates:`。
- 無料版：assets/files/seikyu-daicho-free.xlsx（請求台帳のみ。公開して配布）。
- 完全版（有料）：リポジトリには置かない。Drive「03_収益源/テンプレート販売」に保管。
- 作り直し：`python3 ops/templates/build_ledger.py 完全版.xlsx` ／ `python3 ops/templates/build_ledger.py 無料版.xlsx free`（openpyxl）。
- v1.2（2026-12-13）：「入金予定」シート（支払期日の月ごとの入金予定・入金済・未入金・期日超過、年度の1月〜翌年3月）、確定申告用の「決算書の転記」シート（売上の税込・税抜、源泉徴収税の合計、経費を青色申告決算書の科目順に）、「はじめに」に年度の切り替えを追加。画面の画像 assets/img/templates/daicho-payment.webp・daicho-kessan.webp。
- v1.3（2026-12-30・note の完全版の差し替えの承認待ち。無料版と同時に出す）：請求台帳の右端に「納品日」（O列・入力）と「売上の日」（P列・自動。納品日が空欄なら発行日）を追加し、月次集計・取引先別・決算書の転記を P列で集計。サンプルの集計は v1.2 と同じ（売上 481,000／経費 9,090）。A〜N列の並びは変えていないので、v1.2 の行はそのまま貼り付けられる。12/31 夜に、経費帳の日付の説明を追加（カードは利用した日。12月に受け取って1月に払う分は12月の日付。国税庁 No.2210）。計算式は変えていない。差し替えには 12/31 版の zip を使う。
- 画面の画像：LibreOffice で PDF にして `pdftoppm -r 150` で切り出し → assets/img/templates/*.webp。
- 2026-12-15：Stripe は利用停止となり再開しないため、下の Stripe での販売開始の条件は使わない。販売は note（daicho_note_url・gessha_note_url）に一本化。別の決済は、売上が出て独自ドメインと特商法表記を整えてから検討する。
- （旧）販売開始の条件：特定商取引法に基づく表記を公開し、Stripe の Payment Link（購入後に完全版のダウンロード先へ）を作って `daicho_url` と `tokushoho_url` に入れる。

## 個人教室の月謝・生徒台帳（準備中・2026-12-14 立ち上げ予定）

- 作り直し：`python3 ops/templates/build_gessha.py 完全版.xlsx` ／ `python3 ops/templates/build_gessha.py 無料版.xlsx free`（openpyxl）。
- 完全版：はじめに・設定・コース・生徒名簿（200人）・月謝の入金（生徒×12か月、未納は赤）・振替・欠席・月次集計（グラフ）・生徒別。無料版：生徒名簿と月謝の入金（20人まで）。
- 完全版の xlsx はリポジトリに置かない。Drive「03_収益源/月謝・生徒台帳」に保管。
- 検算（2026-12-13、LibreOffice で再計算）：サンプル5人で年間の月謝 288,000、入金 246,000、期限超過の未納 42,000（6件）。
