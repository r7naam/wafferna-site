// One entry per cover. id = the page it belongs to, file = the name in /covers/ (no extension).
// title: two lines; accent: which line(s) are terracotta. svg: the 620x630 illustration (left side).
// Colours: dark #3d3929, terracotta #c4623d, mustard #e3a92b, cream #faf7f0, grey #d6d1c6 / #b9b2a3,
// kraft #e4c48f / #cfa769, sky #cfe7ee. Outline with class "k" (6px) or "k4" (4px).
const S = (inner) => `<svg viewBox="0 0 620 630" xmlns="http://www.w3.org/2000/svg">${inner}</svg>`;
const T = '#c4623d', M = '#e3a92b', C = '#faf7f0', G = '#d6d1c6', G2 = '#b9b2a3', D = '#3d3929', K = '#e4c48f', K2 = '#cfa769', SKY = '#cfe7ee';

// a small isometric parcel: x,y = front-left-top corner, w,h = front face, d = depth
const box = (x, y, w, h, d, col = K, col2 = K2) => `
  <path class="k" fill="${col2}" d="M${x + w},${y} l${d},${-d * .6} v${h} l${-d},${d * .6} z"/>
  <path class="k" fill="#efd7aa" d="M${x},${y} l${d},${-d * .6} h${w} l${-d},${d * .6} z"/>
  <rect class="k" fill="${col}" x="${x}" y="${y}" width="${w}" height="${h}"/>
  <path fill="${col2}" opacity=".55" d="M${x + w / 2 - 22},${y} h44 l${d},${-d * .6} h-44 z"/>
  <rect fill="${col2}" opacity=".55" x="${x + w / 2 - 22}" y="${y}" width="44" height="${h * .42}"/>`;

// magnifier: lens centre cx,cy radius r, handle towards bottom-right (or bottom-left with flip)
const lens = (cx, cy, r, inner = '', flip = false) => {
  const s = flip ? -1 : 1, a = r * .72;
  return `<path stroke="${D}" stroke-width="30" stroke-linecap="round" d="M${cx + s * a},${cy + a} L${cx + s * (a + 95)},${cy + a + 95}"/>
  <circle cx="${cx}" cy="${cy}" r="${r}" fill="${C}"/>${inner}
  <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${D}" stroke-width="12"/>
  <path fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" opacity=".9" d="M${cx - r * .62},${cy - r * .2} A${r * .66},${r * .66} 0 0 1 ${cx - r * .2},${cy - r * .62}"/>`;
};
const shadow = (cx, cy, rx, ry = 20) => `<ellipse class="sh" cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}"/>`;
const coin = (x, y, r = 26) => `<circle class="k4" fill="${M}" cx="${x}" cy="${y}" r="${r}"/><circle fill="none" stroke="#c48d1c" stroke-width="3" cx="${x}" cy="${y}" r="${r * .66}"/>`;
const pin = (x, y, s = 1, col = T) => `<g transform="translate(${x},${y}) scale(${s})"><path class="k" fill="${col}" d="M0,0 C-44,-50 -50,-70 -50,-92 A50,50 0 1 1 50,-92 C50,-70 44,-50 0,0 Z"/><circle class="k4" fill="${C}" cx="0" cy="-92" r="20"/></g>`;
const check = (x, y, r = 26, col = '#5f8a4f') => `<circle class="k4" fill="${col}" cx="${x}" cy="${y}" r="${r}"/><path fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" d="M${x - r * .42},${y + r * .02} l${r * .3},${r * .32} l${r * .52},${r * .6 * -1}"/>`;

module.exports = [
  // ───────────────────────── the seven pages named in the request ─────────────────────────
  {
    id: 'shipment-tracking', file: 'shipment-tracking', bg: 'plain',
    chip: 'تتبّع الشحنة', title: ['طلبك وين', 'وصل الحين؟'], accent: [1],
    sub: 'علي إكسبرس · شي إن · تيمو',
    alt: 'غلاف: طرد عليه ملصق رقم التتبع وعدسة مكبرة فوق خريطة ومسار ينتهي بدبوس موقع، وعنوان: طلبك وين وصل الحين؟',
    svg: S(`
      <g fill="#e6e2d8">${[0, 1, 2, 3].map(r => [0, 1, 2].map(c => `<rect x="${20 + c * 200}" y="${-10 + r * 165}" width="170" height="135" rx="18"/>`).join('')).join('')}</g>
      <path fill="none" stroke="${T}" stroke-width="10" stroke-dasharray="4 26" stroke-linecap="round" d="M40,600 C120,560 90,470 180,470 S330,560 420,470 S520,240 505,190"/>
      ${pin(505, 205, 1.05)}
      ${shadow(285, 532, 190)}
      ${box(130, 290, 270, 220, 90)}
      <rect class="k" fill="${C}" x="160" y="340" width="190" height="120" rx="10"/>
      <text x="255" y="378" text-anchor="middle" font-size="26">رقم التتبع</text>
      <g fill="${D}">${[0, 6, 10, 18, 22, 30, 38, 42, 50, 56, 64, 70, 78, 84, 92, 98, 106, 112, 120, 128, 134].map((o, i) => `<rect x="${186 + o}" y="394" width="${i % 3 ? 3 : 6}" height="44"/>`).join('')}</g>
      ${lens(150, 220, 72, `<text x="150" y="234" text-anchor="middle" font-size="40" fill="${T}" style="font-family:monospace;font-weight:700">LP…</text>`, true)}
    `),
  },
  {
    id: 'aliexpress-tracking-status', file: 'tracking-status', bg: 'sky',
    chip: 'قاموس التتبع', title: ['رسالة التتبع', 'وش تعني؟'], accent: [1],
    sub: 'أكثر من 25 حالة مترجمة بالعربي',
    alt: 'غلاف: جوال يعرض حالات تتبع بالإنجليزية وفقاعة تترجمها بالعربي، وعنوان: رسالة التتبع وش تعني؟',
    svg: S(`
      ${shadow(200, 592, 165)}
      <rect class="k" fill="${D}" x="50" y="40" width="300" height="545" rx="44"/>
      <rect fill="${C}" x="68" y="62" width="264" height="500" rx="30"/>
      <rect fill="${D}" x="155" y="72" width="90" height="16" rx="8"/>
      <line stroke="${G2}" stroke-width="6" x1="102" y1="150" x2="102" y2="480"/>
      ${[['Order shipped', 150, G2], ['In transit', 260, T], ['Customs', 370, G2], ['Delivering', 480, G2]].map(([t, y, col], i) => `
        <circle class="k4" fill="${i === 1 ? T : C}" cx="102" cy="${y}" r="${i === 1 ? 18 : 13}"/>
        <text x="132" y="${y + 9}" font-size="${i === 1 ? 30 : 25}" style="direction:ltr;font-family:Arial,sans-serif;font-weight:${i === 1 ? 800 : 600}" fill="${i === 1 ? D : '#8a8373'}">${t}</text>`).join('')}
      <rect fill="none" stroke="${T}" stroke-width="5" stroke-dasharray="12 9" x="84" y="226" width="236" height="68" rx="16"/>
      <g transform="translate(470,250) rotate(-3)">
        <path class="k" fill="${M}" d="M-95,-70 H110 Q140,-70 140,-40 V60 Q140,90 110,90 H-95 Q-125,90 -125,60 V25 L-160,8 L-125,-8 V-40 Q-125,-70 -95,-70 Z"/>
        <text x="8" y="-14" text-anchor="middle" font-size="29">يعني بالعربي:</text>
        <text x="8" y="40" text-anchor="middle" font-size="40">في الطريق</text>
        <text x="8" y="78" text-anchor="middle" font-size="25">طبيعي ✓</text>
      </g>
    `),
  },
  {
    id: 'amazon-now-saudi', file: 'amazon-now', bg: 'dots',
    chip: 'أمازون السعودية', title: ['أمازون ناو', 'توصيل بدقايق'], accent: [1],
    sub: 'كم رسومه؟ وهل يستاهل برايم؟',
    alt: 'غلاف: كيس بقالة ورقي وساعة توقيت وبطاقة رسوم 6 ريال للطلب الصغير، وعنوان: أمازون ناو توصيل بدقايق',
    svg: S(`
      ${shadow(290, 575, 200)}
      <g transform="rotate(-14 200 230)"><rect class="k" fill="#f0d7a2" x="168" y="80" width="64" height="250" rx="32"/>
        ${[130, 175, 220].map(y => `<path fill="none" stroke="${K2}" stroke-width="6" stroke-linecap="round" d="M182,${y} l36,-16"/>`).join('')}</g>
      <rect class="k" fill="${C}" x="262" y="130" width="96" height="190" rx="6"/>
      <path class="k" fill="${T}" d="M262,130 L286,92 H334 L358,130 Z"/>
      <rect class="k4" fill="${T}" x="286" y="70" width="48" height="24" rx="4"/>
      <rect fill="${SKY}" x="276" y="180" width="68" height="60" rx="6"/>
      <path class="k" fill="#8aa35c" d="M390,230 C380,150 420,120 455,110 C460,170 430,210 390,230 Z"/>
      <path class="k" fill="#a3bb72" d="M380,240 C330,190 340,150 360,130 C395,170 400,210 380,240 Z"/>
      <path class="k" fill="${K}" d="M140,250 H460 L480,560 H120 Z"/>
      <path fill="${K2}" opacity=".6" d="M140,250 H460 L463,300 H137 Z"/>
      <path class="k" fill="none" d="M140,250 H460 L480,560 H120 Z"/>
      <path fill="none" stroke="${K2}" stroke-width="6" stroke-linecap="round" d="M200,330 L190,520 M400,330 L410,520"/>
      <g transform="translate(470,150)">
        <rect class="k" fill="${D}" x="-16" y="-108" width="32" height="26" rx="5"/>
        <circle class="k" fill="${C}" r="88"/>
        <path fill="${T}" d="M0,0 V-70 A70,70 0 0 1 66,-23 Z"/>
        <circle fill="${D}" r="9"/><path stroke="${D}" stroke-width="7" stroke-linecap="round" d="M0,0 L44,-36"/>
        <text y="52" text-anchor="middle" font-size="28">دقايق</text>
      </g>
      <g transform="translate(150,470) rotate(-7)">
        <rect class="k" fill="${M}" x="-115" y="-56" width="230" height="112" rx="16"/>
        <text y="0" text-anchor="middle" font-size="46">6 ريال</text>
        <text y="38" text-anchor="middle" font-size="24">للطلب الصغير</text>
      </g>
    `),
  },
  {
    id: 'real-discount', file: 'real-discount', bg: 'sun',
    chip: 'قبل ما تشتري', title: ['الخصم حقيقي', 'ولا منفوخ؟'], accent: [1], fs: 86,
    sub: '3 خطوات تكشف الخصم الوهمي',
    alt: 'غلاف: بطاقة سعر 300 مشطوبة و199، وعدسة مكبرة فيها رسم سعر يرتفع قبل العرض ثم ينزل، وعنوان: الخصم حقيقي ولا منفوخ؟',
    note: 'مثال توضيحي',
    svg: S(`
      <path fill="none" stroke="${D}" stroke-width="5" d="M70,10 C90,60 120,90 128,128"/>
      <g transform="rotate(-10 230 200)">
        <path class="k" fill="${T}" d="M150,100 H400 Q420,100 420,120 V280 Q420,300 400,300 H150 L80,200 Z"/>
        <circle class="k4" fill="#f5f3ec" cx="132" cy="200" r="16"/>
        <text x="285" y="175" text-anchor="middle" font-size="58" fill="#f6dccd">300</text>
        <path stroke="${D}" stroke-width="8" stroke-linecap="round" d="M220,160 L350,140"/>
        <text x="285" y="275" text-anchor="middle" font-size="96" fill="#fff">199</text>
      </g>
      ${lens(370, 425, 128, `
        <line x1="262" y1="470" x2="478" y2="470" stroke="${G}" stroke-width="5" stroke-dasharray="10 10"/>
        <polyline fill="none" stroke="${T}" stroke-width="9" stroke-linejoin="round" stroke-linecap="round" points="262,470 318,470 338,384 392,384 412,470 478,470"/>
        <circle fill="${D}" cx="365" cy="384" r="9"/>
        <text x="365" y="365" text-anchor="middle" font-size="30">300</text>
        <text x="300" y="455" text-anchor="middle" font-size="28" fill="#8a8373">199</text>
        <text x="440" y="455" text-anchor="middle" font-size="28" fill="#8a8373">199</text>
        <text x="370" y="500" text-anchor="middle" font-size="22" fill="${T}">رفعوه قبل العرض</text>`)}
    `),
  },

  {
    id: 'tabby-tamara-installments', file: 'tabby-tamara-installments', bg: 'sun',
    chip: 'تابي وتمارا', title: ['القسط 100…', 'والمجموع 350!'], accent: [1],
    sub: 'احسب مجموع أقساطك قبل ما تقسّط',
    alt: 'غلاف: بطاقة سعر صغيرة مكتوب عليها 100 بس خلفها ظل كبير مكتوب فيه 350 ريال كل شهر، وتحتها كيبورد 100 وماوس 50 وشاشة 200، وعنوان: القسط 100… والمجموع 350!',
    note: 'مثال توضيحي',
    svg: S(`
      <g transform="rotate(-7 330 260)">
        <path fill="${D}" d="M190,70 H540 Q568,70 568,98 V402 Q568,430 540,430 H190 L80,250 Z"/>
        <circle fill="#efebe1" cx="160" cy="250" r="24"/>
        <text x="365" y="265" text-anchor="middle" font-size="160" fill="#fff">350</text>
        <text x="380" y="345" text-anchor="middle" font-size="42" fill="${M}">ريال كل شهر</text>
      </g>
      <path fill="none" stroke="${D}" stroke-width="5" d="M40,300 C60,330 80,350 108,372"/>
      <g transform="rotate(12 190 430)">
        <path class="k" fill="${T}" d="M150,360 H300 Q316,360 316,376 V484 Q316,500 300,500 H150 L100,430 Z"/>
        <circle class="k4" fill="#f5f3ec" cx="132" cy="430" r="11"/>
        <text x="215" y="440" text-anchor="middle" font-size="58" fill="#fff">100</text>
        <text x="215" y="482" text-anchor="middle" font-size="26" fill="#fff">بس؟</text>
      </g>
      ${[['كيبورد 100', 505], ['ماوس 50', 340], ['شاشة 200', 175]].map(([t, x], i) => `
        <rect class="k4" fill="#fff" x="${x - 68}" y="524" width="136" height="54" rx="27"/>
        <text x="${x}" y="560" text-anchor="middle" font-size="24">${t}</text>
        ${i < 2 ? `<text x="${x - 82}" y="563" text-anchor="middle" font-size="34" fill="${T}">+</text>` : ''}`).join('')}
    `),
  },
  {
    id: 'sale-seasons', file: 'sale-seasons', bg: 'sun',
    chip: 'مواسم التخفيضات', title: ['تشتري الحين', 'ولا تنتظر؟'], accent: [1],
    sub: 'التأسيس · رمضان · اليوم الوطني · 11.11',
    alt: 'غلاف: تقويم سنة 2027 مظلل فيه شهور مواسم التخفيضات في السعودية، وعنوان: تشتري الحين ولا تنتظر؟',
    svg: S(`
      ${shadow(270, 590, 210)}
      <rect class="k" fill="${C}" x="60" y="90" width="420" height="480" rx="26"/>
      <path class="k" fill="${D}" d="M60,175 V116 Q60,90 86,90 H454 Q480,90 480,116 V175 Z"/>
      <text x="270" y="150" text-anchor="middle" font-size="50" fill="${C}">2027</text>
      ${[120, 210, 330, 420].map(x => `<rect class="k4" fill="${G2}" x="${x - 9}" y="60" width="18" height="56" rx="9"/>`).join('')}
      ${Array.from({ length: 12 }, (_, i) => {
        const col = i % 4, row = Math.floor(i / 4), m = i + 1;
        const x = 380 - col * 96, y = 195 + row * 122;
        const hot = { 2: T, 3: M, 9: T, 11: M }[m];
        return `<rect class="k4" fill="${hot || '#ece8de'}" x="${x}" y="${y}" width="82" height="106" rx="14"/>
          <text x="${x + 41}" y="${y + (hot ? 42 : 66)}" text-anchor="middle" font-size="${hot ? 26 : 32}" fill="${hot ? (hot === T ? '#fff' : D) : '#a39c8c'}">${m}</text>
          ${hot ? `<text x="${x + 41}" y="${y + 90}" text-anchor="middle" font-size="40" fill="${hot === T ? '#fff' : D}">%</text>` : ''}`;
      }).join('')}
      <ellipse fill="none" stroke="${T}" stroke-width="7" cx="${380 - 2 * 96 + 41}" cy="${195 + 2 * 122 + 53}" rx="62" ry="72" transform="rotate(-8 ${380 - 2 * 96 + 41} ${195 + 2 * 122 + 53})"/>
    `),
  },
  {
    id: 'shopping-mistakes', file: 'shopping-mistakes', bg: 'dots',
    chip: 'تسوّق أونلاين', title: ['5 أخطاء', 'تدفّعك أكثر'], accent: [0],
    sub: 'شحن ورسوم، وشراء تحت الضغط',
    alt: 'غلاف: عربة تسوق تتسرب منها العملات على الأرض، وعنوان: 5 أخطاء تدفّعك أكثر',
    svg: S(`
      ${shadow(300, 580, 230)}
      <path fill="none" stroke="${D}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round" d="M30,150 H85 L130,410 H460"/>
      ${box(210, 150, 120, 90, 50)}
      <path class="k" fill="${M}" d="M350,240 L360,120 H440 L450,240 Z"/>
      <path fill="none" stroke="${D}" stroke-width="5" d="M380,120 C380,85 420,85 420,120"/>
      <path class="k" fill="${T}" d="M95,220 H520 L480,400 H130 Z"/>
      ${[205, 290, 375, 455].map(x => `<line stroke="#a44e2f" stroke-width="5" x1="${x}" y1="232" x2="${x - 15}" y2="388"/>`).join('')}
      <line stroke="#a44e2f" stroke-width="5" x1="110" y1="310" x2="500" y2="310"/>
      <path class="k" fill="none" d="M95,220 H520 L480,400 H130 Z"/>
      <circle class="k" fill="${D}" cx="170" cy="480" r="32"/><circle fill="${G}" cx="170" cy="480" r="10"/>
      <circle class="k" fill="${D}" cx="430" cy="480" r="32"/><circle fill="${G}" cx="430" cy="480" r="10"/>
      <path fill="none" stroke="${D}" stroke-width="10" d="M130,410 L150,450 M460,410 L440,450"/>
      ${coin(300, 455, 24)}${coin(335, 520, 24)}${coin(270, 545, 22)}
      ${coin(520, 560, 26)}${coin(560, 548, 26)}${coin(540, 520, 26)}
      <path fill="none" stroke="${G2}" stroke-width="5" stroke-linecap="round" d="M300,420 v-14 M335,486 v-16 M262,512 v-14"/>
    `),
  },
  // ───────────────────────── older covers in the same template ─────────────────────────
  {
    id: 'best-heater-saudi', file: 'best-heater-2027', bg: 'lines',
    chip: 'دليل الشراء 2027', v3: true, title: ['دفاية زيت', 'ولا سيراميك؟'], accent: [1],
    sub: '4 دفايات من أمازون وتكلفة الكهرباء',
    alt: 'غلاف: دفاية زيت بزعانف ودفاية سيراميك صغيرة وموجات حرارة وبطاقة 21 هللة لكل كيلوواط، وعنوان: دفاية زيت ولا سيراميك؟',
    svg: S(`
      ${shadow(300, 575, 240)}
      ${[0, 1, 2].map(i => `<path fill="none" stroke="${T}" stroke-width="9" stroke-linecap="round" d="M${170 + i * 85},130 c-20,-20 20,-40 0,-60 c-20,-20 20,-40 0,-60"/>`).join('')}
      ${Array.from({ length: 7 }, (_, i) => `<rect class="k" fill="${i % 2 ? '#ece8de' : C}" x="${112 + i * 42}" y="160" width="40" height="370" rx="20"/>`).join('')}
      <rect class="k" fill="${D}" x="395" y="200" width="70" height="120" rx="12"/>
      <circle fill="${M}" cx="430" cy="240" r="17"/><rect fill="${T}" x="418" y="280" width="24" height="16" rx="4"/>
      <rect class="k" fill="${G2}" x="110" y="520" width="300" height="20" rx="8"/>
      <circle class="k4" fill="${D}" cx="140" cy="555" r="17"/><circle class="k4" fill="${D}" cx="380" cy="555" r="17"/>
      <rect class="k" fill="${T}" x="465" y="395" width="125" height="150" rx="22"/>
      ${[0, 1, 2, 3].map(i => `<line stroke="#a44e2f" stroke-width="6" stroke-linecap="round" x1="490" y1="${425 + i * 22}" x2="565" y2="${425 + i * 22}"/>`).join('')}
      <circle fill="${C}" cx="527" cy="520" r="9"/>
      <g transform="translate(125,445) rotate(-7)">
        <rect class="k" fill="${M}" x="-105" y="-58" width="210" height="116" rx="16"/>
        <text y="-2" text-anchor="middle" font-size="44">21 هللة</text>
        <text y="38" text-anchor="middle" font-size="24">لكل كيلوواط ساعة</text>
      </g>
    `),
  },
  {
    id: 'kashta-gear-amazon-saudi', file: 'kashta-gear-2027', bg: 'plain',
    chip: 'دليل الشراء 2027', v3: true, title: ['أغراض الكشته', 'من أمازون'], accent: [0],
    sub: '5 أشياء تخلي طلعتك أريح',
    alt: 'غلاف: كرسي رحلات وفانوس مضيء وثلاجة رحلات على كثبان رملية تحت القمر، وعنوان: أغراض الكشته من أمازون',
    svg: S(`
      <circle fill="${C}" stroke="${D}" stroke-width="5" cx="110" cy="110" r="46"/>
      <circle fill="#f4f2ec" cx="132" cy="96" r="40"/>
      ${[[250, 70], [330, 130], [470, 80], [200, 190], [540, 170]].map(([x, y]) => `<path fill="${M}" d="M${x},${y - 12} l4,8 8,4 -8,4 -4,8 -4,-8 -8,-4 8,-4 z"/>`).join('')}
      <path fill="#efd59b" d="M-20,470 C120,400 260,430 380,455 S540,470 610,650 H-20 Z"/>
      <path fill="#e6c57c" d="M-20,560 C150,510 330,520 470,540 S580,600 600,650 H-20 Z"/>
      ${shadow(250, 560, 150, 16)}
      <path fill="none" stroke="${D}" stroke-width="9" stroke-linecap="round" d="M160,350 L330,545 M330,350 L160,545"/>
      <path class="k" fill="${T}" d="M150,330 H340 L330,370 H160 Z"/>
      <path class="k" fill="${T}" d="M170,330 L150,190 H330 L320,330 Z"/>
      <path fill="none" stroke="#a44e2f" stroke-width="6" d="M175,240 H322"/>
      <circle fill="#f8e7b5" opacity=".75" cx="480" cy="330" r="100"/>
      <path fill="none" stroke="${D}" stroke-width="6" d="M450,230 C450,190 510,190 510,230"/>
      <path class="k" fill="${D}" d="M440,250 H520 L505,228 H455 Z"/>
      <rect class="k" fill="${M}" x="445" y="250" width="70" height="120" rx="12"/>
      <path fill="#fff3c8" d="M468,330 c-12,-20 12,-35 12,-50 c10,18 18,30 6,50 z"/>
      <rect class="k" fill="${D}" x="435" y="370" width="90" height="26" rx="8"/>
      ${shadow(480, 560, 110, 14)}
      <rect class="k" fill="${SKY}" x="395" y="450" width="175" height="105" rx="14"/>
      <rect class="k" fill="${C}" x="385" y="430" width="195" height="34" rx="10"/>
      <rect class="k4" fill="${C}" x="445" y="478" width="75" height="22" rx="8"/>
    `),
  },
  {
    id: 'best-coffee-machine-saudi', file: 'best-coffee-machine-2027', bg: 'dots',
    chip: 'دليل الشراء 2027', v3: true, title: ['مكينة قهوة', 'وش يناسبك؟'], accent: [1],
    sub: 'كبسولات · إسبريسو · أوتوماتيك',
    alt: 'غلاف: مكينة إسبريسو تصب في فنجان وكبسولات قهوة وقابس كهرباء، وعنوان: مكينة قهوة وش يناسبك؟',
    svg: S(`
      ${shadow(300, 570, 210)}
      <rect class="k" fill="${G}" x="150" y="110" width="300" height="440" rx="26"/>
      <path class="k" fill="${D}" d="M150,190 V136 Q150,110 176,110 H424 Q450,110 450,136 V190 Z"/>
      <circle fill="${M}" cx="390" cy="150" r="16"/><circle fill="${T}" cx="340" cy="150" r="16"/><rect fill="${C}" x="190" y="136" width="100" height="28" rx="6"/>
      <rect class="k" fill="${D}" x="250" y="240" width="110" height="50" rx="10"/>
      <rect class="k" fill="${D}" x="120" y="252" width="140" height="26" rx="13"/>
      <path stroke="#6b4a2e" stroke-width="10" stroke-linecap="round" d="M290,296 V400 M320,296 V400"/>
      <rect class="k" fill="${D}" x="180" y="505" width="240" height="26" rx="8"/>
      <path class="k" fill="${C}" d="M250,410 H360 L350,500 H260 Z"/>
      <path fill="none" stroke="${D}" stroke-width="6" d="M358,425 c40,0 40,50 -5,52"/>
      ${[0, 1].map(i => `<path fill="none" stroke="${G2}" stroke-width="6" stroke-linecap="round" d="M${490 + i * 30},${380 - i * 20} c-15,-18 15,-30 0,-50 c-15,-18 15,-30 0,-50"/>`).join('')}
      ${[[495, 520, T], [545, 500, M], [570, 545, D]].map(([x, y, col]) => `<g transform="translate(${x},${y})"><path class="k4" fill="${col}" d="M-26,-12 H26 L18,22 H-18 Z"/><rect class="k4" fill="${col}" x="-32" y="-22" width="64" height="12" rx="5"/></g>`).join('')}
      <path fill="none" stroke="${D}" stroke-width="6" d="M150,470 C90,480 70,520 100,560"/>
      <g transform="translate(95,560) rotate(-8)">
        <rect class="k" fill="${C}" x="-42" y="-34" width="84" height="62" rx="10"/>
        <rect fill="${D}" x="-6" y="28" width="12" height="18"/><rect fill="${D}" x="-30" y="28" width="12" height="14"/><rect fill="${D}" x="18" y="28" width="12" height="14"/>
      </g>
      <g transform="translate(70,180) rotate(-8)"><rect class="k" fill="${M}" x="-62" y="-36" width="124" height="72" rx="12"/><text y="12" text-anchor="middle" font-size="30">القابس؟</text></g>
    `),
  },
  {
    id: 'best-dash-cam-saudi', file: 'best-dash-cam-2027', bg: 'plain',
    chip: 'دليل الشراء 2027', v3: true, title: ['داش كام', 'يتحمّل الحر؟'], accent: [1],
    sub: '4 كاميرات سيارة من أمازون السعودية',
    alt: 'غلاف: منظر من داخل السيارة لكاميرا داش كام خلف المرآة وشمس حارقة وميزان حرارة، وعنوان: داش كام يتحمّل الحر؟',
    svg: S(`
      <path fill="#bfe0ea" d="M70,120 H550 L600,560 H20 Z"/>
      <path fill="#e9d9b5" d="M20,560 L250,360 H370 L600,560 Z"/>
      <path fill="${G2}" d="M150,560 L285,360 H335 L470,560 Z"/>
      ${[0, 1, 2].map(i => `<rect fill="#fff" x="${304 - i * 2}" y="${380 + i * 60}" width="${12 + i * 6}" height="${30 + i * 10}" rx="4"/>`).join('')}
      <circle fill="${M}" cx="140" cy="200" r="46"/>
      ${Array.from({ length: 8 }, (_, i) => { const a = i * Math.PI / 4; return `<line stroke="${M}" stroke-width="9" stroke-linecap="round" x1="${140 + Math.cos(a) * 64}" y1="${200 + Math.sin(a) * 64}" x2="${140 + Math.cos(a) * 88}" y2="${200 + Math.sin(a) * 88}"/>`; }).join('')}
      <path fill="none" stroke="${D}" stroke-width="22" stroke-linejoin="round" d="M70,120 H550 L600,560 H20 Z"/>
      <rect fill="${D}" x="0" y="560" width="620" height="80"/>
      <rect fill="${D}" x="302" y="120" width="16" height="46"/>
      <rect class="k" fill="${G2}" x="215" y="160" width="190" height="64" rx="22"/>
      <rect fill="#e7f2f5" x="228" y="172" width="164" height="40" rx="14"/>
      <rect class="k" fill="${D}" x="330" y="224" width="96" height="62" rx="12"/>
      <rect fill="#334f57" x="342" y="236" width="56" height="38" rx="6"/>
      <circle fill="#e0533a" cx="410" cy="246" r="7"/>
      <g transform="translate(505,420) rotate(6)">
        <rect class="k" fill="${C}" x="-30" y="-130" width="60" height="200" rx="30"/>
        <rect fill="${T}" x="-11" y="-80" width="22" height="130" rx="11"/>
        <circle class="k" fill="${T}" cx="0" cy="80" r="42"/>
        ${[0, 1, 2, 3].map(i => `<line stroke="${D}" stroke-width="4" x1="12" y1="${-100 + i * 30}" x2="26" y2="${-100 + i * 30}"/>`).join('')}
      </g>
    `),
  },
  {
    id: 'best-saudi-coffee-machine', file: 'best-saudi-coffee-machine-2027', bg: 'dots',
    chip: 'دليل الشراء 2027', v3: true, title: ['قهوتك السعودية', 'دلة ولا تقطير؟'], accent: [1],
    sub: 'للبيت · للضيوف · بالتقطير',
    alt: 'غلاف: دلة قهوة سعودية كهربائية على قاعدتها وفناجيل وحبات هيل، وعنوان: قهوتك السعودية دلة ولا تقطير؟',
    svg: S(`
      ${shadow(290, 572, 250)}
      ${[0, 1, 2].map(i => `<path fill="none" stroke="${G2}" stroke-width="7" stroke-linecap="round" d="M${70 + i * 34},${190 - i * 14} c-15,-18 15,-30 0,-50 c-15,-18 15,-30 0,-50"/>`).join('')}
      <path fill="none" stroke="${D}" stroke-width="30" stroke-linecap="round" d="M372,270 C470,250 480,430 378,440"/>
      <path fill="none" stroke="${T}" stroke-width="18" stroke-linecap="round" d="M372,270 C470,250 480,430 378,440"/>
      <path class="k" fill="${M}" d="M196,262 C150,250 130,222 78,226 C96,262 140,300 190,330 Z"/>
      <path class="k" fill="${M}" d="M210,232 H360 C352,290 420,330 420,420 C420,480 388,510 360,520 H210 C182,510 150,480 150,420 C150,330 218,290 210,232 Z"/>
      <path fill="#fff" opacity=".35" d="M196,350 C176,380 172,430 188,470 C176,420 190,380 212,346 Z"/>
      <path class="k" fill="${T}" d="M198,232 H372 L350,186 H220 Z"/>
      <path class="k" fill="${M}" d="M232,186 H338 C330,140 300,130 285,100 C270,130 240,140 232,186 Z"/>
      <circle class="k" fill="${T}" cx="285" cy="88" r="16"/>
      <path fill="none" stroke="${T}" stroke-width="9" stroke-linecap="round" d="M176,360 H394 M160,470 H410"/>
      ${[0, 1, 2, 3, 4].map(i => `<path fill="${C}" d="M${205 + i * 40},395 l14,20 -14,20 -14,-20 z"/>`).join('')}
      <rect class="k" fill="${G}" x="170" y="520" width="230" height="40" rx="12"/>
      <circle fill="${T}" cx="205" cy="540" r="8"/><rect fill="${C}" x="330" y="533" width="46" height="14" rx="6"/>
      ${[[470, 505], [560, 520]].map(([x, y]) => `<path class="k4" fill="${C}" d="M${x - 36},${y - 26} H${x + 36} C${x + 34},${y + 18} ${x + 18},${y + 34} ${x + 14},${y + 40} H${x - 14} C${x - 18},${y + 34} ${x - 34},${y + 18} ${x - 36},${y - 26} Z"/><path fill="none" stroke="${T}" stroke-width="6" d="M${x - 31},${y - 6} H${x + 31}"/><ellipse class="k4" fill="${M}" cx="${x}" cy="${y - 26}" rx="36" ry="9"/>`).join('')}
      ${[[62, 470, -20], [104, 500, 25], [50, 520, 60]].map(([x, y, r]) => `<ellipse class="k4" fill="#8fa36a" transform="rotate(${r} ${x} ${y})" cx="${x}" cy="${y}" rx="20" ry="11"/>`).join('')}
    `),
  },

  {
    id: 'aliexpress-12-12', file: 'aliexpress-12-12', bg: 'sun',
    chip: 'علي إكسبرس', title: ['تخفيضات 12.12', 'الخصم حقيقي؟'], accent: [1],
    sub: 'الموعد، والسعر النهائي مع الجمارك',
    alt: 'غلاف: تقويم مكتوب عليه 12.12 ديسمبر وكيس تسوق عليه علامة نسبة وعدسة مكبرة، وعنوان: تخفيضات 12.12 الخصم حقيقي؟',
    svg: S(`
      ${shadow(270, 585, 220)}
      <g transform="rotate(-5 230 320)">
        <rect class="k" fill="${C}" x="60" y="120" width="330" height="360" rx="24"/>
        <path class="k" fill="${T}" d="M60,215 V144 Q60,120 84,120 H366 Q390,120 390,144 V215 Z"/>
        <text x="225" y="182" text-anchor="middle" font-size="40" fill="#fff">ديسمبر</text>
        ${[120, 190, 260, 330].map(x => `<rect class="k4" fill="${D}" x="${x - 9}" y="92" width="18" height="52" rx="9"/>`).join('')}
        <text x="225" y="370" text-anchor="middle" font-size="120" style="direction:ltr">12.12</text>
        <text x="225" y="440" text-anchor="middle" font-size="32" fill="#8a8373">السبت</text>
      </g>
      <path class="k" fill="${M}" d="M370,330 H540 L560,560 H350 Z"/>
      <path fill="none" stroke="${D}" stroke-width="7" d="M410,330 C410,270 500,270 500,330"/>
      <text x="455" y="480" text-anchor="middle" font-size="96">%</text>
      ${lens(510, 200, 70, `<text x="510" y="222" text-anchor="middle" font-size="62" fill="${T}">؟</text>`)}
    `),
  },
  {
    id: 'white-friday-11-11-2026', file: 'white-friday-11-11', bg: 'lines',
    chip: 'الجمعة البيضاء 2026', title: ['انتهى الموسم', 'وش تسوي الحين؟'], accent: [1],
    sub: 'خطوات بعد الشراء، ومواعيد 2027',
    alt: 'غلاف: واجهة متجر على بابه لوحة مكتوب عليها انتهى الموسم وورقة تقويم نوفمبر 2027، وعنوان: انتهى الموسم وش تسوي الحين؟',
    svg: S(`
      ${shadow(300, 585, 250)}
      <rect class="k" fill="${C}" x="70" y="200" width="420" height="375"/>
      <path class="k" fill="${C}" d="M50,200 L80,110 H480 L510,200 Z"/>
      ${Array.from({ length: 7 }, (_, i) => `<path fill="${i % 2 ? C : T}" d="M${50 + i * 65.7},200 L${80 + i * 57.1},110 H${80 + (i + 1) * 57.1} L${50 + (i + 1) * 65.7},200 Z"/>`).join('')}
      <path class="k" fill="none" d="M50,200 L80,110 H480 L510,200 Z"/>
      ${Array.from({ length: 7 }, (_, i) => `<path class="k4" fill="${i % 2 ? C : T}" d="M${50 + i * 65.7},200 a32.85,32.85 0 0 0 65.7,0 Z"/>`).join('')}
      <rect class="k" fill="#bfe0ea" x="100" y="290" width="160" height="150" rx="6"/>
      <rect class="k" fill="#bfe0ea" x="300" y="290" width="160" height="285" rx="6"/>
      <circle fill="${D}" cx="318" cy="440" r="8"/>
      <path fill="none" stroke="${D}" stroke-width="5" d="M345,345 L380,300 L415,345"/>
      <circle fill="${D}" cx="380" cy="300" r="7"/>
      <g transform="rotate(-6 380 395)">
        <rect class="k" fill="${D}" x="295" y="345" width="170" height="100" rx="14"/>
        <text x="380" y="388" text-anchor="middle" font-size="30" fill="${C}">انتهى</text>
        <text x="380" y="428" text-anchor="middle" font-size="30" fill="${M}">الموسم</text>
      </g>
      <g transform="translate(165,500) rotate(-8)">
        <rect class="k" fill="#fff" x="-88" y="-70" width="176" height="150" rx="14"/>
        <path class="k" fill="${M}" d="M-88,-20 V-56 Q-88,-70 -74,-70 H74 Q88,-70 88,-56 V-20 Z"/>
        <text y="-34" text-anchor="middle" font-size="26">نوفمبر</text>
        <text y="45" text-anchor="middle" font-size="52">2027</text>
      </g>
    `),
  },
  {
    id: 'fake-reviews', file: 'fake-reviews', bg: 'sky',
    chip: 'تقييمات المنتجات', title: ['5 نجوم…', 'مين كتبها؟'], accent: [1],
    sub: 'اكشف التقييم المزيف في 5 دقائق',
    alt: 'غلاف: خمس نجوم معلّقة بخيوط من يد تحركها مثل الدمية فوق بطاقة تقييم، وعنوان: 5 نجوم… مين كتبها؟',
    svg: S(`
      ${shadow(300, 590, 220)}
      <g transform="rotate(-4 300 70)">
        <rect class="k" fill="#a77a4f" x="110" y="52" width="380" height="34" rx="12"/>
        <rect class="k" fill="#a77a4f" x="283" y="0" width="34" height="150" rx="12"/>
      </g>
      ${[[130, 290], [215, 330], [300, 300], [385, 340], [470, 290]].map(([x, y], i) => `
        <line stroke="${D}" stroke-width="3" x1="${x}" y1="${i === 2 ? 150 : 80 - (x - 300) * .07}" x2="${x}" y2="${y - 44}"/>
        <path class="k" fill="${M}" transform="translate(${x},${y}) rotate(${(i - 2) * 6})" d="${Array.from({ length: 10 }, (_, j) => { const r = j % 2 ? 22 : 50, a = -Math.PI / 2 + j * Math.PI / 5; return (j ? 'L' : 'M') + (Math.cos(a) * r).toFixed(1) + ',' + (Math.sin(a) * r).toFixed(1); }).join(' ')} Z"/>`).join('')}
      <rect class="k" fill="#fff" x="90" y="420" width="420" height="150" rx="20"/>
      <circle class="k4" fill="${G}" cx="455" cy="470" r="26"/>
      <rect fill="${G}" x="230" y="455" width="190" height="14" rx="7"/>
      <rect fill="${G}" x="280" y="483" width="140" height="12" rx="6"/>
      <text x="320" y="545" text-anchor="middle" font-size="34">«منتج رهيب!!»</text>
      <g transform="translate(160,425) rotate(-6)"><rect class="k4" fill="${T}" x="-105" y="-26" width="210" height="52" rx="26"/><text y="10" text-anchor="middle" font-size="25" fill="#fff">100 تقييم في يوم</text></g>
    `),
  },
  {
    id: 'safe-payment', file: 'safe-payment', bg: 'dots',
    chip: 'الدفع الآمن', title: ['رمز التحقق', 'لا تعطيه أحد'], accent: [1],
    sub: 'حتى لو قال إنه من البنك',
    alt: 'غلاف: صنارة صيد تسحب رمز التحقق 4821 من شاشة جوال وصلته رسالة «أنا من البنك، أرسل الرمز»، وعنوان: رمز التحقق لا تعطيه أحد',
    svg: S(`
      ${shadow(230, 600, 170)}
      <g transform="rotate(-6 230 400)">
        <rect class="k" fill="${D}" x="90" y="190" width="280" height="430" rx="42"/>
        <rect fill="${C}" x="107" y="210" width="246" height="390" rx="28"/>
        <rect fill="${D}" x="190" y="221" width="80" height="14" rx="7"/>
        <circle fill="${G}" cx="148" cy="282" r="20"/>
        <text x="245" y="290" text-anchor="middle" font-size="22" fill="#8a8373">رقم غير معروف</text>
        <path class="k4" fill="#e9e5da" d="M128,318 H332 Q344,318 344,330 V390 Q344,402 332,402 H150 L128,420 Z"/>
        <text x="236" y="352" text-anchor="middle" font-size="23">أنا من البنك…</text>
        <text x="236" y="386" text-anchor="middle" font-size="23" fill="${T}">أرسل لي الرمز</text>
        <rect fill="none" stroke="${G2}" stroke-width="4" stroke-dasharray="10 8" x="128" y="440" width="216" height="80" rx="16"/>
        <text x="236" y="490" text-anchor="middle" font-size="22" fill="#a39c8c">رمز التحقق</text>
      </g>
      <path fill="none" stroke="${G2}" stroke-width="6" stroke-linecap="round" stroke-dasharray="2 16" d="M300,430 C340,380 370,330 390,300"/>
      <path fill="none" stroke="${D}" stroke-width="5" d="M500,-10 C505,60 490,110 470,150"/>
      <g transform="rotate(-10 440 260)">
        <rect class="k" fill="${M}" x="345" y="225" width="190" height="88" rx="18"/>
        <circle class="k4" fill="#f4f2ec" cx="440" cy="243" r="11"/>
        <text x="440" y="298" text-anchor="middle" font-size="44" style="direction:ltr;letter-spacing:4px">4821</text>
      </g>
      <path fill="none" stroke="${D}" stroke-width="20" stroke-linecap="round" d="M470,150 V215 a32,32 0 0 1 -64,0 v-12"/>
      <path fill="none" stroke="#c9c5bb" stroke-width="9" stroke-linecap="round" d="M470,150 V215 a32,32 0 0 1 -64,0 v-12"/>
      <path class="k4" fill="#c9c5bb" d="M394,214 l12,-34 12,30 z"/>
      <g transform="translate(470,450) rotate(8)">
        <circle class="k" fill="${T}" r="58"/>
        <path stroke="#fff" stroke-width="13" stroke-linecap="round" d="M-22,-22 L22,22 M22,-22 L-22,22"/>
      </g>
      <g transform="translate(470,545) rotate(4)">
        <rect class="k4" fill="#fff" x="-82" y="-27" width="164" height="54" rx="27"/>
        <text y="10" text-anchor="middle" font-size="27">لا تشاركه</text>
      </g>
    `),
  },
  {
    id: 'vat-calculator', file: 'vat-calculator', bg: 'lines',
    chip: 'أداة مجانية', title: ['ضريبة 15%', 'احسبها بثانية'], accent: [0],
    sub: 'أضفها أو استخرجها من المبلغ',
    alt: 'غلاف: آلة حاسبة شاشتها 230 وبجانبها فاتورة 200 زائد 15% يساوي 230، وعنوان: ضريبة 15% احسبها بثانية',
    svg: S(`
      ${shadow(300, 590, 220)}
      <g transform="rotate(7 460 300)">
        <path class="k" fill="#fff" d="M380,110 H560 V520 l-22,-16 -22,16 -22,-16 -22,16 -22,-16 -22,16 -22,-16 -26,16 Z"/>
        <text x="470" y="180" text-anchor="middle" font-size="40" style="direction:ltr">200</text>
        <text x="470" y="245" text-anchor="middle" font-size="40" fill="${T}" style="direction:ltr">+ 15%</text>
        <line stroke="${D}" stroke-width="5" stroke-dasharray="10 8" x1="400" y1="280" x2="540" y2="280"/>
        <text x="470" y="345" text-anchor="middle" font-size="48" style="direction:ltr">230</text>
      </g>
      <rect class="k" fill="${D}" x="70" y="110" width="300" height="470" rx="34"/>
      <rect fill="#dfe9d5" x="98" y="140" width="244" height="96" rx="14"/>
      <text x="220" y="208" text-anchor="middle" font-size="62" style="direction:ltr;font-family:monospace;font-weight:700">230.00</text>
      ${Array.from({ length: 12 }, (_, i) => { const c = i % 3, r = Math.floor(i / 3); const last = i === 11; return `<rect class="k4" fill="${last ? T : (c === 2 ? M : '#e9e5da')}" x="${100 + c * 82}" y="${262 + r * 76}" width="70" height="62" rx="14"/>`; }).join('')}
      <text x="305" y="${262 + 3 * 76 + 44}" text-anchor="middle" font-size="40" fill="#fff">=</text>
      <text x="305" y="${262 + 44}" text-anchor="middle" font-size="34">%</text>
    `),
  },
  {
    id: 'amazon-aliexpress-comparison', file: 'og-store-comparison-3', bg: 'sun',
    chip: 'مقارنة قبل الشراء', title: ['أمازون ولا', 'علي إكسبرس؟'], accent: [1],
    sub: 'السعر النهائي بعد الشحن والضريبة',
    alt: 'غلاف: طردان متقابلان بينهما شارة VS، طرد أمازون يمين وطرد علي إكسبرس يسار وعلى كل منهما بطاقة السعر النهائي، وعنوان: أمازون ولا علي إكسبرس؟',
    svg: S(`
      ${shadow(160, 520, 120)}${shadow(450, 520, 120)}
      ${box(70, 320, 160, 180, 50)}
      ${box(360, 320, 160, 180, 50)}
      <g transform="translate(450,250) rotate(4)"><rect class="k" fill="${D}" x="-90" y="-40" width="180" height="80" rx="40"/><text y="14" text-anchor="middle" font-size="34" fill="#fff">أمازون</text></g>
      <g transform="translate(160,250) rotate(-4)"><rect class="k" fill="${T}" x="-105" y="-40" width="210" height="80" rx="40"/><text y="14" text-anchor="middle" font-size="32" fill="#fff">علي إكسبرس</text></g>
      <g transform="translate(305,420)"><circle class="k" fill="${M}" r="52"/><text y="16" text-anchor="middle" font-size="44" style="direction:ltr">VS</text></g>
      ${[[150, 420], [440, 420]].map(([x, y]) => `<g transform="translate(${x},${y})"><rect class="k4" fill="#fff" x="-62" y="-34" width="124" height="68" rx="12"/><text y="-4" text-anchor="middle" font-size="20" fill="#8a8373">النهائي</text><text y="26" text-anchor="middle" font-size="28">؟ ر.س</text></g>`).join('')}
    `),
  },
  {
    id: 'running-shoes-size-guide', file: 'og-running-shoes-3', bg: 'dots',
    chip: 'أحذية الجري', title: ['مقاسك الصح', 'قيسه قبل تطلب'], accent: [0],
    sub: 'حاسبة طول القدم بالسنتيمتر',
    alt: 'غلاف: حذاء جري فوق مسطرة قياس بالسنتيمتر، وعنوان: مقاسك الصح قيسه قبل تطلب',
    svg: S(`
      ${shadow(300, 520, 250, 16)}
      <rect class="k" fill="${M}" x="30" y="440" width="560" height="90" rx="10"/>
      ${Array.from({ length: 27 }, (_, i) => `<line stroke="${D}" stroke-width="4" x1="${50 + i * 20}" y1="440" x2="${50 + i * 20}" y2="${i % 5 ? 462 : 480}"/>`).join('')}
      ${[0, 5, 10, 15, 20, 25].map(n => `<text x="${50 + n * 20}" y="515" text-anchor="middle" font-size="22" style="direction:ltr">${n}</text>`).join('')}
      <text x="560" y="515" text-anchor="middle" font-size="20">سم</text>
      <path class="k" fill="${C}" d="M70,430 C60,400 70,380 100,378 H520 C560,378 575,400 570,430 Z"/>
      <path class="k" fill="${T}" d="M90,378 C80,300 120,250 190,230 L260,210 C300,250 350,270 400,280 C470,295 540,320 560,378 Z"/>
      <path class="k" fill="${C}" d="M190,230 C180,180 200,150 250,150 C270,180 265,200 260,210 Z"/>
      ${[0, 1, 2, 3].map(i => `<path stroke="${C}" stroke-width="7" stroke-linecap="round" d="M${285 + i * 30},${232 + i * 11} l-14,22"/>`).join('')}
      <path fill="none" stroke="${C}" stroke-width="8" stroke-linecap="round" d="M130,345 C230,330 380,330 520,350"/>
      <path fill="none" stroke="${D}" stroke-width="5" stroke-dasharray="10 8" d="M75,110 V420 M565,110 V420"/>
      <path fill="none" stroke="${D}" stroke-width="5" d="M85,110 H555"/>
      <path fill="${D}" d="M75,110 l18,-10 v20 z M565,110 l-18,-10 v20 z"/>
    `),
  },
  {
    id: 'aliexpress-customs-guide', file: 'og-aliexpress-customs-guide', bg: 'sky',
    chip: 'الجمارك والضريبة', title: ['كم يكلفك طلبك', 'بعد الجمارك؟'], accent: [1],
    sub: 'طريقة الحساب خطوة بخطوة، مع أمثلة',
    alt: 'غلاف: طرد عليه ختم جمارك وحوله بطاقات ضريبة 15% ورسوم معالجة وجمارك، وعنوان: كم يكلفك طلبك بعد الجمارك؟',
    svg: S(`
      ${shadow(290, 560, 200)}
      ${box(150, 290, 260, 240, 90)}
      <g transform="rotate(-12 280 420)">
        <rect fill="none" stroke="${T}" stroke-width="8" x="190" y="370" width="180" height="90" rx="12"/>
        <text x="280" y="430" text-anchor="middle" font-size="44" fill="${T}">جمارك</text>
      </g>
      ${[['ضريبة 15%', 150, 150, -6, T, '#fff'], ['رسوم معالجة', 400, 110, 5, D, '#fff'], ['جمارك؟', 110, 270, 4, M, D]].map(([t, x, y, r, bg, fg]) => `
        <g transform="translate(${x},${y}) rotate(${r})"><rect class="k" fill="${bg}" x="-110" y="-36" width="220" height="72" rx="36"/><text y="12" text-anchor="middle" font-size="32" fill="${fg}">${t}</text></g>`).join('')}
    `),
  },
  {
    id: 'customs-calculator', file: 'og-customs-calculator', bg: 'lines',
    chip: 'أداة مجانية', title: ['حاسبة الجمارك', 'والضريبة'], accent: [1],
    sub: 'السعر النهائي بالريال قبل ما تدفع',
    alt: 'غلاف: طرد فوق ميزان شاشته تعرض السعر النهائي بالريال، وعنوان: حاسبة الجمارك والضريبة',
    svg: S(`
      ${shadow(300, 590, 240)}
      ${box(185, 170, 210, 190, 70)}
      <rect class="k" fill="${G}" x="110" y="360" width="380" height="40" rx="14"/>
      <path class="k" fill="${D}" d="M150,400 H450 L480,570 H120 Z"/>
      <rect class="k4" fill="#dfe9d5" x="185" y="430" width="230" height="96" rx="12"/>
      <text x="300" y="465" text-anchor="middle" font-size="22">السعر النهائي</text>
      <text x="300" y="510" text-anchor="middle" font-size="40">؟؟ ر.س</text>
      <circle fill="${T}" cx="445" cy="478" r="12"/><circle fill="${M}" cx="155" cy="478" r="12"/>
      <g transform="translate(500,190) rotate(8)">
        <rect class="k" fill="${M}" x="-72" y="-56" width="144" height="112" rx="14"/>
        <text y="-6" text-anchor="middle" font-size="40">15%</text>
        <text y="34" text-anchor="middle" font-size="24">ضريبة</text>
      </g>
    `),
  },
  {
    id: 'customs-exemption-limit', file: 'og-customs-exemption-limit', bg: 'sun',
    chip: 'الإعفاء الجمركي', title: ['تحت 1000 ريال', 'معفى من كل شي؟'], accent: [1],
    sub: 'الجمارك تسقط… والضريبة 15% تبقى',
    alt: 'غلاف: عداد مؤشره قبل حد 1000 ريال وطرد صغير، وعنوان: تحت 1000 ريال معفى من كل شي؟',
    svg: S(`
      ${shadow(300, 560, 230)}
      <g transform="translate(300,400)">
        <path class="k" fill="${C}" d="M-240,0 A240,240 0 0 1 240,0 Z"/>
        <path fill="#9cc08a" d="M-205,0 A205,205 0 0 1 145,-145 L98,-98 A138,138 0 0 0 -138,0 Z"/>
        <path fill="${T}" d="M145,-145 A205,205 0 0 1 205,0 H138 A138,138 0 0 0 98,-98 Z"/>
        <path fill="none" stroke="${D}" stroke-width="6" d="M145,-145 L80,-80"/>
        <text x="190" y="-180" text-anchor="middle" font-size="40" style="direction:ltr">1000</text>
        <g transform="rotate(-58)"><path fill="${D}" d="M-10,0 L0,-185 L10,0 Z"/></g>
        <circle class="k" fill="${D}" r="24"/>
        <rect class="k" fill="${D}" x="-250" y="0" width="500" height="26" rx="10"/>
      </g>
      ${box(60, 460, 110, 90, 40)}
      <g transform="translate(470,510) rotate(-5)"><rect class="k" fill="${M}" x="-96" y="-36" width="192" height="72" rx="36"/><text y="12" text-anchor="middle" font-size="30">ضريبة 15%</text></g>
    `),
  },
  {
    id: 'tips', file: 'og-tips', bg: 'dots',
    chip: 'وفّرنا', title: ['تسوّق أذكى', 'وادفع أقل'], accent: [1],
    sub: 'متاجر · خصومات · تقييمات · دفع آمن',
    alt: 'غلاف: كيس تسوق ولوحة قائمة فحص فيها أربع علامات صح، وعنوان: تسوّق أذكى وادفع أقل',
    svg: S(`
      ${shadow(300, 580, 230)}
      <path class="k" fill="${T}" d="M70,260 H290 L310,560 H50 Z"/>
      <path fill="none" stroke="${D}" stroke-width="8" d="M120,260 C120,180 240,180 240,260"/>
      <text x="180" y="450" text-anchor="middle" font-size="96" fill="#fff">%</text>
      <rect class="k" fill="#a77a4f" x="250" y="120" width="300" height="440" rx="22"/>
      <rect class="k4" fill="#fff" x="275" y="165" width="250" height="370" rx="10"/>
      <rect class="k" fill="${G2}" x="340" y="100" width="120" height="50" rx="14"/>
      ${['المتجر موثوق', 'الخصم حقيقي', 'التقييمات', 'الدفع آمن'].map((t, i) => `
        ${check(490, 215 + i * 85, 22)}
        <text x="385" y="${226 + i * 85}" text-anchor="middle" font-size="26">${t}</text>`).join('')}
    `),
  },
];
