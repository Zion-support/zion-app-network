from pathlib import Path
import unittest
ROOT = Path(__file__).resolve().parents[1]
PREFIX = "/zion-app-network/"
SLUG = "field-part-compatibility-2026"
LOCALES = {"en": ("", "index.html"), "pt-BR": ("-pt-br", "home-pt.html"), "es": ("-es", "home-es.html"), "fr": ("-fr", "home-fr.html"), "de": ("-de", "home-de.html")}

class FieldPartCompatibilityTest(unittest.TestCase):
    def test_localized_pages_and_navigation(self):
        for lang, (suffix, home) in LOCALES.items():
            with self.subTest(lang=lang):
                name = SLUG + suffix + ".html"
                html = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{lang}">', html)
                self.assertIn(f'<link rel="canonical" href="https://ziontechgroup.com{PREFIX}{name}">', html)
                self.assertEqual(html.count('aria-current="page"'), 1)
                for alt, (other, _) in LOCALES.items():
                    self.assertIn(f'hreflang="{alt}" href="https://ziontechgroup.com{PREFIX}{SLUG}{other}.html"', html)
                self.assertIn("X-17", html)
                self.assertIn("P-40", html)
                self.assertNotIn("<script", html)
                self.assertIn(f'href="{PREFIX}{name}"', (ROOT / home).read_text(encoding="utf-8"))
                for target in (f"field-visit-handoff-2026{suffix}.html", f"field-service-completion-pack-2026{suffix}.html"):
                    self.assertTrue((ROOT / target).is_file(), target)
                    self.assertIn(f'href="{PREFIX}{target}', html)
