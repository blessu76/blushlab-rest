"""Regression: every page's og:image / twitter:image points at a real file in this repo.

The share image URL is built from SITE + OG_IMAGE (scripts/build_site.py). If the file is missing from the
repo (as assets/og-image.png once was), every page advertises a 404 to crawlers and social cards — this test
walks the committed pages, maps each self-hosted share image back to a repo path and asserts it exists.
Also checks that the language switcher keeps the current ?query#hash when it changes language.
"""
import re
import unittest
from urllib.parse import urlsplit

from helpers import REPO, bs

SKIP = ("tests", "scripts", "docs", "ops", "content", "assets", "vendor") + tuple(bs.redirects.LEGACY_REDIRECTS)
SHARE = re.compile(r'<meta (?:property="og:image"|name="twitter:image") content="([^"]+)"')


def pages():
    for p in sorted(REPO.rglob("*.html")):
        rel = p.relative_to(REPO).parts
        if rel[0] in SKIP:
            continue
        yield str(p.relative_to(REPO)), p.read_text(encoding="utf-8")


def repo_file_for(url):
    """Self-hosted URL -> repo path, or None when it is another origin."""
    parts = urlsplit(url)
    if "%s://%s" % (parts.scheme, parts.netloc) != bs.SITE:
        return None
    return REPO / parts.path.lstrip("/")


class ShareImage(unittest.TestCase):
    def test_every_page_has_a_share_image(self):
        n = 0
        for f, h in pages():
            for url in SHARE.findall(h):
                self.assertTrue(url.startswith(bs.SITE + "/"), "%s: %s" % (f, url))
                n += 1
        self.assertGreater(n, 50)

    def test_share_image_file_exists_in_repo(self):
        checked = set()
        for f, h in pages():
            for url in SHARE.findall(h):
                target = repo_file_for(url)
                if target is None:
                    continue
                checked.add(url)
                self.assertTrue(target.is_file(), "%s: og:image %s has no file (%s)" % (f, url, target))

    def test_share_image_is_the_og_png_1200x630(self):
        # the one share image the builder emits, and it must be a real 1200x630 PNG (PNG IHDR, big-endian)
        self.assertTrue((REPO / "assets" / "og-image.png").is_file())
        raw = (REPO / "assets" / "og-image.png").read_bytes()
        self.assertEqual(raw[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(raw[12:16], b"IHDR")
        width = int.from_bytes(raw[16:20], "big")
        height = int.from_bytes(raw[20:24], "big")
        self.assertEqual((width, height), (1200, 630))

    def test_og_image_url_is_the_one_builder_declares(self):
        for f, h in pages():
            for url in SHARE.findall(h):
                self.assertEqual(url, bs.SITE + bs.OG_IMAGE, f)


class LangSwitchTail(unittest.TestCase):
    def test_switch_keeps_query_and_hash(self):
        # the onchange handler in every page concatenates location.search to the target and keeps location.hash
        for f, h in pages():
            if "/privacy/" in "/" + f:
                continue  # kit privacy page has its own layout
            m = re.search(r"<select[^>]*onchange=\"([^\"]*)\"", h)
            self.assertIsNotNone(m, "%s: no onchange on the language select" % f)
            onchange = m.group(1)
            self.assertIn("l.search", onchange, f)  # l = location
            self.assertIn("l.hash", onchange, f)

    def test_kit_and_page_agree_on_the_tail_rule(self):
        # both the inline handler and ipe-lang.js must carry the same ?query#hash rule (kit version skew guard)
        js = (REPO / "assets" / "ipe-lang.js").read_text(encoding="utf-8")
        self.assertIn("loc.search", js)
        self.assertIn("loc.hash", js)


if __name__ == "__main__":
    unittest.main()
