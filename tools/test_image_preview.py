import unittest

from wf_lib import LARGE_IMAGE, allow_large_image

PAGE = '<html><head><title>x</title><link rel="canonical" href="https://wafferna.com/a.html"><style></style></head><body></body></html>'


class ImagePreviewTest(unittest.TestCase):
    def test_line_goes_after_the_canonical_once(self):
        out = allow_large_image(PAGE)
        self.assertEqual(out.count(LARGE_IMAGE), 1)
        self.assertIn('a.html">\n' + LARGE_IMAGE + "<style>", out)
        self.assertEqual(allow_large_image(out), out)

    def test_hidden_pages_keep_their_noindex_line(self):
        hidden = PAGE.replace("<style>", '<meta name="robots" content="noindex,follow"><style>')
        self.assertEqual(allow_large_image(hidden), hidden)

    def test_a_robots_word_in_the_body_does_not_count(self):
        body = PAGE.replace("<body>", '<body><p>name="robots"</p>')
        self.assertIn(LARGE_IMAGE, allow_large_image(body))


if __name__ == "__main__":
    unittest.main()
