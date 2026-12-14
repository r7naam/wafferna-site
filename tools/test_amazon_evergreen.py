import unittest
from amazon_evergreen import evergreen_page, sitemap_block, START, END
from wf_lib import is_evergreen

SEO = {"intro": "كلمة " * 160}
BASE = {"slug": "offer-amzB000TEST1", "store": "Amazon", "archived": True, "archive_reason": "bot", "link": "https://www.amazon.sa/dp/B000TEST1",
        "img_path": "offers/img/x.jpg", "seo": SEO, "created": "2026-11-29T00:58:00+00:00"}
PAGE = """<head>
<meta name="description" content="d">
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="https://wafferna.com/offers/offer-amzB000TEST1.html">
<script type="application/ld+json">{"@type": "Product", "name": "x", "offers": {"@type": "Offer", "price": "399.00"}}</script>
</head>
  <p class="meta">فريق Wafferna · 2026-11-29</p>
  <div class="box"><p class="note"><b>تنبيه:</b> هذا عرض قديم نُشر بتاريخ 2026-11-29 وقد انتهى أو تغيّر سعره. <a href="/offers/">أحدث العروض</a>.</p></div>
<div class="pbox">
    <span class="now">399 ر.س</span>
    <span class="note">سعر أمازون وقت نزول المنشور: 2026-11-29</span>
  </div>
  <div class="box"><p class="note"><b>سجل السعر:</b> السعر الآن أقل.</p></div>
  <p>السعر المعروض هو سعر أمازون وقت نزول المنشور (2026-11-29) وقد يتغير، فتأكد منه في صفحة المنتج قبل الشراء.</p>
"""

class Evergreen(unittest.TestCase):
    def test_eligible(self):
        self.assertTrue(is_evergreen(BASE))
        for change in ({"archived": False}, {"archive_reason": "dead"}, {"archive_reason": "unavailable"}, {"store": "AliExpress"},
                       {"seo": {"intro": "قصير"}}, {"img_path": None}, {"link": ""}):
            self.assertFalse(is_evergreen({**BASE, **change}), change)
        self.assertTrue(is_evergreen({**BASE, "store": "أمازون", "archive_reason": None}))

    def test_page(self):
        t = evergreen_page(PAGE, BASE)
        self.assertNotIn("noindex", t)
        self.assertIn('rel="canonical"', t)
        self.assertNotIn("399", t)
        self.assertNotIn('"offers"', t)
        self.assertNotIn("هذا عرض قديم", t)
        self.assertNotIn("سجل السعر", t)
        self.assertIn("نشرنا هذا المنتج بتاريخ 2026-11-29", t)
        self.assertIn("السعر والتوفر يحددهما المتجر", t)
        self.assertEqual(evergreen_page(t, BASE), t)  # idempotent

    def test_canonical_restored(self):
        page = PAGE.replace('<meta name="robots" content="noindex,follow">\n', "").replace(
            '<link rel="canonical" href="https://wafferna.com/offers/offer-amzB000TEST1.html">', '<meta name="robots" content="noindex,follow">')
        t = evergreen_page(page, BASE)
        self.assertNotIn("noindex", t)
        self.assertEqual(t.count('<link rel="canonical" href="https://wafferna.com/offers/offer-amzB000TEST1.html">'), 1)

    def test_sitemap_block(self):
        b = sitemap_block([BASE])
        self.assertTrue(b.startswith(START) and b.endswith(END))
        self.assertIn("<loc>https://wafferna.com/offers/offer-amzB000TEST1.html</loc><lastmod>2026-11-29</lastmod>", b)

if __name__ == "__main__":
    unittest.main()
