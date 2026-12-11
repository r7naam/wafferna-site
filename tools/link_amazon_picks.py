#!/usr/bin/env python3
"""Link the explained Amazon product pages (amazon-*.html) to each other.

Search Console (4 Dec 2026) showed most of these pages with only 1-2 internal links (from /offers/amazon.html
and one sibling), so Google found them but kept them in "discovered - not indexed". This adds a short
"منتجات أخرى شرحناها من أمازون" list to every product page: up to MAX other product pages, taken in turn after
the page itself in the newest-first order, so every page gets about the same number of links. Pages already
linked in the page's own text are skipped. The block sits between markers and is rewritten each run
(idempotent), so a newly uploaded amazon-*.html joins the other pages' lists after the next rebuild.
Changed pages get today's <lastmod> in sitemap.xml.
"""
import datetime, html, re
from wf_lib import ROOT, load_picks

MAX = 6
LF = chr(10)  # keep the repo's LF line endings when this runs on Windows
START, END = "<!-- picks:start -->", "<!-- picks:end -->"
BLOCK_RX = re.compile(r"\n[ ]*" + re.escape(START) + r".*?" + re.escape(END), re.S)


def block(links):
    items = "".join(f'<li><a href="{p["page"]}">{html.escape(p["title"])}</a></li>' for p in links)
    return f"\n  {START}\n  <h2>منتجات أخرى شرحناها من أمازون</h2>\n  <ul>{items}</ul>\n  {END}"


def main():
    picks = load_picks()
    n = len(picks)
    changed = []
    for i, p in enumerate(picks):
        f = ROOT / p["page"].lstrip("/")
        t = f.read_text("utf-8")
        base = BLOCK_RX.sub("", t)
        main_html = base[base.find("<main"):base.find("</main>")]
        links = []
        for k in range(1, n):
            q = picks[(i + k) % n]
            if f'href="{q["page"]}"' not in main_html:
                links.append(q)
            if len(links) == MAX:
                break
        new = base.replace("\n</main>", block(links) + "\n</main>", 1) if links else base
        if new != t:
            f.write_text(new, "utf-8", newline=LF)
            changed.append(f.name)
    # an amazon-*.html that is no longer a product page (a guide) loses the old list
    pages = {p["page"] for p in picks}
    for f in sorted(ROOT.glob("amazon-*.html")):
        if "/" + f.name in pages:
            continue
        t = f.read_text("utf-8")
        new = BLOCK_RX.sub("", t)
        if new != t:
            f.write_text(new, "utf-8", newline=LF)
            changed.append(f.name)
    if changed:
        today = datetime.date.today().isoformat()
        sm = ROOT / "sitemap.xml"
        s = sm.read_text("utf-8")
        for name in changed:
            s = re.sub(r"(<loc>https://wafferna\.com/" + re.escape(name) + r"</loc>\s*<lastmod>)[^<]*", r"\g<1>" + today, s)
        sm.write_text(s, "utf-8", newline=LF)
    print(f"link_amazon_picks: {len(changed)} of {n} product pages updated")


if __name__ == "__main__":
    main()
