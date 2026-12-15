"""Verify localized partial-acceptance guides and reciprocal network entry links."""
import unittest
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parents[1]
LOCALES = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr", "de": "de"}
PREFIX = "/zion-app-network/"

class GuideParser(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.tags = []
        self.feed(content)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

class PartialAcceptanceTest(unittest.TestCase):
    def test_guides(self):
        titles = set()
        for locale, lang in LOCALES.items():
            name = f"field-partial-acceptance-{locale}.html"
            content = (ROOT / name).read_text(encoding="utf-8")
            parsed = GuideParser(content)
            self.assertIn(("html", {"lang": lang}), parsed.tags)
            self.assertEqual(sum(t == "h1" for t, a in parsed.tags), 1)
            titles.add(content.split("<title>", 1)[1].split("</title>", 1)[0])
            home = "index.html" if locale == "en" else f"home-{locale}.html"
            home_html = (ROOT / home).read_text(encoding="utf-8")
            self.assertIn(f'href="{PREFIX}{name}"', home_html)
            for other, code in LOCALES.items():
                target = f"{PREFIX}field-partial-acceptance-{other}.html"
                self.assertTrue(any(t == "a" and a.get("href") == target and a.get("hreflang") == code for t, a in parsed.tags))
                self.assertTrue(any(t == "link" and a.get("hreflang") == code and a.get("href", "").endswith(target) for t, a in parsed.tags))
            for tag, attrs in parsed.tags:
                href = attrs.get("href", "")
                if tag == "a" and href.startswith(PREFIX):
                    target, _, fragment = href[len(PREFIX):].partition("#")
                    p = ROOT / target
                    self.assertTrue(p.is_file(), target)
                    if fragment:
                        self.assertIn(f'id="{fragment}"', p.read_text(encoding="utf-8"))
            self.assertIn('id="record"', content)
            self.assertNotIn("<form", content)
            self.assertNotIn("<script", content)
        self.assertEqual(len(titles), len(LOCALES))

if __name__ == "__main__":
    unittest.main()
