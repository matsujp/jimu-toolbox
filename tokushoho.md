---
title: 特定商取引法に基づく表記
permalink: /tokushoho/
description: 時短ラボが販売するデジタル商品（Excelテンプレート）の特定商取引法に基づく表記です。
# 販売者情報が確定するまで公開しない。けいさんの回答後、_config.yml の seller を埋めて true にし、
# templates.tokushoho_url に "/jimu-toolbox/tokushoho/" を入れる（時短ラボ側の seller と同じ内容にそろえる）。
published: false
---
{%- assign s = site.seller -%}
「時短ラボ」の無料ツールのサイトで販売するExcelテンプレートについて、特定商取引法に基づき次のとおり表示します。

| 項目 | 内容 |
|---|---|
| 販売事業者 | {{ s.name }} |
| 運営統括責任者 | {{ s.manager }} |
| 所在地 | {{ s.address }} |
| 電話番号 | {{ s.phone }} |
| メールアドレス | {{ s.email }} |
| 販売価格 | 各商品の紹介ページに記載（ひとり事業の事務台帳：{{ site.templates.daicho_price }}円・税込） |
| 商品代金以外の必要料金 | なし（インターネット接続料金・通信料金はお客様のご負担となります） |
| お支払い方法 | クレジットカード（決済は Stripe を利用します） |
| お支払い時期 | ご注文時にお支払いが確定します |
| 商品の引き渡し時期 | 決済完了後、すぐにダウンロードできます |
| 返品・キャンセル | デジタル商品の性質上、購入後の返品・キャンセルはお受けしていません。ファイルが開けない・届かない場合は、メールでご連絡ください。確認のうえ再送または返金で対応します |
| 動作環境 | Microsoft Excel（Windows・Mac）または Googleスプレッドシート |

{% if s.disclose_on_request %}<small>※所在地・電話番号は、ご請求があれば遅滞なく電子メールで開示します。</small>{% endif %}
