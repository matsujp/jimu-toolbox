(function () {
  const { $, num, parseDate, isoDate, fmtDate } = window.JT;
  // 元号：開始日（その日から）と、西暦から引く数
  const ERAS = [
    { k: 'R', n: '令和', start: new Date(2019, 4, 1), off: 2018 },
    { k: 'H', n: '平成', start: new Date(1989, 0, 8), off: 1988 },
    { k: 'S', n: '昭和', start: new Date(1926, 11, 25), off: 1925 },
    { k: 'T', n: '大正', start: new Date(1912, 6, 30), off: 1911 },
    { k: 'M', n: '明治', start: new Date(1868, 0, 1), off: 1867 }
  ];
  const ETO = ['申', '酉', '戌', '亥', '子', '丑', '寅', '卯', '辰', '巳', '午', '未'];
  const eto = y => ETO[y % 12];
  const yn = n => (n === 1 ? '元' : String(n));
  const eraOf = d => ERAS.find(e => d >= e.start);
  // その年に含まれる元号（改元年は2つ）
  function erasOfYear(y) {
    const out = [];
    for (const e of ERAS) {
      const endPrev = ERAS[ERAS.indexOf(e) - 1];
      const from = e.start.getFullYear(), to = endPrev ? endPrev.start.getFullYear() : 9999;
      if (y >= from && y <= to && y - e.off >= 1) out.push(`${e.n}${yn(y - e.off)}年`);
    }
    return out.reverse();
  }
  const now = new Date();
  const ageText = y => (y > now.getFullYear() ? 'これから迎える年' : `${now.getFullYear() - y}歳（誕生日後）`);
  $('#w-date').value = isoDate(now);
  $('#w-year').value = now.getFullYear() - ERAS[0].off; // 和暦→西暦の最初の値は今年の令和
  $('#t-year').textContent = `${now.getFullYear()}年`;
  // 早見表
  let rows = '<tr><th>西暦</th><th>和暦</th><th>年齢（何年前）</th><th>干支</th></tr>';
  for (let y = now.getFullYear() + 1; y >= 1926; y--) rows += `<tr><td>${y}年</td><td>${erasOfYear(y).join('／')}</td><td>${y > now.getFullYear() ? '来年' : `${now.getFullYear() - y}歳`}</td><td>${eto(y)}</td></tr>`;
  $('#w-table').innerHTML = rows;
  function render() {
    const dir = ($('input[name="dir"]:checked') || {}).value;
    $('#w-s2w').hidden = dir !== 's2w'; $('#w-w2s').hidden = dir !== 'w2s';
    if (dir === 's2w') {
      const d = parseDate($('#w-date').value);
      if (!d) return;
      const e = eraOf(d);
      $('#r-label').textContent = '和暦';
      if (!e) { $('#r-main').textContent = '対象外'; $('#r-table').innerHTML = ''; $('#r-formula').textContent = '明治より前の日付には対応していません。'; return; }
      const y = d.getFullYear(), wy = y - e.off;
      $('#r-main').textContent = `${e.n}${yn(wy)}年`;
      const all = erasOfYear(y);
      $('#r-table').innerHTML = `<tr><th>西暦</th><td>${fmtDate(d)}</td></tr><tr><th>和暦</th><td>${e.n}${yn(wy)}年${d.getMonth() + 1}月${d.getDate()}日</td></tr><tr><th>${y}年の和暦</th><td>${all.join('／')}</td></tr><tr><th>干支</th><td>${eto(y)}</td></tr><tr><th>今年の満年齢</th><td>${ageText(y)}</td></tr>`;
      $('#r-formula').textContent = `${y} − ${e.off} ＝ ${wy}${all.length > 1 ? `。${y}年は改元の年なので、${fmtDate(ERAS.find(x => x.start.getFullYear() === y).start)}より前は${all[0]}です。` : ''}`;
    } else {
      const e = ERAS.find(x => x.k === $('#w-era').value), wy = Math.floor(num($('#w-year').value));
      const next = ERAS[ERAS.indexOf(e) - 1];
      const maxY = next ? next.start.getFullYear() - e.off : 999;
      $('#r-label').textContent = '西暦';
      if (wy < 1 || wy > maxY) { $('#r-main').textContent = '—'; $('#r-table').innerHTML = ''; $('#r-formula').textContent = `${e.n}は${maxY === 999 ? '' : `${maxY}年まで`}です。年を確認してください。`; return; }
      const y = wy + e.off;
      $('#r-main').innerHTML = `${y}<small>年</small>`;
      $('#r-table').innerHTML = `<tr><th>和暦</th><td>${e.n}${yn(wy)}年</td></tr><tr><th>西暦</th><td>${y}年</td></tr><tr><th>干支</th><td>${eto(y)}</td></tr><tr><th>今年の満年齢</th><td>${ageText(y)}</td></tr>`;
      const notes = [];
      if (wy === 1 && e.start.getMonth() + e.start.getDate() > 1) notes.push(`${e.n}元年は${fmtDate(e.start)}から`);
      if (next && wy === maxY) { const last = new Date(next.start.getFullYear(), next.start.getMonth(), next.start.getDate() - 1); notes.push(`${e.n}${wy}年は${last.getMonth() + 1}月${last.getDate()}日まで（翌日から${next.n}元年）`); }
      $('#r-formula').textContent = `${wy} ＋ ${e.off} ＝ ${y}` + (notes.length ? '。' + notes.join('、') + '。' : '');
    }
  }
  // URL で条件を渡せる（例：?year=1999 ＝西暦→和暦、?era=R&n=9 ＝和暦→西暦。era は R・H・S・T・M）
  const q = new URLSearchParams(location.search);
  const qYear = q.get('year') || '', qEra = q.get('era') || '', qN = q.get('n') || '';
  if (/^(18[6-9]\d|19\d\d|20\d\d)$/.test(qYear)) $('#w-date').value = `${qYear}-12-31`;
  else if (ERAS.some(e => e.k === qEra) && /^[1-9]\d?$/.test(qN)) {
    $('input[name="dir"][value="w2s"]').checked = true;
    $('#w-era').value = qEra; $('#w-year').value = qN;
  }
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
