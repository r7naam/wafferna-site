#!/usr/bin/env python3
"""Numbers for aliexpress-real-cost-report.html, from the AliExpress offers in data/offers.json.

Run from the repo root:  python3 tools/build_cost_report.py [START END]   (dates YYYY-MM-DD, inclusive)
Writes data/aliexpress-cost-report.csv (Excel-friendly UTF-8 with BOM, no affiliate links) and prints the
figures the page quotes. The page text is written by hand from that output, so re-run with the same dates to
check it, or with new dates for the next edition and update the page.

The cost model is the one in customs-calculator.html, for a personal e-commerce shipment under 1000 SAR:
  - no customs duty (ZATCA: personal purchases under 1000 SAR including shipping and insurance)
  - 15 SAR customs declaration fee (ZATCA Fees Rules on Customs Services, board decision 03-03-24, from 6 Oct 2024)
  - 15% VAT on price + fee (ZATCA: VAT is charged on every amount in the declaration, the declaration fee included)
Assumes one item per shipment and shipping free or included in the price. Offers of 1000 SAR or more are left out
(their customs duty depends on the product).
"""
import csv, json, statistics as st, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FEE, VAT, LIMIT = 15.0, 0.15, 1000.0
BANDS = [(0, 25), (25, 50), (50, 100), (100, 250), (250, 1000)]


def total(p):
    return (p + FEE) * (1 + VAT)


def extra(p):
    return total(p) / p - 1


def offers(start, end):
    data = json.loads((ROOT / "data/offers.json").read_text("utf-8"))
    out = []
    for o in data:
        day = (o.get("created") or "")[:10]
        if o.get("store") == "AliExpress" and o.get("price") and start <= day <= end:
            out.append(o)
    return sorted(out, key=lambda o: o["created"])


def main():
    start, end = (sys.argv[1], sys.argv[2]) if len(sys.argv) == 3 else ("2026-11-01", "2026-12-11")
    allo = offers(start, end)
    rows = [o for o in allo if o["price"] < LIMIT]
    ps = [o["price"] for o in rows]

    with open(ROOT / "data/aliexpress-cost-report.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["رقم العرض", "تاريخ النشر", "السعر المعروض (ريال)", "السعر قبل الخصم (ريال)",
                    "رسم البيان الجمركي (ريال)", "ضريبة القيمة المضافة 15% (ريال)", "الإجمالي التقريبي (ريال)",
                    "الزيادة على السعر (%)", "صفحة العرض في وفّرنا"])
        for o in rows:
            p = o["price"]
            w.writerow([o["id"], o["created"][:10], f"{p:.2f}", f"{o['old_price']:.2f}" if o.get("old_price") else "",
                        f"{FEE:.2f}", f"{(p + FEE) * VAT:.2f}", f"{total(p):.2f}", f"{extra(p) * 100:.1f}",
                        f"https://wafferna.com/offers/{o['slug']}.html"])

    med = st.median(ps)
    disc = [o for o in rows if o.get("old_price") and o["old_price"] > o["price"]]
    adv = [(o["old_price"] - o["price"]) / o["old_price"] for o in disc]
    eff = [(o["old_price"] - o["price"]) / (o["old_price"] + FEE) for o in disc]
    big = [(a, e) for a, e in zip(adv, eff) if a >= 0.5]
    r = {
        "period": [start, end], "offers_all": len(allo), "offers_used": len(rows),
        "left_out_1000_plus": [o["price"] for o in allo if o["price"] >= LIMIT],
        "median_price": round(med, 2), "median_total": round(total(med), 2),
        "median_extra_sar": round(st.median(total(p) - p for p in ps), 2),
        "median_extra_pct": round(st.median(extra(p) for p in ps) * 100, 1),
        "share_extra_50_plus": round(sum(extra(p) >= .5 for p in ps) / len(ps) * 100, 1),
        "share_extra_100_plus": round(sum(extra(p) >= 1 for p in ps) / len(ps) * 100, 1),
        "count_extra_50_plus": sum(extra(p) >= .5 for p in ps),
        "count_extra_100_plus": sum(extra(p) >= 1 for p in ps),
        "bands": [{"band": f"{lo}-{hi}", "n": len(b), "share": round(len(b) / len(ps) * 100),
                   "median_extra_pct": round(st.median(extra(p) for p in b) * 100)}
                  for lo, hi in BANDS for b in [[p for p in ps if lo <= p < hi]] if b],
        "price_for_extra_pct": {x: round(FEE * (1 + VAT) / (x / 100 - VAT), 1) for x in (100, 50, 30, 20)},
        "fees_sum": round(sum(total(p) - p for p in ps), 2), "prices_sum": round(sum(ps), 2),
        "discounts_n": len(disc), "median_advertised_discount": round(st.median(adv) * 100, 1),
        "median_effective_discount": round(st.median(eff) * 100, 1),
        "advertised_50_plus": len(big), "of_those_effective_under_50": sum(e < .5 for a, e in big),
        "bundle_5_median": {"separate": round(5 * total(med), 2), "one_shipment": round(total(5 * med), 2),
                            "saving": round(5 * total(med) - total(5 * med), 2)},
    }
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
