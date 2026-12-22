import unittest

from build_customs_deals import choose, fill, item


def offer(n, **kw):
    return {"slug": f"offer-{n}", "title": f"منتج {n}", "store": "AliExpress", "link": f"https://s.click.aliexpress.com/e/_{n}",
            "price": 50.0, "old_price": 100.0, "created": f"2026-12-{n:02d}T00:00:00+00:00", **kw}


class CustomsDealsTest(unittest.TestCase):
    def slugs(self, offers, has_image=lambda s: True):
        return [o["slug"] for o in choose(offers, has_image)]

    def test_unsuitable_offers_never_show(self):
        bad = [offer(1, archived=True), offer(2, price=950.0, old_price=1200.0), offer(3, price=None),
               offer(4, store="Amazon"), offer(5, link=""), offer(6, price=2.0)]
        self.assertEqual(self.slugs(bad + [offer(7)]), ["offer-7"])
        self.assertEqual(self.slugs([offer(8)], has_image=lambda s: False), [])

    def test_biggest_discount_among_the_newest(self):
        offers = [offer(n, old_price=100.0 + n) for n in range(2, 14)] + [offer(1, old_price=5000.0)]
        self.assertEqual(self.slugs(offers), ["offer-13", "offer-12", "offer-11"])  # offer-1 is older than the newest 12

    def test_item_and_fill(self):
        h = item(offer(9, title='ابدأ بأهم ميزة في المنتج حسب عنوانه: مصباح "ليلي"'))
        self.assertIn("مصباح &quot;ليلي&quot;", h)
        self.assertNotIn("أهم ميزة", h)
        self.assertIn('data-p="50.0"', h)
        self.assertNotIn("<s>", item(offer(9, old_price=None)))
        self.assertEqual(fill("a<!--EXDEALS-->\nold\n<!--/EXDEALS-->b", "new"), "a<!--EXDEALS-->\nnew\n<!--/EXDEALS-->b")


if __name__ == "__main__":
    unittest.main()
