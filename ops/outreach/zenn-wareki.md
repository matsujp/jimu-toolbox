# 技術記事の下書き4：和暦をJavaScriptで変換する（改元日の境目・元年・タイムゾーン）

- 掲載先の候補：Zenn または Qiita（どちらか1つ）。アカウント作成と規約同意はけいさん本人（要確認）。前の記事から1週間以上あけて出す。年明け（「2027年は令和何年」が検索される時期）に合わせると読まれやすい。
- 書き方のルール：技術の説明が主、ツールへのリンクは最後に1回。体験談は書かない。
- 状態：下書き（2026-12-13 集客ループ作成。記事中の出力は Node.js 22（ICU 78）で実行して確認。タイムゾーンの例は TZ=America/Los_Angeles で確認）

---

タイトル：和暦変換をJavaScriptで書くときの3つの落とし穴：改元日の境目・「元年」・タイムゾーン
トピック（Zenn）：javascript, 和暦, intl, 個人開発
絵文字：🎌

## はじめに

請求書や申込書の日付を和暦で出したいとき、「西暦 − 2018 ＝ 令和◯年」だけでは足りない場面があります。

1. 改元は年の途中にある（平成31年4月30日の翌日が令和元年5月1日）
2. 1年目は「1年」ではなく「元年」と書くことが多い
3. `new Date('2019-05-01')` は、実行環境のタイムゾーンによって前日になる

この記事では、標準の `Intl.DateTimeFormat` で済む部分と、自前で持ったほうが安全な部分を分けて書きます。

## 1. Intl.DateTimeFormat の和暦カレンダー

ロケールに `-u-ca-japanese` を付けると、和暦で書式化できます。

```js
const fmt = new Intl.DateTimeFormat('ja-JP-u-ca-japanese', {
  era: 'long', year: 'numeric', month: 'long', day: 'numeric',
});

fmt.format(new Date(2019, 3, 30)); // '平成31年4月30日'
fmt.format(new Date(2019, 4, 1));  // '令和元年5月1日'
fmt.format(new Date(1989, 0, 7));  // '昭和64年1月7日'
fmt.format(new Date(1989, 0, 8));  // '平成元年1月8日'
```

改元日の境目も正しく判定されます。部品ごとに取り出したいときは `formatToParts` を使います。

```js
fmt.formatToParts(new Date(2019, 4, 1));
// [{type:'era',value:'令和'},{type:'year',value:'元'},{type:'literal',value:'年'}, ...]
```

ここで注意したいのは、`year` が `'元'` で返ってくる点です（Node.js 22／ICU 78 で確認）。数値として計算に使うつもりで `Number(part.value)` とすると `NaN` になります。ICU のバージョンによって表記が変わる可能性もあるので、**表示には Intl を使い、計算には使わない**のが無難です。

また、令和の追加（2019年）より前の ICU を積んだ古い実行環境では、2019年5月1日以降も「平成31年」と表示されることがありました。利用者の端末が古い可能性がある場合は、次の自前の表を持っておくと安心です。

## 2. 自前の元号表で変換する

元号は数が少ないので、開始日と「西暦から引く数」を表で持てば十分です。日付は `Date` ではなく年・月・日の数値で比べると、タイムゾーンの影響を受けません。

```js
// 開始日（その日から新しい元号）と、西暦から引く数
const ERAS = [
  { name: '令和', start: [2019, 5, 1],   offset: 2018 },
  { name: '平成', start: [1989, 1, 8],   offset: 1988 },
  { name: '昭和', start: [1926, 12, 25], offset: 1925 },
  { name: '大正', start: [1912, 7, 30],  offset: 1911 },
  { name: '明治', start: [1868, 1, 1],   offset: 1867 },
];
const key = (y, m, d) => y * 10000 + m * 100 + d;

function toWareki(y, m, d) {
  const k = key(y, m, d);
  const era = ERAS.find(e => k >= key(...e.start));
  if (!era) return null; // 明治より前は対象外
  const n = y - era.offset;
  return `${era.name}${n === 1 ? '元' : n}年${m}月${d}日`;
}

toWareki(2019, 4, 30);  // '平成31年4月30日'
toWareki(2019, 5, 1);   // '令和元年5月1日'
toWareki(1926, 12, 24); // '大正15年12月24日'
toWareki(1926, 12, 25); // '昭和元年12月25日'
toWareki(2027, 1, 1);   // '令和9年1月1日'
```

`y * 10000 + m * 100 + d` で「20190501」のような整数にすると、日付の大小を数値の比較だけで判定できます。

明治の開始日を1月1日にしているのは簡略化です。実際の改元は1868年10月23日（旧暦の慶応4年9月8日）で、慶応4年の1月1日（旧暦）にさかのぼって明治元年とされました。また明治5年までは旧暦なので、古い日付を厳密に扱う用途では別の対応が必要です。

### 年だけ分かっているとき

「2019年は令和何年？」のように年しかない場合、改元の年は答えが2つになります。

```js
function erasOfYear(y) {
  return ERAS
    .filter((e, i) => {
      const from = e.start[0];
      const to = i === 0 ? Infinity : ERAS[i - 1].start[0];
      return y >= from && y <= to;
    })
    .map(e => `${e.name}${y - e.offset === 1 ? '元' : y - e.offset}年`)
    .reverse();
}

erasOfYear(2019); // ['平成31年', '令和元年']
erasOfYear(1989); // ['昭和64年', '平成元年']
erasOfYear(2027); // ['令和9年']
```

## 3. new Date('2019-05-01') のタイムゾーン

`'YYYY-MM-DD'` 形式の文字列を `new Date()` に渡すと、**UTC の0時**として解釈されます。日本時間では同じ日の9時なので問題になりませんが、日本より西のタイムゾーンでは前日になります。

```js
// TZ=America/Los_Angeles で実行
fmt.format(new Date('2019-05-01')); // '平成31年4月30日'  ← 前日になる
fmt.format(new Date(2019, 4, 1));   // '令和元年5月1日'
```

海外から使われる可能性があるページや、サーバー（UTC）で実行するコードでは、次のどちらかにします。

- 文字列を自分で分解して `new Date(y, m - 1, d)`（ローカル時刻）で作る、または上の `toWareki(y, m, d)` のように数値のまま扱う
- 書式化のときに `timeZone: 'Asia/Tokyo'` を指定する

```js
const fmtJst = new Intl.DateTimeFormat('ja-JP-u-ca-japanese', {
  era: 'long', year: 'numeric', month: 'long', day: 'numeric',
  timeZone: 'Asia/Tokyo',
});
fmtJst.format(new Date('2019-05-01')); // '令和元年5月1日'（どのタイムゾーンでも）
```

## まとめ

- 表示だけなら `Intl.DateTimeFormat('ja-JP-u-ca-japanese')` で改元日の境目まで正しく出せる。ただし年が「元」で返るなど、計算には向かない。
- 計算や古い端末への対応には、元号の開始日と引く数の小さな表を持ち、年・月・日の数値で比べる。
- `new Date('YYYY-MM-DD')` は UTC として解釈される。ローカル時刻で作るか、`timeZone: 'Asia/Tokyo'` を指定する。

この記事のコードを使った和暦・西暦の変換ツールを公開しています（年齢・干支の早見表つき、登録不要）：https://matsujp.github.io/jimu-toolbox/tools/wareki/
