"""Keep translated release labels in sync with the catalog manifest."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SiteVersionTest(unittest.TestCase):
    def test_published_labels(self):
        release = "v" + json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
        docs = ROOT / "docs"
        home = (docs / "index.html").read_text(encoding="utf-8")
        catalog = json.loads((docs / "skills.json").read_text(encoding="utf-8"))
        self.assertEqual(catalog["version"], release)
        self.assertIn(f'<span class="v">{release}</span><span class="st">● Live', home)
        self.assertIn(f'i18n.js?v={release}', home)
        js = (docs / "i18n.js").read_text(encoding="utf-8")
        translations = json.loads(js.removeprefix("window.NEXA_I18N=").strip().removesuffix(";"))
        self.assertIn(f'data-i18n="hero_eyebrow">{translations["zh"]["hero_eyebrow"]}</span>', home)
        for lang, labels in translations.items():
            with self.subTest(lang=lang):
                self.assertIn(release, labels["hero_eyebrow"].split())
