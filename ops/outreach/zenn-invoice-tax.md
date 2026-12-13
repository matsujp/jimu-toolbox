# 技術記事の下書き2：請求書の消費税をJavaScriptで計算する（インボイス制度の端数処理）

- 掲載先の候補：Zenn または Qiita（どちらか1つ）。アカウント作成と規約同意はけいさん本人（要確認）。1本目（zenn-business-days.md）と同じアカウントで、間を1週間以上あけて出す。
- 書き方のルール：技術の説明が主、ツールへのリンクは最後に1回。体験談は書かない。税の扱いは断定しすぎず、国税庁の公式情報へのリンクを添える。
- 状態：下書き（2026-12-13 集客ループ作成。例の数値は node で検算済み）

---

タイトル：請求書の消費税をJavaScriptで正しく計算する：税率ごとに1回の端数処理と浮動小数の落とし穴
トピック（Zenn）：javascript, インボイス, 消費税, 個人開発
絵文字：🧾

## はじめに

請求書を作るツールで消費税を計算するとき、つまずきやすい点が2つあります。

1. インボイス制度（適格請求書）では、消費税の端数処理を**1枚の請求書につき税率ごとに1回**行う
2. `Math.ceil(100 * 1.1)` が `111` になるような、浮動小数の誤差

この記事では、10%と8%（軽減税率）が混ざった明細から、税率ごとの合計と消費税額を出すコードを書きます。

## 1. 端数処理は「税率ごとに1回」

国税庁の案内では、適格請求書に書く消費税額は、税率ごとに合計した金額に対して端数処理を1回行って計算します。品目ごとに端数処理して足し上げる方法は認められていません（詳しくは国税庁「インボイス制度の概要」で確認してください：https://www.nta.go.jp/taxes/shiraberu/zeimokubetsu/shohi/keigenzeiritsu/invoice_about.htm ）。

結果が変わる例を見てみます。8%の品目が105円×3つあるとき、

```js
// 品目ごとに切り捨てて合計（NG）
Math.floor(105 * 0.08) * 3; // 8 * 3 = 24

// 税率ごとに合計してから1回だけ切り捨て（OK）
Math.floor(315 * 0.08);     // 25
```

1円の差ですが、請求書の金額としては後者が正しい形です。

## 2. 税率ごとにまとめる

明細を税率でグループにまとめ、グループごとに1回だけ端数処理します。

```js
// items: [{ name, qty, price, rate }]  rate は 10 / 8 / 0（対象外）
function calcInvoice(items, mode = 'floor') {
  const groups = {};
  for (const it of items) {
    const amount = Math.round(it.qty * it.price); // 明細の金額（数量×単価）
    groups[it.rate] = (groups[it.rate] || 0) + amount;
  }
  const rows = Object.keys(groups).map(Number).filter(r => r > 0).map(rate => {
    const excl = groups[rate];
    const tax = roundYen(excl * rate / 100, mode); // 税率ごとに1回
    return { rate, excl, tax };
  });
  const free = groups[0] || 0; // 対象外・非課税
  const excl = rows.reduce((s, r) => s + r.excl, 0) + free;
  const tax = rows.reduce((s, r) => s + r.tax, 0);
  return { rows, free, excl, tax, total: excl + tax };
}
```

ポイントは `excl * rate / 100` と、税率を**整数のまま掛けてから割る**ことです。`excl * 0.1` や `excl * 1.1` のように小数を掛けると、次の誤差が入りやすくなります。

## 3. 浮動小数の落とし穴

JavaScriptの数値は2進数の浮動小数なので、0.1や1.1をぴったり表せません。

```js
100 * 1.1;              // 110.00000000000001
Math.ceil(100 * 1.1);   // 111  ← 税込110円のはずが111円に
Math.ceil(100 * 0.07);  // 8    ← 7円のはずが8円に
```

切り捨て（floor）では表に出にくいのですが、切り上げ（ceil）を選べるようにすると、ちょうど割り切れる金額で1円ずれます。端数処理の前に、ごく小さな誤差をならしておくと安全です。

```js
function roundYen(x, mode = 'floor') {
  const v = Math.round(x * 1e6) / 1e6; // 小数第6位で誤差をならす
  if (mode === 'ceil') return Math.ceil(v);
  if (mode === 'round') return Math.sign(v) * Math.round(Math.abs(v));
  return Math.floor(v);
}

roundYen(100 * 1.1, 'ceil'); // 110
```

円単位の金額なら、小数第6位でならしても計算結果に影響はありません。より厳密にしたい場合は、金額を整数（円）で持ち、税率を整数で掛けてから割る、`BigInt` を使う、といった方法もあります。

## 4. 税込価格から逆算する

税込の単価で明細を入れる場合は、税率ごとの税込合計から「その中の消費税」を出します。

```js
// 税込合計 incl から、税率 rate% の消費税額を出す
const taxFromIncl = (incl, rate, mode) => roundYen(incl * rate / (100 + rate), mode);

taxFromIncl(1100, 10); // 100
taxFromIncl(1080, 8);  // 80
```

ここでも端数処理は税率ごとに1回です。

## 5. 確かめ方

10%と8%が混ざった明細で、手計算と一致するかを確認します。

```js
const r = calcInvoice([
  { name: 'トップページ更新', qty: 1, price: 50000, rate: 10 },
  { name: 'バナー制作',       qty: 3, price: 8000,  rate: 10 },
  { name: '立替（食品）',     qty: 1, price: 1080,  rate: 8 },
]);
console.log(r);
// 10%対象 74,000円 → 消費税 7,400円
// 8%対象   1,080円 → 消費税    86円（86.4 を切り捨て）
// 合計 82,566円
```

## おわりに

税率ごとに1回の端数処理と、整数で掛けてから割る計算、誤差をならしてからの端数処理。この3つを押さえておくと、請求書の金額が1円ずれる問題はほぼ防げます。

この計算を使った、ブラウザだけで動く請求書・見積書の作成ページを公開しています。

- 請求書・見積書作成ツール（事務の道具箱）：https://matsujp.github.io/jimu-toolbox/tools/invoice/

---

## 投稿前のチェック

- [ ] 記事中のコードを node で実行し、コメントの数値（24／25、111、8、110、7,400／86／82,566）が出るか確認する
- [ ] 国税庁のリンクが開けるか確認する
- [ ] サービスのガイドラインを確認する
