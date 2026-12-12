(function () {
  const { yen, num, $ } = window.JT;
  function render() {
    const net = num($('#r-net').value), exp = num($('#r-exp').value), tax = Math.min(90, Math.max(0, num($('#r-tax').value)));
    const days = num($('#r-days').value), hours = num($('#r-hours').value), bill = Math.min(100, Math.max(0, num($('#r-bill').value))), months = Math.min(12, Math.max(0, num($('#r-months').value)));
    const sales = net / (1 - tax / 100) + exp;
    const billHours = days * hours * (bill / 100) * months;
    const billDays = days * (bill / 100) * months;
    if (!(billHours > 0)) { $('#r-main').innerHTML = '—'; $('#r-table').innerHTML = '<tr><th>稼働日数・時間・割合・月数を入れてください</th><td></td></tr>'; $('#r-formula').textContent = ''; return; }
    const hourly = Math.ceil(sales / billHours), daily = Math.ceil(sales / billDays), monthly = Math.ceil(sales / months);
    $('#r-main').innerHTML = `${yen(hourly)}<small>円</small>`;
    $('#r-table').innerHTML = `<tr><th>必要な年間売上</th><td>${yen(Math.ceil(sales))}円</td></tr><tr><th>うち税金と社会保険</th><td>${yen(Math.ceil(sales - exp - net))}円</td></tr><tr><th>請求できる時間（年）</th><td>${yen(billHours)}時間</td></tr><tr><th>時給単価</th><td>${yen(hourly)}円</td></tr><tr><th>日単価</th><td>${yen(daily)}円</td></tr><tr><th>月単価（月の売上目標）</th><td>${yen(monthly)}円</td></tr>`;
    $('#r-formula').textContent = `${yen(net)} ÷ (1 − ${tax}%) ＋ ${yen(exp)} ＝ 売上 ${yen(Math.ceil(sales))}円。${days}日 × ${hours}時間 × ${bill}% × ${months}か月 ＝ ${yen(billHours)}時間。単価は1円未満を切り上げています。`;
  }
  document.addEventListener('input', render);
  render();
})();
