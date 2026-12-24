"""Ecosystem top bar: same canonical nav on every page of the AMFE site, at the very top."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"

CANON = [
    ("https://flumos1.github.io/Research-Systems/", "Портал"),
    ("https://flumos1.github.io/MLO-site/", "ИВМ"),
    ("https://flumos1.github.io/Word-economic-model-/", "AMFE"),
    ("https://flumos1.github.io/DREAM-site/", "DREAM"),
    ("https://flumos1.github.io/QuoteSpring/", "QuoteSpring"),
    ("https://flumos1.github.io/QuoteSpring-Data-Terminal/", "Data Terminal"),
    ("https://flumos1.github.io/Data-Catalog/", "Catalog"),
    ("https://flumos1.github.io/MLO-Conflict-Map/", "Conflict Map"),
]


class EcosystemTopBarTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.relative_to(SITE).as_posix(): p.read_text(encoding="utf-8")
                     for p in sorted(SITE.rglob("*.html"))}

    def test_every_page_has_single_canonical_nav(self):
        for rel, s in self.pages.items():
            self.assertEqual(s.count('class="ecosystem-global"'), 1, rel)
            m = re.search(r'<nav class="ecosystem-global"[^>]*>(.*?)</nav>', s, re.S)
            self.assertIsNotNone(m, rel)
            links = re.findall(r'<a href="([^"]+)">([^<]+)</a>', m.group(1))
            self.assertEqual(links, CANON, rel)

    def test_nav_is_at_the_top_of_body(self):
        for rel, s in self.pages.items():
            b = re.search(r'<body\b[^>]*>', s)
            self.assertIsNotNone(b, rel)
            n = s.find('<nav class="ecosystem-global"')
            self.assertGreaterEqual(n, b.end(), rel)
            between = s[b.end():n]
            # only the scoped style block may precede the nav
            self.assertTrue(between.strip() == "" or "eco-global-style" in between, rel)

    def test_no_duplicate_ecosystem_link_bar(self):
        """No second (legacy) ecosystem bar may remain: one canonical top bar only."""
        for rel, s in self.pages.items():
            self.assertEqual(s.count("https://flumos1.github.io/Research-Systems/"), 1, rel)
            self.assertNotIn('class="eco"', s, rel)

    def test_old_ecosystem_nav_removed_and_css_present(self):
        for rel, s in self.pages.items():
            self.assertIsNone(re.search(r'class="ecosystem"', s), rel)
            self.assertIn(".ecosystem-global{", s, rel)
            self.assertIn("border-bottom:1px solid #31516d", s, rel)


if __name__ == "__main__":
    unittest.main()
