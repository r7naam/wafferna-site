#!/usr/bin/env python3
"""Shared helpers for the Wafferna build tools (build_home_cards.py, build_store_pages.py).

1. norm_store(): one spelling per store. The bots sometimes send the Arabic name
   ("أمازون"), which used to hide the offer from /offers/amazon.html and give it the
   wrong badge/button colour on the homepage.
2. load_picks(): every explained Amazon product page (amazon-*.html in the repo root,
   except amazon-picks*.html and guides with Article markup) as a small dict, newest first. Upload a new amazon-*.html
   page and it joins the latest offers on the homepage and on /offers/amazon.html after the next rebuild.
3. fix_drawer(): side menu without the "منتجات أمازون" link and with the two store shortcuts,
   plus the topic hub links (add_hub_links()).
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

_STORES = {
    "amazon": "Amazon", "amazon.sa": "Amazon", "أمازون": "Amazon", "امازون": "Amazon",
    "أمازون السعودية": "Amazon", "امازون السعودية": "Amazon",
    "noon": "Noon", "نون": "Noon",
    "aliexpress": "AliExpress", "ali express": "AliExpress", "علي اكسبرس": "AliExpress",
    "علي إكسبرس": "AliExpress", "على اكسبرس": "AliExpress",
}

# Stores the site no longer carries (Noon removed 2026-11-29). Their offers are dropped from data/offers.json
# and their pages become redirects by tools/drop_stores.py; nothing else should ever show them.
DROPPED_STORES = {"Noon"}

# Products the site never shows, whatever the offers bot sends (dance gear such as pole-dance shoes, banned
# 2026-12-01). Checked against the offer's title, note, link and SEO text; a match is dropped like a Noon offer.
BANNED_PRODUCTS = re.compile(
    r"رقص|راقص|بول\s*دانس|pole[\s_-]*danc|\bdanc(?:e|er|ers|ing)\b|stripper|exotic\s*danc|belly\s*danc", re.I)

# Single offers taken down by hand, by product ID (Amazon ASIN or AliExpress item number). Matched against the
# offer's id, slug and link, so the offer stays off the site even if the bot sends it again.
# B07T3K157H: PROIRON resistance bands, its photo shows a woman (removed 2026-12-04; no photos of women).
BANNED_IDS = {"B07T3K157H"}
_BANNED_IDS_RX = re.compile(r"(?<![A-Za-z0-9])(?:amz-?)?(?:" + "|".join(map(re.escape, sorted(BANNED_IDS))) + r")(?![A-Za-z0-9])", re.I)

# Writing instructions the offers bot's caption model sometimes leaves at the start of a title
# ("يبدأ بالفائدة: ...", "أبدأ بالفائدة الرئيسية: ...", "الفائدة الرئيسية هنا ...", "ابدأ بالمنظم ...", seen 2026-12-08).
# tools/fix_leaked_titles.py strips them from data/offers.json, posts.json and every page on each rebuild.
LEAKED_TITLE_PREFIX = re.compile(
    r"^\s*(?:"
    r"[يأاإ]?بد[أا]\s+ب(?:ال)?فائدة(?:\s+الرئيسية)?\s*(?:هي\s*)?[:：،\-–]?\s*"   # يبدأ/أبدأ/ابدأ بالفائدة (الرئيسية):
    r"|(?:ال)?فائدة\s+(?:ال)?رئيسية\s*(?:هنا|هي)?\s*(?:هي\s*)?[:：،\-–]?\s*"     # الفائدة الرئيسية هنا
    r"|[يأاإ]?بد[أا]\s+ب[أا]هم\s+ميزة(?:\s+في\s+المنتج)?(?:\s+حسب\s+عنوانه)?\s*[:：،\-–]?\s*"  # ابدأ بأهم ميزة في المنتج حسب عنوانه: (2026-12-22)
    r"|[يأاإ]?بد[أا]\s+المنتج\s+من\s+(?=مشكلة)"                                  # يبدأ المنتج من مشكلة تعطل ... -> مشكلة تعطل ...
    r"|[أا]بدأ\s+ب(?=ال)"                                                       # ابدأ بالمنظم ... -> المنظم ...
    r")")

def clean_title(t):
    """Title without a leaked writing instruction at its start; unchanged when there is none."""
    s = str(t or "")
    m = LEAKED_TITLE_PREFIX.match(s)
    return s[m.end():].lstrip() if m and s[m.end():].strip() else s

def is_banned(o):
    ids = " ".join(str(o.get(k) or "") for k in ("id", "slug", "link", "image"))
    if _BANNED_IDS_RX.search(ids):
        return True
    text = " ".join(str(o.get(k) or "") for k in ("title", "note", "link"))
    return bool(BANNED_PRODUCTS.search(text + " " + json.dumps(o.get("seo") or {}, ensure_ascii=False)))

def is_dropped(o):
    return norm_store(o.get("store")) in DROPPED_STORES or is_banned(o)

def norm_store(s):
    """'أمازون' / 'amazon' / ' Amazon ' -> 'Amazon'. Unknown names are returned unchanged."""
    k = " ".join(str(s or "").split())
    return _STORES.get(k.lower(), k)

def store_key(s):
    """CSS key used in class names and data-s: amazon / aliexpress / other."""
    k = norm_store(s).lower()
    return k if k in ("amazon", "aliexpress") else "other"

_unesc = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()

def load_picks():
    out = []
    for p in sorted(ROOT.glob("amazon-*.html")):
        if p.name.startswith("amazon-picks"):
            continue
        t = p.read_text("utf-8")
        # guides (Article markup, e.g. amazon-return-policy-saudi) are not product pages, even with an
        # amazon- name and links to Amazon help pages: the owner keeps the homepage feed for products (Dec 2026)
        if re.search(r'"@type"\s*:\s*"Article"', t):
            print(f"picks: skipped {p.name} (guide, not a product page)")
            continue
        a, b = t.find("<main"), t.find("</main>")
        if a < 0 or b < 0:
            continue
        m = t[a:b]
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", m, re.S)
        tag = re.search(r"<img\b[^>]*>", m)
        at = dict(re.findall(r'([a-z-]+)="([^"]*)"', tag.group(0))) if tag else {}
        img = at if all(k in at for k in ("src", "width", "height", "alt")) else None
        link = re.search(r'<a href="(https://(?:www\.)?amazon\.sa/[^"]+|https://amzn\.[^"]+|https://link\.amazon/[^"]+)"[^>]*>(.*?)</a>', m, re.S)
        date = re.search(r'<time datetime="([^"]+)"', m)
        if not (h1 and img and link):
            print(f"picks: skipped {p.name} (needs h1, product image and Amazon link)")
            continue
        name = re.sub(r"^شاهد\s+", "", _unesc(link.group(2)))
        name = re.sub(r"\s+على أمازون السعودية$", "", name) or _unesc(h1.group(1))
        small = img["src"][:-5] + "-480.webp" if img["src"].endswith(".webp") else ""
        w = int(img["width"])
        srcset = f'{small} 480w, {img["src"]} {w}w' if small and w > 480 and (ROOT / small.lstrip("/")).exists() else ""
        out.append(dict(page="/" + p.name, title=name, h1=_unesc(h1.group(1)), img=img["src"], srcset=srcset,
                        w=w, h=int(img["height"]), alt=html.unescape(img["alt"]),
                        link=html.unescape(link.group(1)), date=date.group(1) if date else ""))
    out.sort(key=lambda x: x["page"])
    out.sort(key=lambda x: x["date"], reverse=True)
    return out

_CART = ('<svg viewBox="0 0 24 24" width="16" height="16" focusable="false"><circle cx="9" cy="20" r="1.4"/>'
         '<circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12.2a1 1 0 0 0 1 .8H18a1 1 0 0 0 1-.8L20.5 8H6"/></svg>')
DRAWER_OLD = '<li><a href="/amazon-picks.html">منتجات أمازون</a></li>'
DRAWER_NEW = '<li class="dr-stores">' + "".join(
    f'<a class="dst" href="/offers/{k}.html" aria-label="عروض {ar}"><span class="sdot st-{k}" aria-hidden="true">{_CART}</span>{en}</a>'
    for k, en, ar in (("amazon", "Amazon", "أمازون"), ("aliexpress", "AliExpress", "علي اكسبرس"))) + '</li>'

def fix_drawer(t):
    t = t.replace('<img src="/wordmark-light.png" alt="Wafferna"', '<img src="/wordmark-light.png" alt=""')  # brand name is already in the link\'s aria-label
    return add_hub_links(t.replace(DRAWER_OLD, DRAWER_NEW))

# Topic hubs (tools/build_topic_hubs.py) in the side menu: "كل الأدوات" heads the tools list,
# the three guide hubs follow "كل النصائح". Idempotent; pages without these menu items are left as they are.
_TOOLS_AT = '<ul class="dr-sub"><li><a href="/customs-calculator.html">'
_TOOLS_ADD = '<ul class="dr-sub"><li><a href="/tools.html">كل الأدوات</a></li><li><a href="/customs-calculator.html">'
_TIPS_AT = '<li><a href="/tips.html">كل النصائح</a></li>'
_TIPS_ADD = _TIPS_AT + ('<li><a href="/customs-shipping.html">الجمارك والشحن والاسترجاع</a></li>'
                        '<li><a href="/scam-protection.html">الحماية من الاحتيال</a></li>'
                        '<li><a href="/payment-installments.html">الدفع والتقسيط</a></li>')

_STORE_AT = '<li><a href="/payment-installments.html">الدفع والتقسيط</a></li>'
_STORE_ADD = _STORE_AT + '<li><a href="/aliexpress-saudi-guide.html">دليل علي إكسبرس</a></li>'
_AMZ_AT = '<li><a href="/aliexpress-saudi-guide.html">دليل علي إكسبرس</a></li>'
_AMZ_ADD = _AMZ_AT + '<li><a href="/amazon-saudi-guide.html">دليل أمازون</a></li>'

# Dec 2026: the 2027 electricity and water calculators had 7-9 internal links while the ended White Friday page had 474
# (Search Console: both calculators went from 0 to about 155 impressions a day in two days). Season link: change it here.
_BILLS_AT = '<li><a href="/shipment-tracking.html">تتبع الشحنات</a></li></ul>'
_BILLS_ADD = ('<li><a href="/shipment-tracking.html">تتبع الشحنات</a></li>'
              '<li><a href="/electricity-bill-2027-saudi.html">حاسبة فاتورة الكهرباء 2027</a></li>'
              '<li><a href="/water-bill-2027-saudi.html">حاسبة فاتورة المياه 2027</a></li></ul>')
_ASK_AT = '<li><a href="/water-bill-2027-saudi.html">حاسبة فاتورة المياه 2027</a></li></ul>'
_ASK_ADD = ('<li><a href="/water-bill-2027-saudi.html">حاسبة فاتورة المياه 2027</a></li>'
            '<li><a href="/where-to-complain-saudi.html">وين أشتكي؟</a></li></ul>')
_COMP_AT = '<li><a href="/where-to-complain-saudi.html">وين أشتكي؟</a></li></ul>'
_COMP_ADD = ('<li><a href="/where-to-complain-saudi.html">وين أشتكي؟</a></li>'
             '<li><a href="/consumer-rights-saudi.html#comp">احسب تعويضك</a></li></ul>')
_SEASON_OLD = '<li><a href="/white-friday-11-11-2026.html">الجمعة البيضاء و11.11</a></li>'
_SEASON_NEW = '<li><a href="/ramadan-offers-2027.html">عروض رمضان 2027</a></li>'

def add_hub_links(t):
    if 'href="/tools.html">كل الأدوات' not in t:
        t = t.replace(_TOOLS_AT, _TOOLS_ADD, 1)
    if 'href="/customs-shipping.html">الجمارك والشحن والاسترجاع' not in t:
        t = t.replace(_TIPS_AT, _TIPS_ADD, 1)
    if 'href="/aliexpress-saudi-guide.html">دليل علي إكسبرس' not in t:  # store hub (Dec 2026), after the topic hubs
        t = t.replace(_STORE_AT, _STORE_ADD, 1)
    if 'href="/amazon-saudi-guide.html">دليل أمازون' not in t:  # Amazon store hub (Dec 2026), after the AliExpress one
        t = t.replace(_AMZ_AT, _AMZ_ADD, 1)
    t = t.replace(_BILLS_AT, _BILLS_ADD, 1)  # the closing </ul> keeps it idempotent
    t = t.replace(_ASK_AT, _ASK_ADD, 1)
    t = t.replace(_COMP_AT, _COMP_ADD, 1)
    return t.replace(_SEASON_OLD, _SEASON_NEW, 1)

def fmt_price(v):
    """1899.0 -> '1899', 87.3 -> '87.30', 375.34 -> '375.34' (whole numbers without decimals, fractions with 2)."""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    return str(int(f)) if f == int(f) else f"{f:.2f}"

# ---- Amazon product pages that stay in Google after the offer ends -----------------------------
# The offers bot archives every offer after 14 days (noindex + "old offer" note), but an Amazon page is a
# product guide with 170-290 words of its own text, and the product usually stays on sale at Amazon. These pages
# were dropped from Google before it ever showed them (Dec 2026: 62 of 89 Amazon pages noindex, all with full text).
# tools/amazon_evergreen.py keeps the eligible ones indexable without the stale price; the rest stay noindex.
EVERGREEN_MIN_WORDS = 150
# archive reasons that mean the product itself is gone or the page is wrong: never index these again
EVERGREEN_SKIP_REASONS = {"dead", "unavailable", "price_suspicious"}

def seo_words(o):
    """Words of the page's own SEO text (intro + sections + FAQ), counted like the offers bot does."""
    seo = o.get("seo") or {}
    parts = [str(seo.get("intro") or "")]
    for sec in seo.get("sections") or []:
        parts += [str(sec.get("h2") or "")] + [str(x) for x in (sec.get("paras") or [])] + [str(x) for x in (sec.get("items") or [])]
    for f in seo.get("faq") or []:
        parts += [str(f.get("q") or ""), str(f.get("a") or "")]
    return len(" ".join(parts).split())

def is_evergreen(o):
    """An archived Amazon offer whose page should stay in Google as a product guide (no price shown)."""
    return (bool(o.get("archived")) and norm_store(o.get("store")) == "Amazon"
            and o.get("archive_reason") not in EVERGREEN_SKIP_REASONS
            and bool(o.get("link")) and bool(o.get("img_path") or o.get("img_remote"))
            and seo_words(o) >= EVERGREEN_MIN_WORDS and not is_dropped(o))

def is_deal(o):
    """Announcements (no price, non-Amazon) are not deals: keep them off the deal grids. Amazon offers may omit prices on purpose."""
    return not (o.get("price") is None and store_key(norm_store(o.get("store"))) != "amazon")

# ---- one publisher identity for the whole site -----------------------------------------
# Every Article / VideoObject / WebApplication / CollectionPage on the site must point at the
# SAME Organization node, so Google merges all pages under one publisher entity instead of
# treating each page's "Wafferna" as a separate thing. Before this the site emitted six
# different publisher shapes and only one page used @id.
#   publisher -> ORG      (the full node, so each page is self-sufficient)
#   author    -> ORG_REF  (a reference; the node is already defined on the page by publisher)
SITE = "https://wafferna.com"
ORG_ID = SITE + "/#organization"

def org(full=True):
    """full=True -> the Organization node (with @id). full=False -> a bare {"@id": ...} reference."""
    if not full:
        return {"@id": ORG_ID}
    return {"@type": "Organization", "@id": ORG_ID, "name": "وفّرنا | Wafferna",
            "url": SITE + "/",
            "logo": {"@type": "ImageObject", "url": SITE + "/logo.png", "width": 260, "height": 151}}

ORG, ORG_REF = org(), org(False)
# schema types that should carry both author and publisher
AUTHORED = ("Article", "NewsArticle", "BlogPosting", "VideoObject", "WebApplication", "CollectionPage")

def set_publisher(node):
    """Give one schema node the shared publisher/author identity. Returns True if anything changed."""
    if not isinstance(node, dict) or node.get("@type") not in AUTHORED:
        return False
    before = (node.get("publisher"), node.get("author"))
    node["publisher"] = ORG
    node["author"] = ORG_REF
    return before != (node["publisher"], node["author"])

def walk_schema(obj, fn):
    """Apply fn to every dict in a parsed JSON-LD tree. Returns True if any call changed something."""
    hit = False
    if isinstance(obj, dict):
        hit = bool(fn(obj)) or hit
        for v in obj.values():
            hit = walk_schema(v, fn) or hit
    elif isinstance(obj, list):
        for v in obj:
            hit = walk_schema(v, fn) or hit
    return hit

# The WebSite entity: WebPage-type pages (the explained Amazon product pages) carry no publisher of
# their own in schema.org terms, so they join the graph through isPartOf -> WebSite -> publisher.
WEBSITE_ID = SITE + "/#website"
WEBSITE_REF = {"@id": WEBSITE_ID}
WEBSITE = {"@type": "WebSite", "@id": WEBSITE_ID, "name": "وفّرنا | Wafferna",
           "url": SITE + "/", "inLanguage": "ar", "publisher": ORG_REF}

def set_site(node):
    """Link a WebPage/AboutPage to the shared WebSite + Organization, and give any WebSite node its @id."""
    if not isinstance(node, dict):
        return False
    before = json.dumps(node, sort_keys=True, ensure_ascii=False)
    if node.get("@type") in ("WebPage", "AboutPage", "ItemPage", "CollectionPage"):
        node["publisher"] = ORG
        node["isPartOf"] = WEBSITE_REF
    elif node.get("@type") == "WebSite":
        node.update({k: v for k, v in WEBSITE.items() if k != "@type"})
    return json.dumps(node, sort_keys=True, ensure_ascii=False) != before

# ---- style.css inside the page --------------------------------------------------------------
# <link rel="stylesheet" href="style.css"> held the first paint back 150-440 ms on mobile (PageSpeed, Nov-Dec 2026),
# so the pages in the site root carry style.css's rules in a <style id="site-css"> block instead (owner's decision,
# 10 Dec 2026). style.css stays the one place to edit: tools/inline_css.py (run by rebuild_all.sh, so by the
# rebuild workflow too) copies it into every root page again. The bot's pages under offers/ still load the file,
# so it must stay on the site.
CSS_LINK_RX = re.compile(r'<link rel="stylesheet" href="/?style\.css(?:\?v=\d+)?"\s*/?>')
CSS_BLOCK_RX = re.compile(r'<style id="site-css">.*?</style>', re.S)

def site_css():
    """style.css without comments and indentation, font URLs made absolute (the same files the pages preload)."""
    css = (ROOT / "style.css").read_text("utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = "\n".join(line.strip() for line in css.splitlines() if line.strip())
    return css.replace("url('fonts/", "url('/fonts/")

def inline_site_css(t, css=None):
    """Swap a style.css <link> for the inline block, and refresh a block that is already there."""
    block = '<style id="site-css">' + (site_css() if css is None else css) + "</style>"
    t = CSS_LINK_RX.sub(lambda m: block, t)
    return CSS_BLOCK_RX.sub(lambda m: block, t)

# ---- big covers in Google --------------------------------------------------------------------
# Google shows a page's cover large (search results, Discover on phones) only when the page says so; without this line
# it falls back to a small thumbnail. The covers are 1200x630 already, so one line in the head is all that was missing.
LARGE_IMAGE = '<meta name="robots" content="max-image-preview:large">'

def allow_large_image(t):
    """Put the line after the canonical. A page that already carries a robots line (noindex) stays as it is. Idempotent."""
    if 'name="robots"' in t[:t.find("</head>")]:
        return t
    return re.sub(r'<link rel="canonical"[^>]*>', lambda m: m.group(0) + "\n" + LARGE_IMAGE, t, count=1)
