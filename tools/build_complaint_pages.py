#!/usr/bin/env python3
"""Builds the complaint finder (where-to-complain-saudi.html) and the report guide (commercial-complaint-saudi.html).

Run from the repo root:  python3 tools/build_complaint_pages.py        (--check: change nothing, exit 1 if stale)
Authorities, numbers and waiting times: tools/complaint_data.py. Icons: tools/complaint_icons.py. Texts: here.
The frame (head, side menu, footer) is copied from an existing page, like build_topic_hubs.py does with tips.html.

The finder works without JavaScript: a shelf label is a link to its answer (#delivery) and CSS :target opens it, so
other pages can link straight to one answer and the phone's back button returns to the shelves. The script only adds
the search, the copy button and the focus.
"""
import html, json, re, sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from complaint_data import ANSWERS, BY, PUBLISHED, RACKS, REPORT, REVIEWED, REVIEWED_AR
from complaint_icons import ICONS
from wf_lib import ORG, ORG_REF, inline_site_css

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wafferna.com"
FRAME = "electricity-bill-2027-saudi.html"
FINDER = "where-to-complain-saudi"
LF = chr(10)
E = lambda s: html.escape(s, quote=True)
plain = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s))

# ---------------------------------------------------------------------------------------------- shared pieces
CSS_BASE = """
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.tw{overflow-x:auto}
table.ex{width:100%;border-collapse:collapse;margin-top:12px;font-size:16px;background:var(--card)}
table.ex th,table.ex td{padding:9px 12px;border:1px solid var(--line);text-align:right;vertical-align:top;line-height:1.7}
table.ex thead th{background:#DCE8C3;font-weight:800}table.ex tbody th{font-weight:700}
.faq h3{font-size:18px;margin-top:18px}
.tldr{background:#DCE8C3;border-radius:18px;padding:18px 20px;margin:24px 0}
.tldr h2{margin:0 0 8px}.tldr ol{margin:0;padding-inline-start:22px}.tldr li{margin:8px 0}
.srcs ul{padding-inline-start:20px}.srcs li{margin:2px 0;font-size:15px;line-height:46px}.tips{grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr))}
.srcs a{display:inline-block;vertical-align:top;padding:10px 0;min-height:48px;line-height:26px}
.st{list-style:none;counter-reset:s;padding:0;margin:18px 0 0}
.st li{counter-increment:s;position:relative;padding-inline-start:48px;min-height:36px;margin:0 0 16px;font-size:17.5px;line-height:1.8}
.st li::before{content:counter(s);position:absolute;inset-inline-start:0;top:-1px;width:34px;height:34px;border-radius:50%;background:#DCE8C3;color:var(--accent-d);font-weight:800;line-height:36px;text-align:center}
.st li:not(:last-child)::after{content:"";position:absolute;inset-inline-start:16px;top:38px;bottom:-12px;width:2px;background:var(--line)}
"""


def ld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + "</script>"


def faq_ld(faq):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq]}


def faq_html(faq):
    return '<div class="faq">' + "".join(f"<h3>{E(q)}</h3><p>{a}</p>" for q, a in faq) + "</div>"


def sources(items):
    return ('<div class="srcs"><ul>' + "".join(
        f'<li><a href="{E(u)}" target="_blank" rel="noopener">{E(t)}</a></li>' for t, u in items) + "</ul></div>")


def cards(items):
    return '<div class="tips">' + "".join(
        f'<a class="tip" href="{h}"><span class="tag">{E(k)}</span><b>{E(t)}</b><span>{E(d)}</span></a>'
        for h, k, t, d in items) + "</div>"


def cover(slug, alt, first):
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    return (f'<img class="cover" src="covers/{slug}.jpg" srcset="covers/{slug}-600.webp 600w, covers/{slug}-1000.webp 1000w" '
            f'sizes="(max-width:600px) 100vw, 720px" width="1200" height="630" alt="{E(alt)}" {load} decoding="async">')


def telegram():
    return re.search(r'<aside class="box" aria-labelledby="tg-cta".*?</aside>', (ROOT / FRAME).read_text("utf-8"), re.S).group(0)


def page(slug, title, name, desc, alt, hub, css, blocks, main, js, published=PUBLISHED, reviewed=REVIEWED):
    """FRAME's head, menu and footer around this page's own texts, style, JSON-LD, <main> and script."""
    url, img = f"{SITE}/{slug}.html", f"{SITE}/covers/{slug}.jpg"
    t = (ROOT / FRAME).read_text("utf-8")
    meta = lambda key, val: (rf'<meta {key} content="[^"]*">', f'<meta {key} content="{E(val)}">')
    for pat, new in [
        (r"<title>.*?</title>", f"<title>{E(title)}</title>"),
        meta('name="description"', desc), (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">'),
        meta('property="og:title"', name), meta('property="og:description"', desc), meta('property="og:url"', url),
        meta('property="og:image"', img), meta('property="og:image:alt"', alt), meta('name="twitter:image"', img),
        # the frame page's own <style> (right after the site css) and its own <main>
        (r'(?<=</style>)\s*<style>.*?</style>', f"\n<style>{css.strip()}</style>"),
        (r"<main .*?</main>", main)]:
        t, n = re.subn(pat, lambda m: new, t, count=1, flags=re.S)
        assert n == 1, pat
    article = {"@context": "https://schema.org", "@type": "Article", "headline": name, "description": desc, "image": img,
               "inLanguage": "ar", "datePublished": published, "dateModified": reviewed, "author": ORG_REF, "publisher": ORG,
               "mainEntityOfPage": url}
    trail = [("الرئيسية", SITE + "/"), ("نصائح", SITE + "/tips.html"), (hub[1], f"{SITE}/{hub[0]}.html"), (name, url)]
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": k + 1, "name": n_, "item": u} for k, (n_, u) in enumerate(trail)]}
    t = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", t, flags=re.S)
    t = t.replace("</head>", LF.join(ld(b) for b in [article] + blocks + [crumbs]) + "\n</head>", 1)
    # the frame page's calculator is its last script: this page's script takes its place
    t = t[:t.rindex("<script>(function(){var d=document,g=function(i)")] + f"<script>{js.strip()}</script>\n</body>\n</html>\n"
    return inline_site_css(t)


def top(name, tag, h1, hub, date_label, reviewed=(REVIEWED, REVIEWED_AR)):
    return f'''  <p class="crumbs"><a href="/">الرئيسية</a> › <a href="tips.html">نصائح</a> › <a href="{hub[0]}.html">{E(hub[1])}</a> › {E(name)}</p>
  <span class="tag">{E(tag)}</span>
  <h1>{E(h1)}</h1>
  <p class="meta"><a href="/about.html#editorial">فريق وفّرنا</a> · {E(date_label)}: <time datetime="{reviewed[0]}">{reviewed[1]}</time> · ضمن <a href="{hub[0]}.html">{E(hub[1])}</a></p>'''


# ------------------------------------------------------------------------------------------------- the finder
def use(icon, size):
    return f'<svg class="ic" width="{size}" height="{size}" viewBox="0 0 64 64" aria-hidden="true" focusable="false"><use href="#i-{icon}"/></svg>'


def sprite():
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>' + "".join(
        f'<symbol id="i-{a["id"]}" viewBox="0 0 64 64"><g fill="none" stroke="#1F6B4A" stroke-width="2.6" stroke-linecap="round" '
        f'stroke-linejoin="round">{ICONS[a["id"]]}</g></symbol>' for a in ANSWERS) + "</defs></svg>")


def number(a, cls):
    """The number as the shelf shows it: long ones a size smaller, and a few words when a number is not the first step."""
    if not a["num"]:
        return f'<span class="{cls} tx">{E(a["numtxt"])}</span>'
    return f'<span class="{cls}{" lg" if len(a["num"]) > 7 else ""}" dir="ltr">{a["num"]}</span>'


def tile(a):
    return (f'<li><a class="tile" href="#{a["id"]}">{use(a["id"], 64)}<span class="pl"></span>'
            f'<span class="lb"><b>{E(a["short"])}</b>{number(a, "n")}</span></a></li>')


def answer(a):
    big = number(a, "big")
    call = ""
    if a["num"]:
        big = f'<a class="nl" href="tel:{a["num"]}" aria-label="اتصل على {a["num"]}">{big}</a>'
        call = f'<a class="go" href="tel:{a["num"]}">اتصل</a>'
    elif a.get("act"):
        call = f'<a class="go" href="{a["act"][0]}">{E(a["act"][1])}</a>'
    links = [f'<a href="{E(a["site"][1])}" target="_blank" rel="noopener">{E(a["site"][0])}</a>'] if a["site"] else []
    links += [f'<a href="{h}">{E(t)}</a>' for h, t in a["more"]]
    link = quote(f'{a["title"]}: {SITE}/{FINDER}.html#{a["id"]}', safe="")  # without JS; the script sends the whole answer
    return f'''<article class="ans" id="{a["id"]}">
<div class="hd">{use(a["id"], 84)}<div class="ti"><h3 tabindex="-1">{E(a["title"])}</h3><p>{E(a["names"])}</p></div><a class="bk" href="#shelf">كل المشاكل</a></div><span class="pl"></span>
<div class="bd"><div class="tg"><span class="wh">{E(a["who"])}</span>{big}<p class="wn"><b>متى؟</b> {E(a["when"])}</p>{f'<p class="hr">{E(a["hrs"])}</p>' if a.get("hrs") and a["num"] else ""}{call}<div class="sh2"><button type="button" class="cp">انسخ الجواب</button><a class="wa" href="https://wa.me/?text={link}" target="_blank" rel="noopener nofollow">أرسله واتساب</a></div></div>
<div class="wd"><ol class="st">{"".join(f"<li>{s}</li>" for s in a["steps"])}</ol>
<p class="kt">جهّز معك</p><ul class="kit">{"".join(f"<li>{E(k)}</li>" for k in a["kit"])}</ul>{f'<p class="nt">{a["note"]}</p>' if a.get("note") else ""}
<p class="lk">{"".join(links)}</p></div></div>
</article>'''


def table():
    order = [i for _, ids in RACKS for i in ids]
    order.insert(order.index("store") + 1, "foreign-store")
    row = lambda a: (f'<tr><th scope="row"><a href="#{a["id"]}">{E(a["title"])}</a><span>{E(a["who"])}</span></th><td class="nu">'
                     + (f'<a href="tel:{a["num"]}" dir="ltr">{a["num"]}</a>' if a["num"] else E(a["numtxt"])) + f'</td><td>{E(a["when"])}</td></tr>')
    return ('<div class="tw"><table class="ex nums"><thead><tr><th scope="col">المشكلة والجهة</th><th scope="col">الرقم</th>'
            '<th scope="col">متى تتصل</th></tr></thead><tbody>' + "".join(row(BY[i]) for i in order + ["bainah"]) + "</tbody></table></div>")


def fold(s):
    """One spelling per word (أ إ آ -> ا, ة -> ه, ى -> ي ...). The page's script folds the typed words the same way."""
    s = re.sub("[\u064b-\u0652\u0640]", "", s.lower())
    s = re.sub("[أإآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    return re.sub("[^\u0621-\u064aa-z0-9&]+", " ", s).strip()


def stem(w):
    return re.sub("^(?:وال|بال|كال|فال|لل|ال)(?=..)", "", w) if len(w) > 3 else w


STOP = ("وين فين اين اشتكي اشكي اشتك شكوي شكاوي شكوه اشتكيت ارفع اقدم تقديم رفع علي عن من في الي مع رقم ارقام بلاغ ابلغ بلغ ابي ابغي ابغا "
        "اقدر كيف طريقه شركه شركات تطبيق تطبيقات ما مو لا لو اذا عندي صار صارت هل كم وش ايش ليش انا هم هو السعوديه بالسعوديه مشكله مشكلتي جهه هيئه وزاره عامه حق حقي")


def search_index():
    """{id: [company names, title words, everyday words]}, folded, so the browser only folds what is typed."""
    words = lambda s: list(dict.fromkeys(stem(w) for w in fold(s).split()))
    stop = set(words(STOP))
    out = {}
    for a in ANSWERS:
        names = [("=" if b.startswith("=") else "") + "".join(stem(w) for w in fold(b).split()) for b in a["br"].split("|") if b]
        title = [w for w in words(a["short"] + " " + a["title"]) if w not in stop and len(w) > 1]
        rest = [w for w in words(a["kw"]) if w not in stop and w not in title and len(w) > 1]
        out[a["id"]] = [" ".join(dict.fromkeys(names)), " ".join(title), " ".join(rest)]
    return out, " ".join(sorted(stop))


CSS_FINDER = CSS_BASE + """
html{scroll-behavior:auto}
.fd,.wide{--w:min(1040px,100vw - 32px);width:var(--w);margin-inline:calc(50% - var(--w)/2)}.fd{--sh:#A9C486;--ed:#86A561;--tg:#FFE58F;margin-top:18px}
.sq{display:grid;gap:8px;max-width:620px}
.sq label{font-weight:800;font-size:20px;line-height:1.5}
.sq .in{position:relative;display:block}
.sq input{width:100%;height:60px;font:inherit;font-size:18px;padding:4px 54px 0;border:2px solid var(--accent);border-radius:16px;background:#fff;color:var(--ink);-webkit-appearance:none;appearance:none}
.sq input::placeholder{color:#5D7363;opacity:1}
.sq input:focus-visible{outline:3px solid var(--gold);outline-offset:2px}
.sq input::-webkit-search-cancel-button{display:none}
.sq .mg{position:absolute;inset-inline-start:16px;top:18px;width:24px;height:24px;fill:none;stroke:var(--accent);stroke-width:2.6;stroke-linecap:round;pointer-events:none}
.sq button{all:unset;box-sizing:border-box;position:absolute;inset-inline-end:6px;top:6px;width:48px;height:48px;display:none;place-items:center;font-size:28px;line-height:1;cursor:pointer;border-radius:12px;color:var(--accent-d)}
.q .sq button{display:grid}.sq button:focus-visible{outline:3px solid var(--gold)}
.pl{display:block;height:20px;background:linear-gradient(var(--sh) 15px,var(--ed) 15px)}
.ic{display:block;overflow:visible}
.rk{display:grid;gap:18px;margin-top:20px;scroll-margin-top:80px}
.rack{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:12px 0 14px;min-width:0}
.rack h3{font-size:18px;font-weight:800;line-height:1.5;padding:0 16px}
.tl{list-style:none;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));padding:0;margin:10px 0 0}
.tl li{margin:0;display:grid;min-width:0}
.tile{display:grid;grid-template-rows:auto auto 1fr;justify-items:center;text-decoration:none;color:var(--ink);min-width:0}
.tile .ic{margin-bottom:-3px;transition:transform .2s cubic-bezier(.2,.8,.3,1)}
.tile .pl{justify-self:stretch}
.lb{justify-self:stretch;margin:0 5px;background:var(--tg);border-radius:0 0 12px 12px;padding:7px 5px 8px;text-align:center;display:grid;align-content:space-between;gap:2px;box-shadow:0 8px 14px -8px rgb(32 54 42/.35)}
.lb b{font-size:15px;font-weight:700;line-height:1.45;text-wrap:balance}
.n{font-size:25px;font-weight:800;line-height:1.35;color:var(--accent-d)}
.n.lg{font-size:18px;line-height:34px}.n.tx{font-size:18px;line-height:34px}
.tile:hover .ic{transform:translateY(-6px)}.tile:hover .lb{background:#FFDD6B}
.tile:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:12px}
.rack.bn{display:grid;grid-template-rows:auto 1fr}.rack.bn .tl{grid-template-columns:1fr}
.rack.bn .lb{margin:0 16px;padding:9px 12px 10px;grid-template-columns:1fr auto;align-items:center;text-align:right;gap:12px;align-self:start}
.rack.bn .lb b{font-size:16px;font-weight:500;text-wrap:wrap}.rack.bn .n{font-size:40px;line-height:1.2}
.res{display:none;margin-top:18px}.q .res{display:block}
.res p{font-weight:700;margin:0}
.res .tl{--c:3;grid-template-columns:repeat(var(--c),minmax(0,1fr));background:var(--card);border:1px solid var(--line);border-radius:18px;padding:16px 0;row-gap:18px;max-width:620px}
.res .tl:empty{display:none}.fl{padding-top:61px}
.ans{display:none;scroll-margin-top:80px;margin-top:20px;background:var(--card);border:1px solid var(--line);border-radius:18px}
.ans:target,.ans.on{display:block}
.fd:has(.ans:target) .rk,.q .rk,.q .ans:not(.on){display:none}
.hd{display:flex;align-items:flex-end;gap:16px;padding:18px 20px 0}
.hd .ic{flex:none;margin-bottom:-4px}
.ti{min-width:0;flex:1;padding-bottom:12px}
.ti h3{font-size:clamp(22px,3.4vw,29px);font-weight:800;line-height:1.4;text-wrap:balance}.ti h3:focus{outline:0}
.ti p{margin:0;color:var(--muted);font-size:16px;line-height:1.6}
.bk{align-self:flex-start;display:inline-flex;align-items:center;gap:8px;min-height:48px;padding:0 16px;border-radius:12px;border:1px solid var(--line);background:#fff;font-weight:700;font-size:15px;text-decoration:none;white-space:nowrap}
.bk::before{content:"";width:9px;height:9px;border:solid;border-width:2.5px 2.5px 0 0;transform:rotate(45deg)}
.bk:hover{border-color:var(--accent)}
.bd{display:grid;gap:0 32px;padding:0 20px 20px}
.tg{background:var(--tg);border-radius:0 0 20px 20px;padding:18px 18px 16px;display:grid;justify-items:center;text-align:center;align-self:start;transform-origin:50% 0;box-shadow:0 14px 22px -14px rgb(32 54 42/.4)}
.wh{font-weight:700;font-size:18px;line-height:1.5}
.nl{text-decoration:none;border-radius:10px}.big{display:block;font-size:64px;font-weight:800;line-height:1.2;color:var(--accent-d)}
.big.lg{font-size:40px;line-height:1.6}.big.tx{font-size:34px;line-height:1.7}
.wn{margin:4px 0 0;font-size:16.5px;line-height:1.65;text-wrap:balance}.hr{margin:2px 0 0;font-size:15px;line-height:1.6;color:#4A4A22}
.go{justify-self:stretch;display:flex;align-items:center;justify-content:center;min-height:54px;margin-top:12px;border-radius:14px;background:var(--accent-d);color:#fff;font-weight:800;font-size:18px;text-decoration:none}
.go:hover{background:var(--accent)}
.sh2{justify-self:stretch;display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}
.sh2>*{font:inherit;font-weight:700;font-size:15.5px;min-height:48px;padding:0 6px;display:flex;align-items:center;justify-content:center;border:2px solid var(--accent-d);border-radius:14px;background:none;color:var(--accent-d);text-decoration:none;cursor:pointer}
.sh2>*:hover{background:#FFF3C6}
.go:focus-visible,.sh2>*:focus-visible,.bk:focus-visible,.nl:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.wd{min-width:0;padding-top:6px}
.kt{font-weight:800;margin-top:4px}
.kit{list-style:none;padding:0;margin:6px 0 0;display:flex;flex-wrap:wrap;gap:8px}
.kit li{margin:0;padding:3px 12px 3px 14px;border-radius:10px;background:#E6EFCF;font-size:16px;line-height:1.8}
.nt{margin-top:16px;font-size:16px;line-height:1.8}
.lk{margin-top:12px;display:flex;flex-wrap:wrap;gap:0 22px}
.lk a{display:inline-flex;align-items:center;min-height:48px;font-weight:700;font-size:16px}
.nums .nu{white-space:nowrap;font-weight:800;font-size:19px}.nums .nu a{display:inline-block;padding:6px 0;text-decoration:none}
.nums th span{display:block;font-weight:400;font-size:15px;color:var(--muted)}.nums tbody th a{display:inline-block;padding:3px 0}
@media(min-width:840px){.rk{grid-template-columns:1fr 1fr;gap:22px}.bd{grid-template-columns:330px 1fr}.wd{padding-top:14px}.hd{padding-inline:26px}.bd{padding-inline:26px}}
@media(max-width:560px){.tile .ic{width:56px;height:56px}.fl{padding-top:53px}.lb{margin:0 3px}.lb b{font-size:14px}.n{font-size:22px}.n.lg{font-size:16px}.n.tx{font-size:16.5px}
.hd{flex-wrap:wrap;gap:0 12px;padding:14px 16px 0}.bk{order:-1;flex:none}.hd .ic{order:-1;width:72px;height:72px;margin-inline-end:auto;align-self:flex-end}
.ti{flex:1 0 100%;order:-2;padding-bottom:6px}.bk{align-self:center}.bd{padding:0 16px 18px}table.ex{font-size:15px}table.ex th,table.ex td{padding:8px}.nums .nu{font-size:17px}}
@media(hover:hover) and (pointer:fine){.go[href^="tel"]{display:none}}
@media(prefers-reduced-motion:no-preference){.ans:target .tg,.ans.on .tg{animation:hang .55s cubic-bezier(.3,1.5,.5,1)}@keyframes hang{from{transform:rotate(-3deg) translateY(-10px)}}}
@media(prefers-reduced-motion:reduce){.tile .ic{transition:none}}
"""

JS_FINDER = r"""
(function(){var d=document,g=function(i){return d.getElementById(i)},fd=g('fd'),q=g('q'),x=g('qx'),msg=g('qm'),ul=g('ql'),say=g('say'),D=__INDEX__,S=' __STOP__ ',from='',tm;
if(!fd)return;
for(var i in D)D[i]=D[i].map(function(s){return s?s.split(' '):[]});
function words(s){return s.toLowerCase().replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي').replace(/[^\u0621-\u064Aa-z0-9&]+/g,' ').trim().split(' ').map(function(w){return w.length>3?w.replace(/^(?:وال|بال|كال|فال|لل|ال)(?=..)/,''):w}).filter(Boolean)}
function near(a,b){var m=a.length,n=b.length,k=Math.min(m,n)>7?2:1,p=[],i,j,o,c;if(Math.min(m,n)<4||Math.abs(m-n)>k)return false;for(j=0;j<=n;j++)p[j]=j;for(i=1;i<=m;i++){o=p[0];p[0]=i;for(j=1;j<=n;j++){c=p[j];p[j]=Math.min(c+1,p[j-1]+1,o+(a[i-1]===b[j-1]?0:1));o=c}}return p[n]<=k}
function fit(w,list,plus){var b=0;list.forEach(function(t){var c=t===w?10+plus:w.length>2&&t.indexOf(w)===0?6+plus:w.length>3&&near(w,t)?4:0;if(c>b)b=c});return b}
function find(s){var all=words(s),core=all.filter(function(w){return S.indexOf(' '+w+' ')<0}),sa=all.join(''),sc=core.join(''),r=[];
for(var id in D){var e=D[id],b=0,c=0;e[0].forEach(function(p){var only=p.charAt(0)==='=',v=only?p.slice(1):p,k=0;if(sa===v||sc===v)k=40;else if(!only){if(v.length>4&&sa.indexOf(v)>=0)k=30;else if(all.indexOf(v)>=0)k=22;else if(sc.length>2&&v.indexOf(sc)===0)k=20;else if(v.length>4&&core.some(function(w){return w.length>4&&near(w,v)}))k=18}if(k>b)b=k});
core.forEach(function(w){c+=Math.max(fit(w,e[1],3),fit(w,e[2],0))});if(b+c>3)r.push([id,b+c])}
r.sort(function(a,b){return b[1]-a[1]});return r.filter(function(a){return a[1]>=r[0][1]*.6}).slice(0,6).map(function(a){return a[0]})}
function tile(id){var a=fd.querySelector('.rk .tile[href="#'+id+'"]')||g('more').content.querySelector('[href="#'+id+'"]');return a.parentNode.cloneNode(true)}
function put(r){var c=r.length===4?2:Math.min(3,r.length),i=r.length,f;ul.style.setProperty('--c',c);r.forEach(function(id){ul.appendChild(tile(id))});for(;i%c;i++){f=d.createElement('li');f.className='fl';f.setAttribute('aria-hidden','true');f.innerHTML='<span class="pl"></span>';ul.appendChild(f)}}
function off(){[].forEach.call(fd.querySelectorAll('.ans.on'),function(a){a.classList.remove('on')});ul.textContent='';msg.textContent=''}
function run(){var s=q.value.trim(),r,a;off();fd.classList.toggle('q',!!s);if(!s)return[];
r=words(s).join('').length>1?find(s):[];
if(r.length===1){a=g(r[0]);a.classList.add('on');msg.textContent='هذي جهتك:'}
else if(r.length){msg.textContent=r.length===2?'طلع لك خيارين. اختر الأقرب:':'طلع لك '+r.length+' خيارات. اختر الأقرب:';put(r)}
else if(s.length>1){msg.textContent='ما لقيناها بهالاسم. متجر أو محل؟ اختره من تحت. وغير كذا بيّنة تستقبل بلاغك مهما كانت الجهة.';put(['store','shop','bainah'])}
return r}
function clear(){q.value='';run()}
function open(){var id=location.hash.slice(1),a=D[id]&&g(id),t;if(a){clear();a.querySelector('h3').focus({preventScroll:true});a.scrollIntoView();from=id}else if(id==='shelf'||!id){t=from&&fd.querySelector('.rk .tile[href="#'+from+'"]');if(t){t.focus({preventScroll:true});if(id)t.scrollIntoView({block:'center'})}from=''}}
q.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(run,90)});
q.form.addEventListener('submit',function(e){e.preventDefault();clearTimeout(tm);var r=run();if(r[0]){q.blur();if(location.hash==='#'+r[0])open();else location.hash=r[0]}});
x.addEventListener('click',function(){clear();q.focus()});
function full(c){var o=function(k){return c.querySelector(k)},n=o('.nl');return o('h3').textContent+': '+o('.wh').textContent+(n?' '+n.getAttribute('href').slice(4):'')+'\n'+[].map.call(c.querySelectorAll('.st li'),function(l,i){return i+1+'. '+l.textContent}).join('\n')+'\nhttps://wafferna.com'+location.pathname.replace(/^.*\//,'/')+'#'+c.id}
fd.addEventListener('click',function(e){var w=e.target.closest('.wa'),b=e.target.closest('.cp'),t;if(w)w.href='https://wa.me/?text='+encodeURIComponent(full(w.closest('.ans')));if(!b)return;t=full(b.closest('.ans'));function ok(){b.textContent='تم النسخ ✓';say.textContent='تم نسخ الجواب';setTimeout(function(){b.textContent='انسخ الجواب';say.textContent=''},2200)}
function old(){var a=d.createElement('textarea');a.value=t;a.style.cssText='position:fixed;top:0;opacity:0';d.body.appendChild(a);a.select();try{d.execCommand('copy');ok()}catch(z){}a.remove()}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,old);else old()});
addEventListener('hashchange',open);if(D[location.hash.slice(1)])open()})()
"""


def finder_page():
    hub = ("tools", "أدوات التسوق الذكي")
    name = "وين أشتكي؟"
    alt = "غلاف: دباب توصيل واقف على رف، وتحته بطاقات صفراء فيها رقم الجهة بدل السعر: التوصيل 19929، الطيران 1929، المويّة 19913، المتجر 1900"
    title = "وين أشتكي؟ أرقام الشكاوى في السعودية لكل مشكلة | Wafferna"
    desc = ("اختر مشكلتك ويطلع لك رقم الجهة الصح ووش تسوي قبل ما تتصل: تطبيق توصيل، شحنة، متجر، بنك، جوال، كهرباء، مويّة، "
            "طيران. كل رقم مأخوذ من موقع جهته.")
    call = lambda i: f'<a href="tel:{BY[i]["num"]}" dir="ltr">{BY[i]["num"]}</a>'
    faq = [
        ("وش رقم حماية المستهلك في السعودية؟",
         f"بلاغات المتاجر والمحلات عند وزارة التجارة على {call('store')} أو تطبيق «بلاغ تجاري». وبيّنة على {call('bainah')} تستقبل بلاغ المستهلك مهما كانت الجهة، وترفعه لها وتتابعه."),
        ("رقم 935 حق مين؟",
         "رقم بيّنة، مركز الاتصال الموحد لبلاغات المستهلك. اتصل عليه إذا ما عرفت الجهة، أو راسلهم على 935@bainah.sa."),
        ("وين أشتكي على هنقرستيشن أو كيتا؟",
         f"داخل التطبيق أول. اللائحة تلزمه يعالج شكواك خلال 3 أيام عمل. بعدها هيئة النقل على {call('delivery')}، مو وزارة التجارة."),
        ("وين أشتكي على متجر إلكتروني ما أرسل طلبي؟",
         f"راسل المتجر كتابة أول، وبعدها ارفع بلاغ من تطبيق «بلاغ تجاري» أو اتصل على {call('store')}. الخطوات والنص الجاهز في <a href=\"{REPORT}.html\">طريقة رفع بلاغ تجاري</a>."),
        ("وين أشتكي على تابي أو تمارا؟",
         f"عند الشركة نفسها أول، وخذ رقم الشكوى. ما انحلت؟ البنك المركزي على {call('bank')}، لأنه هو اللي يشرف على شركات الدفع الآجل."),
        ("وين أشتكي إذا تأخر الراتب؟",
         f"وزارة الموارد البشرية على {call('work')}، من الأحد إلى الخميس، من 8 الصبح إلى 5 العصر."),
        ("لازم أشتكي عند الشركة قبل الجهة؟",
         "في الاتصالات والطيران والتأمين والكهرباء والمويّة والبنوك وتطبيقات التوصيل، نعم. اشتك عندها وخذ رقم الشكوى، لأن الجهة تبدأ معك منه."),
    ]
    app = {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "url": f"{SITE}/{FINDER}.html", "inLanguage": "ar",
           "description": desc, "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "isAccessibleForFree": True,
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "SAR"}, "publisher": ORG_REF}
    racks = "".join(f'<section class="rack"><h3>{E(n)}</h3><ul class="tl">{"".join(tile(BY[i]) for i in ids)}</ul></section>' for n, ids in RACKS)
    racks += ('<section class="rack bn"><h3>ما تعرف الجهة؟</h3><ul class="tl"><li><a class="tile" href="#bainah">' + use("bainah", 64)
              + '<span class="pl"></span><span class="lb"><b>كلّم بيّنة، وهي توصّل بلاغك للجهة وتتابعه</b><span class="n" dir="ltr">935</span></span></a></li></ul></section>')
    main = f'''<main class="wrap article">
  <div class="wide">
{top(name, "أداة", "وين أشتكي؟ اختر مشكلتك ويطلع لك رقم الجهة الصح", hub, "راجعنا كل رقم")}
  <p class="lead">لكل مشكلة جهة ورقم. اكتب اسم الشركة أو اختر من الرفوف، ويطلع لك وش تسوي أول ومتى تتصل.</p>
  </div>

  <div class="fd" id="fd">
  {sprite()}
  <h2 class="sr">دوّر على جهة شكواك</h2>
  <form class="sq" role="search"><label for="q">وش مشكلتك، أو وش اسم الشركة؟</label><span class="in"><svg class="mg" viewBox="0 0 24 24" aria-hidden="true"><circle cx="10.5" cy="10.5" r="7"/><path d="m16 16 5 5"/></svg><input id="q" type="search" enterkeyhint="search" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="هنقرستيشن، تابي، فاتورة المويّة"><button type="button" id="qx" aria-label="امسح البحث">×</button></span></form>
  <noscript><style>.sq{{display:none}}</style></noscript>
  <div class="res"><p id="qm" role="status"></p><ul class="tl" id="ql"></ul></div>
  <p class="sr" id="say" role="status"></p>
  <template id="more">{tile(BY["foreign-store"])}{tile(BY["bainah"])}</template>
  <div class="rk" id="shelf">{racks}</div>
{LF.join(answer(a) for a in ANSWERS)}
  </div>

  <section class="tldr" aria-labelledby="order"><h2 id="order">الترتيب الصح لأي شكوى</h2><ol>
    <li><b>الشركة أول.</b> اشتك عندها وخذ رقم الشكوى. الاتصالات والطيران والتأمين والمويّة ما تستقبلك جهتها إلا بعده.</li>
    <li><b>انتظر المدة.</b> 3 أيام عمل لتطبيقات التوصيل، و5 أيام للاتصالات والتأمين، و7 للشحن والطيران، و10 أيام عمل للمويّة.</li>
    <li><b>اتصل على الجهة.</b> جهّز رقم الشكوى والفاتورة والصور قبل ما تدق.</li>
  </ol></section>

  {cover(FINDER, alt, False)}

  <h2 id="numbers">كل أرقام الشكاوى في جدول واحد</h2>
  <p>اضغط اسم المشكلة وتفتح لك خطواتها، أو اضغط الرقم وتتصل على طول.</p>
  {table()}

  <h2 id="mistakes">أغلاط تأخر شكواك</h2>
  <ul>
    <li><b>تتصل على 1900 وشكواك على تطبيق توصيل.</b> تطبيقات التوصيل وشركات الشحن جهتها هيئة النقل 19929.</li>
    <li><b>تحسب المويّة والكهرباء جهة وحدة.</b> المويّة 19913، والكهرباء 19944.</li>
    <li><b>تختار «شكاوى» في موقع هيئة النقل.</b> هذي على موظفي الهيئة نفسها. شكواك على التطبيق أو شركة الشحن مكانها «بلاغات».</li>
    <li><b>تدوّر في قوقل على موقع للبلاغات.</b> وزارة التجارة تقول ما فيه مواقع مختصة بها. تطبيق «بلاغ تجاري» أو 1900 بس، و<a href="video-fake-complaint-site.html">الموقع اللي يطلب بطاقتك نصب</a>.</li>
  </ul>

  <h2 id="deadlines">مهل لا تفوتك</h2>
  <div class="tw"><table class="ex"><thead><tr><th scope="col">الشكوى</th><th scope="col">آخر موعد</th></tr></thead><tbody>
    <tr><th scope="row">طيران</th><td>60 يوم من يوم المشكلة</td></tr>
    <tr><th scope="row">جوال وإنترنت</th><td>60 يوم عشان تشتكي عند شركتك، وبعدها 180 يوم من إغلاق الشكوى عشان تصعّدها</td></tr>
    <tr><th scope="row">مويّة وصرف</th><td>30 يوم من إغلاق الشكوى عند الشركة</td></tr>
    <tr><th scope="row">متجر من برا</th><td>قبل ما تخلص مدة النزاع أو الإرجاع المكتوبة في التطبيق</td></tr>
  </tbody></table></div>

  <h2 id="faq">أسئلة شائعة</h2>
  {faq_html(faq)}

  <h2 id="sources">المصادر</h2>
  {sources([
      ("هيئة النقل: قنوات التواصل والبلاغات", "https://tga.gov.sa/ar/beneficiary-care-center/contact-us"),
      ("هيئة النقل: لائحة توصيل الطلبات (معالجة الشكوى خلال 3 أيام عمل)", "https://tga.gov.sa/ar/regulations/regulation/4803"),
      ("وكالة الأنباء السعودية: بلاغات تطبيقات التوصيل", "https://spa.gov.sa/N2075973"),
      ("وكالة الأنباء السعودية: شكاوى شركات الشحن بعد 7 أيام", "https://www.spa.gov.sa/N2254251"),
      ("وزارة التجارة: خدمة بلاغ تجاري", "https://mc.gov.sa/ar/eservices/Pages/ServiceDetails.aspx?sID=55"),
      ("وزارة التجارة: بيّنة 935", "https://mc.gov.sa/ar/mediacenter/Pages/bainah.aspx"),
      ("البنك المركزي السعودي: تواصل معنا", "https://www.sama.gov.sa/ar-sa/PortalServices/pages/contactus.aspx"),
      ("أرقام: قواعد البنك المركزي لشركات الدفع الآجل", "https://www.argaam.com/ar/article/articledetail/id/1692088"),
      ("هيئة التأمين: تواصل معنا", "https://www.ia.gov.sa/ar/contact"),
      ("عاجل: الشكوى لهيئة التأمين بعد 5 أيام من شكواك عند الشركة", "https://ajel.sa/local/cfj1i3jo4r"),
      ("هيئة الاتصالات: تصعيد شكاوى الاتصالات (بالإنجليزية)", "https://www.cst.gov.sa/en/services/Telecom-Complaints-Escalation"),
      ("هيئة الاتصالات: الإبلاغ عن الرسائل المزعجة 330330 (بالإنجليزية)", "https://www.cst.gov.sa/en/services/Spam-Reports"),
      ("الهيئة السعودية لتنظيم الكهرباء", "https://www.sera.gov.sa/ar"),
      ("الهيئة السعودية للمياه: الأسئلة الشائعة", "https://www.swa.gov.sa/ar/faq"),
      ("هيئة الطيران المدني: الأسئلة الشائعة", "https://gaca.gov.sa/helping-and-support/FAQs"),
      ("وزارة السياحة: دليل الشكاوى", "https://mt.gov.sa/ar/complaints-guide"),
      ("وزارة الصحة: خدمة 937", "https://www.moh.gov.sa/937/Pages/default.aspx"),
      ("وزارة الموارد البشرية: تواصل معنا", "https://www.hrsd.gov.sa/ar/contact-us"),
      ("مساند: تواصل معنا", "https://musaned.gov.sa/ar/contact-us"),
      ("هيئة الزكاة والضريبة والجمارك: خدمة البلاغ", "https://zatca.gov.sa/ar/eServices/Pages/SubmitaReport.aspx"),
      ("هيئة الغذاء والدواء: تواصل معنا", "https://www.sfda.gov.sa/ar/Contact-us"),
      ("وزارة البلديات والإسكان", "https://momah.gov.sa/"),
      ("الهيئة العامة للعقار", "https://rega.gov.sa/"),
      ("سبق: وش تسوي لو تعرضت لاحتيال مالي، من منصة أبشر", "https://sabq.org/article/4BHUiLu"),
  ])}

  <div class="box note">وفّرنا موقع مستقل، ما يتبع أي جهة حكومية وما يستقبل الشكاوى. راجعنا الأرقام يوم {REVIEWED_AR}، ولو لقيت رقم تغيّر راسلنا على <a href="mailto:info@wafferna.com">info@wafferna.com</a>.</div>

  <h2>اقرأ أيضاً</h2>
  {cards([
      (REPORT + ".html", "دليل", "طريقة رفع بلاغ تجاري", "الخطوات بأسماء الأزرار، ونص جاهز تنسخه."),
      ("consumer-rights-saudi.html", "دليل", "حقوق المستهلك في السعودية", "الرسوم الممنوعة والضمان والاسترجاع."),
      ("store-trust-check.html", "أداة", "فحص المتجر قبل ما تدفع", "12 سؤال تعرف منها إذا المتجر موثوق."),
      ("scam-protection.html", "دليل", "الحماية من الاحتيال", "كيف تعرف الرسالة والرابط المزيف."),
  ])}
{telegram()}
</main>'''
    index, stop = search_index()
    js = JS_FINDER.replace("__INDEX__", json.dumps(index, ensure_ascii=False, separators=(",", ":"))).replace("__STOP__", stop)
    return page(FINDER, title, "وين أشتكي؟ رقم الجهة الصح لكل مشكلة", desc, alt, hub, CSS_FINDER, [app, faq_ld(faq)], main, js)


# ------------------------------------------------------------------------------------------- the report guide
# what went wrong: (choice, sentence in the report, what the buyer asks for, right in one line, page that explains it[, place word])
PROBLEMS = {
    "s": [
        ("ما وصلني الطلب", "دفعت المبلغ وما وصلني الطلب، وموعد التسليم فات.", "إلغاء الطلب واسترداد المبلغ كامل",
         "تأخر أكثر من 15 يوم وما اتفقتوا على موعد ثاني؟ من حقك تلغي الطلب وتسترد فلوسك.", "video-late-order-refund.html"),
        ("رفض يرجّع المنتج أو المبلغ", "طلبت إرجاع المنتج واسترداد المبلغ، والمتجر رفض.", "قبول الإرجاع واسترداد المبلغ",
         "لك 7 أيام من يوم الاستلام ترجّع فيها المنتج إذا ما استخدمته، وتكلفة الإرجاع عليك. وفيه منتجات مستثناة.", "video-return-7-days.html"),
        ("المنتج معيب أو تالف", "المنتج وصلني معيب.", "استبدال المنتج أو استرداد المبلغ",
         "صوّر العيب والكرتون، وخل المنتج بعبوته لين تنحل المشكلة.", "video-damaged-product-return.html"),
        ("المنتج غير اللي طلبته أو ناقص", "المنتج اللي وصلني يختلف عن وصفه في صفحة المتجر.", "إرسال المنتج الصحيح أو استرداد المبلغ", "", ""),
        ("رفض يلغي الطلب", "طلبت إلغاء الطلب قبل التسليم، والمتجر رفض.", "إلغاء الطلب واسترداد المبلغ", "", ""),
        ("إعلان أو خصم غير صحيح", "السعر أو الخصم في إعلان المتجر يختلف عن اللي انحسب علي.", "تطبيق السعر المعلن ورد الفرق", "", ""),
        ("ما أعطاني فاتورة", "طلبت فاتورة والمتجر ما أصدرها.", "إصدار فاتورة نظامية", "", ""),
    ],
    "m": [
        ("سعر الكاشير أعلى من الرف", "السعر المكتوب على الرف أقل من السعر اللي انحسب علي عند الكاشير.", "رد فرق السعر",
         "السعر على الرف لازم يكون شامل الضريبة ومطابق للفاتورة.", "video-shelf-price-vs-cashier.html"),
        ("زاد السعر لأني دفعت بالبطاقة", "المحل زاد السعر لأني دفعت بالبطاقة.", "رد المبلغ الزايد",
         "البنك المركزي يمنع أي رسوم زايدة على الدفع بالبطاقة الائتمانية.", "video-card-payment-fee.html"),
        ("رفض يرجّع منتج معيب", "المنتج طلع معيب، والمحل رفض يرجّعه.", "إصلاح المنتج أو استبداله أو استرداد المبلغ",
         "المعيب يلزم المحل يرجّعه، ولوحة «لا ترد ولا تستبدل» ممنوعة.", "video-no-return-sign.html"),
        ("رفض ينفذ الضمان", "الجهاز تحت الضمان، والوكيل رفض يصلحه.", "إصلاح الجهاز حسب الضمان", 
         "جهازك الكهربائي تصلّح أكثر من مرتين لنفس العيب؟ من حقك تستبدله أو تسترد قيمته، حسب أسئلة وزارة التجارة.", ""),
        ("وكالة سيارات: ضمان أو تأخير", "السيارة تحت الضمان، والوكالة ما أصلحت العيب.", "إصلاح السيارة حسب الضمان",
         "سيارتك عليها استدعاء؟ الإصلاح مجاني وما يتعدى يوم عمل من موعدك. وما فيه قطع غيار والسيارة واقفة؟ لك سيارة بديلة أو تعويض، حسب أسئلة وزارة التجارة.", "replacement-car-agency-saudi.html", "وكالة"),
        ("رسوم خدمة في مطعم", "المطعم أضاف رسوم خدمة على الفاتورة.", "رد رسوم الخدمة",
         "رسوم الخدمة في المطاعم ممنوعة.", "restaurant-service-fee-saudi.html", "مطعم"),
        ("ما فيه دفع بالشبكة", "المحل ما يوفر الدفع الإلكتروني.", "توفير الدفع الإلكتروني", "", ""),
        ("ما أعطاني فاتورة", "طلبت فاتورة والمحل ما أصدرها.", "إصدار فاتورة نظامية", "", ""),
    ],
}

CSS_REPORT = CSS_BASE + """
.bt{display:inline-block;background:#fff;border:1.5px solid var(--accent);border-radius:9px;padding:0 10px;font-weight:700;color:var(--accent-d);line-height:1.75;white-space:nowrap}
.bf{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px;display:grid;gap:14px 16px;margin-top:12px}
.bf>*{min-width:0}
.bf label,.bf legend{display:block;font-weight:700;font-size:16.5px;margin-bottom:4px}
.bf input:not([type=radio]),.bf select,.bf textarea{width:100%;min-height:50px;font:inherit;padding:6px 12px;border:1px solid #7F9A6B;border-radius:12px;background:#fff;color:var(--ink)}
.bf select{-webkit-appearance:none;appearance:none;padding-inline-end:42px;background:#fff url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16' fill='none' stroke='%231F6B4A' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='m3 5.5 5 5 5-5'/%3E%3C/svg%3E") 14px 50%/16px no-repeat}
.bf textarea{min-height:88px;resize:vertical;line-height:1.7}
.bf :is(input,select,textarea):focus-visible{outline:3px solid var(--gold);outline-offset:1px}
.bf fieldset{border:0;display:grid;grid-template-columns:1fr 1fr;gap:10px}.bf legend{padding:0;margin-bottom:8px}
.pr{display:grid;grid-template-columns:1fr 1fr;gap:12px}.pr>div{min-width:0}
.bf .op{display:flex;align-items:center;justify-content:center;gap:10px;min-height:54px;margin:0;border:2px solid var(--line);border-radius:14px;background:#fff;cursor:pointer}
.bf .op input{width:22px;height:22px;accent-color:var(--accent-d);margin:0}
.bf .op:has(:checked){border-color:var(--accent);background:#E6EFCF}
.op2{color:var(--muted);font-weight:400;font-size:15px}
.rt{margin-top:12px;filter:drop-shadow(0 10px 14px rgb(32 54 42/.16))}
.rt>div{background:#FFE58F;padding:18px 20px 30px;-webkit-mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) 50%/18px 100%;mask:conic-gradient(from -45deg at bottom,#0000,#000 1deg 89deg,#0000 90deg) 50%/18px 100%;border-radius:14px 14px 0 0}
.rt h3{font-size:18px;font-weight:800;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
.rt h3 span{font-weight:400;font-size:15.5px}
.rt .tx{white-space:pre-wrap;overflow-wrap:anywhere;margin:10px 0 0;font-size:17.5px;line-height:1.95}
.rt .cp{font:inherit;font-weight:800;font-size:18px;width:100%;min-height:54px;margin-top:14px;border:0;border-radius:14px;background:var(--accent-d);color:#fff;cursor:pointer}
.rt .cp:hover{background:var(--accent)}.rt .cp:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
.ht{margin-top:12px;background:#DCE8C3;border-radius:14px;padding:12px 16px;font-size:16.5px;line-height:1.8}.ht:empty{display:none}
.two{display:grid;gap:14px;margin-top:12px}
.two>div{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:14px 18px 16px}.two h3{font-size:18px;font-weight:800}
@media(min-width:640px){.bf{grid-template-columns:1fr 1fr;padding:22px}.bf .w2{grid-column:1/-1}.pr{display:contents}.two{grid-template-columns:1fr 1fr}}
"""

JS_REPORT = r"""
(function(){var d=document,g=function(i){return d.getElementById(i)},f=g('bf'),P=__PROBLEMS__,M='يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر'.split(' '),own=false;
if(!f)return;
var H=['تواصلت معهم كتابة وما ردوا.','تواصلت معهم ورفضوا يحلون المشكلة.','تواصلت معهم ووعدوني بحل، وما صار شي.','','كلّمتهم وما تجاوبوا.','كلّمتهم ورفضوا يحلون المشكلة.','كلّمتهم ووعدوني بحل، وما صار شي.',''];
function v(i){return g(i).value.trim().replace(/\s+/g,' ')}
var K=/^(متجر|محل|محلات|مطعم|مطاعم|مقهى|كافيه|كوفي|وكال|شرك|مؤسس|معرض|صيدلي|سوبر|هايبر|أسواق|اسواق|سوق|مركز|بقال|تموينات|https?:|www\.)/;
function kind(){return f.elements.bk.value}
function fill(){var s=g('bp');s.textContent='';P[kind()].forEach(function(p,i){s.add(new Option(p[0],i))});g('bnl').textContent=kind()==='s'?'اسم المتجر أو رابطه':'اسم المحل وفرعه';g('bol').textContent=kind()==='s'?'رقم الطلب':'رقم الفاتورة';own=false}
function day(x){var a=x.split('-');return a.length===3?(+a[2])+' '+M[a[1]-1]+' '+a[0]:''}
function run(){var s=kind()==='s',p=P[kind()][+g('bp').value||0],n=v('bn'),i=v('bi'),o=v('bo'),t=day(v('bd')),m=v('bm').replace(/\s*(ريال|ر\.?\s?س\.?|sar|sr)$/i,''),q=p[5]||(s?'متجر':'محل'),w=H[+g('bw').value+(s?0:4)],x=v('bx'),h=g('ht'),a,r;
if(!own)g('ba').value=p[2];
r=(q==='مطعم'?'طلبت ':'اشتريت ')+(i||'[اسم السلعة]')+' من '+(K.test(n)?'':q+' ')+(n||(s?'[اسم المتجر أو رابطه]':'[الاسم والفرع]'))+' بتاريخ '+(t||'[تاريخ الشراء]')+' بمبلغ '+(m||'[المبلغ]')+' ريال، '+(s?'ورقم الطلب ':'ورقم الفاتورة ')+(o||'[الرقم]')+'.\nالمشكلة: '+p[1]+(x?' '+x.replace(/([^.؟!])$/,'$1.'):'')+(w?'\n'+w:'')+'\nأطلب: '+(v('ba')||p[2])+'.';
g('out').textContent=r;g('ln').textContent=r.length+' من 1000 حرف'+(r.length>1000?'، اختصر شوي':'');
h.textContent='';if(+g('bw').value===3)h.textContent=s?'راسلهم أول، لأن صورة المراسلة من مرفقات البلاغ. ':'كلّم مدير الفرع أول، يمكن تنحل في مكانها. ';
if(p[3]){h.appendChild(d.createTextNode(p[3]+' '));if(p[4]){a=d.createElement('a');a.href=p[4];a.textContent='اقرأ التفاصيل';h.appendChild(a)}}}
f.addEventListener('submit',function(e){e.preventDefault()});
f.addEventListener('input',function(e){if(e.target.id==='ba')own=!!v('ba');if(e.target.id==='bp')own=false;if(e.target.name==='bk')fill();run()});
g('cp').addEventListener('click',function(){var t=g('out').textContent,b=this;function ok(){b.textContent='تم النسخ ✓';g('say').textContent='تم نسخ النص';setTimeout(function(){b.textContent='انسخ النص';g('say').textContent=''},2200)}
function old(){var a=d.createElement('textarea');a.value=t;a.style.cssText='position:fixed;top:0;opacity:0';d.body.appendChild(a);a.select();try{d.execCommand('copy');ok()}catch(z){}a.remove()}
if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(t).then(ok,old);else old()});
g('bd').max=new Date(Date.now()+108e5).toISOString().slice(0,10);fill();run()})()
"""


def report_page():
    hub = ("consumer-rights-saudi", "دليل حقوق المستهلك")
    name = "طريقة رفع بلاغ تجاري"
    alt = "غلاف: ورقة وصف بلاغ ناقص منها رقم الطلب، وسهم يأشّر على الخانة الناقصة لأنها توقف البلاغ"
    title = "طريقة رفع بلاغ تجاري على متجر أو محل بالخطوات | Wafferna"
    desc = ("ارفع بلاغ تجاري خطوة بخطوة بأسماء الأزرار، ومعها نص جاهز تعبّيه وتنسخه، والأغلاط اللي توقف البلاغ. الخدمة مجانية "
            "ومدتها 7 أيام عمل.")
    bt = lambda s: f'<b class="bt">{s}</b>'
    faq = [
        ("كم ياخذ بلاغ تجاري وقت؟", "مدة الخدمة 7 أيام عمل حسب صفحة وزارة التجارة، وتتابع حالته من «متابعة البلاغات» في التطبيق."),
        ("وش رقم بلاغ تجاري؟", '<a href="tel:1900" dir="ltr">1900</a>، كل يوم من 8 الصبح إلى 12 بالليل. والبريد cs@mc.gov.sa يستقبلك طول الوقت.'),
        ("بلاغ تجاري بفلوس؟", "لا، الخدمة مجانية."),
        ("هل تطبيق «بلاغ تجاري» رسمي؟",
         'نعم، من وزارة التجارة، وتدخله بحساب نفاذ. حمّله من <a href="https://mc.gov.sa/ar/Pages/MobileApps.aspx" target="_blank" rel="noopener">صفحة تطبيقات الوزارة</a> عشان ما تغلط بتطبيق ثاني.'),
        ("كيف ألغي بلاغ تجاري؟", "من «متابعة البلاغات» افتح البلاغ، وتلقى زر «إلغاء» في صفحة «تتبع البلاغ»."),
        ("ما عندي فاتورة، أقدر أبلّغ؟", "دليل الوزارة يطلب الفاتورة أو إيصال الدفع، فالإيصال يكفي. وما عندك الثنتين؟ اتصل على 1900 واشرح لهم."),
        ("أرفع بلاغ تجاري على هنقرستيشن أو شركة شحن؟",
         f'لا، هذي جهتها هيئة النقل 19929. وباقي الجهات في أداة <a href="{FINDER}.html">وين أشتكي؟</a>'),
    ]
    main = f"""<main class="wrap article">
{top(name, "حقوقك", "طريقة رفع بلاغ تجاري على متجر أو محل، ومعها نص جاهز تنسخه", hub, "آخر تحديث")}
  {cover(REPORT, alt, True)}
  <p class="lead">«بلاغ تجاري» خدمة مجانية من وزارة التجارة، ومدتها 7 أيام عمل. ترفعه من التطبيق بحساب نفاذ، أو تتصل على <a href="tel:1900" dir="ltr">1900</a>. عبّ بيانات مشكلتك تحت ويطلع لك وصف البلاغ جاهز، وبعدها امش على الخطوات.</p>

  <h2 id="text">جهّز وصف البلاغ</h2>
  <form class="bf" id="bf" autocomplete="off">
    <fieldset class="w2"><legend>على وش تبلّغ؟</legend><label class="op"><input type="radio" name="bk" value="s" checked> متجر إلكتروني</label><label class="op"><input type="radio" name="bk" value="m"> محل</label></fieldset>
    <div class="w2"><label for="bp">وش المشكلة؟</label><select id="bp">{"".join(f'<option value="{i}">{E(p[0])}</option>' for i, p in enumerate(PROBLEMS["s"]))}</select></div>
    <div><label for="bn" id="bnl">اسم المتجر أو رابطه</label><input id="bn" type="text" maxlength="80"></div>
    <div><label for="bi">وش اشتريت؟</label><input id="bi" type="text" maxlength="80" placeholder="مثلاً: مكنسة"></div>
    <div class="pr"><div><label for="bo" id="bol">رقم الطلب</label><input id="bo" type="text" maxlength="40"></div>
    <div><label for="bm">المبلغ <span class="op2">(ريال)</span></label><input id="bm" type="text" inputmode="decimal" maxlength="12"></div></div>
    <div><label for="bd">تاريخ الشراء</label><input id="bd" type="date"></div>
    <div><label for="bw">وش صار لما كلّمتهم؟</label><select id="bw"><option value="0">ما ردوا</option><option value="1">رفضوا</option><option value="2">وعدوني وما صار شي</option><option value="3">ما كلّمتهم للحين</option></select></div>
    <div class="w2"><label for="ba">وش تطلب؟</label><input id="ba" type="text" maxlength="120" value="{E(PROBLEMS["s"][0][2])}"></div>
    <div class="w2"><label for="bx">تفاصيل زيادة <span class="op2">(لو تبي)</span></label><textarea id="bx" maxlength="500"></textarea></div>
  </form>
  <div class="rt"><div><h3>وصف البلاغ <span id="ln"></span></h3>
<p class="tx" id="out">اشتريت [اسم السلعة] من متجر [اسم المتجر أو رابطه] بتاريخ [تاريخ الشراء] بمبلغ [المبلغ] ريال، ورقم الطلب [الرقم].
المشكلة: {PROBLEMS["s"][0][1]}
تواصلت معهم كتابة وما ردوا.
أطلب: {PROBLEMS["s"][0][2]}.</p>
  <button type="button" class="cp" id="cp">انسخ النص</button></div></div>
  <p class="ht" id="ht"></p>
  <p class="sr" id="say" role="status"></p>
  <p class="note">النص يبقى في جهازك، ما نحفظه ولا نرسله. ولا تكتب فيه رقم بطاقتك أو حسابك.</p>

  <h2 id="steps">خطوات رفع البلاغ من التطبيق</h2>
  <ol class="st">
    <li>حمّل تطبيق «بلاغ تجاري»: <a href="https://apps.apple.com/sa/app/%D8%A8%D9%84%D8%A7%D8%BA-%D8%AA%D8%AC%D8%A7%D8%B1%D9%8A/id6444128110" target="_blank" rel="noopener">للآيفون</a> أو <a href="https://play.google.com/store/apps/details?id=sa.gov.mc.balaghtejari" target="_blank" rel="noopener">للأندرويد</a>.</li>
    <li>ادخل عبر نفاذ: اكتب رقم هويتك أو إقامتك واضغط {bt("استمرار")}، ثم افتح تطبيق نفاذ واختر نفس الرقم الظاهر لك.</li>
    <li>اضغط {bt("بلاغ جديد")}، وتطلع لك نافذة المساعد الذكي. اضغط {bt("بدء الخدمة")}.</li>
    <li>اختر على وش تبلّغ: <b>متجر إلكتروني</b> أو <b>محل تجاري</b>.</li>
    <li>الصق النص في خانة <b>وصف البلاغ</b>، وحدها 1000 حرف، واضغط {bt("متابعة")}.</li>
    <li>يقترح لك التطبيق تصنيف، والأقرب عليه علامة «الأكثر توافقاً». اختره واضغط {bt("متابعة")}.</li>
    <li>في <b>بيانات المنشأة</b> ابحث بالاسم أو السجل التجاري، و<b>اضغط أيقونة البحث</b> واختر المنشأة. المتجر تلقاه برابطه بعد.</li>
    <li>للمحل اضغط {bt("افتح الخريطة")}، حط العلامة على مكانه، ثم {bt("اختر الموقع")}، وبعده {bt("متابعة")}.</li>
    <li>في <b>بيانات البلاغ</b> اكتب اسم السلعة واختر تصنيفها، وارفق الفاتورة والصور.</li>
    <li>اقرأ الإقرار وعلّم على المربع، واضغط {bt("تقديم البلاغ")}.</li>
  </ol>

  <h2 id="ready">وش ترفق مع البلاغ</h2>
  <div class="two">
    <div><h3>على متجر إلكتروني</h3><ul><li>الفاتورة أو إيصال الدفع</li><li>رقم الطلب وتاريخه</li><li>رابط المتجر</li><li>صورة السلعة</li><li>صورة المراسلة مع المتجر</li></ul></div>
    <div><h3>على محل</h3><ul><li>الفاتورة أو إيصال الدفع</li><li>صورة السلعة أو بطاقة السعر</li><li>اسم المحل وموقعه على الخريطة</li><li>كرت الإصلاح لو عندك ضمان</li></ul></div>
  </div>

  <h2 id="mistakes">أغلاط توقف بلاغك</h2>
  <p>هذي من دليل الوزارة نفسه:</p>
  <ul>
    <li>كتبت اسم المنشأة وما ضغطت <b>أيقونة البحث</b>.</li>
    <li>كتبت منطقتك أو مدينتك وما اخترتها من القائمة لما طلعت.</li>
    <li>ما فتحت الخريطة وحددت مكان المحل.</li>
    <li>نقص اسم السلعة، أو سعرها، أو تاريخ الشراء، أو رقم الطلب.</li>
    <li>ما أرفقت الفاتورة أو صورة السلعة أو صورة المراسلة.</li>
    <li>ما علّمت على مربع الإقرار، أو طلعت قبل ما تضغط {bt("تقديم البلاغ")}.</li>
  </ul>

  <h2 id="track">بعد الإرسال: المتابعة والإلغاء</h2>
  <p>من {bt("متابعة البلاغات")} تلقى البلاغات النشطة والسابقة. افتح بلاغك وتطلع لك صفحة «تتبع البلاغ»: حالته الحين، وآخر إجراء عليه، وزر {bt("إلغاء")} لو انحلت مشكلتك.</p>
  <p>مرّت 7 أيام عمل وما تغيّر شي؟ اتصل على <a href="tel:1900" dir="ltr">1900</a> واسأل عن بلاغك.</p>

  <h2 id="what">وش يستقبله «بلاغ تجاري»</h2>
  <div class="two">
    <div><h3>على المتاجر الإلكترونية</h3><ul><li>تأخر التسليم، أو رفض الإلغاء</li><li>منتج مختلف أو معيب أو ناقص</li><li>رفض الاستبدال أو الاسترجاع</li><li>إعلان مضلل</li><li>ما فيه فاتورة أو وسيلة تواصل</li></ul></div>
    <div><h3>على المحلات</h3><ul><li>سعر الرف غير الكاشير، أو ما فيه سعر</li><li>رسوم على البطاقة، أو ما فيه دفع إلكتروني</li><li>الضمان والصيانة وقطع الغيار</li><li>لوحة «لا ترد ولا تستبدل»</li><li>تخفيضات أو مسابقات بدون ترخيص</li></ul></div>
  </div>
  <p>مشكلتك مع تطبيق توصيل، أو شركة شحن، أو بنك، أو جوال، أو طيران؟ هذي لكل وحدة جهة ثانية. <a href="{FINDER}.html">شوف رقمها في أداة «وين أشتكي؟»</a>.</p>

  <h2 id="unverified">المتجر غير موثّق، أو على سلة، أو من برا السعودية</h2>
  <ul>
    <li><b>تتأكد منه:</b> اكتب اسمه في <a href="https://eauthenticate.saudibusiness.gov.sa/inquiry" target="_blank" rel="noopener">الاستعلام عن متجر موثّق</a>. البلاغ يمشي على المتجر الموثّق أو اللي عنده سجل تجاري.</li>
    <li><b>ما له توثيق ولا سجل؟</b> اتصل على <a href="tel:1900" dir="ltr">1900</a> أو بيّنة <a href="tel:935" dir="ltr">935</a> واسألهم. ولو طلع نصب، كلّم بنكك فوراً ثم بلّغ من أبشر. <a href="{FINDER}.html#fraud">الخطوات هنا</a>.</li>
    <li><b>متجره على سلة؟</b> ارفع شكوى في <a href="https://complaint.salla.sa" target="_blank" rel="noopener">منصة الشكاوى في سلة</a> من {bt("تقديم شكوى جديدة")}، وتابعها من {bt("متابعة شكوى")}.</li>
    <li><b>من برا السعودية؟</b> ابدأ بالنزاع داخل التطبيق قبل ما تخلص مدته. <a href="{FINDER}.html#foreign-store">الخطوات هنا</a>.</li>
  </ul>

  <h2 id="fake">انتبه من موقع البلاغات المزيف</h2>
  <p>وزارة التجارة قالت إن البلاغ من التطبيق أو 1900 بس، وما فيه مواقع مختصة به. وما تطلب منك رقم حسابك ولا بطاقتك ولا كلمة المرور ولا رمز التحقق. واللي يطلبها عشان «يرجّع فلوسك» نصاب. <a href="video-fake-complaint-site.html">شوف كيف تصير الحيلة</a>.</p>

  <h2 id="faq">أسئلة شائعة</h2>
  {faq_html(faq)}

  <h2 id="sources">المصادر الرسمية</h2>
  {sources([
      ("وزارة التجارة: صفحة خدمة بلاغ تجاري", "https://mc.gov.sa/ar/eservices/Pages/ServiceDetails.aspx?sID=55"),
      ("وزارة التجارة: دليل استخدام الخدمة (ملف PDF)", "https://mc.gov.sa/ar/eservices/Documents/ID%3D55.pdf"),
      ("وزارة التجارة: الأسئلة الشائعة", "https://mc.gov.sa/ar/FAQ"),
      ("وزارة التجارة: البلاغات من التطبيق أو 1900 ولا توجد مواقع لها (9 مايو 2023)", "https://mc.gov.sa/ar/mediacenter/News/Pages/09-05-23-01.aspx"),
      ("وزارة التجارة: بلاغات المتاجر الموثّقة في منصة الأعمال (3 سبتمبر 2023)", "https://mc.gov.sa/ar/mediacenter/News/Pages/03-09-23-01.aspx"),
      ("سلة: تقديم شكوى على متجر", "https://help.salla.sa/article/file-a-complaint-about-a-salla-store/m9352vksdknzv42nj082gnof"),
  ])}
  <p class="note">أسماء الأزرار من دليل الوزارة المؤرخ 17 أغسطس 2026، وراجعناه يوم {REVIEWED_AR}. لو تحدّث التطبيق ممكن يتغير شكلها شوي.</p>

  <div class="box note">وفّرنا موقع مستقل، ما يتبع وزارة التجارة ولا يستقبل البلاغات. المقال معلومات عامة، والمرجع النهائي الوزارة.</div>

  <h2>اقرأ أيضاً</h2>
  {cards([
      (FINDER + ".html", "أداة", "وين أشتكي؟", "اختر مشكلتك ويطلع لك رقم الجهة الصح."),
      ("store-trust-check.html", "أداة", "فحص المتجر قبل ما تدفع", "12 سؤال تعرف منها إذا المتجر موثوق."),
      ("fake-stores.html", "دليل", "كيف تعرف المتجر الوهمي", "علامات تشوفها قبل ما تحط بطاقتك."),
      ("video-return-7-days.html", "فيديو", "حق الاسترجاع 7 أيام", "متى يبدأ، ومين يدفع الشحن."),
  ])}
{telegram()}
</main>"""
    js = JS_REPORT.replace("__PROBLEMS__", json.dumps(PROBLEMS, ensure_ascii=False, separators=(",", ":")))
    return page(REPORT, title, name + " على متجر أو محل", desc, alt, hub, CSS_REPORT, [faq_ld(faq)], main, js)


PAGES = {FINDER: finder_page, REPORT: report_page}


def main():
    stale = []
    for slug, build in PAGES.items():
        p, t = ROOT / f"{slug}.html", build()
        if p.exists() and p.read_text("utf-8") == t:
            continue
        stale.append(slug)
        if "--check" not in sys.argv:
            p.write_text(t, "utf-8", newline=LF)
            print("built", slug, len(t.encode()) // 1024, "KB")
    print("complaint pages:", ("stale: " if "--check" in sys.argv else "wrote ") + ", ".join(stale) if stale else "up to date")
    return 1 if stale and "--check" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
