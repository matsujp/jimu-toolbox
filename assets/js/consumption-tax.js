(function () {
  const { yen, num, round, $ } = window.JT;
  const val = n => ($(`input[name="${n}"]:checked`) || {}).value;
  function one(a, from, rate, mode) {
    if (from === 'excl') { const tax = round(a * rate / 100, mode); return { excl: a, tax, incl: a + tax }; }
    const tax = round(a * rate / (100 + rate), mode); return { excl: a - tax, tax, incl: a };
  }
  function render() {
    const from = val('from'), rate = Number(val('rate')), mode = $('#c-round').value;
    const r = one(num($('#c-amount').value), from, rate, mode);
    $('#r-label').textContent = from === 'excl' ? '税込価格' : '税抜価格';
    $('#r-main').innerHTML = `${yen(from === 'excl' ? r.incl : r.excl)}<small>円</small>`;
    let html = `<tr><th>税抜価格</th><td>${yen(r.excl)}円</td></tr><tr><th>消費税（${rate}%）</th><td>${yen(r.tax)}円</td></tr><tr><th>税込価格</th><td>${yen(r.incl)}円</td></tr>`;
    const lines = $('#c-bulk').value.split(/\n/).map(s => s.trim()).filter(Boolean);
    if (lines.length) {
      const t = { excl: 0, tax: 0, incl: 0 };
      html += `<tr><th colspan="2">まとめて計算（${lines.length}件）</th></tr>`;
      lines.forEach(l => { const x = one(num(l), from, rate, mode); t.excl += x.excl; t.tax += x.tax; t.incl += x.incl; html += `<tr><th>${yen(num(l))}円 →</th><td>税抜 ${yen(x.excl)} ／ 税 ${yen(x.tax)} ／ 税込 ${yen(x.incl)}</td></tr>`; });
      html += `<tr><th>合計</th><td>税抜 ${yen(t.excl)} ／ 税 ${yen(t.tax)} ／ 税込 ${yen(t.incl)}</td></tr>`;
    }
    $('#r-table').innerHTML = html;
    $('#r-formula').textContent = from === 'excl' ? `消費税 ＝ ${yen(r.excl)} × ${rate}% ＝ ${yen(r.tax)}円` : `消費税 ＝ ${yen(r.incl)} × ${rate} ÷ ${100 + rate} ＝ ${yen(r.tax)}円`;
  }
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
