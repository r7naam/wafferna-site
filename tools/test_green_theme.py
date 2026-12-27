import unittest

import green_theme as g


class GreenTheme(unittest.TestCase):
    OLD = ('<meta name="theme-color" content="#F4F3EE"><link rel="stylesheet" href="/style.css?v=33">'
           '<style>.obtn:hover{background:#8f4326}.obtn.st-amazon{background:#131921;color:#fff}'
           '.sdot.st-amazon{background:#131921}.p{background:#423A33}.t{color:#423A33;border:1px solid rgba(66,58,51,.2)}</style>')

    def test_bot_page_turns_green(self):
        t = g.recolor(self.OLD)
        self.assertIn('content="#EDF3DC"', t)
        self.assertIn("style.css?v=" + g.CSS_VERSION, t)
        self.assertIn(".obtn.st-amazon{background:#1F6B4A", t)
        self.assertIn(".sdot.st-amazon{background:#131921", t)  # the small store badge keeps the store's colour
        self.assertIn(".p{background:#17523A}", t)
        self.assertIn(".t{color:#20362A;border:1px solid rgba(32,54,42,.2)}", t)

    def test_idempotent(self):
        t = g.recolor(self.OLD)
        self.assertEqual(t, g.recolor(t))

    def test_new_colours_are_not_old_ones(self):
        self.assertFalse({v.lower() for v in g.COLORS.values()} & set(g.COLORS))

    def test_offers_index_is_covered_but_homepage_is_not(self):
        pages = g.pages()
        self.assertIn(g.ROOT / "offers" / "index.html", pages)
        self.assertNotIn(g.ROOT / "index.html", pages)


if __name__ == "__main__":
    unittest.main()
