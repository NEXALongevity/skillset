"""Keep release metadata in the catalog and roadmap, separate from homepage copy."""
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class SiteVersionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.home = (DOCS / "index.html").read_text(encoding="utf-8")
        cls.js = (DOCS / "i18n.js").read_text(encoding="utf-8")

    def test_published_labels(self):
        release = "v" + json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
        catalog = json.loads((DOCS / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["version"], release)
        self.assertIn(f'<span class="v">{release}</span><span class="st">● <span data-i18n="live">', self.home)

    def test_page_assets_follow_content(self):
        css = (DOCS / "style.css").read_text(encoding="utf-8")
        app = (DOCS / "app.js").read_text(encoding="utf-8")
        asset_id = hashlib.sha256((css + self.js + app).encode()).hexdigest()[:12]
        for page in DOCS.rglob("*.html"):
            html = page.read_text(encoding="utf-8")
            for asset in ("style.css", "i18n.js", "app.js"):
                self.assertIn(f'{asset}?v={asset_id}"', html, page.name)

    def test_homepage_copy(self):
        hero = self.home.split('<section class="hero">', 1)[1].split("</section>", 1)[0]
        self.assertEqual(hero.count("<p "), 1)
        self.assertNotIn("Open-source Skills &amp; live MCP infrastructure", hero)
        self.assertNotRegex(self.home.split("<footer>", 1)[0], r"(?i)<br\b")
        self.assertNotRegex(hero, r"\bv\d+\.\d+")
        translations = json.loads(self.js.removeprefix("window.NEXA_I18N=").strip().removesuffix(";"))
        self.assertIn(f'data-i18n="hero_eyebrow">{translations["zh"]["hero_eyebrow"]}</span>', hero)
        keys = set(re.findall(r'data-i18n="([^"]+)"', self.home))
        for lang in ("zh", "en", "ar", "ru", "es"):
            with self.subTest(lang=lang):
                labels = translations[lang]
                self.assertFalse(keys.difference(labels))
                for key in keys:
                    if key.startswith("hero_") or key == "pg_title":
                        self.assertNotRegex(labels[key], r"(?i)\bv\d+\.\d+|\{version\}|<br\b|[\r\n]")
