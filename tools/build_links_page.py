"""يبني links.html: صفحة «روابط وفّرنا» لرابط البايو في تيك توك وإنستقرام.

التشغيل من جذر المستودع:  python3 tools/build_links_page.py
- الأيقونات تُسحب من index.html (نفس أيقونات الموقع).
- آخر فيديو يُسحب تلقائياً من data/videos.json (العنصر الأول).
- عدّل SEASON لما ينتهي الموسم الحالي (مثلاً رمضان بعد 12.12).
"""
import json, re, sys, html as H

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
URL = "https://wafferna.com/links.html"
TODAY = "2026-12-23"

# ── الأولوية ١: الموسم الحالي (بطاقة كبيرة بصورة) ──
SEASON = {
    "href": "/ramadan-offers-2027.html",
    "badge": "الموسم الجاي: رمضان",
    "title": "عروض رمضان 2027",
    "desc": "متى تبدأ تخفيضات أمازون وعلي إكسبرس والمحلات",
    "img": "covers/ramadan-offers-2027-600.webp", "w": 600, "h": 315,
}
# ── حاسبات الفواتير (أول شي تحت البطاقة العلوية) ──
# ريل فاتورة المويّة هو اللي جاب أغلب المتابعين (ديسمبر 2026)، وزواره يدورون الحاسبة. بدّلها لما يبرد الموضوع.
BILLS_TITLE = "فاتورتك من يناير 2027، احسبها الحين"
BILLS = [
    ("/water-bill-2027-saudi.html", "فاتورة المويّة", "بيت أو عمارة، بالشرائح الجديدة", "drop"),
    ("/electricity-bill-2027-saudi.html", "فاتورة الكهرباء", "بالتعرفة والرسم الثابت", "bolt"),
]
# ── شفت المقطع في إنستقرام؟ (أغلب زوار هذي الصفحة جايين من رابط البايو) ──
# رتّبها حسب الوصول في إنستقرام. أضف المقطع الجديد فوق، واحذف الأضعف إذا زادت عن 7.
REELS = [
    ("/restaurant-service-fee-saudi.html", "رسوم الخدمة في المطاعم", "ممنوعة، وهذا اللي تسويه لو انضافت"),
    ("/video-card-payment-fee.html", "كاش بسعر وبالشبكة بسعر؟", "الزيادة على الدفع بالبطاقة ممنوعة"),
    ("/video-printer-ink-cost.html", "طابعة حبرها رخيص", "احسب كم تكلفك الصفحة الوحدة"),
    ("/video-product-recall.html", "استدعاء المنتجات المعيبة", "الإصلاح مجاني وما يحتاج ضمان"),
    ("/video-no-return-sign.html", "«البضاعة المباعة لا ترد»", "اللوحة نفسها ممنوعة"),
    ("/video-customs-1000-limit.html", "جمارك تيمو وشي إن", "وش يعني حد الـ1000 ريال"),
    ("/car-insurance-deductible-saudi.html", "مبلغ التحمل في التأمين", "متى ما تدفع ولا ريال"),
]
REELS_MORE = ("/consumer-rights-saudi.html", "كل حقوقك في دليل واحد")
# ── الأولوية ٢: العروض ──
OFFERS = {
    "href": "/offers/",
    "title": "أحدث العروض والخصومات",
    "desc": "أمازون وعلي إكسبرس بأسعار وقت النشر",
    "pills": [("/offers/amazon.html", "أمازون"), ("/offers/aliexpress.html", "علي إكسبرس"), ("/offers/big-discounts.html", "خصم 50% وأكثر")],
}
# ── الأولوية ٤: أدلة الشراء (شريط يتمرر) ──
GUIDES = [
    ("/best-heater-saudi.html", "أفضل دفاية", "حسب مساحة الغرفة", "covers/best-heater-2027-600.webp"),
    ("/kashta-gear-amazon-saudi.html", "أغراض الكشتة", "قائمة تجهيز كاملة", "covers/kashta-gear-2027-600.webp"),
    ("/best-coffee-machine-saudi.html", "أفضل مكينة قهوة", "4 مكائن لـ4 طرق تحضير", "covers/best-coffee-machine-2027-600.webp"),
    ("/best-dash-cam-saudi.html", "أفضل داش كام", "تتحمل حر الصيف", "covers/best-dash-cam-2027-600.webp"),
    ("/amazon-picks.html", "مختارات أمازون", "منتجات اخترناها لك", "covers/og-amazon-picks-600.webp"),
]
# ── الأولوية ٥: أدوات ──
ICONS = {
    "calc": '<path d="M7 3h10a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm1 3v3h8V6zm0 6v2h2v-2zm3 0v2h2v-2zm3 0v5h2v-5zm-6 3v2h2v-2zm3 0v2h2v-2z"/>',
    "truck": '<path d="M2 6a1 1 0 0 1 1-1h11a1 1 0 0 1 1 1v2h3.4a1 1 0 0 1 .8.4l2.6 3.4a1 1 0 0 1 .2.6V16a1 1 0 0 1-1 1h-1.2a3 3 0 0 1-5.6 0H9.8a3 3 0 0 1-5.6 0H3a1 1 0 0 1-1-1zm13 4v3h4.6l-2.3-3zM7 15.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zm10 0a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z"/>',
    "tag": '<path d="M3 4a1 1 0 0 1 1-1h7.2a2 2 0 0 1 1.4.6l8.2 8.2a2 2 0 0 1 0 2.8l-6.4 6.4a2 2 0 0 1-2.8 0L3.6 12.6A2 2 0 0 1 3 11.2zm5 2.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3z"/>',
    "shield": '<path d="M12 2l8 3v6c0 5-3.4 9.4-8 11-4.6-1.6-8-6-8-11V5zm-1.2 13.2 5.7-5.7-1.4-1.4-4.3 4.3-2-2-1.4 1.4z"/>',
    "reel": '<path d="M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zm5 5v8l6-4z"/>',
    "drop": '<path d="M12 2.2c.3 0 .6.1.8.4 2.6 3.2 6.2 8 6.2 11.9a7 7 0 0 1-14 0c0-3.9 3.6-8.7 6.2-11.9.2-.3.5-.4.8-.4zM8.5 13.5a1 1 0 0 0-1 1 4.5 4.5 0 0 0 4.5 4.5 1 1 0 0 0 0-2 2.5 2.5 0 0 1-2.5-2.5 1 1 0 0 0-1-1z"/>',
    "bolt": '<path d="M13.6 2.3a.8.8 0 0 1 .5.9L13 9.5h5.200a.8.8 0 0 1 .6 1.3l-8.200 10.7a.8.8 0 0 1-1.4-.7l1.200-6.8H5.800a.8.8 0 0 1-.6-1.3l7.5-10.1a.8.8 0 0 1 .9-.3z"/>',
    "doc": '<path d="M6 2h8l6 6v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2zm7 1.5V9h5.5zM8 13v2h8v-2zm0 4v2h5v-2z"/>',
}
TOOLS = [
    ("/customs-calculator.html", "حاسبة الجمارك والضريبة", "اعرف كم بتدفع قبل ما تطلب", "calc"),
    ("/shipment-tracking.html", "تتبع شحنة علي إكسبرس", "برقم التتبع أو رقم الطلب", "truck"),
    ("/discount-calculator.html", "حاسبة الخصم الحقيقي", "هل العرض يستاهل فعلاً؟", "tag"),
    ("/store-trust-check.html", "هل المتجر موثوق؟", "افحص الموقع قبل ما تدفع", "shield"),
    ("/aliexpress-real-cost-report.html", "كم تدفع فعلاً في علي إكسبرس؟", "تقرير من 168 عرض حقيقي", "doc"),
]
# ── الحسابات ──
SOCIAL = [
    ("https://t.me/Wafferna", "تيليجرام", "@Wafferna", "#229ED9"),
    ("https://www.whatsapp.com/channel/0029Vb9JvHR3LdQPRyYHSL22", "واتساب", "قناة وفّرنا", "#1F8F4E"),
    ("https://www.youtube.com/@wafferna", "يوتيوب", "@wafferna", "#D11F1F"),
    ("https://www.tiktok.com/@waffernaa", "تيك توك", "@waffernaa", "#111111"),
    ("https://www.instagram.com/wafferna", "إنستقرام", "@wafferna", "#C1356F"),
    ("https://www.snapchat.com/add/wafferna", "سناب شات", "wafferna", "#F1AE3D;--f:#20362A"),
    ("https://x.com/Waffernaa", "X", "@Waffernaa", "#111111"),
]

index = open(f"{ROOT}/index.html", encoding="utf-8").read()
SVG = {}
for m in re.finditer(r'<a href="(https://[^"]+)" target="_blank" rel="noopener" aria-label="[^"]+"[^>]*>(<svg.*?</svg>)', index):
    SVG.setdefault(m.group(1), m.group(2))
GTM = index[index.index("<!-- Consent-gated GTM -->"):index.index("<meta charset")]

videos = json.load(open(f"{ROOT}/data/videos.json", encoding="utf-8"))
v = videos[0]
vw, vh = 600, 338

def e(s): return H.escape(s, quote=True)
def icon(k): return f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ICONS[k]}</svg>'
CHEV = '<svg class="chev" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>'
EXT = ' target="_blank" rel="noopener"'

social_row = "".join(
    f'<a class="so" href="{u}"{EXT} aria-label="{n}" style="--c:{c}">{SVG[u]}</a>' for u, n, h, c in SOCIAL)
social_grid = "".join(
    f'<a class="sg" href="{u}"{EXT} style="--c:{c}"><span class="sgi">{SVG[u]}</span><span><b>{n}</b><small dir="ltr">{h}</small></span></a>' for u, n, h, c in SOCIAL)
pills = "".join(f'<a class="pill" href="{h}">{t}</a>' for h, t in OFFERS["pills"])
guides = "".join(
    f'<li><a class="gd" href="{h}"><img src="/{img}" alt="" width="600" height="315" loading="lazy" decoding="async"><span><b>{t}</b><small>{d}</small></span></a></li>'
    for h, t, d, img in GUIDES)
reels = "".join(
    f'<li><a class="tl" href="{h}"><span class="tli">{icon("reel")}</span><span class="tx"><b>{t}</b><small>{d}</small></span>{CHEV}</a></li>'
    for h, t, d in REELS)
bills = "".join(
    f'<li><a class="bl{" g" if k == "bolt" else ""}" href="{h}"><span class="bi">{icon(k)}</span><b>{t}</b><small>{d}</small><span class="go">احسبها{CHEV}</span></a></li>'
    for h, t, d, k in BILLS)
tools = "".join(
    f'<li><a class="tl" href="{h}"><span class="tli">{icon(k)}</span><span class="tx"><b>{t}</b><small>{d}</small></span>{CHEV}</a></li>'
    for h, t, d, k in TOOLS)

title = "روابط وفّرنا: العروض والأدوات وكل حساباتنا | Wafferna"
desc = "كل روابط وفّرنا (Wafferna) في صفحة وحدة: حاسبات فاتورة المياه والكهرباء 2027 والجمارك، وحقوقك كمستهلك، وأحدث العروض، وحساباتنا في إنستقرام وتيليجرام ويوتيوب."
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "ProfilePage", "@id": URL + "#webpage", "url": URL, "name": "روابط وفّرنا", "description": desc,
     "inLanguage": "ar-SA", "isPartOf": {"@id": "https://wafferna.com/#website"},
     "mainEntity": {"@id": "https://wafferna.com/#organization"}, "dateModified": TODAY},
    {"@type": "Organization", "@id": "https://wafferna.com/#organization", "name": "وفّرنا",
     "alternateName": ["وفرنا", "Wafferna"], "url": "https://wafferna.com/",
     "logo": {"@type": "ImageObject", "url": "https://wafferna.com/logo.png", "width": 260, "height": 151},
     "sameAs": [s[0] for s in SOCIAL], "email": "info@wafferna.com"},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://wafferna.com/"},
        {"@type": "ListItem", "position": 2, "name": "روابط وفّرنا", "item": URL}]}]}

CSS = """
@font-face{font-family:'Tajawal';font-style:normal;font-weight:400;font-display:optional;src:url('/fonts/tajawal-400.woff2') format('woff2')}
@font-face{font-family:'Tajawal';font-style:normal;font-weight:800;font-display:optional;src:url('/fonts/tajawal-800.woff2') format('woff2')}
:root{--bg:#EDF3DC;--ink:#20362A;--accent:#1F6B4A;--accent-d:#17523A;--deep:#124230;--gold:#F1AE3D;--line:#C9D8B0;--muted:#4F6556;--card:#fff;--r:20px;--sh:0 1px 2px rgba(32,54,42,.06),0 8px 24px rgba(32,54,42,.08)}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-tap-highlight-color:transparent}
body{font-family:'Tajawal',system-ui,sans-serif;color:var(--ink);line-height:1.6;font-size:16px;min-height:100vh;background:var(--bg);background-image:radial-gradient(520px 320px at 100% 0,rgba(241,174,61,.16),transparent 70%),radial-gradient(520px 360px at 0 38%,rgba(31,107,74,.10),transparent 70%)}
a{color:inherit;text-decoration:none}
.page{max-width:480px;margin:0 auto;padding:12px 14px 8px}
/* البطاقة العلوية */
.hero{position:relative;background:var(--card);border-radius:24px;box-shadow:var(--sh);overflow:hidden;padding-bottom:12px}
.cover{position:relative;background:linear-gradient(135deg,var(--accent-d) 0%,var(--deep) 100%);color:#fff;display:flex;align-items:center;gap:12px;padding:14px}
.cover svg.pat{position:absolute;inset:0;width:100%;height:100%;opacity:.1}
.cover>:not(.pat){position:relative}
.av{flex:0 0 60px;height:60px;border-radius:50%;background:#fff;display:grid;place-items:center;box-shadow:0 0 0 3px var(--gold)}
.av img{width:44px;height:auto}
.who{flex:1;min-width:0}
h1{font-size:21px;font-weight:800;line-height:1.3}
h1 span{font-weight:400;font-size:16px;margin-inline-start:4px}
.bio{font-size:15px;line-height:1.5}
.share{flex:0 0 48px;height:48px;border-radius:50%;border:0;background:rgba(255,255,255,.16);color:#fff;display:grid;place-items:center;cursor:pointer}
.share svg{width:20px;height:20px}
.share:hover{background:rgba(255,255,255,.3)}
.socials{display:flex;justify-content:center;gap:6px;flex-wrap:wrap;padding:12px 8px 0}
.so{width:42px;height:42px;border-radius:50%;display:grid;place-items:center;background:var(--c);transition:transform .18s}
.so svg{width:20px;height:20px;fill:var(--f,#fff)}
.so:hover{transform:translateY(-3px) scale(1.06)}
/* الأقسام */
h2{font-size:15px;font-weight:800;color:var(--muted);margin:24px 6px 10px;display:flex;align-items:center;gap:8px}
h2::before{content:"";width:6px;height:18px;border-radius:3px;background:var(--accent)}
ul{list-style:none}
.season{display:block;border-radius:var(--r);overflow:hidden;box-shadow:var(--sh);background:var(--card);border:2px solid var(--gold);transition:transform .18s}
.season img{display:block;width:100%;height:auto}
.season .ov{display:flex;align-items:center;gap:10px;padding:12px 14px 14px}
.season .ov>span{flex:1;min-width:0}
.season b{display:block;font-size:19px;font-weight:800;line-height:1.35}
.season small{font-size:14px;color:var(--muted)}
.badge{display:inline-flex;align-items:center;gap:7px;padding:3px 11px;margin-bottom:4px;border-radius:999px;background:#FBE9E3;color:var(--deep);font-size:13px;font-weight:800}
.dot{width:8px;height:8px;border-radius:50%;background:#d63a1f;box-shadow:0 0 0 0 rgba(214,58,31,.6);animation:pulse 1.6s infinite}
@keyframes pulse{70%{box-shadow:0 0 0 8px rgba(214,58,31,0)}100%{box-shadow:0 0 0 0 rgba(214,58,31,0)}}
.offers{margin-top:12px;border-radius:var(--r);padding:16px;background:linear-gradient(135deg,var(--accent-d),var(--deep));color:#fff;box-shadow:0 10px 24px rgba(23,82,58,.3)}
.offers .main{display:flex;align-items:center;gap:12px}
.offers .oi{flex:0 0 48px;height:48px;border-radius:14px;background:rgba(255,255,255,.16);display:grid;place-items:center}
.offers .oi svg{width:26px;height:26px;fill:#fff}
.offers b{display:block;font-size:19px;font-weight:800;line-height:1.35}
.offers small{font-size:14px;opacity:.92}
.offers .chev{color:#fff;margin-inline-start:auto}
.pills{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.pill{flex:1 1 auto;text-align:center;min-height:44px;display:grid;place-items:center;padding:0 12px;border-radius:12px;background:rgba(255,255,255,.14);border:1px solid rgba(255,255,255,.28);font-size:14px;font-weight:800;color:#fff}
.pill:hover{background:rgba(255,255,255,.24)}
.join{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px}
.jn{display:flex;align-items:center;gap:10px;min-height:60px;padding:10px 12px;border-radius:16px;background:var(--card);box-shadow:var(--sh);border:2px solid var(--c);transition:transform .18s}
.jn .sgi{background:var(--c)}
.jn b{display:block;font-size:15px;font-weight:800;line-height:1.3}
.jn small{font-size:12.5px;color:var(--muted)}
.video{display:block;background:var(--card);border-radius:var(--r);overflow:hidden;box-shadow:var(--sh);transition:transform .18s}
.video .th{position:relative;display:block}
.video img{display:block;width:100%;height:auto}
.play{position:absolute;inset:0;margin:auto;width:62px;height:62px;border-radius:50%;background:rgba(209,31,31,.92);display:grid;place-items:center;box-shadow:0 8px 22px rgba(0,0,0,.35)}
.play svg{width:24px;height:24px;fill:#fff;margin-left:4px}
.dur{position:absolute;bottom:10px;left:10px;background:rgba(0,0,0,.78);color:#fff;font-size:12.5px;font-weight:800;padding:2px 9px;border-radius:8px}
.video .vt{display:block;padding:12px 14px 14px}
.video b{display:block;font-size:17px;font-weight:800;line-height:1.45}
.more{display:flex;justify-content:center;align-items:center;min-height:44px;margin-top:8px;font-weight:800;font-size:15px;color:var(--accent-d)}
.rail{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 12px;margin:0 -14px;padding-inline:14px;scrollbar-width:none}
.rail::-webkit-scrollbar{display:none}
.rail li{flex:0 0 72%;max-width:250px;scroll-snap-align:start}
.gd{display:block;height:100%;background:var(--card);border-radius:18px;overflow:hidden;box-shadow:var(--sh);transition:transform .18s}
.gd img{display:block;width:100%;height:auto;aspect-ratio:600/315;object-fit:cover}
.gd span{display:block;padding:10px 12px 12px}
.gd b{display:block;font-size:16px;font-weight:800}
.gd small{font-size:13.5px;color:var(--muted)}
.bills{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.bl{display:block;height:100%;padding:14px;border-radius:var(--r);background:#DCE8C3;box-shadow:var(--sh);transition:transform .18s}
.bl.g{background:#FFE58F}
.bl .bi{display:grid;place-items:center;width:46px;height:46px;border-radius:14px;background:#fff;margin-bottom:8px}
.bl .bi svg{width:26px;height:26px;fill:var(--accent-d)}
.bl b{display:block;font-size:18px;font-weight:800;line-height:1.35}
.bl small{display:block;font-size:14px;line-height:1.5}
.bl .go{display:inline-flex;align-items:center;gap:4px;margin-top:8px;font-weight:800;font-size:15px;color:var(--deep)}
.bl .go .chev{color:var(--deep)}
.tools{display:grid;gap:9px}
.tl{display:flex;align-items:center;gap:12px;min-height:66px;padding:10px 12px;border-radius:16px;background:var(--card);box-shadow:var(--sh);transition:transform .18s}
.tli{flex:0 0 44px;height:44px;border-radius:12px;background:#E1ECC9;display:grid;place-items:center}
.tli svg{width:22px;height:22px;fill:var(--accent-d)}
.tx{flex:1;min-width:0}
.tx b{display:block;font-size:16px;font-weight:800;line-height:1.4}
.tx small{font-size:13.5px;color:var(--muted)}
.chev{flex:0 0 18px;width:18px;height:18px;color:var(--accent-d)}
.sgrid{display:grid;grid-template-columns:1fr 1fr;gap:9px}
.sg{display:flex;align-items:center;gap:10px;min-height:58px;padding:8px 10px;border-radius:16px;background:var(--card);box-shadow:var(--sh);transition:transform .18s}
.sgi{flex:0 0 38px;width:38px;height:38px;border-radius:11px;background:var(--c);display:grid;place-items:center}
.sgi svg{width:19px;height:19px;fill:var(--f,#fff)}
.sg b{display:block;font-size:14.5px;font-weight:800;line-height:1.3}
.sg small{display:block;font-size:12px;color:var(--muted)}
.sg:last-child{grid-column:1/-1}
.bl:hover,.season:hover,.video:hover,.gd:hover,.tl:hover,.sg:hover,.jn:hover{transform:translateY(-3px)}
a:focus-visible,button:focus-visible{outline:3px solid var(--gold);outline-offset:3px;border-radius:12px}
footer{text-align:center;font-size:14px;color:var(--muted);padding:26px 16px 30px}
footer a{color:var(--accent-d);font-weight:800;display:inline-block;padding:12px 6px}
footer .wm{display:block;margin:0 auto 6px;width:120px;height:auto;opacity:.85}
.toast{position:fixed;bottom:22px;left:50%;transform:translate(-50%,30px);opacity:0;background:var(--deep);color:#fff;padding:10px 18px;border-radius:999px;font-weight:800;font-size:14px;transition:.25s;pointer-events:none}
.toast.on{opacity:1;transform:translate(-50%,0)}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

# نقش نسبة مئوية خفيف داخل الغلاف (هوية الخصومات)
PATTERN = ('<svg class="pat" aria-hidden="true" focusable="false"><defs><pattern id="p" width="46" height="46" patternUnits="userSpaceOnUse" patternTransform="rotate(-18)">'
           '<g fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round"><circle cx="12" cy="13" r="4"/><circle cx="28" cy="31" r="4"/><path d="M30 9 10 35"/></g></pattern></defs><rect width="100%" height="100%" fill="url(#p)"/></svg>')
SHARE = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M18 16a3 3 0 0 0-2.4 1.2l-6.7-3.4a3 3 0 0 0 0-1.6l6.7-3.4A3 3 0 1 0 15 7l-6.7 3.4a3 3 0 1 0 0 3.2L15 17a3 3 0 1 0 3-1z"/></svg>'
TAG = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + ICONS["tag"] + '</svg>'
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M7 4.5v15a1 1 0 0 0 1.5.9l12-7.5a1 1 0 0 0 0-1.8l-12-7.5A1 1 0 0 0 7 4.5z"/></svg>'

tg, wa = SOCIAL[0], SOCIAL[1]
page = f'''<!doctype html>
<html lang="ar" dir="rtl">
<head>
{GTM}<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#17523A">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="canonical" href="{URL}">
<meta name="robots" content="max-image-preview:large">
<meta property="og:title" content="روابط وفّرنا: العروض والأدوات وكل حساباتنا">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="profile">
<meta property="og:locale" content="ar_SA">
<meta property="og:url" content="{URL}">
<meta property="og:site_name" content="Wafferna">
<meta property="og:image" content="https://wafferna.com/covers/og-home.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="وفّرنا Wafferna: وفّر أكثر، وادفع أقل">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Waffernaa">
<link rel="preload" href="/fonts/tajawal-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/tajawal-800.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS.strip()}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(",", ":"))}</script>
</head>
<body>
<main class="page">
<section class="hero" aria-label="عن وفّرنا">
<div class="cover">{PATTERN}<a class="av" href="/" aria-label="موقع وفّرنا"><img src="/logo-116.png" alt="" width="116" height="67"></a><div class="who"><h1>وفّرنا <span lang="en">Wafferna</span></h1><p class="bio">حقك والتكلفة الخفية قبل ما تدفع، وحاسبات مجانية.</p></div><button class="share" type="button" aria-label="شارك صفحة الروابط">{SHARE}</button></div>
<nav class="socials" aria-label="حساباتنا">{social_row}</nav>
</section>

<h2>{BILLS_TITLE}</h2>
<ul class="bills">{bills}</ul>

<h2>شفت المقطع في إنستقرام؟ تفاصيله هنا</h2>
<ul class="tools">{reels}</ul>
<a class="more" href="{REELS_MORE[0]}">{REELS_MORE[1]}</a>

<h2>أدوات تهمك قبل ما تدفع</h2>
<ul class="tools">{tools}</ul>

<h2>آخر فيديو</h2>
<a class="video" href="/{v["slug"]}.html"><span class="th"><img src="/{v["img"]}" alt="" width="{vw}" height="{vh}" loading="lazy" decoding="async"><span class="play">{PLAY}</span><span class="dur">{e(v["duration"])}</span></span><span class="vt"><b>{e(v["title"])}</b></span></a>
<a class="more" href="/videos.html">كل الفيديوهات ({len(videos)})</a>

<h2>الأهم الحين</h2>
<a class="season" href="{SEASON["href"]}"><img src="/{SEASON["img"]}" alt="" width="{SEASON["w"]}" height="{SEASON["h"]}" loading="lazy" decoding="async"><span class="ov"><span><span class="badge"><span class="dot"></span>{SEASON["badge"]}</span><b>{SEASON["title"]}</b><small>{SEASON["desc"]}</small></span>{CHEV}</span></a>
<div class="offers"><a class="main" href="{OFFERS["href"]}"><span class="oi">{TAG}</span><span><b>{OFFERS["title"]}</b><small>{OFFERS["desc"]}</small></span>{CHEV}</a><div class="pills">{pills}</div></div>
<div class="join">
<a class="jn" href="{tg[0]}"{EXT} style="--c:{tg[3]}"><span class="sgi">{SVG[tg[0]]}</span><span><b>قناة تيليجرام</b><small>العروض أول بأول</small></span></a>
<a class="jn" href="{wa[0]}"{EXT} style="--c:{wa[3]}"><span class="sgi">{SVG[wa[0]]}</span><span><b>قناة واتساب</b><small>توصلك على جوالك</small></span></a>
</div>

<h2>أدلة الشراء</h2>
<ul class="rail">{guides}</ul>

<h2>تابعنا في كل مكان</h2>
<nav class="sgrid" aria-label="كل حساباتنا">{social_grid}</nav>
</main>
<footer>
<img class="wm" src="/wordmark-dark.png" alt="Wafferna" width="400" height="68" loading="lazy">
<div>للتواصل: <a href="mailto:info@wafferna.com">info@wafferna.com</a></div>
<div>© 2026 Wafferna · <a href="/about.html">من نحن</a> · <a href="/privacy.html">سياسة الخصوصية</a></div>
</footer>
<div class="toast" role="status" aria-live="polite"></div>
<script>
document.querySelector('.share').addEventListener('click',function(){{var u='https://wafferna.com/links',t=document.querySelector('.toast');
if(navigator.share){{navigator.share({{title:'روابط وفّرنا',url:u}}).catch(function(){{}});return}}
(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){{t.textContent='تم نسخ الرابط'}},function(){{t.textContent=u}}).then(function(){{t.classList.add('on');setTimeout(function(){{t.classList.remove('on')}},2200)}})}});
addEventListener('load',function(){{setTimeout(function(){{var s=document.createElement('script');s.type='module';s.src='https://static.cloudflareinsights.com/beacon.min.js';s.setAttribute('data-cf-beacon','{{"token": "ee12c145e9a5430da869fe618933f8f9"}}');document.body.appendChild(s)}},1500)}});
</script>
</body>
</html>
'''
open(f"{ROOT}/links.html", "w", encoding="utf-8").write(page)
print("links.html", len(page), "bytes")
