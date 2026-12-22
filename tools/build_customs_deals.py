#!/usr/bin/env python3
"""Fill the "عروض اليوم تحت حد الإعفاء الجمركي" box of customs-calculator.html (<!--EXDEALS-->...<!--/EXDEALS-->)
with 3 active AliExpress offers: the biggest discounts among the 12 newest ones that cost 5 to 900 riyals.

The box used to be filled by ~/update_home.py on the server. That job stopped on 2026-11-19 (it found two copies of
the site and gave up), so the box kept showing offers that had been archived for weeks (found 2026-12-22).
It is part of tools/rebuild_all.sh now, so it follows data/offers.json on every bot push and every daily link check.
Run from the repo root:  python3 tools/build_customs_deals.py
"""
import html, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import clean_title, fmt_price, is_dropped, store_key

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!--EXDEALS-->", "<!--/EXDEALS-->"
NEWEST, SHOW = 12, 3
MIN_PRICE, MAX_PRICE = 5, 900
E = lambda s: html.escape(str(s), quote=True)
CART = ('<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><circle cx="9" cy="20" r="1.4"/>'
        '<circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12.2a1 1 0 0 0 1 .8H18a1 1 0 0 0 1-.8L20.5 8H6"/></svg>')

def discount(o):
    price, old = o["price"], o.get("old_price")
    return 1 - price / old if old and old > price else 0

def choose(offers, has_image):
    """The offers to show: active, AliExpress, priced under the exemption limit, with a picture on the site."""
    pool = [o for o in offers if not o.get("archived") and not is_dropped(o)
            and store_key(o.get("store")) == "aliexpress" and o.get("link")
            and MIN_PRICE <= (o.get("price") or 0) < MAX_PRICE and has_image(o["slug"])]
    pool.sort(key=lambda o: o.get("created", ""), reverse=True)
    return sorted(pool[:NEWEST], key=discount, reverse=True)[:SHOW]

def short(t, n=60):
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[: n - 1].rstrip(" ،,") + "…"

def item(o):
    u, price, old = f'/offers/{o["slug"]}.html', o["price"], o.get("old_price")
    t = E(short((o.get("seo") or {}).get("title") or clean_title(o["title"])))
    was = f' <s>{fmt_price(old)} ر.س</s>' if discount(o) else ""
    return (f'<li class="xd"><a class="xd-img" href="{u}" tabindex="-1" aria-hidden="true">'
            f'<img src="/offers/img/{o["slug"]}.jpg" width="96" height="96" alt="" loading="lazy" decoding="async"></a>'
            f'<div class="xd-in"><a class="xd-t" href="{u}">{t}</a><div class="xd-p"><b>{fmt_price(price)} ر.س</b>{was}</div>'
            f'<div class="xd-b"><button type="button" class="xd-calc" data-p="{price}" aria-label="احسب إجمالي {t}">احسب الإجمالي</button>'
            f'<a class="obtn st-aliexpress" href="{E(o["link"])}" target="_blank" rel="sponsored nofollow noopener noreferrer">'
            f'<span>AliExpress</span>{CART}</a></div></div></li>')

def fill(page, body):
    a, b = page.index(START) + len(START), page.index(END)
    return page[:a] + "\n" + body + "\n" + page[b:]

def main():
    offers = json.loads((ROOT / "data/offers.json").read_text("utf-8"))
    picked = choose(offers, lambda slug: (ROOT / "offers/img" / f"{slug}.jpg").exists())
    if not picked:
        print("customs deals: no suitable active offer, box left as it is")
        return
    p = ROOT / "customs-calculator.html"
    old = p.read_text("utf-8")
    new = fill(old, "\n".join(item(o) for o in picked))
    if new != old:
        p.write_text(new, "utf-8", newline="\n")
    print(f"customs deals: {len(picked)} offers ({'updated' if new != old else 'no change'})")

if __name__ == "__main__":
    main()
