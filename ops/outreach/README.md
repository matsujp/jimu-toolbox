# 外部の集客先（無料）と掲載用の文面

時短ラボのブログ（https://matsujp.github.io/jitan-lab/）と時短ラボの無料ツール（https://matsujp.github.io/jimu-toolbox/。旧名「事務の道具箱」は2026-12-15に廃止）の両方を対象にする。集客ループが調べて更新する。登録・規約同意・ログインが必要なものは「要確認」として、けいさん（またはChrome担当）に回す。

最終更新：2026-12-14（集客ループ）

## 優先順（効果 × 手間の少なさ）

| # | 集客先 | 費用 | 必要なこと | 見込み | 状態 |
|---|---|---|---|---|---|
| 1 | Bing Webmaster Tools（Search Console から取り込み） | 無料 | Microsoft または Google アカウントでログイン（本人） | Bing・DuckDuckGo など Bing の検索結果を使う検索に早く載る。IndexNow の通知はすでに自動 | 要確認（Chrome担当で可） |
| 2 | GitHub リポジトリの About（説明・URL・トピック） | 無料 | GitHub にログインした状態で入力（下の文面をそのまま） | GitHub 上で検索した人の入口。リポジトリからサイトへのリンク | 要確認（Chrome担当で可。自動タスクの権限では変更不可） |
| 3 | Zenn または Qiita の技術記事 | 無料 | アカウント作成と規約同意（本人） | 検索に強いサイトからの紹介。フリーランスのエンジニアは請求書ツールの対象読者でもある | 下書き5本：zenn-business-days.md、zenn-invoice-tax.md、zenn-withholding.md、zenn-wareki.md、zenn-due-date.md |
| 4 | note の無料記事 | 無料 | 開設済み（https://note.com/jitanlab）。投稿は本人ログインで | note 内の検索とおすすめからの流入 | 下書きあり：jitan-lab の ops/note/free-articles.md |
| 5 | はてなブックマーク | 無料 | はてなアカウント（本人） | IT・仕事効率化の話題が集まりやすい。自分のページは公開時に1回だけ、コメントは内容の要約に | 要確認（下に文面） |

検討して見送った集客先：
- Tsukutta（tsukutta.app、個人開発アプリの投稿サイト）：紹介記事によると規約上の対象が「AIを活用して作成されたアプリ」で、掲載すると「AIが作った」と示す形になるため、方針（AIが作った・運営していると示唆しない）に合わず見送り（2026-12-14 調査。出典：https://aipicks.jp/tool/tsukutta ）。

GitHub 上の入口：About（説明・Website・トピック）は本人の操作待ちだが、README の先頭にサイトの説明とツール一覧・姉妹サイトへのリンクを載せた（2026-12-14、jimu-toolbox #64・jitan-lab #140）。About を入れるときも文面は下の2.のまま使える。

2026-12-18 夜の追記：
- Search Console：請求書ツール（登録済み）と見積書の解説（未登録・「URL が Google に認識されていません」）のインデックス登録をリクエスト。サイトマップは両サイトとも 12/13 送信分が「取得できませんでした」のままだったため 12/18 に再送信（sitemap.xml 自体は 200・application/xml・XMLとして正常）。数日たっても同じなら、送信済みの行を開いて登録URLが /jimu-toolbox/sitemap.xml になっているかを確認する。
- 調査（検索語「無料 Webツール 紹介 掲載依頼」「フリーランス 請求書 無料ツール まとめ 掲載依頼」）：アカウント不要で自作ツールを載せられる日本語の掲載先は見つからず。請求書ツールの比較記事（例：atsoho.com の無料請求書ツール比較）は見つかったが、掲載依頼は外部への連絡になるため、試すならけいさんの承認が要る。

やらないこと：Q&Aサイトでの自作サイトの宣伝回答、同じ文面の大量投稿、他サイトのコメント欄へのリンク貼り（どれもスパム扱いの恐れ）。

---

## 1. Bing Webmaster Tools

1. https://www.bing.com/webmasters を開き、ログインする。
2. 「Google Search Console からインポート」を選び、Search Console で確認済みの2つのサイトを取り込む。
   - https://matsujp.github.io/jitan-lab/
   - https://matsujp.github.io/jimu-toolbox/
3. サイトマップを送信する（取り込み時に一緒に入ることが多い。入っていなければ追加）。
   - https://matsujp.github.io/jitan-lab/sitemap.xml
   - https://matsujp.github.io/jimu-toolbox/sitemap.xml
4. 取り込みではなくタグで確認する場合は、表示された msvalidate.01 の値を各リポジトリの `_config.yml` の `bing_verification` に入れる（集客ループか改善ループが反映する）。

## 2. GitHub リポジトリの About

各リポジトリのページ右上「About」の歯車から入力する。

**matsujp/jimu-toolbox**
- Description：`時短ラボの無料ツール：請求書・見積書の作成と、源泉徴収税・消費税・支払期日・営業日の計算ができる無料の事務ツール集（登録不要・ブラウザだけで動作）`
- Website：`https://matsujp.github.io/jimu-toolbox/`
- Topics：`invoice` `freelance` `japanese` `calculator` `withholding-tax` `consumption-tax` `business-days` `japanese-holidays` `wareki` `jekyll` `github-pages`

**matsujp/jitan-lab**
- Description：`時短ラボ：ひとり社長・個人事業主の仕事を速くする、コピペで使えるプロンプトとメール文例のブログ`
- Website：`https://matsujp.github.io/jitan-lab/`
- Topics：`jekyll` `github-pages` `japanese` `productivity` `freelance` `small-business` `prompts` `chatgpt` `claude`

## 3. Zenn / Qiita

- 下書き：[zenn-business-days.md](zenn-business-days.md)（日本の祝日と営業日をJavaScriptで計算する）
- どちらか1つに出す。技術の説明が主で、ツールへのリンクは最後に1回。
- 下書き2：[zenn-invoice-tax.md](zenn-invoice-tax.md)（請求書の消費税：税率ごとに1回の端数処理と浮動小数の落とし穴）。1本目から1週間以上あけて出す。
- 下書き3：[zenn-withholding.md](zenn-withholding.md)（源泉徴収税 10.21%／20.42% の境目と、手取りから報酬額を逆算する二分探索）。2本目から1週間以上あけて、できれば1〜3月に出す。
- 下書き4：[zenn-wareki.md](zenn-wareki.md)（和暦変換の3つの落とし穴：改元日の境目・「元年」・タイムゾーン）。年明けに出すと「令和何年」の検索時期に合う。
- 下書き5：[zenn-due-date.md](zenn-due-date.md)（「月末締め翌月末払い」の計算：setMonth のあふれ・締め日の判定・土日祝の前倒し）。営業日の記事（下書き1）の後に出すと、祝日の計算への参照がつながる。
- 次の候補（未着手）：消費税の早見表を作るときの端数（税込から税抜への逆算で1円ずれる理由）。

## 5. はてなブックマーク（コメント案）

1ページ1回だけ。コメントは100字以内で、ページの中身を書く。

- 営業日の計算：`2027年の祝日一覧と月ごとの営業日数つき。◯営業日後の日付と期間の営業日数を、土日祝・年末年始を除いて計算できる。`
- 支払期日の計算：`「月末締め翌月末払い」などの条件から支払期日を出す。土日祝の前倒し・後ろ倒しと、年末年始をまたぐ支払日の表つき。`
- 消費税の計算：`税込⇔税抜を10%・8%で計算。1万円・10万円などの早見表と、税込から逆算すると1円ずれる理由、請求書は税率ごとに1回の端数処理も解説。`
- 日割り計算：`家賃・業務委託の報酬などの月額を日数で按分。その月の日数／365日／30日／営業日の4つの割り方と、月額10万円の1日あたりの早見表つき。`
- 時短ラボ 無料のプロンプト一覧：`メール返信・議事録・見積と請求など、仕事で使うプロンプトを1ページにまとめた一覧。コピーして[ ]を置き換えて使う。`
