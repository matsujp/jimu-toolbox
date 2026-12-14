# ブランド素材（時短ラボ：無料の事務ツール）

2026-12-15 から、このサイトの名前は「時短ラボ」に1本化した（旧名「事務の道具箱」は表示にも呼び方にも使わない）。アドレス（/jimu-toolbox/）とリポジトリ名は Search Console 登録済みのため変えない。ロゴ・色は時短ラボ（matsujp/jitan-lab の ops/brand/）と同じ。

- 名前：時短ラボ（このサイトを指すときは「時短ラボの無料ツール」「時短ラボの請求書ツール」など。旧名の「事務の道具箱」は使わない）
- タグライン：請求書と税の計算を、ブラウザだけで。
- 色：時短ラボと同じ。ティール #0f766e（濃 #115e59／淡 #ecfdf9／中 #b7e4dc）、アンバー #f59e0b（濃 #b45309／淡 #fef3c7）、文字 #1f2937、線 #e3e8ef、背景 #f6f8fb。CSS の変数名 --navy / --red は旧ブランドの名残で、中身は上の色
- フォント：Noto Sans JP（本文400、見出し700/900）
- ロゴ：時短ラボの時計マーク（assets/img/logo-mark.svg。jitan-lab の ops/brand/logo-mark.svg と同じ）。favicon も同じ。
- 画像の作り直し：`node scripts/make-og.js`（共通OGP・アイコン・未作成ページのOGP）、`--force` で全部作り直し。
  - 出力：assets/img/og-default.png、favicon-32.png、apple-touch-icon.png、ops/brand/icon-512.png（SNSアイコン用）、assets/og/<slug>.png
- 表現ルール：名前・紹介文・画像に「AI」やAIが作成・運営していると示唆する表現を入れない。
