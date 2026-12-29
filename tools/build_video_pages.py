#!/usr/bin/env python3
"""Generate one page per video (video-*.html in the site root) from data/videos.json.
Run from the repo root:  python3 tools/build_video_pages.py
Uses offers/under-100.html as the shell (head, header, drawer, footer)."""
import json, html, re
from pathlib import Path
from compensation_calc import CSS_FLIGHT, JS_FLIGHT, flight_html, script
from wf_lib import add_hub_links, allow_large_image, inline_site_css

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wafferna.com"
videos = json.loads((ROOT / "data/videos.json").read_text("utf-8"))
shell = (ROOT / "offers/under-100.html").read_text("utf-8")
head_end = shell.index("</head>")
main_start = shell.index("<main")
main_end = shell.index("</main>") + len("</main>")
head, middle, tail = shell[:head_end], shell[head_end:main_start], shell[main_end:]
middle = add_hub_links(middle)  # the shell is written by the offers bot; add the topic hub links to its side menu
for pat in (r'<title>.*?</title>\n?', r'<meta name="description"[^>]*>\n?', r'<link rel="canonical"[^>]*>\n?',
            r'<meta property="og:(title|description|url|image|image:width|image:height|type)"[^>]*>\n?',
            r'<script type="application/ld\+json">.*?</script>\n?'):
    head = re.sub(pat, '', head, flags=re.S)
head = inline_site_css(head)  # the bot's shell loads /style.css as a file; the video pages carry it inside
# the bot's shell may still carry an old brand theme-color until its next publish; the video pages always use the v3 cream
head = re.sub(r'(<meta name="theme-color" content=")[^"]*(")', r'\g<1>#EDF3DC\2', head)

E = lambda s: html.escape(str(s), quote=True)
absu = lambda u: u if u.startswith(("/", "http")) else "/" + u
abs_srcset = lambda s: ", ".join(absu(p.strip().split(" ")[0]) + " " + p.strip().split(" ")[1] for p in s.split(","))

def cut(s, n):
    if len(s) <= n: return s
    return s[:n].rsplit(" ", 1)[0].rstrip("،,.: ") + "…"

CSS = ('<style>.vid{position:relative;aspect-ratio:16/9;border-radius:18px;overflow:hidden;background:#DCE8C3;margin-top:14px;border:1px solid var(--line)}'
 '.vid-btn,.vid iframe{position:absolute;inset:0;width:100%;height:100%;border:0;padding:0;background:none;cursor:pointer}.vid-btn img{width:100%;height:100%;object-fit:cover;display:block}'
 '.vid-play{position:absolute;left:50%;top:50%;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%;background:#1F6B4A;box-shadow:0 8px 24px rgba(32,54,42,.35)}'
 '.vid-play:after{content:"";position:absolute;left:30px;top:22px;border-style:solid;border-width:16px 0 16px 26px;border-color:transparent transparent transparent #EDF3DC}.vid-btn:focus-visible{outline:3px solid #1F6B4A;outline-offset:-3px}'
 '.vp-sum{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:6px 20px 16px;margin-top:22px}.vp-sum h2{margin-top:14px}'
 '.srcs a{display:inline-block;padding:10px 0;min-height:48px;line-height:24px}.srcs ul{margin:0;padding-inline-start:20px}'
 '.vp-more{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:12px}'
 '.vp-card{display:flex;flex-direction:column;background:#DCE8C3;color:#20362A;border:1px solid rgba(32,54,42,.14);border-radius:18px;overflow:hidden;text-decoration:none;box-shadow:0 10px 20px -14px rgba(32,54,42,.5)}'
 '.vp-card img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block}.vp-card b{display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden;padding:10px 12px 12px;font-size:14px;line-height:1.6}'
 '.vp-card:hover{border-color:var(--accent)}.vp-back{display:inline-flex;align-items:center;min-height:48px;margin-top:18px;font-weight:800}'
 '@media(max-width:700px){.vp-more{grid-template-columns:1fr}.vp-card{flex-direction:row}.vp-card img{width:40%;aspect-ratio:16/9}.vp-card b{padding:8px 12px;font-size:13.5px}}</style>\n')
TR_CSS = ('<style>'
 '.vp-tr{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:0 20px;margin-top:22px}'
 '.vp-tr summary{display:flex;align-items:center;justify-content:space-between;min-height:56px;font-weight:800;font-size:19px;cursor:pointer;list-style:none}'
 '.vp-tr summary::-webkit-details-marker{display:none}.vp-tr summary::after{content:"+";font-size:26px;color:var(--accent-d)}.vp-tr[open] summary::after{content:"−"}'
 '.vp-tr summary:focus-visible{outline:3px solid #1F6B4A;outline-offset:2px;border-radius:8px}.vp-tr div{padding-bottom:12px}'
 '</style>\n')
JS = ("<script>document.querySelectorAll('.vid .vid-btn').forEach(function(b){b.addEventListener('click',function(){var w=b.parentNode,f=document.createElement('iframe');"
      "f.src='https://www.youtube-nocookie.com/embed/'+w.dataset.id+'?autoplay=1&rel=0';f.title=w.dataset.t;f.allow='accelerometer; autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;w.replaceChild(f,b)})})</script>\n")

UPDATED = "12 نوفمبر 2026"
# optional "calc" in data/videos.json: a tool under the video, before its summary
CALCS = {"flight": (flight_html(), CSS_FLIGHT, script(JS_FLIGHT))}

STEP = re.compile(r"^(واحد|وحدة|اثنين|ثنتين|ثلاثة|ثلاث|أربعة|خمسة|(?:أول|ثاني|ثالث|رابع|خامس) (?:شيء|حيلة|خطوة)|الأول|الثاني|الثالث|الرابع|الخامس|أمازون|نون|علي إكسبرس):\s*")
LINK = re.compile(r"\[([^\]]+)\]\((/[^)\s]*)\)")

def transcript(v):
    """Collapsible spoken text of the video (cleaned from YouTube captions)."""
    if not v.get("transcript"): return ""
    lk = lambda t: LINK.sub(r'<a href="\2">\1</a>', E(t))  # [نص](/مسار) → رابط داخلي
    ps = "".join(f"<p><b>{m.group(1)}:</b> {lk(t[m.end():])}</p>" if (m := STEP.match(t)) else f"<p>{lk(t)}</p>" for t in v["transcript"])
    return f'  <details class="vp-tr" id="transcript">\n  <summary>نص الفيديو</summary>\n  <div>{ps}</div>\n  </details>\n'

def summary(v):
    """Lead + key points + official sources when the structured fields exist; else the old body."""
    if not v.get("points"):
        return f'<section class="vp-sum">\n  <h2>ملخص الفيديو والروابط</h2>\n  {v["body"]}\n  </section>'
    pts = "".join(f'<li><b>{E(a)}:</b> {E(b)}</li>' for a, b in v["points"])
    # optional "points_note" when the numbers are real (from the source), not an example
    pnote = v.get("points_note", "الأرقام في الفيديو مثال توضيحي، والقواعد قد تتغير؛ راجع المصدر الرسمي قبل القرار.")
    out = (f'<section class="vp-sum">\n  <h2>ملخص الفيديو</h2>\n  <p>{E(v["lead"])}</p>\n'
           f'  <h2>النقاط الأساسية</h2>\n  <ol>{pts}</ol>\n  <p class="note">{E(pnote)}</p>\n')
    if v.get("sources"):
        src = "".join(f'<li><a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["name"])}</a></li>' for s in v["sources"])
        # optional "sources_title" when the list is not all official pages (e.g. a news source next to a ministry page)
        out += f'  <h2 id="sources">{E(v.get("sources_title", "المصادر الرسمية"))}</h2>\n  <div class="srcs"><ul>{src}</ul></div>\n'
    return out + f'  {v.get("more", "")}\n  </section>'

def affiliate(v):
    """Optional affiliate links box (e.g. Amazon), with the Arabic + English Amazon Associates disclosure."""
    if not v.get("aff"): return ""
    a = v["aff"]
    lis = "".join(f'<li><a href="{E(x["url"])}" target="_blank" rel="sponsored nofollow noopener noreferrer">{E(x["text"])}</a>'
                  f'{(" " + E(x["note"])) if x.get("note") else ""}</li>' for x in a["links"])
    intro = f'  <p>{E(a["intro"])}</p>\n' if a.get("intro") else ""
    kind, gain = ("روابط تسويق بالعمولة أو روابط دعوة", "عمولة أو مكافأة إذا اشتركت أو سجّلت") if a.get("referral") else ("روابط تسويق بالعمولة", "عمولة إذا اشتركت أو اشتريت")
    return (f'  <section class="vp-sum" id="links">\n  <h2>{E(a["title"])}</h2>\n{intro}  <ul>{lis}</ul>\n'
            f'  <p class="note"><b>إفصاح:</b> الروابط أعلاه {kind}، وقد نحصل على {gain} عن طريقها دون أي تكلفة إضافية عليك. '
            f'بصفتي مشارك لأمازون، فإنني أكسب من عمليات الشراء المؤهلة. <span lang="en" dir="ltr">As an Amazon Associate I earn from qualifying purchases.</span></p>\n'
            f'  </section>\n')

for i, v in enumerate(videos):
    url = f'{SITE}/{v["slug"]}.html'
    short = cut(v["title"], 52)
    st = v.get("seo_title") or v["title"]
    title = f'{st} | Wafferna' if len(st) <= 50 else f'{cut(st, 52)} | Wafferna'
    ldd = v["ld"]["description"]
    desc = cut(ldd, 157)
    if len(desc) < 110: desc += " شاهد الفيديو مع الملخص والروابط على وفّرنا."
    thumb = (v["ld"].get("thumbnailUrl") or [SITE + "/covers/og-tips.jpg"])[0]
    if not (ROOT / thumb.replace(SITE + "/", "")).exists(): thumb = SITE + "/covers/og-tips.jpg"
    ld = dict(v["ld"]); ld["url"] = url
    bc = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"الرئيسية","item":SITE+"/"},
        {"@type":"ListItem","position":2,"name":"فيديوهات وفّرنا","item":SITE+"/videos.html"},
        {"@type":"ListItem","position":3,"name":v["title"],"item":url}]}
    h = head + (f'<title>{E(title)}</title>\n<meta name="description" content="{E(desc)}">\n<link rel="canonical" href="{url}">\n'
                f'<meta property="og:title" content="{E(v["title"])}">\n<meta property="og:description" content="{E(desc)}">\n<meta property="og:type" content="video.other">\n'
                f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{thumb}">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n')
    h += "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in (ld, bc))
    dur = f' · مدة الفيديو: {E(v["duration"])}' if v["duration"] else ""
    note = (f'<p class="note">{"مدة الفيديو: " + E(v["duration"]) + ". " if v["duration"] else ""}'
            f'<a href="https://www.youtube.com/watch?v={E(v["id"])}" rel="noopener" target="_blank">شاهده على يوتيوب</a>.</p>')
    others = [videos[(i + k) % len(videos)] for k in (1, 2, 3)]
    more = "".join(f'<a class="vp-card" href="/{o["slug"]}.html"><img src="{E(absu(o["img"]))}" srcset="{E(abs_srcset(o["srcset"]))}" sizes="(max-width:700px) 40vw, 240px" width="{o["w"]}" height="{o["h"]}" alt="{E(o["alt"])}" loading="lazy" decoding="async"><b>{E(o["title"])}</b></a>' for o in others)
    calc, calc_css, calc_js = CALCS.get(v.get("calc"), ("", "", ""))
    main = f'''<main class="wrap article">
  <p class="crumbs"><a href="/">الرئيسية</a> › <a href="/videos.html">فيديوهات وفّرنا</a> › {E(short)}</p>
  <h1>{E(v["title"])}</h1>
  <p class="meta"><a href="/about.html#editorial">فريق وفّرنا</a> · فيديو قصير · آخر تحديث: {v.get("updated_ar", UPDATED)}</p>
  <div class="vid" data-id="{E(v["id"])}" data-t="{E(v["title"])}">
    <button type="button" class="vid-btn" aria-label="تشغيل الفيديو: {E(v["title"])}"><img src="{E(absu(v["img"]))}" srcset="{E(abs_srcset(v["srcset"]))}" sizes="(max-width:760px) 92vw, 728px" width="{v["w"]}" height="{v["h"]}" alt="{E(v["alt"])}" fetchpriority="high" decoding="async"><span class="vid-play" aria-hidden="true"></span></button>
  </div>
  {note}
{calc}  {summary(v)}
{affiliate(v)}{transcript(v)}  <h2>فيديوهات أخرى</h2>
  <div class="vp-more">{more}</div>
  <a class="vp-back" href="/videos.html">← كل الفيديوهات</a>
</main>'''
    css = CSS + (TR_CSS if v.get("transcript") else "") + (f"<style>{calc_css.strip()}</style>\n" if calc else "")
    js = JS + (f"<script>{calc_js}</script>\n" if calc else "")
    page = allow_large_image(h + css + middle + main + tail.replace("</body>", js + "</body>", 1))
    (ROOT / f'{v["slug"]}.html').write_text(page, "utf-8")
    print(v["slug"], len(desc), len(title))
