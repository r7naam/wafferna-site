#!/usr/bin/env python3
"""Search Console: a Product snippet must have offers, review or aggregateRating.
Offer pages without a price (Amazon items, announcements) are not products with an offer we can state,
so their JSON-LD becomes an Article instead of an invalid Product. Pages whose Product has an offer are untouched.
Idempotent. Run from the repo root:  python3 tools/fix_product_schema.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import ORG, ORG_REF, set_publisher, walk_schema
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wafferna.com"
by_slug = {o["slug"]: o for o in json.loads((ROOT / "data/offers.json").read_text("utf-8"))}
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)

def article(j, o):
    out = {"@context": "https://schema.org", "@type": "Article", "headline": j.get("name", ""),
           "description": j.get("description", ""), "url": j.get("url", ""), "mainEntityOfPage": j.get("url", ""),
           "inLanguage": j.get("inLanguage", "ar"), "image": j.get("image", [])}
    if j.get("keywords"): out["keywords"] = j["keywords"]
    if o.get("created"): out["datePublished"] = o["created"]
    if o.get("updated") or o.get("created"): out["dateModified"] = o.get("updated") or o["created"]
    out["publisher"] = ORG; out["author"] = ORG_REF
    return out

n = pub = 0
for p in sorted((ROOT / "offers").glob("offer-*.html")):
    t = p.read_text("utf-8")
    converted = [False]
    def fix(m):
        try: j = json.loads(m.group(2))
        except ValueError: return m.group(0)
        if isinstance(j, dict) and j.get("@type") == "Product" and not any(k in j for k in ("offers", "review", "aggregateRating")):
            converted[0] = True
            return m.group(1) + json.dumps(article(j, by_slug.get(p.stem, {})), ensure_ascii=False) + m.group(3)
        # the offers bot writes its own publisher shape; point it at the shared Organization @id
        # so every offer page joins the same publisher entity as the rest of the site
        if walk_schema(j, set_publisher):
            return m.group(1) + json.dumps(j, ensure_ascii=False) + m.group(3)
        return m.group(0)
    new = LD.sub(fix, t)
    if new != t:
        p.write_text(new, "utf-8")
        n += converted[0]; pub += (not converted[0])
print(f"product schema without offer -> Article: {n} pages; publisher identity normalised: {pub} pages")
