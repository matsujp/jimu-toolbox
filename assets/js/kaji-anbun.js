(function () {
  const { yen, num, round, $ } = window.JT;
  const items = [
    ['rent', '家賃', '地代家賃'],
    ['elec', '電気代', '水道光熱費'],
    ['phone', 'スマホ・ネット', '通信費'],
    ['car', '車・ガソリン', '旅費交通費など']
  ];
  const pct = v => Math.min(Math.max(num(String(v).replace(/[%％]/g, '')), 0), 100);
  function render() {
    const mode = $('#k-round').value;
    let total = 0, rows = '', f = [];
    for (const [id, name, acct] of items) {
      const amt = num($('#k-' + id).value), r = pct($('#k-' + id + '-r').value);
      if (!amt) continue;
      const v = round(amt * r / 100, mode);
      total += v;
      rows += `<tr><th>${name}（${r}%・${acct}）</th><td>${yen(v)}円</td></tr>`;
      f.push(`${yen(amt)}×${r}%`);
    }
    $('#r-main').innerHTML = `${yen(total)}<small>円</small>`;
    $('#r-table').innerHTML = rows ? `${rows}<tr><th>合計</th><td>${yen(total)}円</td></tr>` : '<tr><th>支払額を入れてください</th><td></td></tr>';
    $('#r-formula').textContent = f.length ? f.join('、') + '（行ごとに端数処理）' : '';
    const p = num($('#a-part').value), a = num($('#a-all').value);
    $('#a-res').textContent = p >= 0 && a > 0 ? `割合 ＝ ${p} ÷ ${a} ＝ ${Math.round(p / a * 1000) / 10}%` : '数値を入れてください';
  }
  $('#a-apply').addEventListener('click', () => {
    const p = num($('#a-part').value), a = num($('#a-all').value);
    if (!(p >= 0 && a > 0)) return;
    const r = Math.min(Math.round(p / a * 1000) / 10, 100);
    const to = $('#k-' + $('#a-to').value + '-r');
    to.value = String(r);
    render();
    to.focus();
  });
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
