"""Hidden pages: opened only by whoever has the link. Nothing on the site may lead to them, and they lead nowhere on the site."""
import re
import unittest
from pathlib import Path

from indexnow import HIDDEN, pick

ROOT = Path(__file__).resolve().parent.parent
LISTS = ["sitemap.xml", "llms.txt", "robots.txt", "posts.json"]


class HiddenPagesTest(unittest.TestCase):
    def test_not_sent_to_search_engines(self):
        files = [("A", f"{d}index.html") for d in HIDDEN] + [("D", f"{d}index.html") for d in HIDDEN] + [("A", "tips.html")]
        self.assertEqual(pick(files), ["https://wafferna.com/tips.html"])

    def test_noindex_and_no_way_back_to_the_site(self):
        for d in HIDDEN:
            for p in (ROOT / d).glob("*.html"):
                t = p.read_text("utf-8")
                self.assertRegex(t, r'<meta name="robots" content="noindex')
                for href in re.findall(r'<a\b[^>]*\bhref="([^"]*)"', t):
                    self.assertTrue(href.startswith("#") or (href.startswith("https://") and "wafferna" not in href), f"{p.name}: {href}")

    def test_nothing_on_the_site_mentions_them(self):
        pages = list(ROOT.glob("*.html")) + list((ROOT / "offers").glob("*.html")) + [ROOT / n for n in LISTS]
        for p in pages:
            t = p.read_text("utf-8", "ignore") if p.exists() else ""
            for d in HIDDEN:
                self.assertNotIn(d.rstrip("/"), t, f"{p.name} mentions {d}")


if __name__ == "__main__":
    unittest.main()
