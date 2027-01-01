"""Offline, dependency-free contracts for the five localized field quote worksheets."""
from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://ziontechgroup.com/zion-app-network/"
CASES = (
    ("field-quote-readiness-2026.html", "en", "en", "Explore free planning resources"),
    ("field-quote-readiness-2026-pt-br.html", "pt-BR", "pt", "Explorar recursos gratuitos de planejamento"),
    ("field-quote-readiness-2026-es.html", "es", "es", "Explorar recursos gratuitos de planificación"),
    ("field-quote-readiness-2026-fr.html", "fr", "fr", "Explorer les ressources gratuites de planification"),
    ("field-quote-readiness-2026-de.html", "de", "de", "Kostenlose Planungsressourcen ansehen"),
)
ALL_FILES = {item[0] for item in CASES}
ALL_LANGS = {"en", "pt-BR", "es", "fr", "de", "x-default"}


class Tags(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_lang = None
        self.ids = []
        self.links = []
        self.alternates = []
        self.canonicals = []
        self.inputs = {}
        self.buttons = []
        self.nav_labels = []
        self.link_attributes = []

    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if tag == "html":
            self.html_lang = props.get("lang")
        if props.get("id"):
            self.ids.append(props["id"])
        if tag == "a":
            self.links.append(props.get("href", ""))
            self.link_attributes.append(props)
        if tag == "link" and props.get("rel") == "alternate":
            self.alternates.append((props.get("hreflang"), props.get("href")))
        if tag == "link" and props.get("rel") == "canonical":
            self.canonicals.append(props.get("href"))
        if tag == "input":
            self.inputs[props.get("id")] = props
        if tag == "button":
            self.buttons.append(props)
        if tag == "nav":
            self.nav_labels.append(props.get("aria-label"))


class FieldQuoteReleaseTests(unittest.TestCase):
    def each_page(self):
        for filename, lang, directory_lang, label in CASES:
            source = (ROOT / filename).read_text(encoding="utf-8")
            tags = Tags()
            tags.feed(source)
            yield filename, lang, directory_lang, label, source, tags

    def test_confirmed_supplier_quote_returns_to_local_landed_cost_example(self):
        panel_source = (ROOT / "supplier-coverage.html").read_text(encoding="utf-8")
        for filename, lang, short, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                block = re.search(r'<div class="confirmed-quote" id="confirmed-quote-' + short + r'"[^>]*>.*?</div>', panel_source, re.S)
                self.assertIsNotNone(block)
                panel = Tags()
                panel.feed(block.group())
                suffix = filename.removeprefix("field-quote-readiness-2026").removesuffix(".html")
                self.assertEqual(len(panel.link_attributes), 3)
                self.assertEqual(panel.link_attributes[0], {"href": f"/zion-app-network/field-visit-handoff-2026{suffix}.html#scope-change-message", "hreflang": lang, "data-confirmed-quote-return": None})
                self.assertEqual(panel.link_attributes[1], {"href": f"/zion-app-network/{filename}#quote-landed-cost-example", "hreflang": lang, "data-landed-cost-return": None})
                self.assertEqual(panel.link_attributes[2], {"href": f"/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-offer-comparison", "hreflang": lang})
                self.assertEqual(tags.ids.count("quote-landed-cost-example"), 1)
                self.assertIn('id="quote-landed-cost-example" tabindex="-1"', source)
                self.assertEqual(tags.links.count(f"/zion-app-network/supplier-coverage.html#confirmed-quote-{short}"), 1)

    def test_expired_rate_table_requires_new_written_confirmation(self):
        cases = {
            'en': ('Fictional example RATE-01:', 'A supplier’s rate table for a two-hour visit during business hours was valid through 31 December. A visit is requested in January. The expired table establishes neither the current price nor availability, even if the task is unchanged. Keep the estimate provisional and obtain fresh written confirmation of scope, all-in cost (including taxes, travel and extras), terms, validity and availability. Separately require written client acceptance of the scope, the corresponding PO and Zion’s operational release before any purchase, reservation or dispatch.', 'Check unknown costs and expired rate tables before entering zero or treating an estimate as a quote.'),
            'pt': ('Exemplo fictício RATE-01:', 'A tabela de um fornecedor para uma visita de duas horas em horário comercial tinha validade até 31 de dezembro. Foi solicitada uma visita em janeiro. A tabela vencida não comprova preço atual nem disponibilidade, mesmo que o serviço seja o mesmo. Mantenha a estimativa provisória e obtenha nova confirmação por escrito do escopo, custo integral (incluindo impostos, deslocamento e adicionais), condições, validade e disponibilidade. Exija separadamente o aceite escrito do escopo pelo cliente, o PO correspondente e a liberação operacional da Zion antes de qualquer compra, reserva ou deslocamento.', 'Verifique custos desconhecidos e tabelas de preços vencidas antes de informar zero ou tratar uma estimativa como cotação.'),
            'es': ('Ejemplo ficticio RATE-01:', 'La tabla de tarifas de un proveedor para una visita de dos horas en horario laboral era válida hasta el 31 de diciembre. Se solicita una visita en enero. La tabla caducada no acredita el precio actual ni la disponibilidad, aunque el servicio sea el mismo. Mantenga la estimación provisional y obtenga una nueva confirmación por escrito del alcance, coste total (incluidos impuestos, desplazamientos y suplementos), condiciones, período de validez y disponibilidad. Exija por separado la aceptación escrita del alcance por el cliente, el pedido de compra correspondiente y la autorización operativa de Zion antes de comprar, reservar o movilizar personal.', 'Compruebe los costes desconocidos y las tarifas caducadas antes de poner cero o tratar una estimación como oferta.'),
            'fr': ('Exemple fictif RATE-01 :', 'La grille tarifaire d’un prestataire pour une intervention de deux heures pendant les heures ouvrées était valable jusqu’au 31 décembre. Une intervention est demandée en janvier. La grille expirée ne confirme ni le prix actuel ni la disponibilité, même si la prestation est identique. Gardez l’estimation provisoire et obtenez une nouvelle confirmation écrite du périmètre, du coût total (taxes, déplacement et suppléments compris), des conditions, de la durée de validité et de la disponibilité. Exigez séparément l’acceptation écrite du périmètre par le client, le bon de commande correspondant et l’autorisation opérationnelle de Zion avant tout achat, réservation ou déplacement sur site.', 'Vérifiez les coûts inconnus et les grilles tarifaires expirées avant de saisir zéro ou de traiter une estimation comme un devis.'),
            'de': ('Fiktives Beispiel RATE-01:', 'Die Preisliste eines Dienstleisters für einen zweistündigen Einsatz während der Geschäftszeiten war bis zum 31. Dezember gültig. Ein Einsatz wird für Januar angefragt. Die abgelaufene Preisliste belegt weder den aktuellen Preis noch die Verfügbarkeit, auch wenn die Leistung unverändert ist. Lassen Sie die Schätzung vorläufig und holen Sie eine neue schriftliche Bestätigung zu Leistungsumfang, Gesamtkosten (einschließlich Steuern, Anfahrt und Zuschlägen), Konditionen, Gültigkeitsdauer und Verfügbarkeit ein. Verlangen Sie getrennt davon die schriftliche Kundenzustimmung zum Leistungsumfang, die passende Bestellung und Zions operative Freigabe vor Kauf, Reservierung oder Entsendung.', 'Prüfen Sie unbekannte Kosten und abgelaufene Preislisten, bevor Sie null eintragen oder eine Schätzung als Angebot behandeln.'),
        }
        for filename, lang, short, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                label, body, description = cases[short]
                suffix = filename.removeprefix("field-quote-readiness-2026").removesuffix(".html")
                request_name = f"datacenter-service-request-guide-2026{suffix}.html"
                request_source = (ROOT / request_name).read_text(encoding="utf-8")
                request = Tags()
                request.feed(request_source)
                self.assertEqual(request.html_lang, lang)
                self.assertEqual(tags.ids.count("quote-cost-evidence-example"), 1)
                self.assertEqual(request.ids.count("prepare-quote"), 1)
                worksheet_block = source.split('id="quote-cost-evidence-example"', 1)[1].split("</section>", 1)[0]
                request_block = request_source.split('id="prepare-quote"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(source.count("RATE-01"), 1)
                self.assertEqual(worksheet_block.count(f"<p><strong>{label}</strong> {body}</p>"), 1)
                self.assertEqual(request_block.count(description), 1)
                worksheet_links, request_links = Tags(), Tags()
                worksheet_links.feed(worksheet_block)
                request_links.feed(request_block)
                self.assertEqual([(a["href"], a.get("hreflang")) for a in worksheet_links.link_attributes
                                  if a["href"].endswith("#prepare-quote")],
                                 [(f"/zion-app-network/{request_name}#prepare-quote", lang)])
                self.assertEqual([(a["href"], a.get("hreflang")) for a in request_links.link_attributes
                                  if a["href"].endswith("#quote-cost-evidence-example")],
                                 [(BASE + filename + "#quote-cost-evidence-example", lang)])

    def test_five_localized_standalone_html_pages(self):
        for filename, lang, _, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                self.assertGreater(len(source), 6000)
                self.assertTrue(source.startswith("<!doctype html>"))
                self.assertEqual(tags.html_lang, lang)
                self.assertIn("<main", source)
                self.assertIn("</html>", source)
                self.assertEqual(tags.canonicals, [BASE + filename])

    def test_reciprocal_canonical_and_all_six_hreflang_links(self):
        for filename, _, _, _, _, tags in self.each_page():
            with self.subTest(filename=filename):
                pairs = dict(tags.alternates)
                self.assertEqual(len(tags.alternates), 6)
                self.assertEqual(set(pairs), ALL_LANGS)
                self.assertEqual(pairs["x-default"], BASE + CASES[0][0])
                for other, locale, _, _ in CASES:
                    self.assertEqual(pairs[locale], BASE + other)

    def test_five_localized_language_switcher_targets(self):
        for filename, _, _, _, _, tags in self.each_page():
            with self.subTest(filename=filename):
                self.assertTrue(ALL_FILES.issubset(set(tags.links)))

    def test_worksheet_language_names_and_destination_metadata(self):
        native_names = ["English", "Português", "Español", "Français", "Deutsch"]
        for filename, lang, _, _, source, _ in self.each_page():
            with self.subTest(filename=filename):
                navs = re.findall(r'<nav class="lang"[^>]*>.*?</nav>', source, re.S)
                self.assertEqual(len(navs), 1)
                nav = Tags()
                nav.feed(navs[0])
                self.assertEqual(re.findall(r'<a\b[^>]*>([^<]+)</a>', navs[0]), native_names)
                self.assertEqual(
                    [(a.get("href"), a.get("lang"), a.get("hreflang"), a.get("aria-current"))
                     for a in nav.link_attributes],
                    [(target, locale, locale, "page" if locale == lang else None)
                     for target, locale, _, _ in CASES],
                )

    def test_app_network_header_keeps_worksheet_language(self):
        for filename, lang, directory_lang, _, source, _ in self.each_page():
            with self.subTest(filename=filename):
                header_nav = re.findall(r'<nav aria-label="Zion">.*?</nav>', source, re.S)
                self.assertEqual(len(header_nav), 1)
                nav = Tags()
                nav.feed(header_nav[0])
                destination = BASE if lang == "en" else BASE + f"home-{directory_lang}.html"
                self.assertEqual(nav.links.count(destination), 1)
                if lang != "en":
                    self.assertNotIn(BASE, nav.links)

    def test_catalog_links_keep_worksheet_language(self):
        for filename, lang, directory_lang, _, _, tags in self.each_page():
            with self.subTest(worksheet=filename):
                origin = "https://ziontechgroup.com"
                english = f"{origin}/apps-network/"
                prefix = "" if lang == "en" else f"/{directory_lang}"
                destination = f"{origin}{prefix}/apps-network/"
                self.assertEqual(tags.links.count(destination), 2)
                self.assertNotIn(f"{origin}{prefix}/apps/", tags.links)
                if lang != "en":
                    self.assertNotIn(english, tags.links)
                    self.assertNotIn(f"{origin}/apps/", tags.links)

    def test_zion_homepage_link_keeps_worksheet_language(self):
        for filename, lang, directory_lang, _, source, _ in self.each_page():
            with self.subTest(worksheet=filename):
                header_nav = re.findall(r'<nav aria-label="Zion">.*?</nav>', source, re.S)
                self.assertEqual(len(header_nav), 1)
                nav = Tags()
                nav.feed(header_nav[0])
                home = "https://ziontechgroup.com/"
                destination = home if lang == "en" else home + f"{directory_lang}/"
                self.assertEqual(nav.links.count(destination), 1)
                if lang != "en":
                    self.assertNotIn(home, nav.links)

    def test_zion_footer_homepage_link_matches_the_worksheet_header(self):
        for filename, lang, directory_lang, _, source, _ in self.each_page():
            with self.subTest(worksheet=filename):
                parts = re.findall(r"<footer\b[^>]*>.*?</footer>", source, re.S)
                self.assertEqual(len(parts), 1)
                footer = Tags()
                footer.feed(parts[0])
                home = "https://ziontechgroup.com/"
                expected = {"href": home} if lang == "en" else {
                    "href": home + f"{directory_lang}/", "hreflang": lang,
                }
                self.assertEqual(footer.link_attributes, [
                    {"href": "https://github.com/Zion-support/zion-app-network"}, expected,
                ])

    def test_no_dead_or_misleading_paid_discovery_calls_to_action(self):
        for filename, _, directory_lang, label, source, tags in self.each_page():
            with self.subTest(filename=filename):
                self.assertIn(label, source)
                self.assertIn(BASE + f"directory-{directory_lang}.html", tags.links)
                self.assertNotIn("Start free Discovery", source)
                self.assertNotIn("Iniciar Discovery gratuito", source)
                self.assertNotIn("Commencer le Discovery gratuit", source)
                self.assertNotIn("Kostenloses Discovery starten", source)
                self.assertNotIn("https://ziontechgroup.com/discovery/", tags.links)
                discovery_path = "/discovery/" if directory_lang == "pt" else f"/{directory_lang}/discovery/"
                self.assertEqual(tags.links.count(f"https://ziontechgroup.com{discovery_path}#dq"), 1)

    def test_portuguese_field_guides_use_canonical_discovery(self):
        for guide, count in (("field-service-completion-pack", 2), ("field-visit-handoff", 2)):
            with self.subTest(guide=guide):
                tags = Tags()
                tags.feed((ROOT / f"{guide}-2026-pt-br.html").read_text(encoding="utf-8"))
                self.assertEqual(tags.html_lang, "pt-BR")
                links = [link for link in tags.links if "/discovery/" in link]
                expected = "https://ziontechgroup.com/discovery/" + ("#dq" if guide == "field-visit-handoff" else "")
                self.assertEqual(links, [expected] * count)

    def test_localized_quote_discovery_links_require_questionnaire_anchor(self):
        for filename, _, _, _, _, tags in self.each_page():
            with self.subTest(filename=filename):
                for dead in ("es", "fr", "de"):
                    self.assertNotIn(f"https://ziontechgroup.com/{dead}/discovery/", tags.links)

    def test_cost_evidence_example_precedes_local_calculator(self):
        for filename, _, _, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                self.assertEqual(tags.ids.count("quote-cost-evidence-example"), 1)
                self.assertEqual(tags.ids.count("quote-cost-evidence-title"), 1)
                self.assertIn('aria-labelledby="quote-cost-evidence-title"', source)
                self.assertLess(source.index('id="quote-cost-evidence-example"'), source.index('id="labor"'))
                self.assertLess(source.index('id="labor"'), source.index('id="calculate"'))

    def test_cost_inputs_start_blank(self):
        for filename, _, _, _, _, tags in self.each_page():
            with self.subTest(filename=filename):
                for field in ("labor", "travel", "parts", "tax", "other"):
                    self.assertEqual(tags.inputs[field].get("value", ""), "", field)

    def test_all_in_cost_fields_and_nonbinding_floor(self):
        for filename, _, _, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                for field in ("labor", "travel", "parts", "tax", "other"):
                    self.assertIn(field, tags.inputs)
                    self.assertEqual(tags.inputs[field].get("type"), "number")
                    self.assertEqual(tags.inputs[field].get("min"), "0")
                    self.assertEqual(tags.inputs[field].get("step"), "0.01")
                self.assertIn('Math.ceil(total*1.4*100-1e-9)/100', source)
                self.assertIn("Number.isFinite", source)
                self.assertIn('id="result" hidden', source)
                self.assertIn('id="brief" readonly', source)

    def test_no_silent_network_or_automated_customer_commitments(self):
        for filename, _, _, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                self.assertNotRegex(source, r"\bfetch\s*\(|XMLHttpRequest|sendBeacon|new\s+WebSocket|localStorage|sessionStorage")
                self.assertNotRegex(source, r"<form\b|<iframe\b")
                self.assertIn("navigator.clipboard.writeText", source)
                self.assertIn('role="status"', source)
                self.assertIn('aria-live="polite"', source)
                self.assertTrue(all(button.get("type") == "button" for button in tags.buttons))
                self.assertTrue(len(tags.buttons) >= 2)

    def test_nav_ids_unique_and_accessible(self):
        for filename, _, _, _, source, tags in self.each_page():
            with self.subTest(filename=filename):
                self.assertEqual(len(tags.ids), len(set(tags.ids)))
                self.assertIn("main", tags.ids)
                self.assertIn('href="#main"', source)
                self.assertIn('aria-current="page"', source)
                self.assertIn('focus-visible', source)
                self.assertIn('@media', source)

    def test_field_quote_landmarks_are_localized(self):
        expected = {
            "en": ("Languages", "Workflow"),
            "pt-BR": ("Idiomas", "Etapas da cotação"),
            "es": ("Idiomas", "Pasos de la cotización"),
            "fr": ("Langues", "Étapes du devis"),
            "de": ("Sprachen", "Schritte zur Angebotserstellung"),
        }
        for filename, lang, _, _, source, _ in self.each_page():
            with self.subTest(filename=filename):
                languages, steps = expected[lang]
                self.assertEqual(source.count(f'<nav class="lang" aria-label="{languages}">'), 1)
                self.assertEqual(source.count(f'<section class="grid" aria-label="{steps}">'), 1)

    def test_hub_reciprocal_entry_points(self):
        # Each complete landing now links to the worksheet in its own language.
        # Preserve the public fragments independently of the HTML rendering method.
        home_paths = {"/zion-app-network/"} | {
            f"/zion-app-network/home-{locale}.html" for locale in ("pt", "es", "fr", "de")
        }
        for filename, lang, directory_lang, _ in CASES:
            home = "index.html" if lang == "en" else f"home-{directory_lang}.html"
            with self.subTest(landing=home, worksheet=filename):
                source = (ROOT / home).read_text(encoding="utf-8")
                tags = Tags()
                tags.feed(source)
                self.assertEqual(tags.html_lang, lang)
                self.assertEqual(tags.links.count("/zion-app-network/" + filename), 1)
                self.assertTrue(home_paths.issubset(set(tags.links)))
                self.assertEqual(tags.ids.count("field-quote-readiness-2026"), 1)
                self.assertEqual(tags.ids.count("field-quote-readiness-title"), 1)
                self.assertEqual(len(tags.ids), len(set(tags.ids)))


    def test_visit_handoff_example_returns_to_the_local_delay_simulator(self):
        for filename, lang, _, _ in CASES:
            with self.subTest(locale=lang):
                src = filename.replace("field-quote-readiness", "field-visit-handoff")
                suffix = "" if lang == "en" else "-" + lang[:2]
                dest = f"app-network-batch67-sept27{suffix}.html"
                html = (ROOT / src).read_text(encoding="utf-8")
                example = html.split('aria-labelledby="sample-handoff"', 1)[1].split("</aside>", 1)[0]
                links = Tags()
                links.feed(example)
                guide_suffix = "-pt-br" if lang == "pt-BR" else suffix
                guidance = f"field-documentation-readiness{guide_suffix}.html#pedido-titulo"
                support = f"app-network-ai-customer-support-2026{suffix}.html#support-handoff-worked-example"
                lifecycle = f"equipment-lifecycle-decision-guide-2026{guide_suffix}.html#equipment-destination-example"
                self.assertEqual(links.link_attributes, [
                    {"href": dest + "#calculator", "hreflang": lang},
                    {"href": guidance, "hreflang": lang},
                    {"class": "field-support-handoff-example", "href": support, "hreflang": lang},
                    {"href": lifecycle, "hreflang": lang},
                    {"data-expired-hold-example": None,
                     "href": f"app-network-operations-evidence-checklist-2026{guide_suffix}.html#late-po-window-example",
                     "hreflang": lang},
                ])
                simulator = (ROOT / dest).read_text(encoding="utf-8")
                target = Tags()
                target.feed(simulator)
                self.assertEqual(target.html_lang, lang)
                self.assertEqual(target.ids.count("calculator"), 1)
                self.assertEqual(target.links.count("/zion-app-network/" + src + "#sample-handoff"), 1)

    def test_visit_handoff_reciprocal_locales(self):
        for filename, lang, _, _, _, tags in self.each_page():
            with self.subTest(worksheet=filename):
                expected = filename.replace("field-quote-readiness-", "field-visit-handoff-", 1)
                handoff_links = [
                    link for link in tags.links if "field-visit-handoff-2026" in link
                ]
                target = expected + "#checklist-title"
                assisted = expected + "#assisted-installation"
                scope_change = expected + "#scope-change-title"
                self.assertEqual(handoff_links, [scope_change, assisted, target])
                card = (ROOT / filename).read_text(encoding="utf-8").split('id="quote-written-release"', 1)[1].split('</article>', 1)[0]
                release = Tags()
                release.feed(card)
                self.assertEqual(release.link_attributes, [{"href": scope_change, "hreflang": lang}])
                self.assertIn({"href": assisted, "hreflang": lang}, tags.link_attributes)
                self.assertIn({"href": target, "hreflang": lang}, tags.link_attributes)
                handoff = Tags()
                handoff.feed((ROOT / expected).read_text(encoding="utf-8"))
                self.assertEqual(handoff.html_lang, lang)
                self.assertEqual(handoff.ids.count("checklist-title"), 1)
                self.assertEqual(handoff.ids.count("scope-change-title"), 1)
                self.assertEqual(handoff.ids.count("scope-change-message"), 1)
                self.assertIn(BASE + filename, handoff.links)


    def test_equipment_guide_shows_a_separate_destination_record(self):
        for worksheet, lang, _, _ in CASES:
            with self.subTest(locale=lang):
                suffix = worksheet.removeprefix("field-quote-readiness-2026").removesuffix(".html")
                source = (ROOT / ("equipment-lifecycle-decision-guide-2026" + suffix + ".html")).read_text(encoding="utf-8")
                blocks = re.findall(r'<section class="panel" id="equipment-destination-example".*?</section>', source, re.S)
                self.assertEqual(len(blocks), 1)
                block = blocks[0]
                self.assertIn('aria-labelledby="equipment-destination-title"', block)
                self.assertIn('<h2 id="equipment-destination-title">', block)
                paragraphs = re.findall(r'<p>(.*?)</p>', block)
                self.assertEqual(len(paragraphs), 6)
                for paragraph in paragraphs[:2]:
                    self.assertIn("EX-004", paragraph)
                    self.assertIn("EX-B07", paragraph)
                href = "field-service-completion-pack-2026" + suffix + ".html#report"
                links = Tags()
                links.feed(paragraphs[2])
                self.assertEqual(links.link_attributes, [{"href": href, "hreflang": lang}])
                return_link = Tags()
                return_link.feed(paragraphs[3])
                self.assertEqual(return_link.link_attributes, [
                    {"href": f"field-visit-handoff-2026{suffix}.html#sample-handoff", "hreflang": lang},
                ])
                verification_name = f"asset-return-verification-guide{suffix}.html"
                verification_link = Tags()
                verification_link.feed(paragraphs[4])
                self.assertEqual(verification_link.link_attributes, [
                    {"href": verification_name + "#verify-return", "hreflang": lang},
                ])
                custody_link = Tags()
                custody_link.feed(paragraphs[5])
                self.assertEqual(custody_link.link_attributes, [
                    {"href": verification_name + "#split-custody", "hreflang": lang},
                ])
                verification = Tags()
                verification.feed((ROOT / verification_name).read_text(encoding="utf-8"))
                self.assertEqual(verification.html_lang, lang)
                self.assertEqual(verification.ids.count("verify-return"), 1)
                self.assertEqual(verification.ids.count("split-custody"), 1)
                split_blocks = re.findall(r'<section class="section" id="split-custody".*?</section>', (ROOT / verification_name).read_text(encoding="utf-8"), re.S)
                self.assertEqual(len(split_blocks), 1)
                split = Tags()
                split.feed(split_blocks[0])
                back_link = f"/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-destination-example"
                self.assertEqual([attrs for attrs in split.link_attributes if attrs.get("href") == back_link], [
                    {"href": back_link, "hreflang": lang},
                ])
                target = Tags()
                target.feed((ROOT / href.split("#", 1)[0]).read_text(encoding="utf-8"))
                self.assertEqual(target.html_lang, lang)
                self.assertEqual(target.ids.count("report"), 1)
                self.assertLess(source.index(block), source.index('<section class="panel"><h2>'))

    def test_pilot_example_uses_the_same_stop_decision_in_all_locales(self):
        for worksheet, lang, _, _ in CASES:
            with self.subTest(locale=lang):
                suffix = worksheet.removeprefix("field-quote-readiness-2026").removesuffix(".html")
                source = (ROOT / ("app-to-pilot-paths-2026" + suffix + ".html")).read_text(encoding="utf-8")
                examples = re.findall(r'<section class="card" id="pilot-acceptance-example".*?</section>', source, re.S)
                self.assertEqual(len(examples), 1)
                example = examples[0]
                self.assertIn('aria-labelledby="pilot-acceptance-title"', example)
                self.assertIn('<h2 id="pilot-acceptance-title">', example)
                for number in ('17', '18', '20', '3'):
                    self.assertRegex(example, rf'\b{number}\b')
                self.assertEqual(example.count('<strong>'), 2)
                self.assertLess(source.index(example), source.index('aria-labelledby="pilot-privacy-title"'))

    def test_pilot_guide_selector_announces_each_language(self):
        names = ("English", "Português", "Español", "Français", "Deutsch")
        variants = [(lang, name.removeprefix("field-quote-readiness-2026").removesuffix(".html"))
                    for name, lang, _, _ in CASES]
        for lang, suffix in variants:
            with self.subTest(locale=lang):
                name = "app-to-pilot-paths-2026" + suffix + ".html"
                source = (ROOT / name).read_text(encoding="utf-8")
                navs = re.findall(r'<nav class="lang"[^>]*>.*?</nav>', source, re.S)
                self.assertEqual(len(navs), 1)
                nav = Tags()
                nav.feed(navs[0])
                self.assertEqual(re.findall(r'<a\b[^>]*>([^<]*)</a>', navs[0]), list(names))
                expected = []
                for to_lang, to_suffix in variants:
                    attrs = {"lang": to_lang, "hreflang": to_lang,
                             "href": "app-to-pilot-paths-2026" + to_suffix + ".html"}
                    if to_lang == lang:
                        attrs["aria-current"] = "page"
                    expected.append(attrs)
                self.assertEqual(nav.link_attributes, expected)

    def test_operations_sla_card_links_to_the_calculator_in_its_language(self):
        for worksheet, lang, _, _ in CASES:
            with self.subTest(locale=lang):
                suffix = worksheet.removeprefix("field-quote-readiness-2026").removesuffix(".html")
                source = (ROOT / ("app-network-operations-reliability-2026" + suffix + ".html")).read_text(encoding="utf-8")
                cards = re.findall(r'<article class="card">.*?</article>', source, re.S)
                self.assertEqual(len(cards), 4)
                self.assertIn("SLA", cards[-1])
                link = Tags()
                link.feed(cards[-1])
                prefix = "" if lang == "en" else "/pt" if lang == "pt-BR" else "/" + lang
                href = "https://ziontechgroup.com" + prefix + "/sla-calculator/"
                self.assertEqual(link.links.count(href), 1)
                self.assertIn({"href": href, "hreflang": lang}, link.link_attributes)
                self.assertEqual(source.count(href), 1)

    def test_handoff_and_completion_language_navigation_has_localized_name(self):
        labels = {"en": "Languages", "pt-BR": "Idiomas", "es": "Idiomas",
                  "fr": "Langues", "de": "Sprachen"}
        for family, prefix in (("field-visit-handoff-", BASE),
                               ("field-service-completion-pack-", "")):
            names = [item[0].replace("field-quote-readiness-", family, 1) for item in CASES]
            for name, (_, lang, _, _) in zip(names, CASES):
                with self.subTest(page=name):
                    source = (ROOT / name).read_text(encoding="utf-8")
                    navs = re.findall(r"<nav\b[^>]*>.*?</nav>", source, re.S)
                    self.assertEqual(len(navs), 1)
                    nav = Tags()
                    nav.feed(navs[0])
                    self.assertEqual(nav.nav_labels, [labels[lang]])
                    self.assertEqual(nav.links, [prefix + target for target in names])

    def test_field_documentation_links_to_localized_pending_acceptance_example(self):
        for suffix, lang in (("", "en"), ("-pt-br", "pt-BR"), ("-es", "es"), ("-fr", "fr"), ("-de", "de")):
            with self.subTest(lang=lang):
                guide_name = f"field-documentation-readiness{suffix}.html"
                checklist_name = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                source = (ROOT / guide_name).read_text(encoding="utf-8")
                guide = Tags()
                guide.feed(source)
                href = f"{checklist_name}#acceptance-pending-example"
                self.assertEqual(guide.html_lang, lang)
                self.assertEqual(guide.links.count(href), 1)
                self.assertIn({"href": href, "hreflang": lang}, guide.link_attributes)
                self.assertRegex(source, r'id="report-handoff-example"[^>]*>[^\n]+</p>\n<p class="acceptance-pending-reference">')
                target = Tags()
                target.feed((ROOT / checklist_name).read_text(encoding="utf-8"))
                self.assertEqual(target.html_lang, lang)
                self.assertEqual(target.ids.count("acceptance-pending-example"), 1)
                back = f"{guide_name}#report-handoff-example"
                self.assertEqual(target.links.count(back), 1)
                self.assertIn({"href": back, "hreflang": lang, "data-field-documentation-return": None}, target.link_attributes)
                self.assertEqual(guide.ids.count("report-handoff-example"), 1)
                unchanged_request = f"{guide_name}#pedido-titulo"
                self.assertEqual(target.links.count(unchanged_request), 1)
                self.assertIn({"href": unchanged_request, "hreflang": lang}, target.link_attributes)
                example = re.search(r'<h3[^>]*id="acceptance-pending-example"[^>]*>.*?</div>', (ROOT / checklist_name).read_text(encoding="utf-8"), re.S)
                self.assertIsNotNone(example)
                self.assertIn(f'href="{back}"', example.group())

    def test_operations_closeout_links_to_localized_completion_report(self):
        for filename, lang, _, _ in CASES:
            suffix = filename.removeprefix("field-quote-readiness-2026")
            checklist_name = "app-network-operations-evidence-checklist-2026" + suffix
            report_name = "field-service-completion-pack-2026" + suffix
            with self.subTest(checklist=checklist_name):
                checklist = Tags()
                checklist.feed((ROOT / checklist_name).read_text(encoding="utf-8"))
                self.assertEqual(checklist.html_lang, lang)
                report_links = [link for link in checklist.links if "field-service-completion-pack-2026" in link]
                fragments = ("representative-test", "departure-example-title", "report", "rollback-example",
                             "tempos-do-incidente" if lang == "pt-BR" else "incident-timing")
                self.assertEqual(report_links, [report_name + "#" + fragment for fragment in fragments])
                report = Tags()
                report.feed((ROOT / report_name).read_text(encoding="utf-8"))
                self.assertEqual(report.html_lang, lang)
                for fragment in fragments:
                    self.assertEqual(report.ids.count(fragment), 1)
                back_links = [link for link in report.links if "app-network-operations-evidence-checklist-2026" in link]
                targets = ('acceptance-pending-example', 'before-closure')
                # Departure, incident timing, and rollback preserve their existing
                # contextual paths to the pending-acceptance decision.
                expected_back_links = ('acceptance-pending-example', 'acceptance-pending-example',
                                       'before-closure', 'acceptance-pending-example', 'before-closure')
                self.assertEqual(back_links, [f'{checklist_name}#{target}' for target in expected_back_links])
                for target in targets:
                    self.assertEqual(checklist.ids.count(target), 1)

    def test_network_home_field_quote_links_to_localized_supplier_cost_example(self):
        panel_source = (ROOT / "supplier-coverage.html").read_text(encoding="utf-8")
        for _, lang, short, _ in CASES:
            home_name = "index.html" if short == "en" else f"home-{short}.html"
            with self.subTest(home=home_name):
                source = (ROOT / home_name).read_text(encoding="utf-8")
                article = re.search(r'<article\b[^>]*id="field-quote-readiness-2026"[^>]*>.*?</article>', source, re.S)
                self.assertIsNotNone(article)
                card = Tags()
                card.feed(article.group(0))
                href = f"/zion-app-network/supplier-coverage.html#{short}"
                links = [a for a in card.link_attributes if a.get("class") == "supplier-cost-home-example"]
                self.assertEqual(links, [{"class": "supplier-cost-home-example", "href": href, "hreflang": lang}])
                panel = re.search(rf'<section id="{short}" lang="{lang}"[^>]*>.*?</section>', panel_source, re.S)
                self.assertIsNotNone(panel)
                self.assertIn("data-coverage-comparison", panel.group(0))

    def test_completion_pack_links_to_localized_missing_evidence_guide(self):
        labels = {"en":"Open the written request for missing field evidence","pt-BR":"Abrir o modelo de pedido de evidências de campo","es":"Abrir el modelo para solicitar evidencias de campo","fr":"Ouvrir le modèle de demande de justificatifs de terrain","de":"Musteranfrage für fehlende Nachweise vor Ort öffnen"}
        for worksheet, lang, _, _ in CASES:
            suffix = worksheet.removeprefix("field-quote-readiness-2026").removesuffix(".html")
            report_name = "field-service-completion-pack-2026" + suffix + ".html"
            guide_name = "field-documentation-readiness" + suffix + ".html"
            evidence_name = "app-network-operations-evidence-checklist-2026" + suffix + ".html"
            with self.subTest(locale=lang):
                source = (ROOT / report_name).read_text(encoding="utf-8")
                report = Tags()
                report.feed(source)
                path = source.split('<section aria-labelledby="explore">', 1)[1].split("</section>", 1)[0]
                request_href = guide_name + "#pedido-titulo"
                expected = f'<a href="{request_href}" hreflang="{lang}">{labels[lang]}</a>'
                self.assertEqual(path.count(expected), 1)
                partial_request = {"data-partial-verification-request": None,
                                   "href": request_href, "hreflang": lang}
                self.assertEqual([a for a in report.link_attributes if a.get("href") == request_href], [
                    {"class": "report-correction-request", "href": request_href, "hreflang": lang},
                    partial_request,
                    {"href": request_href, "hreflang": lang},
                ])
                partial = Tags()
                partial.feed(source.split('id="partial-verification"', 1)[1].split("</section>", 1)[0])
                self.assertEqual([a for a in partial.link_attributes if a.get("href") == request_href],
                                 [partial_request])
                explore = Tags()
                explore.feed(path)
                self.assertEqual(explore.links.count(request_href), 1)
                position = explore.links.index(request_href)
                self.assertGreater(position, 0)
                self.assertEqual(explore.links[position - 1], evidence_name + '#before-closure')
                self.assertEqual(report.ids.count("report"), 1)
                target = Tags()
                target.feed((ROOT / guide_name).read_text(encoding="utf-8"))
                self.assertEqual(target.html_lang, lang)
                href = report_name + "#report"
                self.assertNotIn(report_name, target.links)
                self.assertEqual([link for link in target.link_attributes if link.get("href") == href], [
                    {"class": "photo-restriction-report", "href": href, "hreflang": lang},
                    {"href": href, "hreflang": lang, "data-timestamp-completion-report": None},
                    {"href": href, "hreflang": lang},
                ])
                self.assertEqual(report.ids.count("report"), 1)
                self.assertEqual(target.ids.count("report-handoff-example"), 1)
                self.assertEqual(target.ids.count("pedido-titulo"), 1)
                self.assertEqual([link for link in target.link_attributes if link.get("href") == report_name + "#partial-verification"], [
                    {"class": "field-documentation-partial-return", "href": report_name + "#partial-verification", "hreflang": lang},
                ])

    def test_portuguese_field_documentation_footer_keeps_visitor_locale(self):
        name = "field-documentation-readiness-pt-br.html"
        source = (ROOT / name).read_text(encoding="utf-8")
        footers = re.findall(r"<footer\b[^>]*>.*?</footer>", source, re.S)
        self.assertEqual(len(footers), 1)
        tags = Tags()
        tags.feed(footers[0])
        self.assertEqual(tags.links, [
            "https://ziontechgroup.com/pt/",
            BASE + "home-pt.html",
            "https://ziontechgroup.com/discovery/",
            "https://ziontechgroup.com/plans/",
            "https://github.com/Zion-support/zion-app-network",
        ])

    def test_completion_pack_avoids_unpublished_localized_service_plans(self):
        cases = {
            "en": ("en/plans/", "Service plans</a>"),
            "pt-BR": ("plans/", 'hreflang="pt-BR">Planos de serviço</a>'),
            "es": ("en/plans/", 'hreflang="en">Planes de servicio (en inglés)</a>'),
            "fr": ("en/plans/", 'hreflang="en">Offres de service (en anglais)</a>'),
            "de": ("en/plans/", 'hreflang="en">Serviceangebote (auf Englisch)</a>'),
        }
        for worksheet, lang, locale, _ in CASES:
            with self.subTest(locale=lang):
                name = worksheet.replace("field-quote-readiness", "field-service-completion-pack", 1)
                source = (ROOT / name).read_text(encoding="utf-8")
                page = Tags()
                page.feed(source)
                route, label = cases[lang]
                href = "https://ziontechgroup.com/" + route
                self.assertEqual([link for link in page.links if link.endswith("/plans/")], [href])
                self.assertIn(label, source)
                self.assertEqual(page.ids.count("report"), 1)

    def test_handoff_resources_region_uses_the_localized_visible_heading(self):
        expected = {"en": "Start Here", "pt-BR": "Comece aqui", "es": "Empiece aquí",
                    "fr": "Commencez ici", "de": "Hier beginnen"}
        for worksheet, lang, _, _ in CASES:
            name = worksheet.replace("field-quote-readiness-", "field-visit-handoff-", 1)
            with self.subTest(handoff=name):
                source = (ROOT / name).read_text(encoding="utf-8")
                headings = re.findall(
                    r'<section aria-labelledby="handoff-resources-title">\s*'
                    r'<h2 id="handoff-resources-title">([^<]+)</h2>', source,
                )
                self.assertEqual(headings, [expected[lang]])
                self.assertNotIn('aria-label="Zion Apps Network resources"', source)
                tags = Tags()
                tags.feed(source)
                self.assertEqual(tags.ids.count("handoff-resources-title"), 1)

    def test_handoff_resources_take_readers_to_localized_completion_report(self):
        labels = {"en": "Prepare the completion report", "pt-BR": "Preparar o relatório de conclusão",
                  "es": "Preparar el informe de finalización", "fr": "Préparer le compte rendu",
                  "de": "Abschlussbericht vorbereiten"}
        for worksheet, lang, _, _ in CASES:
            name = worksheet.replace("field-quote-readiness-", "field-visit-handoff-", 1)
            report = worksheet.replace("field-quote-readiness-", "field-service-completion-pack-", 1)
            with self.subTest(handoff=name):
                source = (ROOT / name).read_text(encoding="utf-8")
                regions = re.findall(r'<section aria-labelledby="handoff-resources-title">.*?</section>',
                                     source, re.S)
                self.assertEqual(len(regions), 1)
                first_link = re.search(r'<a href="([^"]+)">([^<]+)</a>', regions[0])
                self.assertIsNotNone(first_link)
                self.assertEqual(first_link.groups(), (BASE + report + "#report", labels[lang]))
                target = Tags()
                target.feed((ROOT / report).read_text(encoding="utf-8"))
                self.assertEqual(target.html_lang, lang)
                self.assertEqual(target.ids.count("report"), 1)

    def test_handoff_stop_rule_links_to_localized_service_request(self):
        for filename, lang, _, _ in CASES:
            handoff_name = filename.replace("field-quote-readiness-", "field-visit-handoff-", 1)
            request_name = filename.replace("field-quote-readiness-", "datacenter-service-request-guide-", 1)
            with self.subTest(handoff=handoff_name):
                handoff_text = (ROOT / handoff_name).read_text(encoding="utf-8")
                handoff = Tags()
                handoff.feed(handoff_text)
                self.assertEqual(handoff.html_lang, lang)
                request_section = BASE + request_name + "#define-request"
                quote_return = request_name + "#prepare-quote"
                installation_return = request_name + "#rescheduled-installation"
                review_return = "/zion-app-network/" + request_name + "#review-handoff"
                links = [attrs for attrs in handoff.link_attributes
                         if "datacenter-service-request-guide-2026" in attrs.get("href", "")]
                self.assertEqual([attrs["href"] for attrs in links],
                                 [request_section, quote_return, installation_return, review_return])
                self.assertEqual([attrs["hreflang"] for attrs in links], [lang] * 4)
                review = Tags()
                review.feed(handoff_text.split('id="scope-change-example"', 1)[1].split("</section>", 1)[0])
                self.assertEqual([attrs for attrs in review.link_attributes
                                  if "datacenter-service-request-guide-2026" in attrs.get("href", "")],
                                 [{"href": review_return, "hreflang": lang, "data-scope-change-review-return": None}])

                stop_rule = re.findall(r'<aside class="warning" aria-labelledby="stop-title">.*?</aside>', handoff_text, re.S)
                self.assertEqual(len(stop_rule), 1)
                self.assertIn(f'href="{request_section}" hreflang="{lang}"', stop_rule[0])
                warning = Tags()
                warning.feed(stop_rule[0])
                self.assertEqual([href for href in warning.links if request_name in href], [request_section])
                rack = Tags()
                rack.feed(handoff_text.split('id="rack-site-readiness"', 1)[1].split("</section>", 1)[0])
                self.assertEqual([href for href in rack.links if request_name in href],
                                 [quote_return, installation_return])
                self.assertEqual([attrs["href"] for attrs in rack.link_attributes
                                  if "data-rack-quote-return" in attrs], [quote_return])

                request_source = (ROOT / request_name).read_text(encoding="utf-8")
                request = Tags()
                request.feed(request_source)
                self.assertEqual(request.html_lang, lang)
                self.assertEqual(request.ids.count("define-request"), 1)
                destinations = {
                    "prepare-quote": [BASE + handoff_name + "#rack-readiness-title"],
                    "rescheduled-installation": ["/zion-app-network/" + handoff_name + "#rack-readiness-title"],
                    "review-handoff": ["/zion-app-network/" + handoff_name + "#scope-change-title",
                                       BASE + handoff_name + "#checklist-title",
                                       "/zion-app-network/" + handoff_name + "#rack-access-evidence"],
                }
                reciprocal = [href for href in request.links
                              if "field-visit-handoff-2026" in href]
                self.assertEqual(reciprocal, [href for links in destinations.values() for href in links])
                for section_id, anchored in destinations.items():
                    self.assertEqual(request.ids.count(section_id), 1)
                    for href in anchored:
                        self.assertEqual(handoff.ids.count(href.split("#", 1)[1]), 1)
                    section = request_source.split(f'id="{section_id}"', 1)[1].split("</section>", 1)[0]
                    scoped = Tags()
                    scoped.feed(section)
                    self.assertEqual([(attrs["href"], attrs.get("hreflang"))
                                      for attrs in scoped.link_attributes
                                      if "field-visit-handoff-2026" in attrs.get("href", "")],
                                     [(href, lang) for href in anchored])
                self.assertEqual(handoff.ids.count("checklist-title"), 1)
                self.assertEqual(handoff.ids.count("rack-access-evidence"), 1)
                self.assertIn('id="rack-access-evidence" tabindex="-1"', handoff_text)


if __name__ == "__main__":
    unittest.main()
