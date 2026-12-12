(function () {
  const { $, parseDate, isoDate, fmtDate, holidayName } = window.JT;
  const now = new Date();
  $('#d-date').value = isoDate(now);
  const lastDay = (y, m) => new Date(y, m + 1, 0).getDate();
  function render() {
    const d = parseDate($('#d-date').value);
    if (!d) return;
    const close = Number($('#d-close').value), addM = Number($('#d-month').value), pay = Number($('#d-pay').value);
    const hol = ($('input[name="hol"]:checked') || {}).value;
    const extra = new Set($('#d-extra').value.split(/[,、\s]+/).filter(Boolean).map(s => s.replace(/月/, '/').replace(/日/, '')));
    // 締め日
    let cy = d.getFullYear(), cm = d.getMonth();
    const cday = Math.min(close, lastDay(cy, cm));
    if (d.getDate() > cday) { cm++; if (cm > 11) { cm = 0; cy++; } }
    const closeDate = new Date(cy, cm, Math.min(close, lastDay(cy, cm)));
    // 支払日
    let py = cy, pm = cm + addM; py += Math.floor(pm / 12); pm %= 12;
    let payDate = new Date(py, pm, Math.min(pay, lastDay(py, pm)));
    if (addM === 0 && payDate < closeDate) { pm++; if (pm > 11) { pm = 0; py++; } payDate = new Date(py, pm, Math.min(pay, lastDay(py, pm))); }
    const base = new Date(payDate);
    const isOff = x => x.getDay() === 0 || x.getDay() === 6 || !!holidayName(x) || extra.has(`${x.getMonth() + 1}/${x.getDate()}`);
    const reason = x => x.getDay() === 0 ? '日曜' : x.getDay() === 6 ? '土曜' : holidayName(x) || '休業日';
    let note = '';
    if (hol !== 'none' && isOff(payDate)) {
      note = `${fmtDate(base)}は${reason(base)}のため`;
      while (isOff(payDate)) payDate.setDate(payDate.getDate() + (hol === 'prev' ? -1 : 1));
      note += hol === 'prev' ? '前の営業日に' : '次の営業日に';
    }
    const days = Math.round((payDate - d) / 86400000);
    $('#r-main').textContent = fmtDate(payDate);
    $('#r-table').innerHTML = `<tr><th>取引日</th><td>${fmtDate(d)}</td></tr><tr><th>締め日</th><td>${fmtDate(closeDate)}</td></tr><tr><th>本来の支払日</th><td>${fmtDate(base)}</td></tr><tr><th>支払期日</th><td>${fmtDate(payDate)}</td></tr><tr><th>取引日から</th><td>${days}日${days > 60 ? '（60日を超えています）' : '（60日以内）'}</td></tr>`;
    $('#r-formula').textContent = note ? note + 'しました。' : '';
  }
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
