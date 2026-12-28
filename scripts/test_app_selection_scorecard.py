#!/usr/bin/env python3
"""Offline source, localization and safety contract for the five scorecard pages."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://ziontechgroup.com/zion-app-network/"
LOCALES = [("en", ""), ("pt-BR", "-pt-br"), ("es", "-es"), ("fr", "-fr"), ("de", "-de")]
NAME = "app-selection-evidence-scorecard-2026"

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.canonical = []
        self.alternates = {}
        self.ids = set()
        self.links = set()
        self.anchors = Counter()
        self.selects = []
        self.in_h1 = False
        self.h1 = ""
        self.feed(text)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html": self.lang = a.get("lang", "")
        if a.get("id"): self.ids.add(a["id"])
        if tag == "select": self.selects.append(a.get("id"))
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])
            self.anchors[a["href"]] += 1
        if tag == "script" and a.get("src"): self.links.add(a["src"])
        if tag == "link":
            if a.get("rel") == "canonical": self.canonical.append(a.get("href"))
            if a.get("rel") == "alternate": self.alternates.setdefault(a.get("hreflang"), []).append(a.get("href"))
        if tag == "h1": self.in_h1 = True
    def handle_data(self, data):
        if self.in_h1: self.h1 += data.strip()
    def handle_endtag(self, tag):
        if tag == "h1": self.in_h1 = False

class ScorecardContract(unittest.TestCase):
    def test_five_full_language_routes_and_human_gates(self):
        headings = []
        slugs = [NAME + suffix + ".html" for _, suffix in LOCALES]
        for lang, suffix in LOCALES:
            with self.subTest(locale=lang):
                src = ROOT / (NAME + suffix + ".html")
                self.assertTrue(src.is_file(), str(src))
                content = src.read_text(encoding="utf-8")
                page = Page(content)
                self.assertEqual(page.lang, lang)
                self.assertEqual(page.canonical, [BASE + src.name])
                self.assertEqual(page.alternates.get("x-default"), [BASE + slugs[0]])
                for (other, _), other_slug in zip(LOCALES, slugs):
                    self.assertEqual(page.alternates.get(other), [BASE + other_slug])
                    self.assertIn(BASE + other_slug, page.links)
                headings.append(page.h1)
                self.assertTrue(page.h1)
                self.assertEqual(page.selects, ["criterion-" + str(i) for i in range(5)])
                for required in ("main", "scorecard-form", "report", "score", "advice",
                                 "brief", "copy", "copy-message", "privacy-note",
                                 "score-label", "brief-heading", "copy-ok", "copy-fail",
                                 "state-0", "state-1", "state-2", "next-0", "next-1", "next-2"):
                    self.assertIn(required, page.ids)
                self.assertIn("/zion-app-network/" + NAME + ".js", page.links)
                self.assertIn(BASE + "field-quote-readiness-2026" + suffix + ".html", page.links)
                self.assertIn(BASE + "app-network-operations-evidence-checklist-2026" + suffix + ".html", page.links)
                code = "pt" if lang == "pt-BR" else lang
                hub = BASE if code == "en" else BASE + f"home-{code}.html"
                self.assertEqual(page.anchors[hub], 2)
                if code != "en":
                    self.assertEqual(page.anchors[BASE], 0)
                self.assertNotIn("fetch(", content)
                self.assertNotIn("XMLHttpRequest", content)
                self.assertNotIn("action=", content)
        self.assertEqual(len(set(headings)), 5)
    def test_catalog_navigation_uses_the_full_localized_catalog(self):
        for lang, suffix in LOCALES:
            with self.subTest(locale=lang):
                locale_path = "" if lang == "en" else ("pt/" if lang == "pt-BR" else lang + "/")
                page = Page((ROOT / (NAME + suffix + ".html")).read_text(encoding="utf-8"))
                self.assertEqual(page.anchors[f"/{locale_path}apps-network/"], 2)
                self.assertEqual(page.anchors[f"/{locale_path}apps/"], 0)
                self.assertEqual(page.anchors["#main"], 1)

    def test_scorecard_leads_to_localized_pilot_planning(self):
        for lang, suffix in LOCALES:
            with self.subTest(locale=lang):
                source = (ROOT / (NAME + suffix + ".html")).read_text(encoding="utf-8")
                page = Page(source)
                href = BASE + "app-to-pilot-paths-2026" + suffix + ".html"
                self.assertEqual(page.anchors[href], 1)
                self.assertIn(f'<a href="{href}" hreflang="{lang}">', source)
                locale_path = "pt" if lang == "pt-BR" else lang
                self.assertEqual(page.anchors[f"/{locale_path}/"], 2)
                self.assertEqual(page.anchors["/"], 0)
                self.assertTrue((ROOT / ("app-to-pilot-paths-2026" + suffix + ".html")).is_file())

    def test_first_criterion_links_to_the_localized_discovery_scope_example(self):
        for lang, suffix in LOCALES:
            with self.subTest(locale=lang):
                source = (ROOT / (NAME + suffix + ".html")).read_text(encoding="utf-8")
                filename = "app-to-pilot-paths-2026" + suffix + ".html"
                anchor = "discovery-scope-example"
                href = BASE + filename + "#" + anchor
                page = Page(source)
                self.assertEqual(page.anchors[href], 1)
                self.assertEqual(source.count('id="criterion-0-example"'), 1)
                criterion_end = source.index("</select>", source.index('id="criterion-0"'))
                prompt = source[criterion_end:source.index('for="criterion-1"')]
                self.assertIn('id="criterion-0-example"', prompt)
                self.assertIn(f'<a href="{href}" hreflang="{lang}">', prompt)
                target = (ROOT / filename).read_text(encoding="utf-8")
                self.assertEqual(Page(target).lang, lang)
                self.assertEqual(target.count(f'id="{anchor}"'), 1)
                self.assertIn(f'id="{anchor}" tabindex="-1"', target)

    def test_data_boundary_criterion_links_to_native_privacy_checklist(self):
        labels = {
            "en": "Review the pilot privacy checklist",
            "pt-BR": "Revise o checklist de privacidade do piloto",
            "es": "Revise la lista de privacidad del piloto",
            "fr": "Vérifier la confidentialité avant le pilote",
            "de": "Datenschutz-Checkliste für den Piloten prüfen",
        }
        for lang, suffix in LOCALES:
            with self.subTest(locale=lang):
                scorecard = NAME + suffix + ".html"
                source = (ROOT / scorecard).read_text(encoding="utf-8")
                filename = "app-to-pilot-paths-2026" + suffix + ".html"
                href = "/zion-app-network/" + filename + "#pilot-privacy-title"
                self.assertEqual(Page(source).anchors[href], 1)
                self.assertEqual(source.count('id="criterion-2-privacy-example"'), 1)
                criterion_end = source.index("</select>", source.index('id="criterion-2"'))
                next_label = source.index('for="criterion-3"')
                prompt = source[criterion_end + len("</select>"):next_label]
                self.assertTrue(prompt.startswith('<p class="muted" id="criterion-2-privacy-example">'))
                self.assertIn(f'<a href="{href}" hreflang="{lang}">{labels[lang]}</a>', prompt)
                self.assertEqual(prompt.count("<a "), 1)
                self.assertNotIn("tabindex=", prompt)
                self.assertNotIn("<button", prompt)
                self.assertNotIn("<input", prompt)
                target = (ROOT / filename).read_text(encoding="utf-8")
                self.assertEqual(Page(target).lang, lang)
                self.assertEqual(target.count('id="pilot-privacy-title" tabindex="-1"'), 1)
                checklist = target.split('id="pilot-privacy-title"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(checklist.count("<li>"), 3)
                self.assertIn(f'<a href="{scorecard}#criterion-2" hreflang="{lang}" data-pilot-data-criterion>', checklist)
                for control in ("<form", "<input", "<select", "<button", "<textarea"):
                    self.assertNotIn(control, checklist)

    def test_human_review_criterion_links_to_native_written_extension_example(self):
        title_by_locale = {
            "en": "See the fictional deadline-extension example",
            "pt-BR": "Veja o exemplo fictício de prorrogação de prazo",
            "es": "Vea el ejemplo ficticio de prórroga del plazo",
            "fr": "Voir l’exemple fictif de demande de délai supplémentaire",
            "de": "Fiktives Beispiel zur Fristverlängerung ansehen",
        }
        for lang, suffix in LOCALES:
            with self.subTest(locale=lang):
                source = (ROOT / (NAME + suffix + ".html")).read_text(encoding="utf-8")
                href = "/contract-obligation-tracker/" + ("index" + suffix + ".html" if suffix else "") + "#extension-example"
                self.assertEqual(Page(source).anchors[href], 1)
                self.assertEqual(source.count('id="criterion-3-approval-example"'), 1)
                criterion_end = source.index("</select>", source.index('id="criterion-3"'))
                next_label = source.index('for="criterion-4"')
                # The single native anchor is the next sequential focus stop after criterion 3.
                prompt = source[criterion_end + len("</select>"):next_label]
                self.assertTrue(prompt.startswith('<p class="muted" id="criterion-3-approval-example">'))
                self.assertIn(f'<a href="{href}" hreflang="{lang}">{title_by_locale[lang]}</a>', prompt)
                self.assertEqual(prompt.count("<a "), 1)
                self.assertNotIn("tabindex=", prompt)
                self.assertNotIn("<button", prompt)
                self.assertNotIn("<input", prompt)

    def test_client_script_is_local_only(self):
        code = (ROOT / (NAME + ".js")).read_text(encoding="utf-8")
        for forbidden in ("fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "sessionStorage", "eval("):
            self.assertNotIn(forbidden, code)
        self.assertIn('event.preventDefault()', code)
        self.assertIn("total<=7?0:total<=14?1:2", code)
        self.assertIn('values.every(v=>Number.isInteger(v)&&v>=0&&v<=4)', code)
    def test_hub_has_all_language_links(self):
        home_paths = {"/zion-app-network/"} | {
            f"/zion-app-network/home-{locale}.html" for locale in ("pt", "es", "fr", "de")
        }
        for lang, suffix in LOCALES:
            code = "pt" if lang == "pt-BR" else lang
            home = "index.html" if code == "en" else f"home-{code}.html"
            with self.subTest(landing=home, locale=lang):
                source = (ROOT / home).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.lang, lang)
                self.assertIn("/zion-app-network/" + NAME + suffix + ".html", page.links)
                self.assertTrue(home_paths.issubset(page.links))
                self.assertEqual(source.count(f'id="{NAME}"'), 1)
                self.assertEqual(source.count('id="app-selection-evidence-scorecard-heading"'), 1)
    def test_existing_sibling_paths(self):
        for _, suffix in LOCALES:
            for prefix in ("field-quote-readiness-2026", "app-network-operations-evidence-checklist-2026"):
                self.assertTrue((ROOT / (prefix + suffix + ".html")).is_file(), prefix + suffix)
if __name__ == "__main__": unittest.main()
