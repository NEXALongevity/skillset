"""Prevent partial localization from returning as new pages and Skills are added."""
import json
import re
import unittest
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
LANGUAGES = {"zh", "en", "ar", "es", "ru"}
HAN = re.compile(r"[\u3400-\u9fff\uf900-\ufaff]")


class PageText(HTMLParser):
    """Look for Chinese fallback text outside elements that the switcher replaces."""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.keys = set()
        self.unmarked = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("data-i18n", "data-prompt"):
            if key in attrs:
                self.keys.add(attrs[key])
        if tag in "area base br col embed hr img input link meta param source track wbr".split():
            return
        translated = ("data-i18n" in attrs or tag in {"script", "style", "template", "head"}
                      or attrs.get("id") in {"reader", "lang-menu", "lang-cur"})
        self.stack.append((tag, translated))

    def handle_endtag(self, tag):
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()

    def handle_data(self, data):
        if HAN.search(data) and not any(translated for _, translated in self.stack):
            self.unmarked.append(data.strip()[:80])


class SiteLanguagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = (DOCS / "i18n.js").read_text(encoding="utf-8")
        cls.labels = json.loads(script.removeprefix("window.NEXA_I18N=").strip().removesuffix(";"))

    def test_all_pages_are_translatable(self):
        self.assertEqual(set(self.labels), LANGUAGES)
        keys = set()
        for page in DOCS.rglob("*.html"):
            with self.subTest(page=page.name):
                html = page.read_text(encoding="utf-8")
                parser = PageText()
                parser.feed(html)
                parser.close()
                keys.update(parser.keys)
                self.assertFalse(parser.unmarked)
                self.assertEqual(set(re.findall('data-lang="(.*?)"', html)), LANGUAGES)
        for lang, data in self.labels.items():
            with self.subTest(lang=lang):
                self.assertEqual(data.keys(), self.labels["zh"].keys())
                self.assertFalse(keys.difference(data))
                self.assertFalse([key for key, value in data.items() if not value.strip()])
                if lang != "zh":
                    self.assertFalse([key for key, value in data.items() if HAN.search(value)])

    def test_public_website_search(self):
        for path in ("index.html", "specialties/index.html"):
            html = (DOCS / path).read_text(encoding="utf-8")
            self.assertIn('id="institutions" class="finder"', html)
            self.assertIn('data-website-count', html)
            self.assertNotRegex(html, r'data-website-count>\d+')
            self.assertIn("https://med123.nxlongevity.com/search?evidence=site", html)
        home = (DOCS / "index.html").read_text(encoding="utf-8")
        self.assertIn('class="stat" href="#institutions"', home)
        self.assertIn('data-i18n="data_fold_summary"', home)
        for lang, labels in self.labels.items():
            self.assertIn("med_only", labels, lang)
            self.assertIn("med_unknown", labels, lang)
        for slug in ("hospital-search", "specialty-search"):
            reader = (DOCS / "skills" / f"{slug}.html").read_text(encoding="utf-8")
            self.assertIn('href="../index.html#institutions"', reader)
            self.assertGreaterEqual(reader.count("website_only"), len(LANGUAGES))

    def test_all_skill_editions_and_examples(self):
        skills = {p.parent.name: p.parent for p in (ROOT / "skills").glob("[a-z]*/SKILL.md")}
        self.assertEqual({p.stem for p in (DOCS / "skills").glob("*.html")}, set(skills))
        for slug, directory in skills.items():
            html = (DOCS / "skills" / f"{slug}.html").read_text(encoding="utf-8")
            samples = len(list((directory / "examples").glob("*.md")))
            editions = dict(re.findall(r'<template data-edition="(\w+)">(.*?)</template>', html, re.S))
            editions["zh"] = html.split('<div id="reader">', 1)[1].split("</div><template", 1)[0]
            self.assertEqual(set(editions), LANGUAGES)
            for lang, body in editions.items():
                with self.subTest(skill=slug, lang=lang):
                    labels = self.labels[lang]
                    self.assertTrue(labels["skill_" + slug] and labels["purpose_" + slug])
                    for key in ("when", "inputs", "steps", "output", "bounds", "disclaimer", "sk_examples_h2"):
                        self.assertIn(f"<h2>{escape(labels[key])}</h2>", body)
                    self.assertEqual(body.count('<details class="ex"'), samples)
                    if lang != "zh":
                        self.assertNotRegex(body, HAN)
