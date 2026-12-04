#!/usr/bin/env python3
"""Keep stores the site no longer carries (wf_lib.DROPPED_STORES, Noon since 2026-11-29) and banned products
(wf_lib.BANNED_PRODUCTS: dance gear such as pole-dance shoes, since 2026-12-01) off the site.
Run by tools/rebuild_all.sh before anything is built. Idempotent: a clean repo is left untouched.

1. data/offers.json: offers from a dropped store are removed (the file keeps its own JSON layout).
2. offers/<slug>.html of such an offer becomes a small redirect to /offers/ (noindex), its images are
   deleted and its sitemap entry is removed. The URL keeps working, so old links do not end in a 404.
3. Pages the offers bot writes (offers/*.html) still get their side menu and wording from the server
   templates; the Noon store shortcut, Noon colours and Noon wording are stripped from them here.
4. Links to a retired offer page (any offers/offer-*.html that is now the redirect) are taken out of the pages
   the bot writes and of posts.json: offer cards in the listings, "عروض أخرى" items and ItemList entries.
   Single offers can be banned by product ID with wf_lib.BANNED_IDS (2026-12-04).
Run from the repo root:  python3 tools/drop_stores.py
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import is_dropped

ROOT = Path(__file__).resolve().parent.parent
REDIRECT = '''<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أحدث العروض | Wafferna</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://wafferna.com/offers/">
<meta http-equiv="refresh" content="0; url=/offers/">
<meta name="theme-color" content="#eeece2">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<style>body{margin:0;background:#eeece2;color:#3d3929;font-family:Tahoma,Arial,sans-serif;text-align:center;padding:48px 16px}a{color:#9b4a2c;font-weight:700}</style>
</head>
<body>
<p>انتقلت هذه الصفحة إلى <a href="/offers/">أحدث العروض</a>.</p>
<script>location.replace('/offers/'+location.hash)</script>
</body>
</html>
'''

def read(p):
    raw = p.read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), "\r\n" in raw

def write(p, text, crlf=False):
    p.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))

# ---- 1 + 2: offers.json, offer pages, images, sitemap ----------------------------------------
def drop_offers():
    p = ROOT / "data/offers.json"
    txt, crlf = read(p)
    data = json.loads(txt)
    gone = [o for o in data if is_dropped(o)]
    if not gone:
        return []
    keep = [o for o in data if not is_dropped(o)]
    indent = next((i for i in (1, 2, None) if json.dumps(data, ensure_ascii=False, indent=i).rstrip("\n") == txt.rstrip("\n")), 1)
    write(p, json.dumps(keep, ensure_ascii=False, indent=indent) + ("\n" if txt.endswith("\n") else ""), crlf)
    return [o["slug"] for o in gone if o.get("slug")]

def retire_pages(slugs):
    for s in slugs:
        page = ROOT / "offers" / f"{s}.html"
        if page.exists():
            write(page, REDIRECT)
        for img in (ROOT / "offers/img").glob(f"{s}*"):
            if re.fullmatch(re.escape(s) + r"(-\d+)?\.(jpg|webp|png)", img.name):
                img.unlink()
    sm = ROOT / "sitemap.xml"
    t, crlf = read(sm)
    n = t
    for s in slugs:
        n = re.sub(r"[ \t]*<url><loc>https://wafferna\.com/offers/" + re.escape(s) + r"\.html</loc>.*?</url>\n?", "", n, flags=re.S)
    if n != t:
        write(sm, n, crlf)

# ---- 3: Noon leftovers in the pages the bot writes ---------------------------------------------
ELEMS = [re.compile(p, re.S) for p in (
    r'<a class="(?:dst|nst)" href="/offers/noon\.html"[^>]*>.*?</a>',
    r'<a class="stab st-noon[^"]*" href="/offers/noon\.html"[^>]*>Noon</a>',
    r'<a class="side-link side-st" href="/offers/noon\.html">.*?</a>\s*',
    r'<a class="(?:obtn|sb) st-noon" href="https://s\.noon\.com/[^"]*"[^>]*>.*?</a>',
    r'<a href="/offers/noon\.html">نون</a> · ',
)]
TEXT = [
    ("noon-amazon-aliexpress-comparison.html", "amazon-aliexpress-comparison.html"),
    ("أمازون السعودية ونون وعلي اكسبرس", "أمازون السعودية وعلي اكسبرس"),
    ("أمازون السعودية ونون وعلي إكسبرس", "أمازون السعودية وعلي إكسبرس"),
    ("أمازون ونون وعلي اكسبرس", "أمازون وعلي اكسبرس"),
    ("أمازون ونون وعلي إكسبرس", "أمازون وعلي إكسبرس"),
    ("نون وأمازون وعلي إكسبرس", "أمازون وعلي إكسبرس"),
    ("نون وأمازون وعلي اكسبرس", "أمازون وعلي اكسبرس"),
    ("(Amazon / Noon / AliExpress)", "(Amazon / AliExpress)"),
    ("li.dr-stores{display:grid;grid-template-columns:repeat(3,minmax(0,1fr))",
     "li.dr-stores{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))"),
]
RULE = re.compile(r'([^{}<>]*)\{([^{}<>]*)\}')
STYLE = re.compile(r'(<style[^>]*>)(.*?)(</style>)', re.S)

def clean_css(css):
    def fix(m):
        sel = m.group(1)
        if "noon" not in sel.lower():
            return m.group(0)
        lead = sel[: len(sel) - len(sel.lstrip())]
        keep = [s.strip() for s in sel.split(",") if "noon" not in s.lower()]
        return lead + ",".join(keep) + "{" + m.group(2) + "}" if keep else lead.rstrip(" \t")
    return RULE.sub(fix, css)

def clean_page(t):
    for rx in ELEMS:
        t = rx.sub("", t)
    for a, b in TEXT:
        t = t.replace(a, b)
    return STYLE.sub(lambda m: m.group(1) + clean_css(m.group(2)) + m.group(3), t)

def clean_bot_pages():
    n = 0
    for p in sorted((ROOT / "offers").glob("*.html")):
        t, crlf = read(p)
        if 'http-equiv="refresh"' in t:
            continue
        new = clean_page(t)
        if new != t:
            write(p, new, crlf); n += 1
    return n

# ---- 4: links to retired offer pages ---------------------------------------------------------
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)

def retired_slugs():
    return {p.stem for p in (ROOT / "offers").glob("offer-*.html")
            if 'http-equiv="refresh"' in (t := p.read_text("utf-8")) and "url=/offers/" in t}

def _prune_ld(node, dead):
    """Drop ItemList entries that point at a dead page; renumber the rest. Returns True if changed."""
    changed = False
    if isinstance(node, dict):
        items = node.get("itemListElement")
        if isinstance(items, list):
            def url(i):
                item = i.get("item")
                return str(i.get("url") or (item.get("url") or item.get("@id") if isinstance(item, dict) else item) or "")
            keep = [i for i in items if not (isinstance(i, dict) and dead(url(i)))]
            if len(keep) != len(items):
                for n, i in enumerate(keep, 1):
                    if isinstance(i, dict) and "position" in i:
                        i["position"] = n
                node["itemListElement"] = keep
                if "numberOfItems" in node:
                    node["numberOfItems"] = len(keep)
                changed = True
        for v in node.values():
            changed |= _prune_ld(v, dead)
    elif isinstance(node, list):
        for v in node:
            changed |= _prune_ld(v, dead)
    return changed

def strip_retired(t, slugs):
    alt = "|".join(map(re.escape, sorted(slugs)))
    href = r'href="(?:https://wafferna\.com)?/offers/(?:' + alt + r')\.html"'
    t = re.sub(r'\n?[ \t]*<a class="ocard" ' + href + r'[^>]*>.*?</a>', "", t, flags=re.S)
    t = re.sub(r'<li><a ' + href + r'[^>]*>.*?</a></li>', "", t, flags=re.S)
    dead_rx = re.compile(r'/offers/(?:' + alt + r')\.html$')
    def ld(m):
        try:
            data = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        if not _prune_ld(data, lambda u: bool(dead_rx.search(u))):
            return m.group(0)
        compact = '","' in m.group(2) or '":"' in m.group(2)
        return m.group(1) + json.dumps(data, ensure_ascii=False, separators=(",", ":") if compact else None) + m.group(3)
    return LD.sub(ld, t)

def purge_links(slugs):
    if not slugs:
        return 0
    n = 0
    for p in sorted((ROOT / "offers").glob("*.html")):
        t, crlf = read(p)
        if 'http-equiv="refresh"' in t or not any(s in t for s in slugs):
            continue
        new = strip_retired(t, slugs)
        if new != t:
            write(p, new, crlf); n += 1
    pj = ROOT / "posts.json"
    if pj.exists():
        txt, crlf = read(pj)
        posts = json.loads(txt)
        keep = [x for x in posts if not any(f"/offers/{s}.html" in str(x.get("page") or "") or
                                            f"/offers/img/{s}." in str(x.get("image") or "") for s in slugs)]
        if len(keep) != len(posts):
            indent = next((i for i in (1, 2, None) if json.dumps(posts, ensure_ascii=False, indent=i).rstrip("\n") == txt.rstrip("\n")), 1)
            write(pj, json.dumps(keep, ensure_ascii=False, indent=indent) + ("\n" if txt.endswith("\n") else ""), crlf)
            n += 1
    return n

if __name__ == "__main__":
    slugs = drop_offers()
    retire_pages(slugs)
    print(f"drop_stores: {len(slugs)} offers from dropped stores removed{': ' + ', '.join(slugs) if slugs else ''}")
    print(f"drop_stores: {clean_bot_pages()} offer pages cleaned")
    print(f"drop_stores: links to retired offers removed from {purge_links(retired_slugs())} files")
