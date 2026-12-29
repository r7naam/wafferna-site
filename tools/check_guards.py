#!/usr/bin/env python3
"""Guards that stop the offer problems of 2026-12 from coming back quietly (run by .github/workflows/guards.yml).

Errors (exit 1):
  - a URL in sitemap.xml whose local page carries noindex (Search Console then reports "submitted but noindex")
  - an active offer whose page is missing, has noindex, or has no canonical
  - an active non-Amazon offer without a price (the site shows it as an announcement, not a deal)
  - a page in the site root that loads style.css as a file, or carries an older copy of it
    (the root pages keep style.css inside the page; fix with: python3 tools/inline_css.py)
Warnings (printed, exit 0):
  - an ended Amazon offer kept in Google (wf_lib.is_evergreen) that the bot wrote back with noindex
    (tools/amazon_evergreen.py fixes it on the next rebuild)
  - offer pages that are not in data/offers.json and are indexable (the bot wrote them without a record)
  - archived offers without an archive_reason (so nobody can tell later why an offer was taken down)
  - an ended offer still shown in the offers box of customs-calculator.html (tools/build_customs_deals.py)
  - offer titles that start with a leaked writing instruction (tools/fix_leaked_titles.py removes them on rebuild)
  - a page in the site root that does not let Google show its cover large (tools/image_preview.py adds the line on rebuild)
Run from the repo root:  python3 tools/check_guards.py
"""
import json, re, sys
from pathlib import Path
from wf_lib import norm_store, clean_title, is_evergreen
from inline_css import stale_pages
from image_preview import pages_without

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wafferna.com"

def local_path(url):
    p = url.replace(SITE, "").lstrip("/")
    if p == "" or p.endswith("/"):
        p += "index.html"
    return ROOT / p

def main():
    errors, warnings = [], []
    offers = json.loads((ROOT / "data/offers.json").read_text("utf-8"))
    known = {o["slug"] for o in offers}

    # 0) titles must not start with the caption model's own instruction ("يبدأ بالفائدة: ...")
    for o in offers:
        if clean_title(o.get("title", "")) != o.get("title", ""):
            warnings.append(f"leaked instruction in title of {o.get('slug')}: {o['title'][:40]}")

    # 1) sitemap must not list noindex pages. Ended Amazon offers kept in Google are the one short exception:
    #    the bot writes them back with noindex on each run and the rebuild workflow fixes them minutes later,
    #    so on the bot's own push that is a warning, not an error.
    sm = (ROOT / "sitemap.xml").read_text("utf-8")
    ever = {f'{SITE}/offers/{o["slug"]}.html' for o in offers if is_evergreen(o)}
    for url in re.findall(r"<loc>([^<]+)</loc>", sm):
        p = local_path(url)
        if p.exists() and 'name="robots" content="noindex' in p.read_text("utf-8", "ignore"):
            (warnings if url in ever else errors).append(f"sitemap lists a noindex page: {url}"
                                                         + (" (waits for tools/amazon_evergreen.py)" if url in ever else ""))

    # 2) active offers: page exists, indexable, canonical; non-Amazon offers need a price
    for o in offers:
        if o.get("archived"):
            continue
        slug = o["slug"]
        p = ROOT / "offers" / f"{slug}.html"
        if not p.exists():
            errors.append(f"active offer has no page: {slug}")
            continue
        t = p.read_text("utf-8", "ignore")
        if 'name="robots" content="noindex' in t:
            errors.append(f"active offer is marked noindex: {slug}")
        if f'rel="canonical" href="{SITE}/offers/{slug}.html"' not in t:
            errors.append(f"active offer has no canonical: {slug}")
        if o.get("price") is None and norm_store(o.get("store")) != "Amazon":
            errors.append(f"active non-Amazon offer without a price: {slug}")

    # 3) archived offers must say why they were archived
    for o in offers:
        if o.get("archived") and not o.get("archive_reason"):
            warnings.append(f"archived offer has no archive_reason: {o['slug']}")

    # 4) indexable offer pages that the data does not know about
    for p in sorted((ROOT / "offers").glob("offer-*.html")):
        if p.stem in known:
            continue
        if 'name="robots" content="noindex' not in p.read_text("utf-8", "ignore"):
            warnings.append(f"indexable offer page not in offers.json: {p.stem}")

    # 5) root pages carry style.css inside the page (a <link> holds the first paint back on mobile)
    for name, why in stale_pages():
        errors.append(f"{name} {why} (run python3 tools/inline_css.py)")

    # 6) the customs calculator's offers box must not show ended offers (a warning: the bot's own push archives
    #    offers first, and the rebuild workflow refreshes the box minutes later)
    ended = {o["slug"] for o in offers if o.get("archived")}
    box = (ROOT / "customs-calculator.html").read_text("utf-8").partition("<!--EXDEALS-->")[2].partition("<!--/EXDEALS-->")[0]
    for slug in sorted(set(re.findall(r'class="xd-t" href="/offers/([^"]+)\.html"', box)) & ended):
        warnings.append(f"customs-calculator.html shows an ended offer: {slug} (run python3 tools/build_customs_deals.py)")

    # 7) big covers in Google
    for name in pages_without():
        warnings.append(f"{name} has no max-image-preview line (run python3 tools/image_preview.py)")

    for w in warnings:
        print("WARN", w)
    for e in errors:
        print("ERROR", e)
    print(f"guards: {len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
