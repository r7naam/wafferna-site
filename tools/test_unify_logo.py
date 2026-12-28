import re
import unittest

import unify_logo as u
from green_theme import ROOT, pages


class UnifyLogo(unittest.TestCase):
    BOT = ('<a class="sh-logo" href="/" aria-label="x"><img class="mk" src="/logo.png" alt="" width="52" height="30">'
           '<img src="/wordmark-dark.png" alt="Wafferna" width="176" height="30"></a>'
           '<a class="dr-lg" href="/" aria-label="y"><img class="mk" src="/logo.png" alt="" width="58" height="34">'
           '<img src="/wordmark-light.png" alt="Wafferna" width="200" height="34"></a>'
           '<script>{"logo":"https://wafferna.com/logo.png"}</script>')

    def test_bot_page_gets_the_homepage_logo(self):
        t = u.unify(self.BOT)
        self.assertIn(u.MARK, t)
        self.assertIn(u.WORD, t)
        self.assertIn(u.LIGHT, t)
        self.assertNotIn('src="/logo.png"', t)
        self.assertIn('href="/" aria-label="x"', t)
        self.assertIn('https://wafferna.com/logo.png', t)  # structured data keeps its file

    def test_idempotent(self):
        t = u.unify(self.BOT)
        self.assertEqual(t, u.unify(t))

    def test_same_files_as_the_homepage(self):
        home = (ROOT / "index.html").read_text("utf-8")
        self.assertIn(f'src="{u.MARK}"', home)
        self.assertIn(f'src="{u.WORD}"', home)

    def test_root_pages_carry_the_new_logo(self):
        # offers/ is left out: the bot's own push may carry the older header until the rebuild runs
        old = [p.name for p in pages() if p.parent == ROOT and u.unify(p.read_text("utf-8")) != p.read_text("utf-8")]
        self.assertEqual(old, [])


if __name__ == "__main__":
    unittest.main()
