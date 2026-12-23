"""Hidden pages: opened only by whoever has the link. Nothing on the site may lead to them, and they lead nowhere on the site.
A name ending in "/" in HIDDEN is the folder of a page. The root .html file of the same name only opens that page when the link
is typed without the last slash (Cloudflare sends /name to /name.html)."""
import re
import unittest
from pathlib import Path

from indexnow import HIDDEN, pick

ROOT = Path(__file__).resolve().parent.parent
LISTS = ["sitemap.xml", "llms.txt", "robots.txt", "posts.json"]
DIRS = [d for d in HIDDEN if d.endswith("/")]
DOORS = [d for d in HIDDEN if d.endswith(".html")]


class HiddenPagesTest(unittest.TestCase):
    def test_not_sent_to_search_engines(self):
        paths = [f"{d}index.html" for d in DIRS] + DOORS
        files = [(s, p) for s in "AMD" for p in paths] + [("A", "tips.html")]
        self.assertEqual(pick(files), ["https://wafferna.com/tips.html"])

    def test_noindex_and_no_way_back_to_the_site(self):
        for d in DIRS:
            for p in (ROOT / d).glob("*.html"):
                t = p.read_text("utf-8")
                self.assertRegex(t, r'<meta name="robots" content="noindex')
                for href in re.findall(r'<a\b[^>]*\bhref="([^"]*)"', t):
                    self.assertTrue(href.startswith("#") or (href.startswith("https://") and "wafferna" not in href), f"{p.name}: {href}")

    def test_link_works_without_the_last_slash(self):
        for d in DIRS:
            door = d.rstrip("/") + ".html"
            self.assertIn(door, DOORS)
            t = (ROOT / door).read_text("utf-8")
            self.assertRegex(t, r'<meta name="robots" content="noindex')
            self.assertIn(f'<meta http-equiv="refresh" content="0;url=/{d}">', t)
            self.assertEqual(re.findall(r'<a\b[^>]*\bhref="([^"]*)"', t), [f"/{d}"])

    def test_nothing_on_the_site_mentions_them(self):
        pages = [p for p in ROOT.glob("*.html") if p.name not in DOORS] + list((ROOT / "offers").glob("*.html")) + [ROOT / n for n in LISTS]
        for p in pages:
            t = p.read_text("utf-8", "ignore") if p.exists() else ""
            for d in DIRS:
                self.assertNotIn(d.rstrip("/"), t, f"{p.name} mentions {d}")


if __name__ == "__main__":
    unittest.main()
