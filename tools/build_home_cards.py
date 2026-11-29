#!/usr/bin/env python3
"""Fill the homepage <!--CARDS-->...<!--/CARDS--> block with the newest N offers (default 21 = 7 rows of 3)
The explained Amazon product pages (amazon-*.html) are part of the same feed, sorted by date with the offers.
Store names are normalised (أمازون -> Amazon) so every card gets its store's badge and button colour.
Run from the repo root:  python3 tools/build_home_cards.py [N]"""
import json, html, sys
from pathlib import Path
from wf_lib import norm_store, store_key, load_picks, fmt_price, is_deal, is_dropped

ROOT = Path(__file__).resolve().parent.parent
N = int(sys.argv[1]) if len(sys.argv) > 1 else 21
E = lambda s: html.escape(str(s), quote=True)
EMOJI = __import__("re").compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]+")
clean = lambda s: " ".join(EMOJI.sub("", str(s)).split()).rstrip("!").strip()
CART = '<svg viewBox="0 0 24 24" width="19" height="19" aria-hidden="true"><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M2 3h3l2.6 12.2a1 1 0 0 0 1 .8H18a1 1 0 0 0 1-.8L20.5 8H6"/></svg>'
offers = [o for o in json.loads((ROOT / "data/offers.json").read_text("utf-8")) if not o.get("archived") and is_deal(o) and not is_dropped(o)]
offers.sort(key=lambda o: o.get("created", ""), reverse=True)

def card(o):
    s = norm_store(o["store"]); k = store_key(s)
    old = o.get("old_price")
    price = o.get("price")
    sale = bool(old and price and old > price)
    pill = f'<span class="pill">خصم {round((1 - price / old) * 100)}%</span>' if sale else ""
    oldh = f'<s class="old">{fmt_price(old)} ر.س</s>' if sale else ""
    prh = f'<div class="pr"><span class="price">{fmt_price(price)} ر.س</span>{oldh}</div>' if price is not None else ""
    u = f'/offers/{o["slug"]}.html'
    local = ROOT / "offers/img" / f'{o["slug"]}.jpg'
    src = f'/offers/img/{o["slug"]}.jpg' if local.exists() else (o.get("image") or f'/offers/img/{o["slug"]}.jpg')
    seo = o.get("seo") or {}
    alt = seo.get("alt") or clean(o["title"])
    name = seo.get("title") or clean(o["title"])
    return (f'<article class="deal"><a class="deal-img" href="{u}" tabindex="-1" aria-hidden="true"><img src="{E(src)}" width="{o.get("img_w",720)}" height="{o.get("img_h",720)}" alt="{E(alt)}" loading="lazy" decoding="async">{pill}</a>'
            f'<div class="deal-body"><span class="merchant" data-s="{E(k)}">{E(s)}</span><h3><a href="{u}">{E(name)}</a></h3>'
            f'{prh}'
            f'<a class="obtn st-{E(k)}" href="{E(o["link"])}" target="_blank" rel="sponsored nofollow noopener noreferrer"><span>{E(s)}</span>{CART}</a>'
            f'<a class="go" href="{u}">شوف التفاصيل</a></div></article>')

SRCSET = lambda k: f' srcset="{E(k["srcset"])}" sizes="(max-width:700px) 46vw, 300px"' if k["srcset"] else ""

def pick_card(k):
    u = k["page"]
    return (f'<article class="deal"><a class="deal-img" href="{u}" tabindex="-1" aria-hidden="true"><img src="{E(k["img"])}"{SRCSET(k)} width="{k["w"]}" height="{k["h"]}" alt="{E(k["alt"])}" loading="lazy" decoding="async"></a>'
            f'<div class="deal-body"><span class="merchant" data-s="amazon">Amazon</span><h3><a href="{u}">{E(k["title"])}</a></h3>'
            f'<a class="obtn st-amazon" href="{E(k["link"])}" target="_blank" rel="sponsored nofollow noopener noreferrer"><span>Amazon</span>{CART}</a>'
            f'<a class="go" href="{u}">شوف التفاصيل</a></div></article>')

def hero(o):
    """Featured ticket = the newest priced offer, so it always matches the first card of the feed."""
    s = norm_store(o["store"]); price = o.get("price"); old = o.get("old_price")
    sale = bool(old and price and old > price)
    seo = o.get("seo") or {}
    local = ROOT / "offers/img" / f'{o["slug"]}.jpg'
    src = f'/offers/img/{o["slug"]}.jpg' if local.exists() else (o.get("image") or f'/offers/img/{o["slug"]}.jpg')
    stub = f'<span class="t-prices"><span class="t-new">{fmt_price(price)} ر.س</span>' + (f'<s class="t-old">{fmt_price(old)} ر.س</s>' if sale else "") + "</span>"
    if sale: stub += f'<span class="t-pct">خصم {round((1 - price / old) * 100)}%</span>'
    return (f'<div class="hero-tk"><a class="ticket" href="/offers/{o["slug"]}.html"><span class="t-img"><img src="{E(src)}" width="{o.get("img_w",720)}" height="{o.get("img_h",720)}" alt="{E(seo.get("alt") or clean(o["title"]))}" decoding="async" fetchpriority="high"></span>'
            f'<span class="t-body"><span class="t-tag">أحدث إضافة · {E(s)}</span><b class="t-title">{E(seo.get("title") or clean(o["title"]))}</b></span><span class="t-stub">{stub}</span></a></div>')

p = ROOT / "index.html"
t = p.read_text("utf-8")
priced = [o for o in offers if o.get("price") is not None]
if priced and "<!--HERO-->" in t:
    a, b = t.index("<!--HERO-->") + len("<!--HERO-->"), t.index("<!--/HERO-->")
    t = t[:a] + hero(priced[0]) + t[b:]
picks = load_picks()
# one feed, newest first: offers by their created time, product pages by their page date
feed = [(o.get("created", ""), card(o)) for o in offers] + [(k["date"], pick_card(k)) for k in picks]
feed.sort(key=lambda x: x[0], reverse=True)
a, b = t.index("<!--CARDS-->") + len("<!--CARDS-->"), t.index("<!--/CARDS-->")
t = t[:a] + "\n" + "\n".join(h for _, h in feed[:N]) + "\n" + t[b:]
p.write_text(t, "utf-8")
print(f"{min(N, len(feed))} cards (offers + amazon product pages)")
