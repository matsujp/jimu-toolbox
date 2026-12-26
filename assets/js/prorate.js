(function () {
  const { yen, num, round, $, parseDate, isoDate, fmtDate } = window.JT;
  const now = new Date();
  $('#p-start').value = isoDate(new Date(now.getFullYear(), now.getMonth(), 10));
  $('#p-end').value = isoDate(new Date(now.getFullYear(), now.getMonth() + 1, 0));
  function render() {
    const amt = num($('#p-amount').value), s = parseDate($('#p-start').value), e = parseDate($('#p-end').value);
    const basis = ($('input[name="basis"]:checked') || {}).value, mode = $('#p-round').value;
    if (!s || !e || e < s) { $('#r-main').innerHTML = '—'; $('#r-table').innerHTML = '<tr><th>開始日と終了日を確認してください</th><td></td></tr>'; $('#r-formula').textContent = ''; return; }
    let total = 0, days = 0, rows = '', f = [];
    let cur = new Date(s);
    while (cur <= e) {
      const y = cur.getFullYear(), m = cur.getMonth();
      const mEnd = new Date(y, m + 1, 0);
      const segEnd = mEnd < e ? mEnd : e;
      const d = Math.round((segEnd - cur) / 86400000) + 1;
      const dim = mEnd.getDate();
      const raw = basis === 'year' ? amt * 12 / 365 * d : amt * d / (basis === '30' ? 30 : dim);
      const full = d === dim;
      const v = full ? amt : raw;
      total += v; days += d;
      rows += `<tr><th>${y}年${m + 1}月（${d}/${dim}日）</th><td>${yen(round(v, mode))}円</td></tr>`;
      f.push(full ? `${y}年${m + 1}月は丸1か月のため月額` : basis === 'year' ? `${yen(amt)}×12÷365×${d}日` : `${yen(amt)}÷${basis === '30' ? 30 : dim}日×${d}日`);
      cur = new Date(y, m + 1, 1);
    }
    const res = round(total, mode);
    $('#r-main').innerHTML = `${yen(res)}<small>円</small>`;
    $('#r-table').innerHTML = `<tr><th>期間</th><td>${fmtDate(s)}〜${fmtDate(e)}</td></tr><tr><th>日数</th><td>${days}日</td></tr>${rows}<tr><th>日割り額</th><td>${yen(res)}円</td></tr>`;
    $('#r-formula').textContent = f.join('、') + '（端数は合計で1回処理）';
  }
  // URL で条件を渡せる（例：?amount=100000&start=2026-12-01&end=2026-12-25&basis=month 。basis は month＝その月の日数・year＝365日・30＝30日）
  const q = new URLSearchParams(location.search);
  if (/^\d{1,12}$/.test(q.get('amount') || '')) $('#p-amount').value = q.get('amount');
  const qDate = k => { const v = q.get(k) || ''; const d = /^\d{4}-\d{2}-\d{2}$/.test(v) ? parseDate(v) : null; return d && isoDate(d) === v ? v : ''; };
  const qs = qDate('start'), qe = qDate('end');
  if (qs && qe && qs <= qe) { $('#p-start').value = qs; $('#p-end').value = qe; }
  if (['month', 'year', '30'].includes(q.get('basis'))) $(`input[name="basis"][value="${q.get('basis')}"]`).checked = true;
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
