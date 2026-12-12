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
      const raw = basis === 'year' ? amt * 12 / 365 * d : amt / dim * d;
      const full = d === dim;
      const v = full ? amt : raw;
      total += v; days += d;
      rows += `<tr><th>${y}年${m + 1}月（${d}/${dim}日）</th><td>${yen(round(v, mode))}円</td></tr>`;
      f.push(full ? `${y}年${m + 1}月は丸1か月のため月額` : basis === 'year' ? `${yen(amt)}×12÷365×${d}日` : `${yen(amt)}÷${dim}日×${d}日`);
      cur = new Date(y, m + 1, 1);
    }
    const res = round(total, mode);
    $('#r-main').innerHTML = `${yen(res)}<small>円</small>`;
    $('#r-table').innerHTML = `<tr><th>期間</th><td>${fmtDate(s)}〜${fmtDate(e)}</td></tr><tr><th>日数</th><td>${days}日</td></tr>${rows}<tr><th>日割り額</th><td>${yen(res)}円</td></tr>`;
    $('#r-formula').textContent = f.join('、') + '（端数は合計で1回処理）';
  }
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
