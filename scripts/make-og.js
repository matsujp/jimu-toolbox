#!/usr/bin/env node
/*
 * OGP画像（1200×630）とアイコンを作る。
 *   node scripts/make-og.js          # 共通画像・アイコン＋画像がないページだけ作る
 *   node scripts/make-og.js --force  # 全ページ作り直し
 * 対象: tools/<slug>/index.html、templates/<dir>/index.html（templates-<dir>.png）と _guides/<slug>.md。front matter に image: を追記する。
 * フォント: Noto Sans JP（OFL）。初回に google/fonts から ~/.cache/jitan-lab-fonts に取得。
 */
const fs = require('fs'), os = require('os'), path = require('path'), https = require('https');
const { chromium } = require('playwright');
const ROOT = path.resolve(__dirname, '..');
const FORCE = process.argv.includes('--force');
const FONT_DIR = path.join(os.homedir(), '.cache', 'jitan-lab-fonts');
const FONT = path.join(FONT_DIR, 'NotoSansJP-VF.ttf');
const FONT_URL = 'https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf';
const LOGO = fs.readFileSync(path.join(ROOT, 'assets/img/logo-mark.svg'), 'utf8');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
function get(url, dest) {
  return new Promise((res, rej) => https.get(url, r => {
    if (r.statusCode >= 300 && r.statusCode < 400 && r.headers.location) return get(r.headers.location, dest).then(res, rej);
    if (r.statusCode !== 200) return rej(new Error(`${url}: ${r.statusCode}`));
    const f = fs.createWriteStream(dest); r.pipe(f); f.on('finish', () => f.close(res));
  }).on('error', rej));
}
const BASE_CSS = `@font-face{font-family:N;font-weight:100 900;src:url("file://${FONT}")}*{box-sizing:border-box;margin:0}body{font-family:N,sans-serif;-webkit-font-smoothing:antialiased;word-break:auto-phrase;line-break:strict}`;
const BG = 'radial-gradient(circle at 90% 6%,rgba(245,158,11,.42),transparent 36%),linear-gradient(140deg,#0f766e,#115e59)';
function pageHtml(title, tag) {
  const [main, sub] = title.split(/[｜|（(]/, 2).map(s => s && s.replace(/[）)]$/, '').trim());
  const n = main.length, size = n <= 12 ? 84 : n <= 18 ? 74 : n <= 26 ? 62 : 52;
  return `<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>${BASE_CSS}
  html,body{width:1200px;height:630px;overflow:hidden}body{background:${BG};padding:40px}
  .card{height:100%;background:#fff;border-radius:28px;padding:50px 60px 40px;display:flex;flex-direction:column;box-shadow:0 20px 50px rgba(0,0,0,.3);position:relative;overflow:hidden}
  .card::after{content:"";position:absolute;right:-60px;bottom:-60px;width:260px;height:260px;border-radius:50%;border:14px solid #fef3c7}
  .tag{align-self:flex-start;background:#ecfdf9;color:#0f766e;font-weight:700;font-size:26px;padding:6px 22px;border-radius:999px}
  .t{margin-top:auto;font-weight:900;font-size:${size}px;line-height:1.35;color:#1f2937}
  .s{margin-top:14px;font-weight:700;font-size:30px;color:#5b6575}
  .s::before{content:"";display:inline-block;width:34px;height:6px;border-radius:3px;background:#f59e0b;vertical-align:middle;margin-right:14px;transform:translateY(-3px)}
  .f{margin-top:auto;padding-top:24px;display:flex;align-items:center;gap:14px;position:relative;z-index:1}.f svg{width:58px;height:58px}
  .name{font-weight:900;font-size:34px;color:#1f2937;letter-spacing:.06em}.tl{margin-left:auto;font-weight:700;font-size:22px;color:#0f766e}
  </style></head><body><div class="card">${tag ? `<div class="tag">${esc(tag)}</div>` : ''}<div class="t">${esc(main)}</div>${sub ? `<div class="s">${esc(sub)}</div>` : ''}
  <div class="f">${LOGO}<span class="name">時短ラボ</span><span class="tl">${tag === 'テンプレート' ? '無料版あり' : '無料・登録不要'}</span></div></div></body></html>`;
}
const defaultHtml = `<!doctype html><html lang="ja"><head><meta charset="utf-8"><style>${BASE_CSS}
  html,body{width:1200px;height:630px;overflow:hidden}body{background:${BG};color:#fff;padding:80px 90px;display:flex;flex-direction:column}
  .logo{display:flex;align-items:center;gap:22px}.logo svg{width:110px;height:110px;filter:drop-shadow(0 8px 20px rgba(0,0,0,.3))}
  .name{font-weight:900;font-size:64px;letter-spacing:.08em}
  h1{margin-top:auto;font-weight:900;font-size:76px;line-height:1.3}h1 em{font-style:normal;background:linear-gradient(transparent 64%,rgba(245,158,11,.85) 64%)}
  .pts{display:flex;gap:16px;margin-top:34px}.pts span{font-weight:700;font-size:26px;border:2px solid rgba(255,255,255,.45);border-radius:999px;padding:6px 24px}
  </style></head><body><div class="logo">${LOGO}<span class="name">時短ラボ</span></div>
  <h1>請求書と税の計算を、<br><em>ブラウザだけで。</em></h1><div class="pts"><span>無料</span><span>登録不要</span><span>インボイス対応</span><span>入力内容は送信しない</span></div></body></html>`;
const iconHtml = px => `<!doctype html><html><head><style>*{margin:0}html,body{width:${px}px;height:${px}px;overflow:hidden;background:transparent}svg{width:${px}px;height:${px}px;display:block}</style></head><body>${LOGO}</body></html>`;
function pages() {
  const out = [];
  for (const d of fs.readdirSync(path.join(ROOT, 'tools'))) out.push({ slug: d, file: path.join(ROOT, 'tools', d, 'index.html'), tag: 'ツール' });
  for (const d of fs.readdirSync(path.join(ROOT, 'templates'), { withFileTypes: true }).filter(e => e.isDirectory())) out.push({ slug: `templates-${d.name}`, file: path.join(ROOT, 'templates', d.name, 'index.html'), tag: 'テンプレート' });
  for (const f of fs.readdirSync(path.join(ROOT, '_guides')).filter(f => f.endsWith('.md'))) out.push({ slug: f.replace(/\.md$/, ''), file: path.join(ROOT, '_guides', f), tag: '使い方・解説' });
  return out.map(p => { const src = fs.readFileSync(p.file, 'utf8'); const fm = src.match(/^---\n([\s\S]*?)\n---/)[1]; return Object.assign(p, { src, fm, title: (fm.match(/^title:\s*(.+)$/m) || [])[1] }); });
}
(async () => {
  fs.mkdirSync(FONT_DIR, { recursive: true });
  if (!fs.existsSync(FONT)) { console.log('フォント取得中…'); await get(FONT_URL, FONT); }
  const b = await chromium.launch(); const pg = await b.newPage();
  async function shot(html, out, w, h, transparent) { await pg.setViewportSize({ width: w, height: h }); const tmp = path.join(os.tmpdir(), 'jimu-og.html'); fs.writeFileSync(tmp, html); await pg.goto('file://' + tmp, { waitUntil: 'load' }); await pg.evaluate(() => document.fonts.ready); await pg.screenshot({ path: out, omitBackground: !!transparent }); }
  await shot(defaultHtml, path.join(ROOT, 'assets/img/og-default.png'), 1200, 630);
  await shot(iconHtml(32), path.join(ROOT, 'assets/img/favicon-32.png'), 32, 32, true);
  await shot(iconHtml(180), path.join(ROOT, 'assets/img/apple-touch-icon.png'), 180, 180);
  await shot(iconHtml(512), path.join(ROOT, 'ops/brand/icon-512.png'), 512, 512);
  for (const p of pages()) {
    const out = path.join(ROOT, 'assets/og', `${p.slug}.png`);
    if (fs.existsSync(out) && !FORCE) continue;
    await shot(pageHtml(p.title, p.tag), out, 1200, 630);
    if (!/^image:/m.test(p.fm)) fs.writeFileSync(p.file, p.src.replace(/^---\n/, `---\nimage: /assets/og/${p.slug}.png\n`));
    console.log('作成:', p.slug);
  }
  await b.close();
})();
