"""Regression checks for the property example and its localized return."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PropertyCaseReturnTest(unittest.TestCase):
    def test_case_returns_to_one_existing_focusable_section_per_locale(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        property_block = layout.split("== 'property' %}", 1)[1].split("{% elsif", 1)[0]
        self.assertIn("unless c == 'en' %}-{{ c }}", property_block)
        self.assertIn('app/network-batch96-showcase{{ property_suffix }}.html#property-resources', property_block)
        self.assertIn('hreflang="{{ ui.lang }}"', property_block)
        for locale, suffix in (("en", ""), ("pt-BR", "-pt"), ("es", "-es"), ("fr", "-fr"), ("de", "-de")):
            with self.subTest(locale=locale):
                page = ROOT / "app" / f"network-batch96-showcase{suffix}.html"
                html = page.read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{locale}">', html)
                self.assertEqual(html.count('id="property-resources" tabindex="-1"'), 1)
