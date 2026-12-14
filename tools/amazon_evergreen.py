#!/usr/bin/env python3
"""Keep ended Amazon offer pages in Google as product guides (run by tools/rebuild_all.sh). Idempotent.

The offers bot archives every offer 14 days after it is posted: <meta robots noindex>, an "old offer" note,
and the URL leaves the sitemap. For Amazon that hid 62 of 89 pages from Google, although each one has its own
170-290 word guide (title, description, sections, FAQ) and the product is usually still sold on Amazon.

For every offer that wf_lib.is_evergreen() accepts (archived Amazon offer, not dead / unavailable / suspicious,
with an image and at least EVERGREEN_MIN_WORDS words of its own text), this script:
  1. removes the noindex (and puts the canonical back if a link check replaced it),
  2. hides the old price: the price box says to check the price on Amazon, the "price history" box goes,
     the disclosure line no longer speaks of a price, and the Product JSON-LD loses its stale Offer
     (tools/fix_product_schema.py, which runs next, then turns it into an Article),
  3. replaces the "this offer has ended" note with a short dated note,
  4. lists the pages in their own block at the top of sitemap.xml (<!-- AMAZON-EVERGREEN -->), far from the
     bot's OFFERS block so the bot's merge never meets it.
The bot rewrites archived pages on its next run; the rebuild-after-bot workflow then runs this again.
Run from the repo root:  python3 tools/amazon_evergreen.py
"""
import html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import is_evergreen

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wafferna.com"
START, END = "<!-- AMAZON-EVERGREEN:START -->", "<!-- AMAZON-EVERGREEN:END -->"

ROBOTS = re.compile(r'<meta name="robots" content="noindex[^"]*">\n?')
OLD_NOTE = re.compile(r'[ \t]*<div class="box"><p class="note"><b>تنبيه:</b> هذا عرض قديم[^\n]*?</div>\n?')
PBOX = re.compile(r'<div class="pbox">.*?</div>', re.S)
HISTORY = re.compile(r'<div class="box"><p class="note"><b>سجل السعر:</b>.*?</div>\n?\s*', re.S)
PRICE_LINE = re.compile(r"السعر المعروض هو سعر أمازون وقت نزول المنشور \([^)]*\) وقد يتغير، فتأكد منه في صفحة المنتج قبل الشراء\.")
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
NEW_PBOX = '<div class="pbox">\n    <span class="now">شاهد السعر الحالي في أمازون</span>\n  </div>'
NO_PRICE_LINE = "السعر والتوفر يحددهما المتجر، فتأكد منهما في صفحة المنتج قبل الشراء."
NOTE = ('  <div class="box"><p class="note"><b>ملاحظة:</b> نشرنا هذا المنتج بتاريخ {d}. السعر والخصم يتغيران في أمازون، '
        'فتأكد من السعر الحالي من زر المتجر، أو شاهد <a href="/offers/amazon.html">أحدث عروض أمازون</a>.</p></div>\n')


def drop_offer(m):
    try:
        j = json.loads(m.group(2))
    except ValueError:
        return m.group(0)
    if isinstance(j, dict) and j.get("@type") == "Product" and "offers" in j:
        j.pop("offers")
        return m.group(1) + json.dumps(j, ensure_ascii=False) + m.group(3)
    return m.group(0)


def evergreen_page(t, o):
    """Return the page text as an indexable product guide without the old price. Safe to run again."""
    url = f'{SITE}/offers/{o["slug"]}.html'
    canonical = f'<link rel="canonical" href="{url}">'
    if canonical in t:
        t = ROBOTS.sub("", t, count=1)
    else:  # a link check put robots where the canonical was
        t = ROBOTS.sub(canonical + "\n", t, count=1) if ROBOTS.search(t) else t.replace("</head>", canonical + "\n</head>", 1)
    if "<b>ملاحظة:</b> نشرنا هذا المنتج" not in t:
        d = html.escape((o.get("created") or "")[:10])
        t, n = OLD_NOTE.subn(NOTE.format(d=d), t, count=1)
        if not n:
            t = re.sub(r'(<p class="meta">[^<]*</p>\n)', lambda m: m.group(1) + NOTE.format(d=d), t, count=1)
    t = PBOX.sub(NEW_PBOX, t, count=1)
    t = HISTORY.sub("", t, count=1)
    t = PRICE_LINE.sub(NO_PRICE_LINE, t)
    t = LD.sub(drop_offer, t)
    return t


def sitemap_block(items):
    rows = []
    for o in items:
        img = o.get("image") if o.get("img_remote") else f'{SITE}/offers/img/{o["slug"]}.jpg'
        imgx = f"<image:image><image:loc>{html.escape(img)}</image:loc></image:image>" if img else ""
        rows.append(f'  <url><loc>{SITE}/offers/{o["slug"]}.html</loc><lastmod>{(o.get("updated") or o["created"])[:10]}</lastmod>{imgx}</url>')
    return START + "\n" + "\n".join(rows) + ("\n" if rows else "") + "  " + END


def main():
    offers = json.loads((ROOT / "data/offers.json").read_text("utf-8"))
    items, changed = [], 0
    for o in sorted((x for x in offers if is_evergreen(x)), key=lambda x: x["created"], reverse=True):
        p = ROOT / "offers" / f'{o["slug"]}.html'
        if not p.exists():
            continue
        t = p.read_text("utf-8")
        n = evergreen_page(t, o)
        if n != t:
            p.write_text(n, "utf-8"); changed += 1
        items.append(o)
    sm = ROOT / "sitemap.xml"
    s = sm.read_text("utf-8")
    block = sitemap_block(items)
    if START in s and END in s:
        a, b = s.index(START), s.index(END) + len(END)
        s2 = s[:a] + block + s[b:]
    else:  # right after <urlset ...>, far from the bot's OFFERS block
        i = s.index(">", s.index("<urlset")) + 1
        s2 = s[:i] + "\n" + block + s[i:]
    if s2 != s:
        sm.write_text(s2, "utf-8")
    print(f"amazon evergreen: {len(items)} pages indexable, {changed} pages updated")


if __name__ == "__main__":
    main()
