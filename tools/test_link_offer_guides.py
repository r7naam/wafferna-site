import unittest

from link_offer_guides import START, END, add_guide, guide_box, guide_store

PAGE = """<main class="wrap article">
  <span class="tag">{store}</span>
  <div class="box">
    <p class="note"><b>إفصاح:</b> رابط تسويقي.</p>
  </div>
  <h2>عروض أخرى</h2><ul class="rel-list"><li>x</li></ul>
  <p style="margin-top:20px"><a href="/offers/">كل العروض</a></p>
</main>
"""


class GuideTest(unittest.TestCase):
    def test_store_names(self):
        for s in ("Amazon", "أمازون", " amazon.sa ", "امازون السعودية"):
            self.assertEqual(guide_store(s), "Amazon")
        for s in ("AliExpress", "علي اكسبرس", "علي إكسبرس"):
            self.assertEqual(guide_store(s), "AliExpress")
        self.assertEqual(guide_store("Shein"), "")
        self.assertEqual(guide_box("Shein"), "")

    def test_box_after_disclosure_and_idempotent(self):
        t = PAGE.format(store="AliExpress")
        once = add_guide(t, "AliExpress")
        self.assertEqual(once.count(START), 1)
        self.assertIn('href="/aliexpress-saudi-guide.html"', once)
        self.assertLess(once.index("إفصاح"), once.index(START))
        self.assertLess(once.index(END), once.index("عروض أخرى"))
        self.assertEqual(add_guide(once, "AliExpress"), once)

    def test_same_bytes_as_the_bot_template(self):
        # the patched offers bot writes "  " + guide_box(store) + "\\n  " right before "<h2>عروض أخرى</h2>"
        t = PAGE.format(store="Amazon")
        bot = t.replace("  <h2>عروض أخرى</h2>", "  " + guide_box("Amazon") + "\n  <h2>عروض أخرى</h2>")
        self.assertEqual(add_guide(t, "Amazon"), bot)
        self.assertEqual(add_guide(bot, "Amazon"), bot)

    def test_without_related_list(self):
        t = PAGE.format(store="Amazon").replace('  <h2>عروض أخرى</h2><ul class="rel-list"><li>x</li></ul>\n', "")
        out = add_guide(t, "Amazon")
        self.assertIn('href="/amazon-saudi-guide.html"', out)
        self.assertLess(out.index(END), out.index("كل العروض"))

    def test_other_store_loses_old_box(self):
        boxed = add_guide(PAGE.format(store="Amazon"), "Amazon")
        self.assertNotIn(START, add_guide(boxed, "Shein"))


if __name__ == "__main__":
    unittest.main()
