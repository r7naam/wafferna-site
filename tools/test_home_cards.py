"""Homepage shelves: cards, prices and the picture tool (build_home_cards.py, product_cutouts.py)."""
import tempfile, unittest
from pathlib import Path
import build_home_cards as h
import product_cutouts as pc

try:
    from PIL import Image, ImageDraw
except ImportError:  # the guards workflow has no Pillow
    Image = None

OFFER = dict(slug="offer-x", store="أمازون", title="منتج 🎉 تجربة!", link="https://www.amazon.sa/dp/X?tag=t&a=1", price=39.95, old_price=79.9, created="2026-12-28")


class Cards(unittest.TestCase):
    def test_price(self):
        self.assertIn('39<sup>.95</sup>', h.money(39.95))
        self.assertNotIn("sup", h.money(3799.0))
        self.assertIn("3,799", h.money(3799.0))

    def test_card(self):
        c = h.card(h.from_offer(OFFER), {})
        self.assertIn('rel="sponsored nofollow noopener noreferrer"', c)
        self.assertIn("tag=t&amp;a=1", c)
        self.assertIn("خصم 50%", c)
        self.assertIn('src="/offers/img/offer-x.jpg"', c)  # no prepared picture: the original one
        self.assertIn(">منتج تجربة<", c)

    def test_small_discount_and_no_price(self):
        self.assertNotIn("خصم", h.card(h.from_offer({**OFFER, "old_price": 41}), {}))
        self.assertIn("السعر في Amazon", h.card(h.from_offer({**OFFER, "price": None}), {}))

    def test_homepage_markers(self):
        t = (h.ROOT / "index.html").read_text("utf-8")
        for m in ("HERO", "CARDS", "HUBS"):
            self.assertEqual((t.count(f"<!--{m}-->"), t.count(f"<!--/{m}-->")), (1, 1), m)


@unittest.skipUnless(Image, "Pillow is not installed")
class Cutouts(unittest.TestCase):
    def test_kinds(self):
        im = Image.new("RGB", (200, 200), "white")
        ImageDraw.Draw(im).rectangle((60, 40, 140, 160), fill="navy")
        pic, kind = pc._cut(im)
        self.assertEqual((kind, pic.mode), ("cut", "RGBA"))
        self.assertLess(pic.height, 130)
        self.assertEqual(pc._cut(Image.new("RGB", (200, 200), "navy"))[1], "photo")
        self.assertEqual(pc._cut(Image.new("RGB", (200, 200), "white"))[1], "photo")

    def test_bad_picture_does_not_stop_the_build(self):
        with tempfile.TemporaryDirectory() as d:
            bad, old = Path(d) / "a.jpg", (pc.OUT, pc.INDEX)
            bad.write_bytes(b"not a picture")
            pc.OUT, pc.INDEX = Path(d) / "cut", Path(d) / "cut/index.json"
            try:
                self.assertEqual(pc.ensure({"a": bad}), {})
            finally:
                pc.OUT, pc.INDEX = old


if __name__ == "__main__":
    unittest.main()
