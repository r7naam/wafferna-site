#!/usr/bin/env node
// Cover studio for wafferna.com article covers, in the style of the @wafferna video thumbnails:
// one flat illustration with thick dark outlines on the left, a chip + two-line bold title + one
// sub-line on the right, and the stacked Wafferna logo with its tagline.
//
//   node tools/cover_studio/render.js                 render every cover in covers.js
//   node tools/cover_studio/render.js real-discount   render only these ids
//   node tools/cover_studio/render.js --sheet         also write a contact sheet of what was rendered
//
// Writes covers/<file>.png (temporary), then tools/cover_studio/export.py turns it into
// covers/<file>.jpg (1200x630) + covers/<file>-600.webp + covers/<file>-1000.webp.
const path = require('path');
const fs = require('fs');
const { execFileSync } = require('child_process');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..', '..').replace(/\\/g, '/');
const FILE = ROOT.startsWith('/') ? 'file://' : 'file:///';  // Windows: file:///C:/...
const covers = require('./covers.js');

const BG = {
  sun: 'background:repeating-conic-gradient(from 0deg at 26% 52%, #ebe7dc 0 7.5deg, #f5f3ec 7.5deg 15deg)',
  lines: 'background:#f4f2ec repeating-linear-gradient(180deg, transparent 0 60px, #e3e0d6 60px 63px)',
  sky: 'background:#dcedf2 linear-gradient(90deg, rgba(255,255,255,.35) 1px, transparent 1px) 0 0/60px 60px, #dcedf2 linear-gradient(0deg, rgba(255,255,255,.35) 1px, transparent 1px) 0 0/60px 60px',
  dots: 'background:#f4f2ec radial-gradient(#dcd7ca 2.2px, transparent 2.6px) 0 0/30px 30px',
  plain: 'background:#f4f2ec',
};

// v3 brand colours (Dec 2026): dark brown #423A33 is for text only, so outlines and dark fills become a deeper warm grey.
// Set v3: true on a cover to use it; the older covers keep the colours they were published with.
const V3_LINE = '#857F74';
const v3svg = (s) => s.replace(/<text(?![^>]*fill=)/g, '<text fill="#423A33"').replace(/#3d3929/gi, V3_LINE)
  .replace(/#c4623d/gi, '#C15F3C').replace(/#e3a92b/gi, '#D6A62D').replace(/#cfe7ee|#bfe0ea/gi, '#D9EEF2').replace(/#b9b2a3/gi, '#B1ADA1');
const V3_CSS = `body,h1,.sub,.brand span{color:#423A33}.chip.dark{background:#C15F3C;color:#fff}h1 .a{color:#C15F3C}
svg .k,svg .k4{stroke:${V3_LINE}}svg text:not([fill]){fill:#423A33}svg .sh{fill:rgba(133,127,116,.18)}`;

function page(c) {
  const title = c.title.map((l, i) => `<span class="l${(c.accent || [1]).includes(i) ? ' a' : ''}">${l}</span>`).join('');
  return `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:500;src:url('${FILE}${ROOT}/fonts/tajawal-500.woff2')}
@font-face{font-family:T;font-weight:700;src:url('${FILE}${ROOT}/fonts/tajawal-700.woff2')}
@font-face{font-family:T;font-weight:800;src:url('${FILE}${ROOT}/fonts/tajawal-800.woff2')}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{font-family:T,sans-serif;color:#3d3929;position:relative;${BG[c.bg || 'sun']}}
.hero{position:absolute;left:0;top:0;width:620px;height:630px}
.hero svg{width:620px;height:630px;display:block;overflow:visible}
.txt{position:absolute;right:66px;top:${c.top || 86}px;width:${c.w || 560}px;display:flex;flex-direction:column;align-items:flex-start}
.chip{display:inline-block;font-weight:800;font-size:30px;line-height:1;padding:15px 26px 13px;border-radius:999px;margin-bottom:24px}
.chip.dark{background:#3d3929;color:#f6f3ea}
.chip.gray{background:#bdb6a6;color:#3d3929}
.chip.mus{background:#e3a92b;color:#3d3929;border:5px solid #3d3929;padding:11px 24px 9px}
.chip.ter{background:#c4623d;color:#fff}
h1{font-weight:800;font-size:${c.fs || 92}px;line-height:1.13;letter-spacing:0}
h1 .l{display:block;white-space:nowrap}
h1 .a{color:#c4623d}
.sub{font-weight:700;font-size:${c.sfs || 32}px;line-height:1.35;margin-top:20px;color:#3d3929;white-space:nowrap}
.brand{position:absolute;right:66px;bottom:34px;display:flex;flex-direction:column;align-items:center;gap:2px}
.brand img.m{width:118px;height:auto}
.brand img.w{width:146px;height:auto;margin-top:4px}
.brand span{font-weight:700;font-size:17px;color:#3d3929;margin-top:1px}
.note{position:absolute;left:30px;bottom:22px;font-weight:700;font-size:20px;color:#8a8373}
svg .k{stroke:#3d3929;stroke-width:6;stroke-linejoin:round;stroke-linecap:round}
svg .k4{stroke:#3d3929;stroke-width:4;stroke-linejoin:round;stroke-linecap:round}
svg text{font-family:T;font-weight:800;direction:rtl;unicode-bidi:embed}
svg text:not([fill]){fill:#3d3929}
svg .sh{fill:rgba(61,57,41,.13)}
${c.v3 ? V3_CSS : ''}
${c.css || ''}
</style></head><body>
<div class="hero">${c.v3 ? v3svg(c.svg) : c.svg}</div>
${c.html || ''}
<div class="txt"><span class="chip ${c.chipStyle || 'dark'}">${c.chip}</span><h1>${title}</h1>${c.sub ? `<p class="sub">${c.sub}</p>` : ''}</div>
<div class="brand"><img class="m" src="${FILE}${ROOT}/logo.png" alt=""><img class="w" src="${FILE}${ROOT}/wordmark-dark.png" alt=""><span>وفّر أكثر، وادفع أقل</span></div>
${c.note ? `<div class="note">${c.note}</div>` : ''}
</body></html>`;
}

(async () => {
  const args = process.argv.slice(2);
  const sheet = args.includes('--sheet');
  const ids = args.filter(a => !a.startsWith('--'));
  const todo = ids.length ? covers.filter(c => ids.includes(c.id)) : covers;
  if (!todo.length) { console.error('no cover matches', ids.join(' ')); process.exit(1); }
  const browser = await chromium.launch();
  const pg = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  const tmp = path.join(__dirname, '.out');
  fs.mkdirSync(tmp, { recursive: true });
  const pngs = [];
  for (const c of todo) {
    const f = path.join(tmp, c.id + '.html');
    fs.writeFileSync(f, page(c));
    await pg.goto(FILE + f.replace(/\\/g, '/'));
    await pg.evaluate(() => document.fonts.ready);
    // shrink the title until no line runs into the illustration (lines are right-aligned, so check their left edge)
    const over = await pg.evaluate(() => {
      const h = document.querySelector('h1'), lines = [...h.querySelectorAll('.l')];
      const tooWide = () => lines.some(l => { const r = document.createRange(); r.selectNodeContents(l); return r.getBoundingClientRect().left < 612; });
      let fs = parseFloat(getComputedStyle(h).fontSize);
      while (tooWide() && fs > 60) { fs -= 2; h.style.fontSize = fs + 'px'; }
      const sub = document.querySelector('.sub');
      if (sub) { let sf = parseFloat(getComputedStyle(sub).fontSize); while (sub.getBoundingClientRect().left < 612 && sf > 22) { sf -= 1; sub.style.fontSize = sf + 'px'; } }
      return tooWide() || (sub && sub.getBoundingClientRect().left < 612);
    });
    if (over) console.warn('!! text runs into the illustration:', c.id);
    const png = path.join(tmp, c.file + '.png');
    await pg.screenshot({ path: png });
    pngs.push(png);
    console.log('rendered', c.id, '->', c.file);
  }
  await browser.close();
  execFileSync(process.platform === 'win32' ? 'python' : 'python3', [path.join(__dirname, 'export.py'), path.join(ROOT, 'covers'), ...pngs, ...(sheet ? ['--sheet'] : [])], { stdio: 'inherit' });
})();
