// 共通の小さな道具（計算はすべてブラウザ内で行い、どこにも送信しない）
window.JT = (function () {
  const yen = n => (isFinite(n) ? Math.round(n) : 0).toLocaleString('ja-JP');
  const num = v => {
    if (v == null) return 0;
    const s = String(v).replace(/[０-９．－]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/[,，\s円]/g, '');
    const n = parseFloat(s);
    return isFinite(n) ? n : 0;
  };
  const round = (x, mode) => {
    // 浮動小数の誤差をならしてから端数処理
    const v = Math.round(x * 1e6) / 1e6;
    if (mode === 'ceil') return Math.ceil(v);
    if (mode === 'round') return Math.sign(v) * Math.round(Math.abs(v));
    return Math.floor(v);
  };
  const $ = (s, el) => (el || document).querySelector(s);
  const $$ = (s, el) => Array.from((el || document).querySelectorAll(s));
  function copy(text, btn) {
    const done = () => { if (!btn) return; const t = btn.textContent; btn.textContent = 'コピーしました'; setTimeout(() => (btn.textContent = t), 1400); };
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, () => fallback());
    else fallback();
    function fallback() { const ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (e) {} ta.remove(); done(); }
  }
  // 日本の祝日（内閣府の規定に基づく計算。1980〜2099年向け）
  function holidays(year) {
    const h = {};
    const add = (m, d, name) => { h[`${year}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`] = name; };
    const nthMon = (m, n) => { const first = new Date(year, m - 1, 1).getDay(); return 1 + ((8 - first) % 7) + (n - 1) * 7; };
    add(1, 1, '元日'); add(1, nthMon(1, 2), '成人の日'); add(2, 11, '建国記念の日');
    if (year >= 2020) add(2, 23, '天皇誕生日');
    const spring = Math.floor(20.8431 + 0.242194 * (year - 1980) - Math.floor((year - 1980) / 4));
    const autumn = Math.floor(23.2488 + 0.242194 * (year - 1980) - Math.floor((year - 1980) / 4));
    add(3, spring, '春分の日'); add(4, 29, '昭和の日'); add(5, 3, '憲法記念日'); add(5, 4, 'みどりの日'); add(5, 5, 'こどもの日');
    if (year === 2020) { add(7, 23, '海の日'); add(7, 24, 'スポーツの日'); add(8, 10, '山の日'); }
    else if (year === 2021) { add(7, 22, '海の日'); add(7, 23, 'スポーツの日'); add(8, 8, '山の日'); }
    else { add(7, nthMon(7, 3), '海の日'); add(8, 11, '山の日'); add(10, nthMon(10, 2), 'スポーツの日'); }
    add(9, nthMon(9, 3), '敬老の日'); add(9, autumn, '秋分の日'); add(11, 3, '文化の日'); add(11, 23, '勤労感謝の日');
    // 国民の休日（祝日に挟まれた平日）
    const key = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    for (let d = new Date(year, 0, 2); d.getFullYear() === year; d.setDate(d.getDate() + 1)) {
      const prev = new Date(d); prev.setDate(d.getDate() - 1); const next = new Date(d); next.setDate(d.getDate() + 1);
      if (!h[key(d)] && d.getDay() !== 0 && h[key(prev)] && h[key(next)]) h[key(d)] = '国民の休日';
    }
    // 振替休日（祝日が日曜なら、次の祝日でない日）
    Object.keys(h).sort().forEach(k => {
      const [y, m, dd] = k.split('-').map(Number); const d = new Date(y, m - 1, dd);
      if (d.getDay() === 0) { const n = new Date(d); do { n.setDate(n.getDate() + 1); } while (h[key(n)]); if (n.getFullYear() === year) h[key(n)] = '振替休日'; }
    });
    return h;
  }
  const hCache = {};
  function holidayName(d) { const y = d.getFullYear(); if (!hCache[y]) hCache[y] = holidays(y); return hCache[y][`${y}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`] || ''; }
  const wd = ['日', '月', '火', '水', '木', '金', '土'];
  const fmtDate = d => `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日（${wd[d.getDay()]}）`;
  const isoDate = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const parseDate = s => { if (!s) return null; const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
  // コピーボタン
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-copy]'); if (!b) return;
    const el = document.getElementById(b.dataset.copy); if (el) copy(el.innerText.trim(), b);
  });
  return { yen, num, round, $, $$, copy, holidays, holidayName, fmtDate, isoDate, parseDate };
})();
// 解説記事の文例にコピーボタンを付ける
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.prose pre').forEach(pre => {
    const wrap = document.createElement('div'); wrap.className = 'pre-copy no-print';
    const b = document.createElement('button'); b.type = 'button'; b.className = 'btn btn-navy btn-sm'; b.textContent = '文例をコピー';
    b.addEventListener('click', () => window.JT.copy(pre.innerText.trim(), b));
    wrap.appendChild(b);
    (pre.closest('.highlighter-rouge') || pre).insertAdjacentElement('afterend', wrap);
  });
});
