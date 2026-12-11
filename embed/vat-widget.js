/* حاسبة ضريبة القيمة المضافة 15% من Wafferna للتضمين في المواقع الأخرى.
   الاستخدام وكود النسخ: https://wafferna.com/vat-calculator-widget.html
   الحساب كله داخل متصفح الزائر: لا يرسل المبلغ لأي جهة، ولا يستخدم كوكيز. */
(function () {
  'use strict';
  var RATE = 0.15;
  var n = 0;

  var CSS =
    ':host{display:block;max-width:440px}' +
    '.w{box-sizing:border-box;font-family:inherit;font-size:16px;line-height:1.5;color:#423A33;background:#F4F3EE;border:1px solid #B1ADA1;border-radius:16px;padding:16px;text-align:start}' +
    '.w *{box-sizing:border-box}' +
    '.w .t{margin:0 0 12px;font-weight:800;font-size:17px;border-inline-start:5px solid #C15F3C;padding-inline-start:10px}' +
    '.w .tg{display:grid;grid-template-columns:1fr 1fr;gap:4px;background:#D9EEF2;border-radius:12px;padding:4px;margin:0 0 12px}' +
    '.w .tg button{font:inherit;font-size:15px;font-weight:700;min-height:48px;border:0;border-radius:9px;background:transparent;color:#423A33;cursor:pointer;padding:6px}' +
    '.w .tg button[aria-pressed="true"]{background:#423A33;color:#F4F3EE}' +
    '.w .tg button:focus-visible,.w .a:focus-visible{outline:3px solid #D6A62D;outline-offset:2px}' +
    '.w label{display:block;font-weight:700;font-size:15px;margin:0 0 6px}' +
    '.w .a{display:block;width:100%;font:inherit;font-size:18px;min-height:48px;padding:8px 12px;border:1px solid #B1ADA1;border-radius:10px;background:#fff;color:#423A33}' +
    '.w dl{margin:12px 0 0;padding:0}' +
    '.w dl div{display:flex;justify-content:space-between;align-items:baseline;gap:10px;padding:7px 2px;border-bottom:1px dashed #B1ADA1}' +
    '.w dt{margin:0;font-size:15px}.w dd{margin:0;font-weight:700;unicode-bidi:isolate;white-space:nowrap}' +
    '.w dl div.tot{border:0;margin-top:8px;background:#423A33;color:#F4F3EE;border-radius:10px;padding:10px 12px}' +
    '.w .tot dt{font-weight:700}.w .tot dd{color:#D6A62D;font-size:20px;font-weight:800}' +
    '.w .ft{margin-top:10px;font-size:13px;color:#423A33}' +
    '::slotted(a){color:#423A33;text-decoration:underline}';

  function num(s) {
    s = String(s || '')
      .replace(/[٠-٩]/g, function (d) { return d.charCodeAt(0) - 0x0660; })
      .replace(/[۰-۹]/g, function (d) { return d.charCodeAt(0) - 0x06F0; })
      .replace(/٫/g, '.')
      .replace(/[,٬\s]/g, '');
    if (!/^\d*\.?\d+$|^\d+\.$/.test(s)) return NaN;
    return parseFloat(s);
  }

  function fmt(v) {
    return v.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ر.س';
  }

  function build(host) {
    if (host.getAttribute('data-wfv-ready')) return;
    host.setAttribute('data-wfv-ready', '1');
    var id = 'wfv-' + (++n);
    var root = host.attachShadow ? host.attachShadow({ mode: 'open' }) : host;
    var box = document.createElement('div');
    box.className = 'w';
    box.setAttribute('dir', 'rtl');
    box.setAttribute('lang', 'ar');
    box.innerHTML =
      '<style>' + CSS + '</style>' +
      '<p class="t">حاسبة ضريبة القيمة المضافة 15%</p>' +
      '<div class="tg" role="group" aria-label="نوع الحساب">' +
        '<button type="button" data-m="add" aria-pressed="true">أضف الضريبة</button>' +
        '<button type="button" data-m="ex" aria-pressed="false">استخرج الضريبة</button>' +
      '</div>' +
      '<label for="' + id + '">المبلغ قبل الضريبة (ريال)</label>' +
      '<input class="a" id="' + id + '" type="text" inputmode="decimal" autocomplete="off" placeholder="مثال: 200">' +
      '<dl aria-live="polite">' +
        '<div><dt>السعر قبل الضريبة</dt><dd data-k="net">—</dd></div>' +
        '<div><dt>الضريبة 15%</dt><dd data-k="vat">—</dd></div>' +
        '<div class="tot"><dt>الإجمالي شامل الضريبة</dt><dd data-k="tot">—</dd></div>' +
      '</dl>' +
      '<div class="ft">' + (host.attachShadow ? '<slot></slot>' : '') + '</div>';
    if (host.attachShadow) {
      root.appendChild(box);
    } else {
      // متصفح قديم بدون Shadow DOM: نحط الحاسبة قبل الرابط ونبقي الرابط مكانه
      host.insertBefore(box, host.firstChild);
    }

    var mode = 'add';
    var q = function (s) { return box.querySelector(s); };
    var input = q('.a'), label = q('label');
    var out = { net: q('[data-k="net"]'), vat: q('[data-k="vat"]'), tot: q('[data-k="tot"]') };

    function calc() {
      var v = num(input.value);
      if (!(v >= 0) || !isFinite(v)) {
        out.net.textContent = out.vat.textContent = out.tot.textContent = '—';
        return;
      }
      var net, vat, tot;
      if (mode === 'add') { net = v; vat = v * RATE; tot = v + vat; }
      else { tot = v; net = v / (1 + RATE); vat = v - net; }
      out.net.textContent = fmt(net);
      out.vat.textContent = fmt(vat);
      out.tot.textContent = fmt(tot);
    }

    var btns = box.querySelectorAll('.tg button');
    for (var i = 0; i < btns.length; i++) {
      btns[i].addEventListener('click', function () {
        mode = this.getAttribute('data-m');
        for (var j = 0; j < btns.length; j++) btns[j].setAttribute('aria-pressed', btns[j] === this ? 'true' : 'false');
        label.textContent = mode === 'add' ? 'المبلغ قبل الضريبة (ريال)' : 'المبلغ شامل الضريبة (ريال)';
        calc();
      });
    }
    input.addEventListener('input', calc);
  }

  function init() {
    var els = document.querySelectorAll('[data-wafferna-vat]');
    for (var i = 0; i < els.length; i++) build(els[i]);
  }

  init();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
})();
