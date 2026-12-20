(function () {
  const { $, num, parseDate, isoDate, fmtDate, holidayName } = window.JT;
  const now = new Date();
  $('#b-start').value = isoDate(now);
  $('#b-end').value = isoDate(new Date(now.getFullYear(), now.getMonth() + 1, 0));
  function offReason(d, o) {
    const md = `${d.getMonth() + 1}/${d.getDate()}`;
    if (o.sat && d.getDay() === 6) return '土曜日';
    if (o.sun && d.getDay() === 0) return '日曜日';
    if (o.hol) { const h = holidayName(d); if (h) return h; }
    if (o.ny && ((d.getMonth() === 11 && d.getDate() >= 29) || (d.getMonth() === 0 && d.getDate() <= 3))) return '年末年始';
    if (o.extra.has(md)) return '休業日（追加）';
    return '';
  }
  function render() {
    const mode = ($('input[name="mode"]:checked') || {}).value;
    $('#b-add').hidden = mode !== 'add'; $('#b-count').hidden = mode !== 'count';
    const o = {
      sat: $('#b-sat').checked, sun: $('#b-sun').checked, hol: $('#b-hol').checked, ny: $('#b-ny').checked,
      extra: new Set($('#b-extra').value.split(/[,、\s]+/).filter(Boolean).map(s => s.replace(/[０-９]/g, c => String.fromCharCode(c.charCodeAt(0) - 0xFEE0)).replace(/月/, '/').replace(/日/, '').replace(/^0/, '').replace(/\/0/, '/')))
    };
    const s = parseDate($('#b-start').value);
    if (!s) return;
    const skipped = [];
    if (mode === 'add') {
      const n = Math.max(0, Math.min(3650, Math.floor(num($('#b-n').value)))), dir = Number($('#b-dir').value);
      let d = new Date(s), c = 0, guard = 0;
      while (c < n && guard++ < 20000) { d.setDate(d.getDate() + dir); const r = offReason(d, o); if (r) skipped.push([new Date(d), r]); else c++; }
      $('#r-label').textContent = `${n}営業日${dir > 0 ? '後' : '前'}`;
      $('#r-main').textContent = n ? fmtDate(d) : fmtDate(s);
      const cal = Math.round(Math.abs(d - s) / 86400000);
      $('#r-table').innerHTML = `<tr><th>開始日</th><td>${fmtDate(s)}</td></tr><tr><th>${n}営業日${dir > 0 ? '後' : '前'}</th><td>${fmtDate(d)}</td></tr><tr><th>暦の日数</th><td>${cal}日</td></tr><tr><th>飛ばした休日</th><td>${skipped.length}日</td></tr>`;
      $('#r-formula').textContent = (skipped.length ? '飛ばした日：' + skipped.slice(0, 12).map(([x, r]) => `${x.getMonth() + 1}/${x.getDate()}（${r}）`).join('、') + (skipped.length > 12 ? ' ほか' : '') + '。' : '') + '開始日は数えず、翌日から1営業日目として数えています。';
    } else {
      const e = parseDate($('#b-end').value);
      if (!e || e < s) { $('#r-label').textContent = '営業日数'; $('#r-main').textContent = '—'; $('#r-table').innerHTML = '<tr><th>開始日と終了日を確認してください</th><td></td></tr>'; $('#r-formula').textContent = ''; return; }
      let c = 0, total = 0;
      for (let d = new Date(s); d <= e && total < 20000; d.setDate(d.getDate() + 1)) { total++; const r = offReason(d, o); if (r) skipped.push([new Date(d), r]); else c++; }
      $('#r-label').textContent = '営業日数';
      $('#r-main').innerHTML = `${c}<small>日</small>`;
      $('#r-table').innerHTML = `<tr><th>期間</th><td>${fmtDate(s)}〜${fmtDate(e)}</td></tr><tr><th>暦の日数</th><td>${total}日</td></tr><tr><th>休日</th><td>${skipped.length}日</td></tr><tr><th>営業日数</th><td>${c}日</td></tr>`;
      const hols = skipped.filter(([, r]) => r !== '土曜日' && r !== '日曜日');
      $('#r-formula').textContent = '開始日と終了日を含めて数えています。' + (hols.length ? '土日以外の休み：' + hols.slice(0, 12).map(([x, r]) => `${x.getMonth() + 1}/${x.getDate()}（${r}）`).join('、') + (hols.length > 12 ? ' ほか' : '') + '。' : '');
    }
  }
  // URL で条件を渡せる（例：?start=2026-12-25&n=5 、?mode=count&start=2027-01-01&end=2027-01-31 、?ny=0 で年末年始を休みにしない）
  const q = new URLSearchParams(location.search);
  const qd = k => { const v = q.get(k) || ''; return /^\d{4}-\d{2}-\d{2}$/.test(v) && !isNaN(parseDate(v)) ? v : ''; };
  if (q.get('mode') === 'count' || q.get('mode') === 'add') { const el = $(`input[name="mode"][value="${q.get('mode')}"]`); if (el) el.checked = true; }
  if (qd('start')) $('#b-start').value = qd('start');
  if (qd('end')) $('#b-end').value = qd('end');
  if (q.get('n') && /^\d{1,4}$/.test(q.get('n'))) $('#b-n').value = q.get('n');
  if (q.get('dir') === 'before') $('#b-dir').value = '-1';
  if (q.get('ny') === '0') $('#b-ny').checked = false;
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
