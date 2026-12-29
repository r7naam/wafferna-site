import unittest

from wf_lib import add_hub_links

MENU = ('<ul class="dr-sub"><li><a href="/customs-calculator.html">x</a></li>'
        '<li><a href="/shipment-tracking.html">تتبع الشحنات</a></li></ul>'
        '<li><a href="/white-friday-11-11-2026.html">الجمعة البيضاء و11.11</a></li>')


class MenuTest(unittest.TestCase):
    def test_bill_calculators_and_season_once(self):
        out = add_hub_links(MENU)
        for u in ("electricity-bill-2027-saudi", "water-bill-2027-saudi", "where-to-complain-saudi", "ramadan-offers-2027"):
            self.assertEqual(out.count(f'href="/{u}.html"'), 1)
        self.assertEqual(out.count('href="/consumer-rights-saudi.html#comp"'), 1)
        self.assertNotIn("white-friday-11-11-2026", out)
        self.assertEqual(add_hub_links(out), out)


if __name__ == "__main__":
    unittest.main()
