(function () {
  const { yen, num, round, $, $$, parseDate } = window.JT;
  const KEY = 'jimu-toolbox.invoice.v1';
  const form = $('#inv-form');
  const itemsEl = $('#items');
  const sheet = $('#sheet');
  let stamp = '';
  const LABELS = {
    invoice: { title: '請 求 書', date: '請求日', due: 'お支払期限', subject: '件名', total: 'ご請求金額', lead: '下記のとおりご請求申し上げます。', showDue: true, showBank: true },
    estimate: { title: '御 見 積 書', date: '見積日', due: '有効期限', subject: '件名', total: 'お見積金額', lead: '下記のとおりお見積申し上げます。', showDue: true, showBank: false },
    delivery: { title: '納 品 書', date: '納品日', due: '', subject: '件名', total: '合計金額', lead: '下記のとおり納品いたします。', showDue: false, showBank: false },
    receipt: { title: '領 収 書', date: '発行日', due: '', subject: '但し書き', total: '領収金額', lead: '上記正に領収いたしました。', showDue: false, showBank: false }
  };
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const today = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  const endOfNextMonth = () => { const d = new Date(); const e = new Date(d.getFullYear(), d.getMonth() + 2, 0); return `${e.getFullYear()}-${String(e.getMonth() + 1).padStart(2, '0')}-${String(e.getDate()).padStart(2, '0')}`; };
  const jpDate = s => { const d = parseDate(s); return d ? `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日` : ''; };

  function itemRow(it) {
    const div = document.createElement('div');
    div.className = 'item-row';
    div.innerHTML = `
      <div class="item-head"><input type="text" class="i-name" placeholder="品目・内容" aria-label="品目" value="${esc(it.name)}"><button type="button" class="del" aria-label="この行を削除">削除</button></div>
      <div class="row3">
        <div class="field"><label class="hint">数量</label><input type="text" inputmode="decimal" class="i-qty" value="${esc(it.qty)}"></div>
        <div class="field"><label class="hint">単位</label><input type="text" class="i-unit" placeholder="式" value="${esc(it.unit)}"></div>
        <div class="field"><label class="hint">単価（円）</label><input type="text" inputmode="numeric" class="i-price" value="${esc(it.price)}"></div>
      </div>
      <div class="field"><label class="hint">税率</label><select class="i-rate"><option value="10">10%</option><option value="8">8%（軽減税率）</option><option value="0">対象外・非課税</option></select></div>`;
    $('.i-rate', div).value = String(it.rate == null ? 10 : it.rate);
    $('.del', div).addEventListener('click', () => { div.remove(); if (!$$('.item-row').length) addItem(); update(); });
    return div;
  }
  function addItem(it) { itemsEl.appendChild(itemRow(it || { name: '', qty: 1, unit: '', price: '', rate: 10 })); }

  function read() {
    const fd = new FormData(form);
    const v = Object.fromEntries(fd.entries());
    v.wh = $('#f-wh').checked;
    v.items = $$('.item-row').map(r => ({ name: $('.i-name', r).value, qty: $('.i-qty', r).value, unit: $('.i-unit', r).value, price: $('.i-price', r).value, rate: Number($('.i-rate', r).value) }));
    v.stamp = stamp;
    return v;
  }
  function write(v) {
    Object.entries(v).forEach(([k, val]) => {
      if (k === 'items' || k === 'stamp' || k === 'wh') return;
      const els = $$(`[name="${k}"]`, form);
      els.forEach(el => { if (el.type === 'radio') el.checked = el.value === val; else if (el.type !== 'file') el.value = val; });
    });
    $('#f-wh').checked = !!v.wh;
    stamp = v.stamp || '';
    itemsEl.innerHTML = '';
    (v.items && v.items.length ? v.items : [{}]).forEach(it => addItem(Object.assign({ name: '', qty: 1, unit: '', price: '', rate: 10 }, it)));
  }

  function calc(v) {
    const mode = v.round || 'floor';
    const groups = { 10: 0, 8: 0, 0: 0 };
    const lines = v.items.map(it => {
      const qty = num(it.qty), price = num(it.price);
      const amount = round(qty * price, 'round');
      groups[it.rate] = (groups[it.rate] || 0) + amount;
      return Object.assign({}, it, { qtyN: qty, priceN: price, amount });
    }).filter(l => l.name || l.amount);
    const res = { lines, rows: [], excl: 0, tax: 0, incl: 0 };
    [10, 8].forEach(r => {
      const g = groups[r]; if (!g) return;
      let excl, tax;
      if (v.priceMode === 'incl') { tax = round(g * r / (100 + r), mode); excl = g - tax; }
      else { excl = g; tax = round(g * r / 100, mode); }
      res.rows.push({ rate: r, excl, tax, incl: excl + tax });
      res.excl += excl; res.tax += tax;
    });
    if (groups[0]) { res.rows.push({ rate: 0, excl: groups[0], tax: 0, incl: groups[0] }); res.excl += groups[0]; }
    res.incl = res.excl + res.tax;
    res.wh = 0;
    if (v.wh && v.docType !== 'delivery') {
      const base = res.excl;
      res.wh = base <= 1000000 ? Math.floor(base * 0.1021) : Math.floor((base - 1000000) * 0.2042) + 102100;
    }
    res.pay = res.incl - res.wh;
    return res;
  }

  function render() {
    const v = read();
    const L = LABELS[v.docType] || LABELS.invoice;
    $('#l-date').textContent = L.date;
    $('#l-due').textContent = L.due || '期限';
    $('#w-due').hidden = !L.showDue;
    $('#l-subject').textContent = L.subject;
    $('#w-bank').hidden = !L.showBank;
    const reg = (v.reg || '').trim();
    $('#reg-hint').classList.toggle('warn', reg && !/^T\d{13}$/.test(reg.replace(/[\s-]/g, '')));
    const c = calc(v);
    const unitPriceHead = v.priceMode === 'incl' ? '単価（税込）' : '単価';
    const amountHead = v.priceMode === 'incl' ? '金額（税込）' : '金額';
    const hasReduced = c.lines.some(l => l.rate === 8);
    const minRows = 6;
    const blank = Math.max(0, minRows - c.lines.length);
    const rowsHtml = c.lines.map(l => `<tr><td>${esc(l.name)}${l.rate === 8 ? ' ※' : ''}</td><td class="num">${l.qtyN ? esc(String(l.qtyN)) : ''}${esc(l.unit)}</td><td class="num">${yen(l.priceN)}</td><td class="num">${l.rate ? l.rate + '%' : '対象外'}</td><td class="num">${yen(l.amount)}</td></tr>`).join('') +
      Array(blank).fill('<tr><td>&nbsp;</td><td></td><td></td><td></td><td></td></tr>').join('');
    const taxRows = c.rows.map(r => r.rate ? `<tr><th>${r.rate}%対象（税抜）</th><td class="num">${yen(r.excl)}円</td></tr><tr><th>　消費税（${r.rate}%）</th><td class="num">${yen(r.tax)}円</td></tr>` : `<tr><th>対象外・非課税</th><td class="num">${yen(r.excl)}円</td></tr>`).join('');
    const whRows = c.wh ? `<tr><th>合計（税込）</th><td class="num">${yen(c.incl)}円</td></tr><tr><th>源泉徴収税</th><td class="num">−${yen(c.wh)}円</td></tr>` : '';
    const isReceipt = v.docType === 'receipt';
    sheet.innerHTML = `
      <div class="meta">${v.no ? `No. ${esc(v.no)}<br>` : ''}${L.date}：${jpDate(v.date)}</div>
      <h2>${L.title}</h2>
      <div class="parties">
        <div class="to">
          <div class="name">${esc(v.to) || '&nbsp;'} ${esc(v.honor)}</div>
          <p>${isReceipt ? '' : L.lead}</p>
          ${v.subject ? `<p><b>${L.subject}：</b>${esc(v.subject)}</p>` : ''}
          <div class="total-box"><span class="lbl">${L.total}</span><span class="amt">¥${yen(c.pay)}-</span></div>
          ${isReceipt ? `<p>${L.lead}</p>` : ''}
          ${L.showDue && v.due ? `<p><b>${L.due}：</b>${jpDate(v.due)}</p>` : ''}
        </div>
        <div class="from">
          ${stamp ? `<img class="stamp-img" src="${stamp}" alt="">` : ''}
          <div class="fname">${esc(v.from)}</div>
          ${reg ? `<div>登録番号：${esc(reg)}</div>` : ''}
          <div>${esc(v.addr).replace(/\n/g, '<br>')}</div>
          ${v.tel ? `<div>TEL：${esc(v.tel)}</div>` : ''}${v.mail ? `<div>${esc(v.mail)}</div>` : ''}
        </div>
      </div>
      <table><thead><tr><th>品目</th><th>数量</th><th>${unitPriceHead}</th><th>税率</th><th>${amountHead}</th></tr></thead><tbody>${rowsHtml}</tbody></table>
      ${hasReduced ? '<div class="reduced-note">※は軽減税率（8%）対象</div>' : ''}
      <table class="sum"><tbody>${taxRows}<tr><th>消費税合計</th><td class="num">${yen(c.tax)}円</td></tr>${whRows}<tr class="grand"><th>${L.total}</th><td class="num">${yen(c.pay)}円</td></tr></tbody></table>
      ${L.showBank && v.bank ? `<div class="bank"><b>お振込先</b><br>${esc(v.bank)}</div>` : ''}
      ${v.notes ? `<div class="notes"><b>備考</b><br>${esc(v.notes)}</div>` : ''}`;
    fit();
    if (keep) try { localStorage.setItem(KEY, JSON.stringify(v)); } catch (e) {}
  }
  let t; function update() { clearTimeout(t); t = setTimeout(render, 60); }

  function fit() {
    const wrap = $('#preview-scroll');
    const w = wrap.clientWidth - 32;
    const s = Math.min(1, w / 794);
    sheet.style.transform = s < 1 ? `scale(${s})` : '';
    wrap.style.height = s < 1 ? `${1123 * s + 32}px` : '';
  }

  const SAMPLE = {
    docType: 'invoice', no: `${new Date().getFullYear()}-012`, date: today(), due: endOfNextMonth(), subject: `ウェブサイト更新作業（${new Date().getMonth() + 1}月分）`, to: '株式会社サンプル商事', honor: '御中',
    from: 'やまだデザイン室　山田 花子', reg: 'T1234567890123', addr: '〒100-0000\n東京都千代田区丸の内 0-0-0', tel: '03-0000-0000', mail: 'hello@example.com',
    priceMode: 'excl', round: 'floor', wh: false, bank: '〇〇銀行 本店営業部 普通 1234567\nヤマダ ハナコ', notes: 'お振込手数料はご負担いただけますと幸いです。',
    items: [{ name: 'トップページ更新', qty: 1, unit: '式', price: 50000, rate: 10 }, { name: 'バナー制作', qty: 3, unit: '点', price: 8000, rate: 10 }, { name: '打ち合わせ用お菓子（立替）', qty: 1, unit: '箱', price: 1080, rate: 8 }]
  };

  // ?type=receipt&sample=gessha で開く見本（解説「月謝の領収書の書き方」からのリンク用）
  const GESSHA = {
    docType: 'receipt', no: '', date: today(), due: '', to: '山田 花子', honor: '様', priceMode: 'incl', round: 'floor', wh: false, notes: '',
    from: '〇〇ピアノ教室　鈴木 春子', reg: '', addr: '東京都〇〇区〇〇 0-0-0', tel: '', mail: ''
  };
  // 見本の月は開いた月、1年分は12月ならその年・それ以外は前の年（年明けに前年分を頼まれることが多いため）
  const now = new Date(); const thisM = now.getMonth() + 1; const sampleY = thisM === 12 ? now.getFullYear() : now.getFullYear() - 1;
  const LINK_SAMPLES = {
    'cancel': Object.assign({}, GESSHA, { from: '〇〇サロン　鈴木 春子', subject: `${thisM}月${now.getDate()}日ご予約分 キャンセル料として`, items: [{ name: 'キャンセル料', qty: 1, unit: '回', price: 5000, rate: 0 }] }),
    'lesson': Object.assign({}, GESSHA, { subject: `山田 太郎さん ${thisM}月${now.getDate()}日 ピアノレッスン代（1回分）として`, items: [{ name: 'ピアノレッスン代', qty: 1, unit: '回', price: 3000, rate: 10 }] }),
    'gessha': Object.assign({}, GESSHA, { subject: `山田 太郎さん ${thisM}月分 ピアノレッスン月謝として`, items: [{ name: `${thisM}月分 月謝`, qty: 1, unit: 'か月', price: 8000, rate: 10 }] }),
    'gessha-year': Object.assign({}, GESSHA, { subject: `山田 太郎さん ${sampleY}年1月〜12月分 ピアノレッスン月謝として`, notes: `${sampleY}年1月〜12月に、上記の金額を受領しました。`, items: [{ name: `月謝（${sampleY}年1月〜12月分）`, qty: 12, unit: 'か月', price: 8000, rate: 10 }] })
  };
  let keep = true; // 見本を開いただけのときは、保存済みの入力を上書きしない（書き換えたら保存する）
  const startKeep = () => { keep = true; };
  form.addEventListener('input', startKeep);
  form.addEventListener('change', startKeep);
  $$('#btn-add, #btn-sample, #btn-clear').forEach(b => b.addEventListener('click', startKeep));
  form.addEventListener('input', update);
  form.addEventListener('change', update);
  $('#btn-add').addEventListener('click', () => { addItem(); update(); });
  $('#btn-sample').addEventListener('click', () => { write(SAMPLE); render(); });
  $('#btn-clear').addEventListener('click', () => {
    const v = read();
    write({ docType: v.docType, date: today(), due: endOfNextMonth(), honor: '御中', priceMode: 'excl', round: 'floor', from: '', reg: '', addr: '', tel: '', mail: '', items: [] });
    stamp = ''; $('#f-stamp').value = '';
    try { localStorage.removeItem(KEY); } catch (e) {}
    render();
  });
  // 書類を作り終えた（印刷画面を開いた）あとに、記録用の台帳を1つだけ案内する。月謝・レッスン代の領収書は月謝台帳、それ以外は請求台帳
  const showNext = v => {
    $('#next-doc').hidden = false;
    const lesson = v.docType === 'receipt' && /月謝|レッスン|授業料|受講料/.test([v.subject].concat((v.items || []).map(i => i.name)).join(' '));
    $('#next-gessha').hidden = !lesson;
    $('#next-ledger').hidden = lesson;
  };
  $('#btn-print').addEventListener('click', () => { render(); const old = document.title; const v = read(); document.title = `${(LABELS[v.docType] || LABELS.invoice).title.replace(/\s/g, '')}_${v.to || ''}_${v.date || ''}`; window.print(); setTimeout(() => (document.title = old), 500); showNext(v); });
  // 次の1枚：番号を1つ進め、日付を今日にする。期限は前の書類と同じ間隔（月末払いは月末のまま、見積書は日数）でずらす
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const nextNo = (no, prevDate) => {
    const m = String(no || '').match(/^(.*?)(\d+)(\D*)$/);
    if (!m) return no || '';
    const now8 = today().replace(/-/g, ''), old8 = String(prevDate || '').replace(/-/g, '');
    // 番号の前半が前の書類の年・年月・年月日なら、変わったときに新しくして1番から
    for (const n of [8, 6, 4]) {
      const head = m[1].match(new RegExp(`^(|.*\\D)${old8.slice(0, n) || 'x'}(\\D+)$`));
      if (head && now8 > old8 && old8.slice(0, n) !== now8.slice(0, n)) return head[1] + now8.slice(0, n) + head[2] + '1'.padStart(m[2].length, '0') + m[3];
    }
    return m[1] + String(Number(m[2]) + 1).padStart(m[2].length, '0') + m[3];
  };
  const nextDue = v => {
    const a = parseDate(v.date), b = parseDate(v.due), n = new Date();
    if (!a || !b || b < a) return v.due ? endOfNextMonth() : '';
    if (v.docType === 'estimate') return iso(new Date(n.getFullYear(), n.getMonth(), n.getDate() + Math.round((b - a) / 86400000)));
    const months = (b.getFullYear() - a.getFullYear()) * 12 + b.getMonth() - a.getMonth();
    const last = d => new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();
    const to = new Date(n.getFullYear(), n.getMonth() + months, 1);
    const day = b.getDate() === last(b) ? last(to) : Math.min(b.getDate(), last(to));
    const due = new Date(to.getFullYear(), to.getMonth(), day);
    return iso(due < n ? new Date(to.getFullYear(), to.getMonth() + 1, Math.min(day, last(new Date(to.getFullYear(), to.getMonth() + 1, 1)))) : due);
  };
  $('#btn-next').addEventListener('click', () => {
    keep = true;
    const v = read(); const label = (LABELS[v.docType] || LABELS.invoice);
    v.no = nextNo(v.no, v.date); v.due = nextDue(v); v.date = today();
    write(v); render();
    $('#next-gessha').hidden = true; $('#next-ledger').hidden = true;
    $('#next-hint').textContent = `${v.no ? `番号を「${v.no}」、` : ''}${label.date}を今日にしました。宛先と${label.subject}${label.showDue ? `、${label.due}` : ''}を確かめてください。`;
    $('#f-to').focus(); $('#f-to').select();
  });
  $('#f-stamp').addEventListener('change', e => {
    const f = e.target.files[0]; if (!f) return;
    const r = new FileReader(); r.onload = () => { stamp = r.result; render(); }; r.readAsDataURL(f);
  });
  window.addEventListener('resize', fit);

  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) {}
  if (saved) { write(saved); if (saved.date && saved.date !== today()) $('#next-doc').hidden = false; } // 前に作った書類が残っているとき
  else { write({ docType: 'invoice', date: today(), due: endOfNextMonth(), honor: '御中', priceMode: 'excl', round: 'floor', items: [] }); }
  // ?type=estimate などで書類の種類を選んだ状態で開く（解説記事からのリンク用）
  const qs = new URLSearchParams(location.search);
  const ls = qs.get('sample');
  if (ls && Object.prototype.hasOwnProperty.call(LINK_SAMPLES, ls)) { keep = false; write(LINK_SAMPLES[ls]); }
  const qt = qs.get('type');
  if (qt && LABELS[qt]) { const r = $(`input[name="docType"][value="${qt}"]`, form); if (r) r.checked = true; }
  render();
})();
