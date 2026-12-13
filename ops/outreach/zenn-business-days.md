# 技術記事の下書き：日本の祝日と営業日をJavaScriptだけで計算する

- 掲載先の候補：Zenn（https://zenn.dev/）または Qiita（https://qiita.com/）。どちらも無料。アカウント作成と規約への同意はけいさん本人が行う（要確認）。
- 投稿前に、各サービスのガイドライン（宣伝目的の投稿の扱い）を確認する。本文は技術の説明が主で、ツールへのリンクは最後に1回だけ。
- 同じ記事を両方に出さない（重複コンテンツになるため、どちらか1つ）。
- 書き方のルール：体験談や架空の人物は書かない。「AIが作った・運営している」と受け取れる表現を入れない。数字は検算できるものだけ。
- 状態：下書き（2026-12-13 集客ループ作成）

---

タイトル：日本の祝日と営業日を、ライブラリなしのJavaScriptで計算する（振替休日・国民の休日対応）
トピック（Zenn）：javascript, 祝日, 日付, フロントエンド
絵文字：🗓️

## はじめに

請求書の支払期日や「5営業日後」の日付を出すには、土日に加えて日本の祝日を知る必要があります。祝日の一覧をAPIや外部ファイルから読む方法もありますが、ブラウザだけで動く小さなツールなら、祝日法のルールをそのまま関数にしてしまうのが手軽です。

この記事では、次の3つを外部ライブラリなしで書きます。

- ある年の祝日の一覧（ハッピーマンデー・春分/秋分・振替休日・国民の休日を含む）
- 「◯営業日後」の日付
- 2つの日付のあいだの営業日数

対象は1980〜2099年の現行ルールです。将来の法改正や、2020・2021年のような特例の年は、個別に上書きする前提です。

## 1. 固定の祝日とハッピーマンデー

月と日が決まっている祝日はそのまま登録し、「第2月曜」などは月の1日の曜日から計算します。

```js
const pad = n => String(n).padStart(2, '0');
const key = d => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;

function holidays(year) {
  const h = {};
  const add = (m, d, name) => { h[`${year}-${pad(m)}-${pad(d)}`] = name; };
  // m月の第n月曜日が何日か
  const nthMon = (m, n) => {
    const first = new Date(year, m - 1, 1).getDay();
    return 1 + ((8 - first) % 7) + (n - 1) * 7;
  };

  add(1, 1, '元日');
  add(1, nthMon(1, 2), '成人の日');
  add(2, 11, '建国記念の日');
  if (year >= 2020) add(2, 23, '天皇誕生日');
  add(4, 29, '昭和の日');
  add(5, 3, '憲法記念日');
  add(5, 4, 'みどりの日');
  add(5, 5, 'こどもの日');
  add(7, nthMon(7, 3), '海の日');
  add(8, 11, '山の日');
  add(9, nthMon(9, 3), '敬老の日');
  add(10, nthMon(10, 2), 'スポーツの日');
  add(11, 3, '文化の日');
  add(11, 23, '勤労感謝の日');
  // 2〜4 の処理もこの位置に続けて書く
  return h;
}
```

`(8 - first) % 7` は「1日から最初の月曜日まで何日進むか」です。1日が月曜（getDay() が 1）なら 0 になり、第1月曜は1日になります。

## 2. 春分の日・秋分の日

春分・秋分の日は、前年の2月に国立天文台の暦要項にもとづいて官報で公表されます。プログラムでは、よく使われる近似式で求めます。1980〜2099年の範囲で使われている式です。

```js
const y = year - 1980;
const spring = Math.floor(20.8431 + 0.242194 * y - Math.floor(y / 4));
const autumn = Math.floor(23.2488 + 0.242194 * y - Math.floor(y / 4));
add(3, spring, '春分の日');
add(9, autumn, '秋分の日');
```

近似式なので、確定した日付は毎年の公表（国立天文台「暦要項」）と照らし合わせておくと安心です。

## 3. 国民の休日（祝日に挟まれた平日）

前日と翌日がどちらも祝日で、その日が祝日でも日曜でもないとき、その日は休日になります。2026年は敬老の日（9/21）と秋分の日（9/23）に挟まれた9月22日が国民の休日です。

```js
for (let d = new Date(year, 0, 2); d.getFullYear() === year; d.setDate(d.getDate() + 1)) {
  const prev = new Date(d); prev.setDate(d.getDate() - 1);
  const next = new Date(d); next.setDate(d.getDate() + 1);
  if (!h[key(d)] && d.getDay() !== 0 && h[key(prev)] && h[key(next)]) {
    h[key(d)] = '国民の休日';
  }
}
```

## 4. 振替休日

祝日が日曜と重なったら、その後の「祝日でない最初の日」が休日になります。2026年は5月3日が日曜で、4日・5日も祝日なので、6日が振替休日です。単純に「翌日」にすると、この年を間違えます。

```js
Object.keys(h).sort().forEach(k => {
  const [yy, m, dd] = k.split('-').map(Number);
  const d = new Date(yy, m - 1, dd);
  if (d.getDay() === 0) {
    const n = new Date(d);
    do { n.setDate(n.getDate() + 1); } while (h[key(n)]);
    if (n.getFullYear() === year) h[key(n)] = '振替休日';
  }
});
```

## 5. 「◯営業日後」と営業日数

休みの判定を1つの関数にまとめると、あとは1日ずつ進めて数えるだけです。年末年始（12/29〜1/3）を休みにするかどうかは会社によって違うので、オプションにしておきます。

```js
const cache = {};
function isHoliday(d) {
  const y = d.getFullYear();
  if (!cache[y]) cache[y] = holidays(y);
  return Boolean(cache[y][key(d)]);
}
function isOff(d, { newYear = true } = {}) {
  if (d.getDay() === 0 || d.getDay() === 6) return true;
  if (isHoliday(d)) return true;
  const m = d.getMonth() + 1, day = d.getDate();
  if (newYear && ((m === 12 && day >= 29) || (m === 1 && day <= 3))) return true;
  return false;
}

// 開始日は数えず、翌日を1営業日目とする
function addBusinessDays(start, n, opt) {
  const d = new Date(start);
  let c = 0;
  while (c < n) {
    d.setDate(d.getDate() + 1);
    if (!isOff(d, opt)) c++;
  }
  return d;
}

// 開始日と終了日を含めて数える
function countBusinessDays(start, end, opt) {
  let c = 0;
  for (const d = new Date(start); d <= end; d.setDate(d.getDate() + 1)) {
    if (!isOff(d, opt)) c++;
  }
  return c;
}
```

「開始日を数えるか」「終了日を含めるか」は、契約書や社内ルールで決め方が違います。画面に「どう数えたか」を表示しておくと、使う人が確かめられます。

## 6. 確かめ方

祝日の計算は、公表済みの年で突き合わせるのが確実です。たとえば2027年（令和9年）は、`holidays(2027)` の結果を国立天文台の暦要項「令和9年 国民の祝日」と比べます。1月11日（成人の日）、3月21日（春分の日）とその翌日22日の振替休日、9月23日（秋分の日）などが一致するかを見ます。

```js
console.table(holidays(2027));
```

## おわりに

祝日法のルールは数行ずつの関数に分けると読みやすく、テストもしやすくなります。

この計算を使ったブラウザだけで動く営業日の計算ページを公開しています。2027年の祝日一覧と月ごとの営業日数も載せています。

- 営業日の計算（事務の道具箱）：https://matsujp.github.io/jimu-toolbox/tools/business-days/

---

## 投稿前のチェック

- [ ] `holidays(2027)` を実行し、記事の例（1/11、3/21、3/22、9/23）が出力と一致するか確認する
- [ ] リンク先が表示されるか確認する
- [ ] サービスのガイドラインを確認する
