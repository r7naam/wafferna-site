#!/usr/bin/env python3
"""Link every offer page to its store's guide hub (run by tools/rebuild_all.sh). Idempotent.

The offer pages are the biggest group of pages on the site (about 270 under offers/), but none of them linked to
the two store hubs added in December 2026 (amazon-saudi-guide.html, aliexpress-saudi-guide.html), so the hubs got
almost no internal links from them and the offer pages sent no reader to the guide that answers "how do I buy
this safely?". This adds one short box after the disclosure on every offer page:
  Amazon offers     -> /amazon-saudi-guide.html
  AliExpress offers -> /aliexpress-saudi-guide.html
and the same box to the explained Amazon product pages in the repo root (amazon-*.html, see wf_lib.load_picks).
It also puts the two hub links in the side menu of every page under offers/ (wf_lib.add_hub_links).

The offers bot on the server rewrites every offer page on each run. Its own template carries the same box and
menu links (wafferna-bots: server-patches/apply_offer_guides.py), byte for byte the same as GUIDE_BOX here, so this
script changes nothing on a page the patched bot wrote. On a page written before that patch, or by an unpatched bot,
it adds them a few minutes after the bot's push. Keep GUIDE_BOX and the store names in step with that patch.
Redirect stubs (no store tag) are left alone. Run from the repo root:  python3 tools/link_offer_guides.py
"""
import re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import ROOT, add_hub_links, load_picks

LF = chr(10)  # keep the repo's LF line endings when this runs on Windows
START, END = "<!-- guide:start -->", "<!-- guide:end -->"
BLOCK_RX = re.compile(r"\n[ ]*" + re.escape(START) + r".*?" + re.escape(END), re.S)

GUIDES = {
    "Amazon": ('<b>تشتري من أمازون السعودية؟</b> مدة التوصيل والإرجاع وبرايم، من الطلب إلى الاسترجاع، في '
               '<a href="/amazon-saudi-guide.html">دليل أمازون السعودية</a>.'),
    "AliExpress": ('<b>أول مرة تطلب من علي إكسبرس؟</b> الجمارك ومدة التوصيل وتتبع الشحنة والنزاع، من الطلب إلى الاستلام، في '
                   '<a href="/aliexpress-saudi-guide.html">دليل علي إكسبرس في السعودية</a>.'),
}


def guide_store(store):
    """'Amazon' / 'أمازون' / 'amazon.sa' -> 'Amazon'; 'AliExpress' / 'علي اكسبرس' -> 'AliExpress'; else ''."""
    s = " ".join(str(store or "").split()).lower()
    if "amazon" in s or "أمازون" in s or "امازون" in s:
        return "Amazon"
    if "aliexpress" in s or "ali express" in s or "اكسبرس" in s or "إكسبرس" in s:
        return "AliExpress"
    return ""


def guide_box(store):
    """The box for one store (the exact HTML the patched offers bot writes), or '' for other stores."""
    key = guide_store(store)
    return f'{START}<div class="box"><p class="note">{GUIDES[key]}</p></div>{END}' if key else ""


ANCHORS = ("\n  <h2>عروض أخرى</h2>", '\n  <p style="margin-top:20px"><a href="/offers/">', "\n  <!-- picks:start -->", "\n</main>")


def add_guide(t, store):
    """Page text with exactly one guide box for this store, after the disclosure (before "عروض أخرى")."""
    base = BLOCK_RX.sub("", t)
    box = guide_box(store)
    if not box:
        return base
    for a in ANCHORS:
        i = base.find(a)
        if i >= 0 and base.find("<main") < i:
            return base[:i] + "\n  " + box + base[i:]
    return base


TAG_RX = re.compile(r'<span class="tag">([^<]*)</span>')


def main():
    changed = boxed = 0
    for p in sorted((ROOT / "offers").glob("*.html")):
        t = p.read_text("utf-8")
        new = add_hub_links(t)
        m = TAG_RX.search(new)
        if p.name.startswith("offer-") and m and "<main" in new:
            new = add_guide(new, m.group(1))
            boxed += START in new
        if new != t:
            p.write_text(new, "utf-8", newline=LF)
            changed += 1
    for pk in load_picks():
        p = ROOT / pk["page"].lstrip("/")
        t = p.read_text("utf-8")
        new = add_guide(t, "Amazon")
        boxed += START in new
        if new != t:
            p.write_text(new, "utf-8", newline=LF)
            changed += 1
    print(f"link_offer_guides: guide box on {boxed} pages, {changed} files updated")


if __name__ == "__main__":
    main()
