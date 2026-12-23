"""Language switcher: RU<->EN links point to the matching page, no auto-redirect loops."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


def counterpart(rel: str):
    if rel == "map/index.html":
        return "map/index-en.html"
    if rel == "map/index-en.html":
        return "map/index.html"
    if rel.startswith("en/"):
        target = "../" + rel[3:]
        return target if (SITE / rel[3:]).is_file() else None
    if rel.startswith("business/en/"):
        target = "../" + rel[len("business/en/"):]
        return target if (SITE / rel.replace("business/en/", "business/")).is_file() else None
    if rel.startswith("business/"):
        target = "en/" + rel[len("business/"):]
        return target if (SITE / "business" / "en" / rel[len("business/"):]).is_file() else None
    target = "en/" + rel
    return target if (SITE / target).is_file() else None


class LanguageSwitchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {p.relative_to(SITE).as_posix(): p.read_text(encoding="utf-8")
                     for p in sorted(SITE.rglob("*.html"))}

    def test_no_auto_redirect_loop(self):
        # the old script redirected RU pages back to EN whenever localStorage held 'en';
        # only the explicit eco-prefs bridge (arrival with ?eco_lang=…) may navigate
        eco = re.compile(r'<script id="eco-prefs">.*?</script>', re.S)
        for rel, s in self.pages.items():
            plain = eco.sub('', s)
            self.assertNotIn("location.replace", plain, rel)
            self.assertNotIn("location.href", plain, rel)

    def test_switcher_targets_matching_counterpart(self):
        checked = 0
        for rel, s in self.pages.items():
            m = re.search(r'<div[^>]*class="lang-switch"[^>]*>.*?</div>', s, re.S)
            if not m:
                continue
            lang = re.search(r'<html[^>]*lang="([^"]+)"', s).group(1)[:2]
            other = "en" if lang == "ru" else "ru"
            tgt = counterpart(rel)
            block = m.group(0)
            if tgt is not None:
                self.assertIn(f'href="{tgt}"', block, f"{rel}: expected link to {tgt}")
                self.assertIn(f'hreflang="{other}"', block, rel)
                self.assertIn(f'lang="{other}"', block, rel)
                checked += 1
            self.assertIn('class="current"', block, rel)
        self.assertGreaterEqual(checked, 30)

    def test_specific_pairs_are_not_generic_home(self):
        for rel in ("buyers.html", "process.html", "products.html", "demo.html",
                    "roadmap.html", "references.html", "commercial.html", "science.html",
                    "status.html", "terms.html"):
            s = self.pages[rel]
            m = re.search(r'<div[^>]*class="lang-switch"[^>]*>.*?</div>', s, re.S)
            self.assertIsNotNone(m, rel)
            self.assertIn(f'href="en/{rel}"', m.group(0), f"{rel} should link en/{rel}")

    def test_en_pages_link_back_to_same_page(self):
        for rel in ("en/buyers.html", "en/process.html", "en/products.html", "en/demo.html",
                    "en/roadmap.html", "en/references.html", "en/commercial.html",
                    "en/science.html", "en/status.html", "en/terms.html"):
            s = self.pages[rel]
            m = re.search(r'<div[^>]*class="lang-switch"[^>]*>.*?</div>', s, re.S)
            self.assertIsNotNone(m, rel)
            self.assertIn(f'href="../{rel[3:]}"', m.group(0), rel)

    def test_language_memory_has_no_redirect_and_stores_choice(self):
        script = re.compile(r'<script id="amfe-language-memory">(.*?)</script>', re.S)
        found = 0
        for rel, s in self.pages.items():
            for m in script.finditer(s):
                found += 1
                body = m.group(1)
                self.assertNotIn("location.replace", body, rel)
                self.assertIn("amfe-lang", body, rel)
                self.assertIn("hreflang", body, rel)
        self.assertGreater(found, 20)

    def test_switch_to_ru_clears_stored_preference(self):
        # even a cached old RU page (with the legacy auto-redirect) will not bounce when the
        # preference is cleared on the EN->RU click
        script = re.compile(r'<script id="amfe-language-memory">(.*?)</script>', re.S)
        found = 0
        for rel, s in self.pages.items():
            for m in script.finditer(s):
                found += 1
                body = m.group(1)
                self.assertIn("removeItem('amfe-lang')", body, rel)
                self.assertIn("l==='ru'", body, rel)
        self.assertGreater(found, 20)

    def test_ecosystem_preferences_bridge_present(self):
        """Every page with the ecosystem nav carries the theme/language carry-over bridge."""
        found = 0
        for rel, s in self.pages.items():
            if 'ecosystem-global' in s:
                found += 1
                self.assertIn('id="eco-prefs"', s, rel)
                for token in ("eco_theme", "eco_lang", "URLSearchParams", "flumos1.github.io",
                              "searchParams.set"):
                    self.assertIn(token, s, f"{rel}: {token}")
        self.assertGreater(found, 50)

    def test_pages_with_switcher_have_language_memory(self):
        for rel, s in self.pages.items():
            if 'class="lang-switch"' in s:
                self.assertIn('id="amfe-language-memory"', s, rel)


if __name__ == "__main__":
    unittest.main()
