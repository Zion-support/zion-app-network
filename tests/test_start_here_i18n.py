from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

PAGES = {
    "en": "app-network-start-here-2026.html",
    "pt-BR": "app-network-start-here-2026-pt-br.html",
    "es": "app-network-start-here-2026-es.html",
    "fr": "app-network-start-here-2026-fr.html",
    "de": "app-network-start-here-2026-de.html",
}

EXPECTED_ROUTES = [
    "/zion-app-network/app-selection-evidence-scorecard-2026",
    "/zion-app-network/field-quote-readiness-2026",
    "/zion-app-network/app-network-operations-evidence-checklist-2026",
]

CATALOG_CTAS = {
    "en": ("Browse Apps", "/apps-network/"),
    "pt-BR": ("Explorar Apps", "/pt/apps-network/"),
    "es": ("Explorar Apps", "/es/apps-network/"),
    "fr": ("Explorer les Apps", "/fr/apps-network/"),
    "de": ("Apps entdecken", "/de/apps-network/"),
}
JOURNEY_ROOT = "https://ziontechgroup.com/zion-app-network/"


class JourneyLinks(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.anchors = []
        self.alternates = []
        self._anchor = None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == "a":
            self._anchor = (attrs.get("href"), [])
        if tag == "link" and "alternate" in (attrs.get("rel") or "").split():
            if "hreflang" in attrs:
                self.alternates.append((attrs["hreflang"], attrs.get("href")))

    def handle_endtag(self, tag):
        if tag == "a" and self._anchor is not None:
            href, text = self._anchor
            self.anchors.append((" ".join("".join(text).split()), href))
            self._anchor = None

    def handle_data(self, data):
        if self._anchor is not None:
            self._anchor[1].append(data)


class StartHereI18nTest(unittest.TestCase):
    def test_all_locales_exist_and_share_release_marker(self):
        for locale, filename in PAGES.items():
            text = (ROOT / filename).read_text(encoding="utf-8")
            self.assertIn('data-start-here-release="buyer-journey-i18n-20261028"', text, filename)
            self.assertIn(f'<html lang="{locale}">', text, filename)
            self.assertIn("commercial@ziontechgroup.com", text, filename)

    def test_each_page_links_all_five_languages(self):
        expected = [(lang, JOURNEY_ROOT + path) for lang, path in PAGES.items()]
        expected.append(("x-default", JOURNEY_ROOT + PAGES["en"]))
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                text = (ROOT / filename).read_text(encoding="utf-8")
                for target in PAGES.values():
                    self.assertIn(target, text, f"{filename} missing {target}")
                self.assertCountEqual(JourneyLinks(text).alternates, expected)

    def test_both_app_ctas_link_directly_to_localized_catalog(self):
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                label, expected = CATALOG_CTAS[locale]
                text = (ROOT / filename).read_text(encoding="utf-8")
                routes = [href for name, href in JourneyLinks(text).anchors if name == label]
                self.assertEqual(routes, [expected, expected])

    def test_each_page_links_core_journey(self):
        for filename in PAGES.values():
            text = (ROOT / filename).read_text(encoding="utf-8")
            for route in EXPECTED_ROUTES:
                self.assertIn(route, text, f"{filename} missing {route}")
            self.assertIn("40%", text, filename)
            self.assertIn("PO", text, filename)

    def test_hub_interlinks_family(self):
        text = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn('id="app-network-start-here-2026"', text)
        for filename in PAGES.values():
            self.assertIn(f"/zion-app-network/{filename}", text)


    def test_quote_example_opens_in_the_journey_language(self):
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                text = (ROOT / filename).read_text(encoding="utf-8")
                suffix = filename.removeprefix("app-network-start-here-2026").removesuffix(".html")
                target = f"field-quote-readiness-2026{suffix}.html"
                href = "/zion-app-network/" + target + "#quote-cost-evidence-example"
                link = f'<a href="{href}" hreflang="{locale}">'
                self.assertEqual(text.count(href), 1)
                cards = re.findall(r'<article class="card step">.*?</article>', text, flags=re.S)
                quote_card = next(card for card in cards if f'href="/zion-app-network/{target}"' in card)
                self.assertIn(link, quote_card)
                self.assertLess(quote_card.index(link), quote_card.index("field-visit-handoff-2026"))
                destination = (ROOT / target).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{locale}">', destination)
                self.assertEqual(destination.count('id="quote-cost-evidence-example"'), 1)

    def test_quote_journey_describes_field_costs_in_the_readers_language(self):
        labels = {
            "pt-BR": ("Prepare os custos do atendimento em campo", "Preparar a cotação de atendimento em campo",
                      "acréscimo mínimo de 40%", "Atendimento em campo"),
            "es": ("Prepare los costes del servicio en campo", "Preparar la cotización del servicio en campo",
                   "recargo mínimo del 40%", "Servicios en campo"),
            "fr": ("Évaluez les coûts de l’intervention sur site", "Préparer un devis d’intervention sur site",
                   "majoration minimale de 40%", "Interventions sur site"),
            "de": ("Kosten für den Vor-Ort-Einsatz ermitteln", "Angebotsprüfung für Vor-Ort-IT-Service",
                   "Mindestaufschlag von 40%", "Vor-Ort-Service"),
        }
        for locale, (heading, cta, rate, eyebrow) in labels.items():
            with self.subTest(locale=locale):
                name = PAGES[locale]
                suffix = name.removeprefix("app-network-start-here-2026").removesuffix(".html")
                target = f"field-quote-readiness-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                cards = re.findall(r'<article class="card step">.*?</article>', source, flags=re.S)
                card, = (card for card in cards if f'href="/zion-app-network/{target}"' in card)
                self.assertIn(f'<h2>{heading}</h2>', card)
                self.assertIn(rate, card)
                self.assertNotRegex(card, r'(?i)\b(?:onsite|field[- ]service|markup)\b')
                self.assertIn((cta + " →", "/zion-app-network/" + target), JourneyLinks(card).anchors)
                quote = (ROOT / target).read_text(encoding="utf-8")
                self.assertIn(f'<p class="eyebrow">Zion Tech Group · {eyebrow}</p>', quote)
                if locale == "pt-BR":
                    title = "Preparação de cotação para atendimento em campo"
                    self.assertIn(f'<h1>{title}</h1>', quote)
                    self.assertIn(f'"title":"{title}"', quote)
                    self.assertNotIn("Field Service", quote)

    def test_visit_checklist_follows_quote_in_matching_locale(self):
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                text = (ROOT / filename).read_text(encoding="utf-8")
                suffix = filename.removeprefix("app-network-start-here-2026").removesuffix(".html")
                handoff = f"field-visit-handoff-2026{suffix}.html"
                target = f"/zion-app-network/{handoff}"
                quote = f"/zion-app-network/field-quote-readiness-2026{suffix}.html"
                anchors = re.findall(r'<a\b[^>]*href="([^"]*field-visit-handoff-2026[^"]*)"', text)
                self.assertEqual(anchors, [target])
                cards = re.findall(r'<article class="card step">.*?</article>', text, flags=re.S)
                containing = [card for card in cards if f'href="{target}"' in card]
                self.assertEqual(len(containing), 1)
                self.assertIn(f'href="{quote}"', containing[0])
                self.assertLess(containing[0].index(f'href="{quote}"'), containing[0].index(f'href="{target}"'))
                destination = (ROOT / handoff).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{locale}">', destination)


    def test_operational_evidence_links_to_local_pending_acceptance_example(self):
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                text = (ROOT / filename).read_text(encoding="utf-8")
                suffix = filename.removeprefix("app-network-start-here-2026").removesuffix(".html")
                target = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                general = f"/zion-app-network/{target}"
                example = general + "#acceptance-pending-example"
                self.assertEqual(text.count(f'href="{example}"'), 1)
                cards = re.findall(r'<article class="card step">.*?</article>', text, flags=re.S)
                closure = [card for card in cards if f'href="{general}"' in card]
                self.assertEqual(len(closure), 1)
                self.assertIn(f'<a href="{example}" hreflang="{locale}">', closure[0])
                destination = (ROOT / target).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{locale}">', destination)
                self.assertEqual(destination.count('id="acceptance-pending-example"'), 1)


    def test_pending_acceptance_example_returns_to_the_same_language_closure_step(self):
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                journey = (ROOT / filename).read_text(encoding="utf-8")
                suffix = filename.removeprefix("app-network-start-here-2026").removesuffix(".html")
                checklist_name = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                return_href = filename + "#operational-evidence-step"
                target = '<h2 id="operational-evidence-step" tabindex="-1">'
                self.assertEqual(journey.count('id="operational-evidence-step"'), 1)
                cards = re.findall(r'<article class="card step">.*?</article>', journey, flags=re.S)
                closure = [card for card in cards if target in card]
                self.assertEqual(len(closure), 1)
                self.assertIn(f'{checklist_name}#acceptance-pending-example', closure[0])
                checklist = (ROOT / checklist_name).read_text(encoding="utf-8")
                self.assertEqual(checklist.count(f'href="{return_href}"'), 1)
                example = checklist.split('id="acceptance-pending-example"', 1)[1]
                links = re.match(r'(?:\s*<p><a\b[^>]*>[^<]+</a></p>)+',
                                 example.split('</dl>', 1)[1])
                self.assertIsNotNone(links)
                self.assertEqual(re.findall(r'<p><a href="([^"]+)" hreflang="([^"]+)">', links.group()), [
                    (f'field-service-completion-pack-2026{suffix}.html#departure-example-title', locale),
                    (return_href, locale),
                ])


    def test_operational_evidence_links_to_local_logistics_handoff_after_acceptance(self):
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                journey = (ROOT / filename).read_text(encoding="utf-8")
                suffix = filename.removeprefix("app-network-start-here-2026").removesuffix(".html")
                checklist = f"/zion-app-network/app-network-operations-evidence-checklist-2026{suffix}.html"
                target = f"app/network-industry-planning{suffix}.html"
                handoff = f"/zion-app-network/{target}#logistics-shift-handoff"
                cards = re.findall(r'<article class="card step">.*?</article>', journey, flags=re.S)
                closure, = (card for card in cards if 'id="operational-evidence-step"' in card)
                self.assertEqual([href for _, href in JourneyLinks(closure).anchors], [
                    checklist, checklist + "#acceptance-pending-example", handoff,
                ])
                self.assertEqual(journey.count('data-start-here-logistics-example'), 1)
                self.assertEqual(journey.count(f'href="{handoff}"'), 1)
                self.assertIn(f'<a href="{handoff}" hreflang="{locale}" data-start-here-logistics-example>', closure)
                destination = (ROOT / target).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{locale}">', destination)
                self.assertEqual(destination.count('id="logistics-shift-handoff" tabindex="-1"'), 1)
                segment = destination.split('id="logistics-shift-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertIn("L-204", segment)
                self.assertNotIn("<form", segment)


    def test_confirmed_landed_cost_example_preserves_the_quote_card_link_order(self):
        labels = {
            "en": "See the fictional landed-cost example",
            "pt-BR": "Veja o exemplo fictício de composição do custo integral",
            "es": "Vea el ejemplo ficticio de cálculo del coste completo",
            "fr": "Voir l’exemple fictif de calcul du coût complet",
            "de": "Fiktives Beispiel zur Berechnung der Gesamtkosten ansehen",
        }
        for locale, filename in PAGES.items():
            with self.subTest(locale=locale):
                source = (ROOT / filename).read_text(encoding="utf-8")
                suffix = filename.removeprefix("app-network-start-here-2026").removesuffix(".html")
                name = f"field-quote-readiness-2026{suffix}.html"
                base = "/zion-app-network/" + name
                target = base + "#quote-landed-cost-example"
                cards = re.findall(r'<article class="card step">.*?</article>', source, flags=re.S)
                card, = (card for card in cards if f'href="{base}"' in card)
                self.assertEqual([href for _, href in JourneyLinks(card).anchors], [
                    f"/zion-app-network/datacenter-service-request-guide-2026{suffix}.html",
                    base, base + "#quote-cost-evidence-example", target,
                    f"/zion-app-network/field-visit-handoff-2026{suffix}.html",
                ])
                self.assertEqual(source.count('data-start-here-landed-cost-example'), 1)
                self.assertEqual(source.count(f'href="{target}"'), 1)
                self.assertIn(f'<a href="{target}" hreflang="{locale}" data-start-here-landed-cost-example>{labels[locale]}</a>', card)
                destination = (ROOT / name).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{locale}">', destination)
                self.assertEqual(destination.count('id="quote-landed-cost-example" tabindex="-1"'), 1)
                section = destination.split('id="quote-landed-cost-example"', 1)[1].split('</article>', 1)[0]
                for number in ("800", "100", "25", "925"):
                    self.assertIn(number, section)
                self.assertRegex(section, r'1[,.\s]295')
                self.assertNotRegex(section, r'<(?:form|input|select|button|textarea)\b')


if __name__ == "__main__":
    unittest.main()
