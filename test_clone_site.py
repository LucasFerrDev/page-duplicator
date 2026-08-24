import os
import unittest

from clone_site import local_path_for_url, normalize_url, parse_srcset, update_html


class CloneSiteHelpersTest(unittest.TestCase):
    def test_normalize_url(self):
        self.assertEqual(normalize_url("/app.css", "https://example.com/page"), "https://example.com/app.css")
        self.assertIsNone(normalize_url("data:image/png;base64,x", "https://example.com"))

    def test_external_local_path(self):
        result = local_path_for_url("https://cdn.example.net/a.css", "example.com")
        self.assertEqual(result, os.path.join("_external", "cdn.example.net", "a.css"))

    def test_srcset_and_html_rewrite(self):
        self.assertEqual(parse_srcset("a.png 1x, b.png 2x"), [("a.png", "1x"), ("b.png", "2x")])
        html = '<img src="a.png" srcset="a.png 1x, b.png 2x">'
        updated = update_html(html, {"a.png": "img/a.png", "b.png": "img/b.png"})
        self.assertIn('src="img/a.png"', updated)
        self.assertIn('srcset="img/a.png 1x, img/b.png 2x"', updated)


if __name__ == "__main__":
    unittest.main()
