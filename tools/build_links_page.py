import re, json, sys
root = sys.argv[1] if len(sys.argv)>1 else "."
s = open(f'{root}/index.html', encoding='utf-8').read()
svg = {}
for m in re.finditer(r'<a href="(https://[^"]+)" target="_blank" rel="noopener" aria-label="([^"]+)"[^>]*>(<svg.*?</svg>)', s):
    svg.setdefault(m.group(1), m.group(3))

head_gtm = s[s.index('<!-- Consent-gated GTM -->'):s.index('<meta charset')]

social = [
  ("https://t.me/Wafferna", "تيليجرام", "العروض والكوبونات أول بأول", "@Wafferna", "#229ED9"),
  ("https://www.whatsapp.com/channel/0029Vb9JvHR3LdQPRyYHSL22", "واتساب", "قناة العروض على واتسابك", "قناة وفّرنا", "#1F8F4E"),
  ("https://www.youtube.com/@wafferna", "يوتيوب", "فيديوهات تكشف حيل المتاجر", "@wafferna", "#D11F1F"),
  ("https://www.tiktok.com/@waffernaa", "تيك توك", "مقاطع قصيرة ونصايح تسوق سريعة", "@waffernaa", "#111111"),
  ("https://www.instagram.com/wafferna", "إنستقرام", "ريلز ومنشورات العروض والنصايح", "@wafferna", "#C1356F"),
  ("https://www.snapchat.com/add/wafferna", "سناب شات", "تابع يومياتنا مع العروض", "wafferna", "#3d3929"),
  ("https://x.com/Waffernaa", "X", "الخصومات والتنبيهات أول ما تنزل", "@Waffernaa", "#111111"),
]
site = [
  ("/videos.html", "فيديوهات وفّرنا", "كل فيديوهاتنا مع الشرح المكتوب"),
  ("/amazon-picks.html", "مختارات أمازون السعودية", "منتجات اخترناها لك مع الأسعار"),
  ("/tools.html", "الحاسبات المجانية", "الجمارك والضريبة والخصم الحقيقي"),
  ("/tips.html", "نصائح التسوق الذكي", "قبل ما تدفع، اقرأ هذي"),
]
arrow = '<svg class="ar" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

items = []
for url, name, desc, handle, color in social:
    items.append(f'<li><a class="card" href="{url}" target="_blank" rel="noopener"><span class="ic" style="background:{color}">{svg[url]}</span><span class="tx"><b>{name} <small dir="ltr">{handle}</small></b><span>{desc}</span></span>{arrow}</a></li>')
sitems = []
for url, name, desc in site:
    sitems.append(f'<li><a class="card s" href="{url}"><span class="tx"><b>{name}</b><span>{desc}</span></span>{arrow}</a></li>')

title = "روابط وفّرنا: كل حساباتنا في مكان واحد | Wafferna"
desc = "كل حسابات وفّرنا (Wafferna) في صفحة وحدة: تيليجرام وواتساب ويوتيوب وتيك توك وإنستقرام وسناب وX، مع روابط العروض والحاسبات ونصائح التسوق في السعودية."
url = "https://wafferna.com/links.html"
ld = {"@context":"https://schema.org","@graph":[
  {"@type":"ProfilePage","@id":url+"#webpage","url":url,"name":"روابط وفّرنا","description":desc,"inLanguage":"ar-SA",
   "isPartOf":{"@id":"https://wafferna.com/#website"},"mainEntity":{"@id":"https://wafferna.com/#organization"},"dateModified":"2026-12-12"},
  {"@type":"Organization","@id":"https://wafferna.com/#organization","name":"وفّرنا","alternateName":["وفرنا","Wafferna"],"url":"https://wafferna.com/",
   "logo":{"@type":"ImageObject","url":"https://wafferna.com/logo.png","width":260,"height":151},
   "sameAs":[x[0] for x in social],"email":"info@wafferna.com"},
  {"@type":"BreadcrumbList","itemListElement":[
    {"@type":"ListItem","position":1,"name":"الرئيسية","item":"https://wafferna.com/"},
    {"@type":"ListItem","position":2,"name":"روابط وفّرنا","item":url}]}]}

html = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
{head_gtm}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#F4F3EE">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="{url}">
<meta property="og:title" content="روابط وفّرنا: كل حساباتنا في مكان واحد">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="profile">
<meta property="og:locale" content="ar_SA">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="Wafferna">
<meta property="og:image" content="https://wafferna.com/covers/og-home.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="وفّرنا Wafferna: وفّر أكثر، وادفع أقل">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Waffernaa">
<link rel="preload" href="/fonts/tajawal-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/tajawal-800.woff2" as="font" type="font/woff2" crossorigin>
<style>
@font-face{{font-family:'Tajawal';font-style:normal;font-weight:400;font-display:optional;src:url('/fonts/tajawal-400.woff2') format('woff2')}}
@font-face{{font-family:'Tajawal';font-style:normal;font-weight:800;font-display:optional;src:url('/fonts/tajawal-800.woff2') format('woff2')}}
:root{{--bg:#F4F3EE;--ink:#423A33;--accent:#C15F3C;--accent-d:#A44E30;--gold:#D6A62D;--card:#fbfaf4;--line:#D3D0C7;--muted:#5a5748}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:'Tajawal',system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.7;font-size:17px;min-height:100vh}}
main{{max-width:520px;margin:0 auto;padding:28px 16px 24px}}
.top{{text-align:center;margin-bottom:22px}}
.logo{{display:inline-flex;align-items:center;justify-content:center;gap:10px;width:96px;height:96px;border-radius:50%;background:#fff;border:1px solid var(--line);box-shadow:0 6px 18px rgba(66,58,51,.10);margin-bottom:12px}}
.logo img{{width:68px;height:auto}}
h1{{font-size:24px;font-weight:800;line-height:1.4}}
.wm{{display:block;margin:6px auto 6px;width:150px;height:auto}}
.top p{{color:var(--muted);font-size:16px;max-width:400px;margin:0 auto}}
.cta{{display:flex;align-items:center;justify-content:center;gap:8px;min-height:56px;margin:18px 0 26px;border-radius:16px;background:var(--accent-d);color:#fff;font-weight:800;font-size:18px;text-decoration:none;box-shadow:0 6px 16px rgba(164,78,48,.28)}}
.cta:hover{{background:#8f3f1f}}
h2{{font-size:15px;font-weight:800;color:var(--muted);margin:0 4px 10px}}
ul{{list-style:none;display:grid;gap:10px;margin-bottom:26px}}
.card{{display:flex;align-items:center;gap:12px;min-height:64px;padding:10px 14px;border-radius:16px;background:var(--card);border:1px solid var(--line);color:var(--ink);text-decoration:none;transition:transform .15s,box-shadow .15s}}
.card:hover{{transform:translateY(-2px);box-shadow:0 6px 16px rgba(66,58,51,.12)}}
.card:focus-visible,.cta:focus-visible{{outline:3px solid var(--gold);outline-offset:2px}}
.ic{{flex:0 0 44px;width:44px;height:44px;border-radius:12px;display:grid;place-items:center}}
.ic svg{{width:22px;height:22px;fill:#fff}}
.tx{{flex:1;min-width:0;display:flex;flex-direction:column}}
.tx b{{font-size:17px;font-weight:800;line-height:1.4}}
.tx span{{font-size:14px;color:var(--muted);line-height:1.5}}
.tx b small{{font-size:13px;font-weight:400;color:var(--muted);margin-inline-start:4px}}
.ar{{flex:0 0 18px;width:18px;height:18px;color:var(--accent-d)}}
.s{{border-inline-start:4px solid var(--accent)}}
footer{{text-align:center;font-size:14px;color:var(--muted);padding:6px 16px 28px}}
footer a{{color:var(--accent-d);font-weight:700;display:inline-block;padding:12px 6px}}
@media (prefers-reduced-motion:reduce){{.card{{transition:none}}}}
</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',',':'))}</script>
</head>
<body>
<main>
<div class="top">
<a class="logo" href="/" aria-label="الصفحة الرئيسية لوفّرنا"><img src="/logo-116.png" alt="" width="116" height="67"></a>
<h1>روابط وفّرنا</h1>
<img class="wm" src="/wordmark-dark.png" alt="Wafferna" width="400" height="68">
<p>عروض وخصومات ونصايح تسوق ذكي في السعودية. اختر المنصة اللي تناسبك وتابعنا.</p>
</div>
<a class="cta" href="/">زُر موقع وفّرنا {arrow.replace('class="ar"','class="ar" style="color:#fff"')}</a>
<h2>تابعنا على</h2>
<ul>
{chr(10).join(items)}
</ul>
<h2>من الموقع</h2>
<ul>
{chr(10).join(sitems)}
</ul>
</main>
<footer>
<div>للتواصل: <a href="mailto:info@wafferna.com">info@wafferna.com</a></div>
<div>© 2026 Wafferna · <a href="/about.html">من نحن</a> · <a href="/privacy.html">سياسة الخصوصية</a></div>
</footer>
<script>addEventListener('load',function(){{setTimeout(function(){{var s=document.createElement('script');s.type='module';s.src='https://static.cloudflareinsights.com/beacon.min.js';s.setAttribute('data-cf-beacon','{{"token": "ee12c145e9a5430da869fe618933f8f9"}}');document.body.appendChild(s)}},1500)}})</script>
</body>
</html>
'''
open(f'{root}/links.html','w',encoding='utf-8').write(html)
print(len(html), len(svg))
