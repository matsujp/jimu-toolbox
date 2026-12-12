(function () {
  const { yen, num, $, $$ } = window.JT;
  // 第17号の1文書（売上代金の受取書）の税額表：[上限（以下）, 税額]
  const TABLE = [[1e6, 200], [2e6, 400], [3e6, 600], [5e6, 1000], [1e7, 2000], [2e7, 4000], [3e7, 6000], [5e7, 10000], [1e8, 20000], [2e8, 40000], [3e8, 60000], [5e8, 100000], [1e9, 150000], [Infinity, 200000]];
  const band = b => { let lo = 50000; for (const [hi, t] of TABLE) { if (b <= hi) return { t, lo, hi }; lo = hi; } };
  const man = n => n >= 1e8 ? `${n / 1e8}億円` : `${(n / 1e4).toLocaleString('ja-JP')}万円`;
  function render() {
    const amt = num($('#s-amount').value);
    const sep = ($('input[name="taxsep"]:checked') || {}).value === 'yes';
    const rate = Number(($('input[name="rate"]:checked') || {}).value || 10);
    $('#s-taxrow').hidden = !sep;
    const autoTax = Math.floor(amt * rate / (100 + rate));
    const taxIn = $('#s-tax').value.trim();
    const tax = sep ? (taxIn === '' ? autoTax : num(taxIn)) : 0;
    const base = Math.max(0, amt - tax);
    const kind = $('#s-kind').value, pay = $('#s-pay').value, send = $('#s-send').value, nonbiz = $('#s-nonbiz').checked;
    let stamp = 0, reason = '';
    if (send === 'digital') reason = 'PDFやメールで送る領収書は紙の文書ではないため、印紙税はかかりません。';
    else if (pay === 'card') reason = 'クレジットカード払いの受取書は金銭の受取書に当たらないため不要です。「クレジットカード利用」と書いておきます。';
    else if (nonbiz) reason = '営業に関しない受取書（事業でない個人の取引など）は、金額にかかわらず非課税です。';
    else if (base < 50000) reason = `判定に使う金額が${yen(base)}円で、5万円未満のため非課税です。`;
    else if (kind === 'other') { stamp = 200; reason = '売上代金以外の受取書は、5万円以上なら一律200円です。'; }
    else { const b = band(base); stamp = b.t; reason = `判定に使う金額が${yen(base)}円で、「${man(b.lo)}${b.lo === 50000 ? '以上' : '超'}${b.hi === Infinity ? '' : ` ${man(b.hi)}以下`}」の区分のため${yen(stamp)}円です。`; }
    $('#r-main').innerHTML = stamp ? `${yen(stamp)}<small>円</small>` : '不要';
    let rows = `<tr><th>受取金額（税込）</th><td>${yen(amt)}円</td></tr>`;
    if (sep) rows += `<tr><th>うち消費税額（${rate}%）</th><td>${yen(tax)}円</td></tr>`;
    rows += `<tr><th>判定に使う金額</th><td>${yen(base)}円${sep ? '（税抜）' : '（税込）'}</td></tr><tr><th>収入印紙</th><td>${stamp ? yen(stamp) + '円' : '不要'}</td></tr>`;
    $('#r-table').innerHTML = rows;
    let tip = '';
    if (!sep && send === 'paper' && pay === 'cash' && !nonbiz) {
      const b2 = amt - Math.floor(amt * rate / (100 + rate));
      if (b2 < 50000 && amt >= 50000) tip = ` 消費税額を分けて書けば税抜${yen(b2)}円で判定するので、印紙は不要になります。`;
      else if (kind === 'sales' && amt >= 50000 && band(b2).t < band(amt).t) tip = ` 消費税額を分けて書けば${yen(band(b2).t)}円に下がります。`;
    }
    $('#r-formula').textContent = reason + tip;
  }
  document.addEventListener('input', render);
  document.addEventListener('change', render);
  render();
})();
