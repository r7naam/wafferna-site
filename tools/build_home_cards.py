#!/usr/bin/env python3
"""Fill the homepage shelves ("رفوف الحارة", Dec 2026) with the newest offers.

  <!--HERO-->...<!--/HERO-->    first shelf: the newest 5 priced offers whose picture could be cut out
  <!--CARDS-->...<!--/CARDS-->  the shelves below it: the next N offers, newest first (default 20 = 5 rows of 4)

No offer is shown twice. The explained Amazon product pages (amazon-*.html) are part of the same feed, sorted by
date with the offers. Store names are normalised (أمازون -> Amazon). Product pictures come from
tools/product_cutouts.py, and the original JPG is used for any picture it could not prepare.
Run from the repo root:  python3 tools/build_home_cards.py [N]"""
import json, html, re, sys
from pathlib import Path
from wf_lib import norm_store, load_picks, fmt_price, is_deal, is_dropped
import product_cutouts

ROOT = Path(__file__).resolve().parent.parent
FIRST = 5
MIN_OFF = 10  # a smaller discount is not worth a label: the card shows the price only
E = lambda s: html.escape(str(s), quote=True)
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]+")
clean = lambda s: " ".join(EMOJI.sub("", str(s)).split()).rstrip("!").strip()
CART = '<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12.2a1 1 0 0 0 1 .8H18a1 1 0 0 0 1-.8L20.5 8H6"/></svg>'


def money(v):
    """39.95 -> 39 with a small raised .95, so the riyals are read first."""
    whole, _, cents = fmt_price(v).partition(".")
    whole = f"{int(whole):,}" if whole.isdigit() else whole
    return f'<bdi class="m">{whole}{f"<sup>.{cents}</sup>" if cents and cents != "00" else ""} <small>ر.س</small></bdi>'


def from_offer(o):
    price, old = o.get("price"), o.get("old_price")
    off = round((1 - price / old) * 100) if old and price and old > price else 0
    seo = o.get("seo") or {}
    return dict(date=o.get("created", ""), key=o["slug"], url=f'/offers/{o["slug"]}.html', store=norm_store(o["store"]),
                name=seo.get("title") or clean(o["title"]), alt=seo.get("alt") or clean(o["title"]), link=o["link"],
                price=price, old=old if off >= MIN_OFF else None, off=off,
                img=f'/offers/img/{o["slug"]}.jpg', far=o.get("image"), w=o.get("img_w", 720), h=o.get("img_h", 720))


def from_pick(k):
    return dict(date=k["date"], key="pick-" + Path(k["img"]).stem, url=k["page"], store="Amazon", name=k["title"],
                alt=k["alt"], link=k["link"], price=None, old=None, off=0, img=k["img"], far=None, w=k["w"], h=k["h"])


def local(x):
    return ROOT / x["img"].lstrip("/")


def picture(x, cuts, lead):
    c = cuts.get(x["key"])
    if c and (product_cutouts.OUT / f'{x["key"]}.webp').exists():
        kind, src, w, h = c["k"], f'/offers/img/cut/{x["key"]}.webp?v={c["v"]}', c["w"], c["h"]
    else:
        kind, w, h = "photo", x["w"], x["h"]
        src = x["img"] if local(x).exists() or not x["far"] else x["far"]
    # the first pictures of the first shelf are on screen at once (LCP): never lazy
    load = ' fetchpriority="high"' if lead == 0 else "" if lead is not None and lead < 3 else ' loading="lazy"'
    return kind, f'<img src="{E(src)}" width="{w}" height="{h}" alt="{E(x["alt"])}"{load} decoding="async">'


def card(x, cuts, lead=None):
    kind, img = picture(x, cuts, lead)
    if x["price"] is None:
        price = f'<p class="pr np">السعر في {E(x["store"])}</p>'
    else:
        sale = f'<s>{fmt_price(x["old"])}</s><span class="off">خصم {x["off"]}%</span>' if x["old"] else ""
        price = f'<p class="pr">{money(x["price"])}{sale}</p>'
    return (f'<article class="it"><a class="pic{" ph" if kind == "photo" else ""}" href="{x["url"]}" tabindex="-1" aria-hidden="true">{img}</a>'
            f'<div class="lb"><h3><a href="{x["url"]}">{E(x["name"])}</a></h3>{price}'
            f'<a class="buy" href="{E(x["link"])}" target="_blank" rel="sponsored nofollow noopener noreferrer" aria-label="{E(x["store"])}: {E(x["name"])}"><span>{E(x["store"])}</span>{CART}</a></div></article>')


def fill(t, mark, cards):
    a, b = t.index(f"<!--{mark}-->") + len(f"<!--{mark}-->"), t.index(f"<!--/{mark}-->")
    return t[:a] + "\n" + "\n".join(cards) + "\n" + t[b:]


def main(n=20):
    offers = [o for o in json.loads((ROOT / "data/offers.json").read_text("utf-8"))
              if not o.get("archived") and is_deal(o) and not is_dropped(o)]
    feed = [from_offer(o) for o in offers] + [from_pick(k) for k in load_picks()]
    feed.sort(key=lambda x: x["date"], reverse=True)
    feed = feed[:n + FIRST]
    cuts = product_cutouts.ensure({x["key"]: local(x) for x in feed if local(x).exists()})
    stands = [x for x in feed if x["price"] is not None and cuts.get(x["key"], {}).get("k") == "cut"]
    first = (stands + [x for x in feed if x not in stands])[:FIRST]
    rest = [x for x in feed if x not in first]
    p = ROOT / "index.html"
    t = p.read_text("utf-8")
    t = fill(t, "HERO", [card(x, cuts, i) for i, x in enumerate(first)])
    t = fill(t, "CARDS", [card(x, cuts) for x in rest])
    p.write_text(t, "utf-8", newline="\n")
    print(f"home: {len(first)} on the first shelf, {len(rest)} below (offers + amazon product pages)")


if __name__ == "__main__":
    main(*map(int, sys.argv[1:2]))
