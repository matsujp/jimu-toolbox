(function () {
  const { yen, num, $, $$ } = window.JT;
  const wh = b => (b <= 1000000 ? Math.floor(b * 0.1021) : Math.floor((b - 1000000) * 0.2042) + 102100);
  const val = n => ($(`input[name="${n}"]:checked`) || {}).value;
  function fwd(fee, taxSep, baseIncl) {
    const tax = taxSep ? Math.floor(fee * 0.1) : 0;
    const incl = fee + tax;
    const w = wh(baseIncl ? incl : fee);
    return { fee, tax, incl, w, net: incl - w };
  }
  function rev(net, taxSep, baseIncl) {
    // 手取りが net 以上になる最小の報酬額を探す
    const rate = (taxSep ? 1.1 : 1) - (baseIncl ? (taxSep ? 1.1 : 1) : 1) * 0.1021;
    let fee = Math.max(0, Math.floor(net / rate) - 5);
    while (fwd(fee, taxSep, baseIncl).net < net) fee++;
    return fwd(fee, taxSep, baseIncl);
  }
  function render() {
    const dir = val('dir'), taxSep = val('tax') === 'sep', baseIncl = val('base') === 'incl';
    $('#w-amount-l').textContent = dir === 'rev' ? '受け取りたい金額（振込額）' : '報酬額（税抜）';
    $('#w-amount-h').textContent = dir === 'rev' ? '源泉徴収が引かれたあとに受け取りたい金額' : '消費税を含まない報酬の金額';
    $$('input[name="base"]').forEach(i => (i.disabled = !taxSep));
    const a = num($('#w-amount').value);
    const r = dir === 'rev' ? rev(a, taxSep, baseIncl && taxSep) : fwd(a, taxSep, baseIncl && taxSep);
    $('#r-label').textContent = dir === 'rev' ? '必要な報酬額（税抜）' : '振込される金額（手取り）';
    $('#r-main').innerHTML = `${yen(dir === 'rev' ? r.fee : r.net)}<small>円</small>`;
    $('#r-table').innerHTML = `<tr><th>報酬額（税抜）</th><td>${yen(r.fee)}円</td></tr>` +
      (taxSep ? `<tr><th>消費税（10%）</th><td>${yen(r.tax)}円</td></tr><tr><th>請求額（税込）</th><td>${yen(r.incl)}円</td></tr>` : '') +
      `<tr><th>源泉徴収税</th><td>−${yen(r.w)}円</td></tr><tr><th>振込額（手取り）</th><td>${yen(r.net)}円</td></tr>`;
    const base = baseIncl && taxSep ? r.incl : r.fee;
    $('#r-formula').textContent = base <= 1000000 ? `源泉徴収税 ＝ ${yen(base)} × 10.21% ＝ ${yen(r.w)}円（1円未満切り捨て）` : `源泉徴収税 ＝ （${yen(base)} − 1,000,000）× 20.42% ＋ 102,100 ＝ ${yen(r.w)}円`;
  }
  // URLの ?dir=rev&amount=100000&tax=none で条件を指定して開ける（SNS・解説記事からの案内用）
  const q = new URLSearchParams(location.search);
  const pick = (n, v) => { const el = $(`input[name="${n}"][value="${v}"]`); if (el) el.checked = true; };
  if (q.get('dir')) pick('dir', q.get('dir'));
  if (q.get('tax')) pick('tax', q.get('tax'));
  if (q.get('base')) pick('base', q.get('base'));
  if (q.get('amount') && num(q.get('amount')) > 0) $('#w-amount').value = num(q.get('amount')).toLocaleString('ja-JP');
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
