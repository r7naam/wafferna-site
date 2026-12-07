import unittest

from prune_sitemap_noindex import prune

SM = """<urlset>
  <url><loc>https://wafferna.com/</loc><lastmod>2026-12-08</lastmod></url>
  <!-- OFFERS:START -->
  <url><loc>https://wafferna.com/offers/offer-1.html</loc><lastmod>2026-12-07</lastmod></url>
  <!-- OFFERS:END -->
  <url><loc>https://wafferna.com/tips.html</loc><lastmod>2026-11-20</lastmod></url>
  <url><loc>https://wafferna.com/offers/offer-2.html</loc><lastmod>2026-12-07</lastmod><image:image><image:loc>https://wafferna.com/offers/img/offer-2.jpg</image:loc></image:image></url>
  <url><loc>https://wafferna.com/offers/offer-3.html</loc><lastmod>2026-12-07</lastmod></url>
</urlset>
"""


class PruneTest(unittest.TestCase):
    def test_removes_noindex_offers_outside_bot_block_only(self):
        dead = {"offers/offer-1.html", "offers/offer-2.html"}
        out, removed = prune(SM, lambda rel: rel in dead)
        self.assertEqual(removed, ["offers/offer-2.html"])
        self.assertIn("offer-1.html", out)  # inside the bot block: left to the bot
        self.assertNotIn("offer-2.html", out)
        self.assertIn("offer-3.html", out)  # still indexable
        self.assertIn("tips.html", out)

    def test_no_change_when_nothing_is_noindex(self):
        out, removed = prune(SM, lambda rel: False)
        self.assertEqual(out, SM)
        self.assertEqual(removed, [])


if __name__ == "__main__":
    unittest.main()
