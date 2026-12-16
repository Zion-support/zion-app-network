"""Publication contracts for the maintained guides and their original resources."""
import copy
import importlib.util
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('guides',ROOT/'scripts/render_localized_guides.py')
guides=importlib.util.module_from_spec(spec)
spec.loader.exec_module(guides)

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.tags=[]
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        self.tags.append((tag,dict(attrs)))
    def find(self,tag):
        return [attrs for t,attrs in self.tags if t==tag]

class LocalizedGuideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models=guides.load_guides()
        cls.original=json.loads((ROOT/'tests/fixtures/guide-original-destinations.json').read_text())

    def test_featured_readme_showcases_use_existing_canonical_language_pages(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        locales = {"en": "", "pt-BR": "-pt", "es": "-es", "fr": "-fr", "de": "-de"}
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        featured = readme.split("## ⭐ Featured — Q4 2026", 1)[1].split("\n## ", 1)[0]
        self.assertNotIn(base + "app/app-network-", featured)
        for family in ("agent-marketplace", "ai-stack-matcher", "implementation-vault",
                       "geotopics", "vertical-trust", "sales-leadgen", "ai-sdr-multi-agent",
                       "content-intelligence-geo-agent", "ai-recruiting-pipeline",
                       "ai-customer-support", "ai-marketing-campaign", "ai-sales-outreach",
                       "ai-voice-omnichannel", "ai-data-analytics"):
            stem = f"app-network-{family}-2026"
            routes = {lang: base + stem + suffix + ".html" for lang, suffix in locales.items()}
            for doc in ("README.md", "APPS_INDEX.md", "INTERLINKS-MASTER.md"):
                source = (ROOT / doc).read_text(encoding="utf-8")
                self.assertNotIn(f"{base}app/{stem}", source)
                if doc != "INTERLINKS-MASTER.md":
                    self.assertIn(routes["en"], source)
            for lang, suffix in locales.items():
                with self.subTest(family=family, locale=lang):
                    page = Page((ROOT / f"{stem}{suffix}.html").read_text(encoding="utf-8"))
                    self.assertEqual(page.find("html")[0]["lang"], lang)
                    self.assertTrue(page.find("nav")[0].get("aria-label"))
                    self.assertEqual([a["href"] for a in page.find("link") if a["rel"] == "canonical"], [routes[lang]])
                    self.assertEqual([a["content"] for a in page.find("meta") if a.get("property") == "og:url"], [routes[lang]])
                    self.assertEqual({a["hreflang"]: a["href"] for a in page.find("link") if a["rel"] == "alternate"}, routes)
                    switch = [a for a in page.find("a") if "lang" in a]
                    self.assertEqual(len(switch), len(routes))
                    self.assertEqual({(a["lang"], a["hreflang"]): a["href"] for a in switch},
                                     {(tag, tag): url for tag, url in routes.items()})
                    self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [lang])

    def test_featured_showcases_open_the_same_language_free_discovery(self):
        families = ("governance-trust", "saas-optimization", "operations-diagnostic")
        suffixes = {"en": "", "pt-BR": "-pt", "es": "-es", "fr": "-fr", "de": "-de"}
        for family in families:
            for lang, suffix in suffixes.items():
                with self.subTest(family=family, locale=lang):
                    file = ROOT / f"app-network-{family}-2026{suffix}.html"
                    page = Page(file.read_text(encoding="utf-8"))
                    self.assertEqual(page.find("html")[0]["lang"], lang)
                    links = [a["href"] for a in page.find("a") if "/discovery/" in a.get("href", "")]
                    path = "/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/"
                    self.assertEqual(links, ["https://ziontechgroup.com" + path])

    def test_saas_optimization_links_to_five_local_finops_guides(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        stem = "app-network-saas-optimization-2026"
        locales = {"en": ("", ""), "pt-BR": ("-pt", ".pt-br"), "es": ("-es", ".es"),
                   "fr": ("-fr", ".fr"), "de": ("-de", ".de")}
        routes = {tag: f"{base}{stem}{pair[0]}.html" for tag, pair in locales.items()}
        for tag, (suffix, guide) in locales.items():
            with self.subTest(locale=tag):
                page = Page((ROOT / f"{stem}{suffix}.html").read_text())
                self.assertEqual(page.find("html")[0]["lang"], tag)
                links = page.find("link")
                self.assertEqual([a["href"] for a in links if a["rel"] == "canonical"], [routes[tag]])
                self.assertEqual({a["hreflang"]: a["href"] for a in links if a["rel"] == "alternate"}, routes)
                switch = [x for x in page.find("a") if "lang" in x]
                self.assertEqual({x["lang"]: x["href"] for x in switch}, routes)
                self.assertEqual([x["lang"] for x in switch if x.get("aria-current") == "page"], [tag])
                guide_path = f"finops-pilot-path{guide}.html"
                self.assertEqual([x for x in page.find("a") if "data-finops-pilot-guide" in x],
                                 [{"href": f"/zion-app-network/{guide_path}", "hreflang": tag,
                                   "data-finops-pilot-guide": None}])
                self.assertEqual(Page((ROOT / guide_path).read_text()).find("html")[0]["lang"], tag)

    def test_customer_success_links_to_local_pending_acceptance_evidence(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        stem = "app-network-customer-success-suite-2026"
        suffixes = {"en": "", "pt-BR": "-pt", "es": "-es", "fr": "-fr", "de": "-de"}
        urls = {tag: f"{base}{stem}{suffix}.html" for tag, suffix in suffixes.items()}
        for tag, suffix in suffixes.items():
            with self.subTest(locale=tag):
                page = Page((ROOT / f"{stem}{suffix}.html").read_text())
                self.assertEqual(page.find("html")[0]["lang"], tag)
                self.assertEqual([x["href"] for x in page.find("link") if x["rel"] == "canonical"], [urls[tag]])
                self.assertEqual({x["hreflang"]: x["href"] for x in page.find("link") if x["rel"] == "alternate"}, urls)
                nav = [x for x in page.find("a") if "lang" in x]
                self.assertEqual({(x["lang"], x["hreflang"]): x["href"] for x in nav}, {(t, t): u for t, u in urls.items()})
                self.assertEqual([x["lang"] for x in nav if x.get("aria-current") == "page"], [tag])
                discovery_path = "/discovery/" if tag == "pt-BR" else f"/{tag}/discovery/"
                discovery_links = [a["href"] for a in page.find("a") if "/discovery/" in a.get("href", "")]
                self.assertEqual(discovery_links, ["https://ziontechgroup.com" + discovery_path])
                target = f"app-network-operations-evidence-checklist-2026{'-pt-br' if tag == 'pt-BR' else suffix}.html"
                links = [x for x in page.find("a") if "data-customer-acceptance-guide" in x]
                self.assertEqual(links, [{"href": f"/zion-app-network/{target}#acceptance-pending-example",
                                          "hreflang": tag, "data-customer-acceptance-guide": None}])
                evidence = Page((ROOT / target).read_text())
                self.assertEqual(evidence.find("html")[0]["lang"], tag)
                self.assertEqual([x.get("tabindex") for x in evidence.find("h3") if x.get("id") == "acceptance-pending-example"], ["-1"])

    def test_localization_hub_routes_to_matching_published_directory_languages(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        stem = "app-network-multilingual-localization-2026"
        locales = {"en": ("", "en"), "pt-BR": ("-pt", "pt"), "es": ("-es", "es"),
                   "fr": ("-fr", "fr"), "de": ("-de", "de")}
        routes = {tag: f"{base}{stem}{pair[0]}.html" for tag, pair in locales.items()}
        for tag, (suffix, directory) in locales.items():
            with self.subTest(locale=tag):
                page = Page((ROOT / f"{stem}{suffix}.html").read_text())
                self.assertEqual(page.find("html"), [{"lang": tag}])
                self.assertEqual([a["href"] for a in page.find("link") if a["rel"] == "canonical"], [routes[tag]])
                self.assertEqual({a["hreflang"]: a["href"] for a in page.find("link") if a["rel"] == "alternate"}, routes)
                switch = [a for a in page.find("a") if "lang" in a]
                self.assertEqual({a["lang"]: a["href"] for a in switch}, routes)
                self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [tag])
                self.assertEqual([a for a in page.find("a") if "data-localization-directory" in a],
                                 [{"href": f"/zion-app-network/directory-{directory}.html", "hreflang": tag,
                                   "data-localization-directory": None}])
                self.assertIn(f"lang: {tag}", (ROOT / f"directory-{directory}.html").read_text().splitlines())
                self.assertTrue(any(a["href"] == "https://ziontechgroup.com/discovery/" for a in page.find("a")))

    def test_operations_diagnostics_link_locales_and_measurable_pilot_stop_rule(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        stem = "app-network-operations-diagnostic-2026"
        suffixes = {"en": "", "pt-BR": "-pt", "es": "-es", "fr": "-fr", "de": "-de"}
        routes = {tag: f"{base}{stem}{suffix}.html" for tag, suffix in suffixes.items()}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                html = (ROOT / f"{stem}{suffix}.html").read_text()
                page = Page(html)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                self.assertEqual([a["href"] for a in page.find("link") if a["rel"] == "canonical"], [routes[lang]])
                self.assertEqual({a["hreflang"]: a["href"] for a in page.find("link") if a["rel"] == "alternate"}, routes)
                switch = [a for a in page.find("a") if "lang" in a]
                self.assertEqual({(a["lang"], a["hreflang"]): a["href"] for a in switch}, {(l, l): u for l, u in routes.items()})
                self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [lang])
                target = f"app-to-pilot-paths-2026{'-pt-br' if lang == 'pt-BR' else suffix}.html"
                guide = [a for a in page.find("a") if "data-diagnostic-pilot-guide" in a]
                self.assertEqual(guide, [{"href": f"/zion-app-network/{target}#pilot-acceptance-example", "hreflang": lang, "data-diagnostic-pilot-guide": None}])
                target_page = Page((ROOT / target).read_text())
                self.assertEqual(target_page.find("html")[0]["lang"], lang)
                self.assertEqual([s["tabindex"] for s in target_page.find("section") if s.get("id") == "pilot-acceptance-example"], ["-1"])
                self.assertIn("https://ziontechgroup.com/ops-diagnostic-sprint/", [a["href"] for a in page.find("a")])
                self.assertNotIn("40%", html)

    def test_field_voice_locales_switch_and_link_to_the_handoff_example(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        stem = "app-network-voice-field-2026"
        suffixes = {"en": "", "pt-BR": "-pt", "es": "-es", "fr": "-fr", "de": "-de"}
        routes = {tag: f"{base}{stem}{suffix}.html" for tag, suffix in suffixes.items()}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                report = ROOT / f"{stem}{suffix}.html"
                page = Page(report.read_text())
                self.assertEqual(page.find("html"), [{"lang": lang}])
                metadata = page.find("link")
                self.assertEqual([a["href"] for a in metadata if a["rel"] == "canonical"], [routes[lang]])
                self.assertEqual({a["hreflang"]: a["href"] for a in metadata if a["rel"] == "alternate"}, routes)
                self.assertEqual([a["content"] for a in page.find("meta") if a.get("property") == "og:url"], [routes[lang]])
                switch = [a for a in page.find("a") if "lang" in a]
                self.assertEqual(len(switch), 5)
                self.assertEqual({a["lang"]: a["href"] for a in switch}, routes)
                self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [lang])
                guide = f"field-visit-handoff-2026{'-pt-br' if lang == 'pt-BR' else suffix}.html"
                self.assertEqual([a for a in page.find("a") if "data-field-handoff-guide" in a], [{
                    "href": f"/zion-app-network/{guide}#sample-handoff", "hreflang": lang, "data-field-handoff-guide": None
                }])
                target = Page((ROOT / guide).read_text())
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual(sum(x.get("id") == "sample-handoff" for x in target.find("h2")), 1)
                self.assertIn("https://ziontechgroup.com/voice-field-automation/", [a["href"] for a in page.find("a")])
                discovery_path = "/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/"
                discovery_links = [a["href"] for a in page.find("a") if "/discovery/" in a.get("href", "")]
                self.assertEqual(discovery_links, ["https://ziontechgroup.com" + discovery_path])
                self.assertNotIn("40%", report.read_text())

    def test_governance_showcases_bind_language_navigation_and_canonical_to_real_files(self):
        import gen_html
        expected = {lang: url for lang, url in gen_html.LANGS}
        prefix = "https://ziontechgroup.com/zion-app-network/"
        for code, (lang, _, nav_label) in gen_html.LOCALES.items():
            with self.subTest(locale=lang):
                url = expected[lang]
                filename = url.removeprefix(prefix)
                self.assertNotIn("/", filename)
                body = (ROOT / filename).read_text()
                self.assertEqual(body, gen_html.assemble(code) + "\n")
                self.assertNotIn("__CSS__", body)
                page = Page(body)
                self.assertEqual(page.find("html"), [{"lang": lang}])
                self.assertEqual(page.find("nav")[0]["aria-label"], nav_label)
                links = page.find("link")
                self.assertEqual([a["href"] for a in links if a["rel"] == "canonical"], [url])
                self.assertEqual({a["hreflang"]: a["href"] for a in links
                                  if a["rel"] == "alternate"}, expected)
                self.assertEqual([a["content"] for a in page.find("meta")
                                  if a.get("property") == "og:url"], [url])
                switch = [a for a in page.find("a") if "hreflang" in a]
                self.assertEqual(len(switch), len(expected))
                self.assertEqual({a["lang"]: a["href"] for a in switch}, expected)
                self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [lang])
                self.assertTrue(all(a["lang"] == a["hreflang"] for a in switch))

    def test_logistics_stockout_card_links_to_local_return_hold_example(self):
        labels = {'en': 'See how to handle a serial-number mismatch', 'pt-BR': 'Veja como tratar uma divergência de número de série', 'es': 'Consulta cómo gestionar una discrepancia de número de serie', 'fr': 'Voir comment traiter un écart de numéro de série', 'de': 'So behandeln Sie abweichende Seriennummern'}
        for lang, showcase_suffix, guide_suffix in (
            ('en', '', ''), ('pt-BR', '-pt', '-pt-br'), ('es', '-es', '-es'),
            ('fr', '-fr', '-fr'), ('de', '-de', '-de'),
        ):
            with self.subTest(locale=lang):
                source = (ROOT / f'app-network-batch99-oct08{showcase_suffix}.html').read_text()
                guide_file = f'asset-return-verification-guide{guide_suffix}.html'
                expected = f'/zion-app-network/{guide_file}#verify-return'
                cards = [part for part in source.splitlines() if 'https://ziontechgroup.com/stockout-predictor/' in part]
                self.assertEqual(len(cards), 1)
                self.assertIn('https://github.com/Zion-support/stockout-predictor', cards[0])
                self.assertIn(f'<a href="{expected}" hreflang="{lang}">{labels[lang]}</a>', cards[0])
                self.assertEqual(source.count(expected), 1)
                destination = Page((ROOT / guide_file).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual(sum(s.get('id') == 'verify-return' for s in destination.find('section')), 1)

    def test_all_maintained_families_have_complete_distinct_translations(self):
        self.assertEqual({g['id'] for g in self.models},{'catalog-navigation','calculator-planning','green-education','infrastructure','industry-planning','govtech','legal-ops','field-service','reliability-sre','people-energy','q4-showcase','real-estate','service-request','asset-return-verification','form-builder-planning','mining-planning', 'storage-maintenance'})
        for model in self.models:
            for locale in guides.LOCALES:
                c=model['locales'][locale]
                for field in ('title','description','intro','scope'):
                    self.assertGreater(len(c[field]),15)
                    if locale!='en':
                        self.assertNotEqual(c[field],model['locales']['en'][field])
                self.assertGreaterEqual(len(c['steps']),3)
                self.assertGreater(len(c['example']['body']),70)
                self.assertEqual(len({s['id'] for s in c['sections']}),len(c['sections']))
                self.assertEqual(set(guides.UI[locale]),set(guides.UI['en']))

    def test_infrastructure_distinguishes_backup_success_from_restore_acceptance(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        captions = {
            "en": "Fictional example: a successful backup is not a verified restore",
            "pt": "Exemplo fictício: backup concluído não comprova restauração",
            "es": "Ejemplo ficticio: una copia completada no demuestra la restauración",
            "fr": "Exemple fictif : une sauvegarde réussie ne prouve pas la restauration",
            "de": "Fiktives Beispiel: Eine erfolgreiche Sicherung belegt keine Wiederherstellung"
        }
        for locale, caption in captions.items():
            with self.subTest(locale=locale):
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'reliability')
                table = section['table']
                self.assertEqual(table['caption'], caption)
                self.assertEqual(len(table['columns']), 3)
                self.assertEqual(len(table['rows']), 2)
                self.assertIn('BK-04', table['rows'][0][0])
                self.assertIn('RT-04', table['rows'][1][0])
                self.assertNotEqual(table['rows'][0][2], table['rows'][1][2])
                rendered = guides.render(model, locale, self.models)
                self.assertIn(guides.comparison_table(table), rendered.split('id="reliability"', 1)[1].split('</section>', 1)[0])

    def test_restore_evidence_routes_to_the_local_controlled_change_review(self):
        restore = next(g for g in self.models if g['id'] == 'infrastructure')
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(restore, locale, self.models)
                source = html.split('id="reliability"', 1)[1].split('</section>', 1)[0]
                href = guides.route(sre, locale) + '#controlled-change'
                links = [a for a in Page(source).find('a') if a.get('href', '').endswith('#controlled-change')]
                self.assertEqual(links, [{'href': href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertIn('RT-04', source)
                self.assertIn('id="controlled-change"', guides.render(sre, locale, self.models))

    def test_sre_change_review_opens_the_local_restore_evidence_example(self):
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = 'https://ziontechgroup.com' + guides.route(infrastructure, locale) + '#reliability'
                html = guides.render(sre, locale, self.models)
                section = html.split('id="controlled-change"', 1)[1].split('</section>', 1)[0]
                destinations = [a for a in Page(section).find('a') if a.get('href') == href]
                self.assertEqual(len(destinations), 1)
                self.assertEqual(destinations[0]['hreflang'], guides.UI[locale]['lang'])
                target = guides.render(infrastructure, locale, self.models)
                evidence = target.split('id="reliability"', 1)[1].split('</section>', 1)[0]
                self.assertIn('BK-04', evidence)
                self.assertIn('RT-04', evidence)

    def test_property_maintenance_links_to_define_the_local_technical_request(self):
        property_guide = next(g for g in self.models if g['id'] == 'real-estate')
        service_request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = 'https://ziontechgroup.com' + guides.route(service_request, locale) + '#define-request'
                html = guides.render(property_guide, locale, self.models)
                section = html.split('id="property-resources"', 1)[1].split('</section>', 1)[0]
                destinations = [a for a in Page(section).find('a') if a.get('href') == href]
                self.assertEqual(len(destinations), 1)
                self.assertEqual(destinations[0]['hreflang'], guides.UI[locale]['lang'])
                self.assertIn('id="define-request"', guides.render(service_request, locale, self.models))

    def test_asset_return_records_expected_and_observed_serials_separately(self):
        guide = next(g for g in self.models if g['id'] == 'asset-return-verification')
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                verify = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'verify-return')
                table = verify['table']
                labels.add(table['caption'])
                self.assertEqual(len(table['rows']), 3)
                self.assertEqual([('TESTE-042' in row[1], 'TESTE-024' in row[1]) for row in table['rows']],
                                 [(True, False), (False, True), (False, False)])
                html = guides.render(guide, locale, self.models)
                section = html.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                self.assertEqual(Page(section).find('th'), [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 3)
                links = Page(section).find('a')
                self.assertEqual(len(links), 4)
                suffix = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}[locale]
                name = f'field-documentation-readiness{suffix}.html'
                lang = guides.UI[locale]['lang']
                self.assertEqual(links[3], {'href': f'/zion-app-network/{name}#pedido-titulo', 'hreflang': lang})
                target = Page((ROOT / name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in target.find('h2')].count('pedido-titulo'), 1)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_asset_return_links_directly_to_the_local_completion_template(self):
        model = next(g for g in self.models if g['id'] == 'asset-return-verification')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                target = 'field-service-completion-pack-2026' + suffix + '.html'
                html = guides.render(model, locale, self.models)
                section = html.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if target in a.get('href', '')]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0]['href'], '/zion-app-network/' + target + '#report')
                self.assertEqual(links[0]['hreflang'], guides.UI[locale]['lang'])
                self.assertIn('id="report"', (ROOT / target).read_text())

    def test_operations_hub_discovery_action_opens_the_local_questionnaire(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                prefix = '' if locale == 'pt' else f'/{locale}'
                overview = (ROOT / f'app-network-operations-reliability-2026{suffix}.html').read_text(encoding='utf-8')
                before_actions, actions = overview.split('<div class="actions">', 1)
                actions = actions.split('</div>', 1)[0]
                hrefs = [a['href'] for a in Page(actions).find('a') if '/discovery/' in a['href']]
                self.assertEqual(hrefs, [f'{guides.ORIGIN}{prefix}/discovery/#dq'])
                self.assertTrue(any(a['href'] == f'{guides.ORIGIN}{prefix}/discovery/' for a in Page(before_actions).find('a')))

    def test_operations_hub_sla_card_opens_the_local_closure_evidence(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                tag = guides.UI[locale]['lang']
                filename = 'app-network-operations-evidence-checklist-2026' + suffix + '.html'
                hub = (ROOT / ('app-network-operations-reliability-2026' + suffix + '.html')).read_text()
                card = hub.split('<div class="grid">', 1)[1].split('</article>', 4)[3]
                links = Page(card).find('a')
                self.assertEqual(
                    [a for a in links if a['href'].startswith('app-network-operations-evidence-checklist-')],
                    [{'href': filename + '#before-closure', 'hreflang': tag}],
                )
                self.assertEqual(sum('/sla-calculator/' in a['href'] for a in links), 1)
                actions = hub.split('<div class="actions">', 1)[1].split('</div>', 1)[0]
                self.assertEqual(sum(a['href'] == filename for a in Page(actions).find('a')), 1)
                checklist = Page((ROOT / filename).read_text())
                self.assertEqual(checklist.find('html')[0]['lang'], tag)
                self.assertEqual(sum(a.get('id') == 'before-closure' for _, a in checklist.tags), 1)

    def test_operations_hub_incident_card_opens_the_local_restoration_example(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                tag = guides.UI[locale]['lang']
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                fragment = 'tempos-do-incidente' if locale == 'pt' else 'incident-timing'
                hub = (ROOT / ('app-network-operations-reliability-2026' + suffix + '.html')).read_text()
                card = hub.split('<div class="grid">', 1)[1].split('</article>', 2)[1]
                links = Page(card).find('a')
                self.assertEqual(
                    [a for a in links if a['href'].startswith('field-service-completion-pack-')],
                    [{'href': filename + '#' + fragment, 'hreflang': tag}],
                )
                if locale in {'en', 'pt'}:
                    guide_suffix = '-pt' if locale == 'pt' else ''
                    original = guides.ORIGIN + '/apps/operations-reliability-ai-2026' + guide_suffix + '.html'
                    self.assertIn(original, [a['href'] for a in links])
                report = Page((ROOT / filename).read_text())
                self.assertEqual(report.find('html')[0]['lang'], tag)
                self.assertEqual([a['id'] for a in report.find('h2') if a.get('id') == fragment], [fragment])

    def test_operations_hub_field_card_opens_the_local_service_intake(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                file = ROOT / ('app-network-operations-reliability-2026' + suffix + '.html')
                html = file.read_text()
                card = html.split('<div class="grid">', 1)[1].split('</article>', 1)[0]
                href = guides.local_path(field, locale) + '#service-intake'
                self.assertEqual(
                    [a for a in Page(card).find('a') if 'network-field-service-showcase' in a['href']],
                    [{'href': href, 'hreflang': guides.UI[locale]['lang']}],
                )
                target = Page((ROOT / guides.local_path(field, locale)).read_text())
                self.assertEqual(target.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(sum(a.get('id') == 'service-intake' for _, a in target.tags), 1)

    def test_field_showcase_portuguese_discovery_uses_the_canonical_path(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        expected = {'en': '/en/discovery/', 'pt': '/discovery/', 'es': '/es/discovery/',
                    'fr': '/fr/discovery/', 'de': '/de/discovery/'}
        for locale, href in expected.items():
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                links = [a['href'] for a in Page(html).find('a') if '/discovery/' in a.get('href', '')]
                self.assertEqual(links, [href, href, href])

    def test_industry_language_switch_links_have_fragment_free_no_script_fallback(self):
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        self.assertTrue((ROOT / 'assets/preserve-planning-paths.js').is_file())
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                rendered = guides.render(industry, locale, self.models)
                nav = rendered.split(' data-preserve-planning-paths', 1)[1].split('</nav>', 1)[0]
                links = Page(nav).find('a')
                self.assertEqual([(a['href'], a['hreflang'], a.get('aria-current')) for a in links],
                                 [(guides.route(industry, lang), guides.UI[lang]['lang'],
                                   'page' if lang == locale else None) for lang in guides.LOCALES])

    def test_industry_it_operations_path_can_return_from_incident_evidence(self):
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                paths = guides.render(industry, locale, self.models)
                start = paths.split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                outbound = guides.route(sre, locale) + '#incident-evidence'
                self.assertEqual([a['hreflang'] for a in Page(start).find('a')
                                  if a['href'] == outbound], [lang])
                destination = (ROOT / guides.local_path(sre, locale)).read_text()
                parsed = Page(destination)
                self.assertEqual(parsed.find('html')[0]['lang'], lang)
                self.assertEqual([a['id'] for a in parsed.find('section')
                                  if a.get('id') == 'incident-evidence'], ['incident-evidence'])
                section = destination.split('id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                backlinks = [a for a in Page(section).find('a') if 'network-industry-planning' in a['href']]
                self.assertEqual([(a['href'], a['hreflang']) for a in backlinks],
                                 [(guides.route(industry, locale) + '#planning-paths', lang)])

    def test_industry_workplace_path_can_return_from_people_planning(self):
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        workplace = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                paths = guides.render(industry, locale, self.models)
                start = paths.split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                outbound = guides.route(workplace, locale) + '#people-planning'
                self.assertEqual([a['hreflang'] for a in Page(start).find('a')
                                  if a['href'] == outbound], [lang])
                destination = (ROOT / guides.local_path(workplace, locale)).read_text()
                parsed = Page(destination)
                self.assertEqual(parsed.find('html')[0]['lang'], lang)
                self.assertEqual([a['id'] for a in parsed.find('section')
                                  if a.get('id') == 'people-planning'], ['people-planning'])
                section = destination.split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                backlinks = [a for a in Page(section).find('a') if 'network-industry-planning' in a['href']]
                self.assertEqual([(a['href'], a['hreflang']) for a in backlinks],
                                 [(guides.route(industry, locale) + '#planning-paths', lang)])

    def test_industry_property_path_can_return_from_property_resources(self):
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        property_guide = next(g for g in self.models if g['id'] == 'real-estate')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                entry = (ROOT / guides.local_path(industry, locale)).read_text()
                self.assertEqual(Page(entry).find('html')[0]['lang'], lang)
                self.assertEqual(sum(a.get('id') == 'planning-paths' for a in Page(entry).find('section')), 1)
                start = entry.split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                outbound = guides.route(property_guide, locale) + '#property-resources'
                self.assertEqual([a['hreflang'] for a in Page(start).find('a')
                                  if a['href'] == outbound], [lang])
                destination = (ROOT / guides.local_path(property_guide, locale)).read_text()
                self.assertEqual(Page(destination).find('html')[0]['lang'], lang)
                self.assertEqual(sum(a.get('id') == 'property-resources'
                                     for a in Page(destination).find('section')), 1)
                section = destination.split('id="property-resources"', 1)[1].split('</section>', 1)[0]
                backlinks = [a for a in Page(section).find('a') if 'network-industry-planning' in a['href']]
                self.assertEqual([(a['href'], a['hreflang']) for a in backlinks],
                                 [(guides.route(industry, locale) + '#planning-paths', lang)])

    def test_industry_planning_stays_in_the_selected_language(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        destinations = [next(g for g in self.models if g['id'] == i)
                        for i in ('real-estate', 'people-energy', 'reliability-sre')]
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = guides.render(field, locale, self.models)
                references = source.split('id="network-references"', 1)[1].split('</section>', 1)[0]
                target_path = guides.route(industry, locale)
                links = [a for a in Page(references).find('a') if 'network-industry-planning' in a['href']]
                self.assertEqual([(a['href'], a['hreflang']) for a in links],
                                 [(target_path + '#planning-paths', lang)])
                target = (ROOT / target_path.removeprefix('/zion-app-network/')).read_text()
                content = Page(target)
                self.assertEqual(content.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in content.find('section') if s.get('id') == 'planning-paths'],
                                 ['planning-paths'])
                planning = target.split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                anchors = ('property-resources', 'people-planning', 'incident-evidence')
                self.assertEqual([(a['href'], a['hreflang']) for a in Page(planning).find('a')],
                                 [(guides.route(g, locale) + '#' + anchor, lang)
                                  for g, anchor in zip(destinations, anchors)])
                for guide, anchor in zip(destinations, anchors):
                    page = Page((ROOT / guides.local_path(guide, locale)).read_text())
                    self.assertEqual(page.find('html')[0]['lang'], lang)
                    self.assertEqual([s['id'] for s in page.find('section') if s.get('id') == anchor],
                                     [anchor])

    def test_industry_planning_buttons_describe_each_destination(self):
        guide = next(g for g in self.models if g['id'] == 'industry-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'planning-paths')
                labels = [r['linkLabel'] for r in section['resources']]
                self.assertEqual(len(set(labels)), 3)
                self.assertNotIn(guides.UI[locale]['open'], labels)
                rendered = guides.render(guide, locale, self.models).split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                for r in section['resources']:
                    self.assertIn(
                        f'<a href="{r["href"]}" hreflang="{guides.UI[locale]["lang"]}">{guides.esc(r["linkLabel"])}</a>',
                        rendered,
                    )

    def test_field_industry_showcase_discloses_english_in_the_link_name(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        href = guides.ORIGIN + '/zion-app-network/app/network-industry-suites-showcase.html'
        suffixes = {'pt': 'em inglês', 'es': 'en inglés', 'fr': 'en anglais', 'de': 'auf Englisch'}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                section = html.split('id="network-references"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in links], ['en'])
                if locale == 'en':
                    self.assertIn(f'<a href="{href}" hreflang="en" aria-label="Open resource: Industry suites showcase">Open resource</a>', section)
                else:
                    self.assertNotIn('aria-label', links[0])
                    label = next(r['linkLabel'] for s in field['locales'][locale]['sections'] for r in s['resources'] if r['href'] == href)
                    self.assertTrue(label.endswith('(' + suffixes[locale] + ')'))
                    self.assertIn(f'<a href="{href}" hreflang="en">{guides.esc(label)}</a>', section)
        target = Page((ROOT / 'app/network-industry-suites-showcase.html').read_text())
        self.assertEqual(target.find('html')[0]['lang'], 'en')

    def test_field_showcase_homepage_keeps_the_visitor_language(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        homes = {guides.ORIGIN + '/' + language + '/' for language in guides.LOCALES}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                references = html.split('id="network-references"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(references).find('a') if a['href'] in homes or a['href'].rstrip('/') == guides.ORIGIN]
                self.assertEqual([(a['href'], a['hreflang']) for a in links], [(guides.ORIGIN + '/' + locale + '/', guides.UI[locale]['lang'])])

    def test_field_rollout_records_physical_work_remote_check_and_acceptance_separately(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                workflow = next(s for s in field['locales'][locale]['sections'] if s['id'] == 'service-workflow')
                table = workflow['table']
                self.assertIn('SW-07', table['caption'])
                self.assertEqual(len(table['rows']), 3)
                self.assertEqual(len({row[0] for row in table['rows']}), 3)
                self.assertIn('SW-07', table['rows'][0][1])
                html = guides.render(field, locale, self.models)
                section = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                self.assertEqual(Page(section).find('th'), [{'scope': 'col'}] * 3 + [{'scope': 'row'}] * 3)
                links = Page(section).find('a')
                self.assertEqual(len(links), 6)
                suffix = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}[locale]
                self.assertEqual([a['href'] for a in links[:5]], [
                    guides.ORIGIN + '/zion-app-network/app-network-operations-evidence-checklist-2026' + suffix + '.html',
                    guides.ORIGIN + '/zion-app-network/field-visit-handoff-2026' + suffix + '.html#checklist-title',
                    guides.ORIGIN + '/zion-app-network/field-service-completion-pack-2026' + suffix + '.html#report',
                    guides.ORIGIN + '/zion-app-network/field-documentation-readiness' + suffix + '.html#report-handoff-example',
                    guides.ORIGIN + '/zion-app-network/field-service-completion-pack-2026' + suffix + '.html#departure-example-title',
                ])

                handoff_path = 'field-visit-handoff-2026' + suffix + '.html'
                handoff = Page((ROOT / handoff_path).read_text())
                self.assertEqual([h['id'] for h in handoff.find('h2') if h.get('id') == 'checklist-title'],
                                 ['checklist-title'])
                self.assertEqual(handoff.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(links[1]['hreflang'], guides.UI[locale]['lang'])

    def test_field_intake_links_directly_to_localized_scope_and_quote_preparation(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                section = html.split('id="service-intake"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                href = guides.ORIGIN + guides.route(request, locale)
                self.assertEqual([(a['href'], a['hreflang']) for a in links], [
                    (href + '#define-request', guides.UI[locale]['lang']),
                    (href + '#prepare-quote', guides.UI[locale]['lang']),
                ])
                self.assertNotIn('aria-label', links[1])  # The link's visible label explains the destination.
                target = guides.render(request, locale, self.models)
                for section_id in ('define-request', 'prepare-quote'):
                    self.assertEqual([s.get('id') for s in Page(target).find('section')
                                      if s.get('id') == section_id], [section_id])

    def test_field_reference_opens_localized_directory_service_planning(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        labels = set()
        layout = (ROOT / '_layouts/network_directory.html').read_text()
        self.assertIn('id="service-planning-title"', layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                file = 'directory-' + locale + '.html'
                href = '/zion-app-network/' + file + '#service-planning-title'
                guide = field['locales'][locale]
                reference = next(s for s in guide['sections'] if s['id'] == 'network-references')
                card, = (r for r in reference['resources'] if r['href'] == href)
                labels.add(card['linkLabel'])
                html = guides.render(field, locale, self.models)
                section = html.split('id="network-references"', 1)[1].split('</section>', 1)[0]
                redirects = [a for a in Page(section).find('a') if a['href'] == href]
                self.assertEqual(redirects, [{'href': href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertNotIn('href="' + guides.ORIGIN + '/zion-app-network/"', section)
                self.assertIn('lang: ' + guides.UI[locale]['lang'] + '\n', (ROOT / file).read_text())
                footer = html.split('<footer>', 1)[1].split('</footer>', 1)[0]
                self.assertIn('/zion-app-network/' + file, [a['href'] for a in Page(footer).find('a')])
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_field_service_q4_card_keeps_the_selected_language(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                section = html.split('id="network-references"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if 'network-q4-2026-showcase' in a.get('href', '')]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0]['href'], 'https://ziontechgroup.com' + guides.route(q4, locale))
                self.assertEqual(links[0]['hreflang'], guides.UI[locale]['lang'])
                self.assertTrue((ROOT / guides.local_path(q4, locale)).exists())

    def test_legal_document_example_keeps_suggestions_traceable_to_draft_evidence(self):
        guide = next(g for g in self.models if g['id'] == 'legal-ops')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                documents = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'documents')
                table = documents['table']
                self.assertEqual(len(table['columns']), 3)
                self.assertEqual(len(table['rows']), 2)
                self.assertIn('D-02', table['rows'][0][1])
                self.assertIn('D-02', table['rows'][1][1])
                captions.add(table['caption'])
                html = guides.render(guide, locale, self.models)
                block = html.split('id="documents"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), block)
                page = Page(block)
                self.assertEqual(page.find('th'), [{'scope': 'col'}] * 3 + [{'scope': 'row'}] * 2)
                self.assertEqual(len(page.find('a')), 4)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_legal_ops_separates_signature_status_from_version_evidence(self):
        guide = next(g for g in self.models if g['id'] == 'legal-ops')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'review-status')
                table = section['table']
                self.assertEqual(len(table['columns']), 3)
                self.assertEqual(len(table['rows']), 2)
                self.assertIn('L-03', table['rows'][0][0])
                self.assertIn('ENV-07', table['rows'][1][0])
                self.assertIn('3', table['rows'][0][1])
                self.assertIn('2', table['rows'][1][1])
                html = guides.render(guide, locale, self.models)
                self.assertIn(guides.comparison_table(table), html.split('id="review-status"', 1)[1].split('</section>', 1)[0])

    def test_property_lease_card_opens_local_signature_version_example(self):
        property_guide = next(g for g in self.models if g['id'] == 'real-estate')
        legal = next(g for g in self.models if g['id'] == 'legal-ops')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = 'https://ziontechgroup.com' + guides.route(legal, locale) + '#review-status'
                html = guides.render(property_guide, locale, self.models)
                section = html.split('id="property-resources"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if a.get('href') == href]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0]['hreflang'], guides.UI[locale]['lang'])
                target = guides.render(legal, locale, self.models)
                self.assertIn('ENV-07', target.split('id="review-status"', 1)[1].split('</section>', 1)[0])

    def test_signature_version_example_returns_to_the_local_lease_resources(self):
        legal = next(g for g in self.models if g['id'] == 'legal-ops')
        property_guide = next(g for g in self.models if g['id'] == 'real-estate')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                page = guides.render(legal, locale, self.models)
                review = page.split('id="review-status"', 1)[1].split('</section>', 1)[0]
                links = Page(review).find('a')
                lang = guides.UI[locale]['lang']
                self.assertEqual(links[-1],
                                 {'href': guides.route(property_guide, locale) + '#property-resources',
                                  'hreflang': lang})
                self.assertEqual(len([a for a in links if 'esignature-flow-tracker/' in a['href']]), 1)
                self.assertIn('ENV-07', review)
                local_properties = guides.render(property_guide, locale, self.models)
                self.assertIn('id="property-resources"', local_properties)
                self.assertEqual(Page(local_properties).find('html')[0]['lang'], lang)

    def test_people_planning_opens_the_local_peak_staffing_example(self):
        people = next(g for g in self.models if g['id'] == 'people-energy')
        planning = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = guides.render(people, locale, self.models).split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                href = 'https://ziontechgroup.com' + guides.route(planning, locale) + '#planning-tools'
                direct = [a for a in Page(section).find('a') if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                self.assertLess(section.index('Shift Scheduler AI'), section.index(href))
                target = next(s for s in planning['locales'][locale]['sections'] if s['id'] == 'planning-tools')
                rendered = guides.render(planning, locale, self.models).split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(target['table']), rendered)
                return_href = guides.route(people, locale) + '#people-planning'
                returns = [a for a in Page(rendered).find('a') if a['href'] == return_href]
                self.assertEqual(returns, [{'href': return_href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertLess(rendered.index('https://ziontechgroup.com/it-staffing-calculator/'),
                                rendered.index(return_href))
                self.assertLess(rendered.index(return_href),
                                rendered.index('https://ziontechgroup.com/ai-model-cost-calculator/'))
                self.assertEqual(guides.render(people, locale, self.models).count('id="people-planning"'), 1)

    def test_people_onboarding_keeps_equipment_and_access_evidence_separate(self):
        guide = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'people-planning')
                table = section['table']
                self.assertEqual(len(table['columns']), 3)
                self.assertEqual(len(table['rows']), 2)
                self.assertIn('EQ-03', table['rows'][0][0])
                self.assertIn('AC-03', table['rows'][1][0])
                self.assertNotEqual(table['rows'][0][2], table['rows'][1][2])
                html = guides.render(guide, locale, self.models)
                self.assertIn(guides.comparison_table(table), html.split('id="people-planning"', 1)[1].split('</section>', 1)[0])

    def test_energy_baseline_example_keeps_meter_boundaries_separate(self):
        guide = next(g for g in self.models if g['id'] == 'people-energy')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'energy-water')
                table = section['table']
                self.assertEqual(len(table['columns']), 3)
                self.assertEqual(len(table['rows']), 2)
                reference, following = table['rows']
                self.assertIn('M-07', reference[0])
                self.assertIn('M-12', following[0])
                self.assertIn('420 kWh', reference[1])
                self.assertIn('330 kWh', following[1])
                self.assertIn('90 kWh', following[2])
                captions.add(table['caption'])
                html = guides.render(guide, locale, self.models)
                live_section = html.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), live_section)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_q4_supplier_example_keeps_document_receipt_and_sharing_review_separate(self):
        guide = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'governance')
                table = section['table']
                self.assertEqual(len(table['columns']), 3)
                self.assertEqual(len(table['rows']), 2)
                self.assertIn('DOC-05', table['rows'][0][0])
                self.assertIn('ACC-05', table['rows'][1][0])
                self.assertNotEqual(table['rows'][0][2], table['rows'][1][2])
                html = guides.render(guide, locale, self.models)
                self.assertIn(guides.comparison_table(table), html.split('id="governance"', 1)[1].split('</section>', 1)[0])

    def test_form_planning_start_distinguishes_questionnaire_from_after_discovery_paths(self):
        model = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                section = html.split('id="starting-point"', 1)[1].split('</section>', 1)[0]
                actions = Page(section).find('a')
                self.assertEqual(actions[0]['href'], model['locales'][locale]['discoveryPath'])
                self.assertTrue(actions[0]['href'].endswith('/discovery/#dq'))
                self.assertTrue(actions[1]['href'].endswith('/apps/discovery-app-paths.html'))
                self.assertEqual(actions[0]['hreflang'], guides.UI[locale]['lang'])
                self.assertEqual(actions[1]['hreflang'], guides.UI[locale]['lang'])
                self.assertEqual(len(actions), 3)

    def test_calculator_recovery_targets_link_to_local_restore_evidence(self):
        planning = next(g for g in self.models if g['id'] == 'calculator-planning')
        infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = 'https://ziontechgroup.com' + guides.route(infrastructure, locale) + '#reliability'
                html = guides.render(planning, locale, self.models)
                section = html.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                actions = Page(section).find('a')
                self.assertIn('https://ziontechgroup.com/rto-rpo-planner/', [a['href'] for a in actions])
                self.assertEqual([a['hreflang'] for a in actions if a['href'] == href], [guides.UI[locale]['lang']])
                target = guides.render(infrastructure, locale, self.models)
                self.assertIn('RT-04', target.split('id="reliability"', 1)[1].split('</section>', 1)[0])

    def test_field_showcase_links_incomplete_evidence_to_the_local_example(self):
        model = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-documentation-readiness' + suffix + '.html'
                html = guides.render(model, locale, self.models)
                work = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                destination = 'https://ziontechgroup.com/zion-app-network/' + filename + '#report-handoff-example'
                links = [a for a in Page(work).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in links], [guides.UI[locale]['lang']])
                self.assertIn('id="report-handoff-example"', (ROOT / filename).read_text())

    def test_completion_report_opens_the_local_return_discrepancy_section(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source_name = f'field-service-completion-pack-2026{suffix}.html'
                target_name = f'asset-return-verification-guide{suffix}.html'
                source = (ROOT / source_name).read_text()
                target = (ROOT / target_name).read_text()
                self.assertEqual(Page(source).find('html')[0]['lang'], lang)
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual(source.count('id="report"'), 1)
                report = source.split('id="report"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(report).find('a')
                         if a.get('href') == f'/zion-app-network/{target_name}#verify-return']
                self.assertEqual(links, [{'href': f'/zion-app-network/{target_name}#verify-return',
                                          'hreflang': lang}])
                self.assertEqual(target.count('id="verify-return"'), 1)
                returns = target.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(returns).find('h2'), [{'id': 'verify-return-title'}])
                self.assertIn({'href': f'/zion-app-network/{source_name}#report', 'hreflang': lang},
                              Page(returns).find('a'))

    def test_completion_opens_the_local_written_evidence_request(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-service-completion-pack-2026{suffix}.html').read_text()
                related = source.split('aria-labelledby="explore"', 1)[1].split('</section>', 1)[0]
                filename = f'field-documentation-readiness{suffix}.html'
                actions = Page(related).find('a')
                self.assertEqual([a for a in actions if a['href'].startswith(filename)],
                                 [{'href': filename + '#pedido-titulo', 'hreflang': lang}])
                self.assertIn({'href': f'field-visit-handoff-2026{suffix}.html#checklist-title',
                               'hreflang': lang}, actions)
                self.assertIn({'href': f'app-network-operations-evidence-checklist-2026{suffix}.html#before-closure',
                               'hreflang': lang}, actions)
                destination = Page((ROOT / filename).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h['id'] for h in destination.find('h2') if h.get('id') == 'pedido-titulo'],
                                 ['pedido-titulo'])

    def test_german_start_here_names_local_buyer_resources_in_german(self):
        html = (ROOT / 'app-network-start-here-2026-de.html').read_text()
        choices = {
            'app-selection-evidence-scorecard-2026-de.html': 'Nachweise zur App-Auswahl prüfen',
            'field-quote-readiness-2026-de.html': 'Angebotsprüfung für Vor-Ort-IT-Service',
            'app-network-operations-evidence-checklist-2026-de.html': 'Checkliste für Betriebsnachweise',
        }
        content = html.split('<main ', 1)[1].split('</main>', 1)[0]
        for filename, label in choices.items():
            with self.subTest(resource=filename):
                href = f'/zion-app-network/{filename}'
                self.assertEqual(content.count(f'<a href="{href}">{label} →</a>'), 1)
                self.assertEqual(content.count(f'<a href="{href}">{label}</a>'), 1)
                self.assertEqual(len([a for a in Page(content).find('a') if a['href'] == href]), 2)
                self.assertEqual(Page((ROOT / filename).read_text()).find('html')[0]['lang'], 'de')

    def test_start_here_actions_open_the_local_questionnaire_not_the_overview(self):
        routes = {
            'en': ('', '/en/discovery/', 'Start Free Discovery'),
            'pt': ('-pt-br', '/discovery/', 'Iniciar Discovery gratuito'),
            'es': ('-es', '/es/discovery/', 'Iniciar Discovery gratuito'),
            'fr': ('-fr', '/fr/discovery/', 'Démarrer le Discovery gratuit'),
            'de': ('-de', '/de/discovery/', 'Kostenloses Discovery starten'),
        }
        for locale, (suffix, overview, label) in routes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertIn(f'<a href="{overview}">Discovery</a>', html)
                self.assertEqual([a['href'] for a in page.find('a') if '/discovery/' in a['href']],
                                 [overview] + [overview + '#dq'] * 3)
                self.assertEqual(html.count(f'href="{overview}#dq">{label}</a>'), 2)
                self.assertEqual(html.count(f'href="{overview}#dq">{label} →</a>'), 1)

    def test_consolidated_showcase_opens_the_full_local_app_catalog(self):
        suffixes = {'en': '', 'pt-BR': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                filename = f'app-network-consolidated-2026-10-23{suffix}.html'
                page = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(page.find('html')[0]['lang'], lang)
                prefix = '' if lang == 'en' else '/pt' if lang == 'pt-BR' else f'/{lang}'
                hrefs = [a['href'] for a in page.find('a')]
                self.assertEqual(hrefs.count(f'{guides.ORIGIN}{prefix}/apps-network/'), 3 if lang == 'pt-BR' else 1)
                self.assertNotIn(f'{guides.ORIGIN}{prefix}/apps/', hrefs)

    def test_collection_index_footer_opens_translated_guide_collections(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        layout = (ROOT / '_layouts/collection_index.html').read_text(encoding='utf-8')
        self.assertNotIn('CATALOG-NAVIGATION.html', layout)
        self.assertIn('catalog-navigation{{ guide_suffix }}.html#translated-collections-{{ page.locale }}', layout)
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                index = (ROOT / f'collections-{locale}.html').read_text(encoding='utf-8')
                self.assertRegex(index, r'(?m)^guide_collections: .+
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'app-network-consolidated-2026-10-23' + suffix + '.html'
                html = (ROOT / filename).read_text()
                parsed = Page(html)
                self.assertEqual(parsed.find('html')[0]['lang'], guides.UI[locale]['lang'])
                homes = {guides.ORIGIN + '/' + lang + '/' for lang in guides.LOCALES}
                homes.add(guides.ORIGIN + '/')
                actual = [a['href'] for a in parsed.find('a') if a.get('href') in homes]
                self.assertEqual(actual, [guides.ORIGIN + '/' + locale + '/'] * 2)

    def test_consolidated_showcase_opens_the_local_discovery_use_case_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-network-consolidated-2026-10-23{suffix}.html').read_text(encoding='utf-8')
                page = Page(source)
                links = page.find('a')
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                href = filename + '#discovery-scope-example'
                actions = [a for a in links if a['href'] == href]
                self.assertEqual(actions, [{'href': href, 'hreflang': lang}])
                route = f'{guides.ORIGIN}/' + ('' if locale == 'en' else locale + '/') + 'discovery/'
                first_cta = next(i for i, a in enumerate(links)
                                 if a['href'] == route and a.get('class') in ('btn green', 'button'))
                self.assertEqual(links[first_cta + 1], actions[0])
                self.assertIn(filename, [a['href'] for a in links])
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([(tag, attrs.get('tabindex')) for tag, attrs in target.tags
                                  if attrs.get('id') == 'discovery-scope-example'], [('section', '-1')])

    def test_start_here_header_and_footer_keep_the_homepage_language(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                html = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text()
                home = '/' + locale + '/'
                for landmark in ('header', 'footer'):
                    section = html.split('<' + landmark, 1)[1].split('</' + landmark + '>', 1)[0]
                    self.assertIn(f'<a href="{home}">Zion Tech Group</a>', section)
                    self.assertNotIn('<a href="/">Zion Tech Group</a>', section)

    def test_equipment_lifecycle_skip_targets_focusable_main(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'equipment-lifecycle-decision-guide-2026' + suffix + '.html'
                page = Page((ROOT / filename).read_text())
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(len([a for a in page.find('a') if a.get('href') == '#content']), 1)
                main, = page.find('main')
                self.assertEqual(main.get('id'), 'content')
                self.assertEqual(main.get('tabindex'), '-1')

    def test_start_here_keyboard_skip_targets_focusable_local_main(self):
        locales = {
            'en': ('', 'Skip to main content', 'Languages'),
            'pt': ('-pt-br', 'Ir para o conteúdo principal', 'Idiomas'),
            'es': ('-es', 'Saltar al contenido principal', 'Idiomas'),
            'fr': ('-fr', 'Aller au contenu principal', 'Langues'),
            'de': ('-de', 'Zum Hauptinhalt springen', 'Sprachauswahl'),
        }
        for locale, (suffix, label, languages) in locales.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text()
                self.assertIn(f'<body><a class="skip" href="#main">{label}</a>', html)
                page = Page(html)
                self.assertEqual(page.find('a')[0], {'class': 'skip', 'href': '#main'})
                self.assertEqual(page.find('main'), [{'class': 'wrap', 'id': 'main', 'tabindex': '-1'}])
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([a['aria-label'] for a in page.find('nav') if a.get('class') == 'lang'],
                                 [languages])

    def test_form_planning_tests_complete_incomplete_and_duplicate_requests(self):
        model = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = model['locales'][locale]['sections'][0]
                self.assertEqual(source['id'], 'starting-point')
                table = source['table']
                self.assertEqual([r[0].split(' · ')[0] for r in table['rows']], ['R-01', 'R-02', 'R-01'])
                self.assertEqual(len({r[2] for r in table['rows']}), 3)
                html = guides.render(model, locale, self.models)
                section = html.split('id="starting-point"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                page = Page(section)
                self.assertEqual(page.find('th'), [{'scope': 'col'}] * 3 + [{'scope': 'row'}] * 3)
                self.assertEqual(page.find('input') + page.find('form'), [])
                self.assertEqual(len(page.find('a')), 3)

    def test_sre_incident_evidence_opens_the_matching_timing_example(self):
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                anchor = 'tempos-do-incidente' if locale == 'pt' else 'incident-timing'
                html = guides.render(sre, locale, self.models)
                evidence = html.split('id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                links = Page(evidence).find('a')
                href = f'{guides.ORIGIN}/zion-app-network/{filename}#{anchor}'
                self.assertEqual([a for a in links if a['href'].split('#')[0].endswith(filename)],
                                 [{'href': href, 'hreflang': lang}])
                self.assertIn('network-industry-planning', links[-1]['href'])
                destination = Page((ROOT / filename).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h['id'] for h in destination.find('h2') if h.get('id') == anchor],
                                 [anchor])

    def test_sre_rehearsal_opens_local_operations_practice(self):
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(sre, locale, self.models)
                practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                target = f'/zion-app-network/practice/operations-{locale}.html'
                links = [a for a in Page(practice).find('a') if a['href'].startswith('/zion-app-network/practice/')]
                self.assertEqual(links, [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                route = ROOT / f'practice/operations-{locale}.html'
                self.assertIn(f'locale: {locale}\ntopic: operations\n', route.read_text())

    def test_operations_practice_returns_to_local_incident_evidence(self):
        topics = json.loads((ROOT / '_data/practice_topics.json').read_text())
        self.assertEqual([slug for slug, topic in topics.items() if 'guide' in topic], ['operations'])
        self.assertEqual(set(topics['operations']['guide']), set(guides.LOCALES))
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale, link in topics['operations']['guide'].items():
            with self.subTest(locale=locale):
                self.assertTrue(link['label'].strip())
                self.assertEqual(link['path'], guides.local_path(sre, locale) + '#incident-evidence')
                html = guides.render(sre, locale, self.models)
                self.assertIn('id="incident-evidence"', html)
                self.assertEqual(Page(html).find('html')[0]['lang'], guides.UI[locale]['lang'])
        layout = (ROOT / '_layouts/practice.html').read_text()
        self.assertIn('{% assign follow_up_guide = topic.guide[locale] %}', layout)
        self.assertIn('{% if follow_up_guide %}<p><a href="{{ base }}{{ follow_up_guide.path | escape }}"'
                      ' hreflang="{{ common.lang }}">{{ follow_up_guide.label | escape }}</a></p>{% endif %}', layout)

    def test_equipment_lifecycle_opens_the_free_local_discovery_questionnaire(self):
        locales = {
            'en': ('', '/en/discovery/#dq', 'Open the free Discovery questionnaire'),
            'pt-BR': ('-pt-br', '/discovery/#dq', 'Abrir o questionário gratuito do Discovery'),
            'es': ('-es', '/es/discovery/#dq', 'Abrir el cuestionario gratuito de Discovery'),
            'fr': ('-fr', '/fr/discovery/#dq', 'Ouvrir le questionnaire Discovery gratuit'),
            'de': ('-de', '/de/discovery/#dq', 'Kostenlosen Discovery-Fragebogen öffnen'),
        }
        for lang, (suffix, href, label) in locales.items():
            with self.subTest(locale=lang):
                source = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8')
                page = Page(source)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertEqual([a['href'] for a in page.find('a') if '/discovery/' in a.get('href', '')], [href])
                self.assertIn(f'href="{href}">{label}</a>', source)

    def test_equipment_lifecycle_returns_to_local_directory_service_planning(self):
        layout = (ROOT / '_layouts/network_directory.html').read_text()
        self.assertIn('id="service-planning-title"', layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'equipment-lifecycle-decision-guide-2026' + suffix + '.html'
                tag = guides.UI[locale]['lang']
                html = (ROOT / filename).read_text()
                actions = html.split('<nav class="actions"', 1)[1].split('</nav>', 1)[0]
                directory = 'directory-' + locale + '.html'
                self.assertEqual([a for a in Page(actions).find('a') if 'directory-' in a['href']],
                                 [{'href': directory + '#service-planning-title',
                                   'hreflang': tag, 'class': 'button alt'}])
                source = (ROOT / directory).read_text()
                self.assertIn('lang: ' + tag + '\n', source)
                self.assertIn('/zion-app-network/' + filename, source)

    def test_equipment_lifecycle_opens_the_full_local_app_catalog(self):
        routes = {
            'en': ('', 'Explore App Network'),
            'pt': ('-pt-br', 'Explorar rede de apps'),
            'es': ('-es', 'Explorar la red de apps'),
            'fr': ('-fr', 'Explorer le réseau d’apps'),
            'de': ('-de', 'App-Netzwerk erkunden'),
        }
        for locale, (suffix, label) in routes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'en' else f'/{locale}'
                self.assertEqual(html.count(f'href="{prefix}/apps-network/">{label}</a>'), 1)
                self.assertNotIn(f'{prefix}/apps/', [a['href'] for a in page.find('a')])

    def test_lifecycle_compares_temporary_availability_in_five_locales(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text()
                marker = 'id="equipment-availability-example" aria-labelledby="equipment-availability-title"'
                self.assertEqual(html.count(marker), 1)
                block = html.split(marker, 1)[1].split('</section>', 1)[0]
                for number in ('3 ', '7 ', '10 '):
                    self.assertIn(number, block)
                example = Page(block)
                self.assertEqual(example.find('h2'), [{'id': 'equipment-availability-title'}])
                self.assertEqual(len(example.find('li')), 3)
                self.assertEqual(example.find('form') + example.find('input'), [])
                lang = guides.UI[locale]['lang']
                target_name = f'asset-return-verification-guide{suffix}.html'
                request_name = f'datacenter-service-request-guide-2026{suffix}.html'
                self.assertEqual(example.find('a'), [
                    {'href': f'field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example',
                     'hreflang': lang},
                    {'href': target_name + '#rental-kit', 'hreflang': lang},
                    {'href': request_name + '#define-request', 'hreflang': lang},
                ])
                request = Page((ROOT / request_name).read_text())
                self.assertEqual(request.find('html')[0]['lang'], lang)
                self.assertEqual([section['id'] for section in request.find('section')
                                  if section.get('id') == 'define-request'], ['define-request'])
                lifecycle_href = f'{guides.ORIGIN}/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example'
                self.assertIn({'href': lifecycle_href, 'hreflang': lang}, request.find('a'))
                target = Page((ROOT / target_name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([attrs['id'] for _, attrs in target.tags if attrs.get('id') == 'rental-kit'],
                                 ['rental-kit'])
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'rental-kit'],
                                 ['rental-kit'])
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertTrue(any(s.get('id') == 'equipment-destination-example' for s in page.find('section')))

    def test_equipment_availability_opens_the_same_language_unconfirmed_cost_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8')
                section = source.split('id="equipment-availability-example"', 1)[1].split('</section>', 1)[0]
                filename = f'field-quote-readiness-2026{suffix}.html'
                href = filename + '#quote-cost-evidence-example'
                self.assertEqual([a for a in Page(section).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags
                                  if attrs.get('id') == 'quote-cost-evidence-example'], ['section'])

    def test_directory_separates_visit_preparation_from_operational_evidence(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                directory = (ROOT / f'directory-{locale}.html').read_text()
                line = next(line for line in directory.splitlines() if line.startswith('routes: ['))
                routes = line.removeprefix('routes: [').removesuffix(']').split(', ')
                self.assertEqual(len(routes), 4)
                handoff_name = f'field-visit-handoff-2026{suffix}.html'
                evidence_name = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                self.assertEqual(routes[-1], f'/zion-app-network/{handoff_name}#checklist-title')
                self.assertIn(f'    - /zion-app-network/{evidence_name}', directory)
                self.assertNotIn(f'/zion-app-network/{evidence_name}', routes)
                handoff = Page((ROOT / handoff_name).read_text())
                self.assertEqual(handoff.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([h['id'] for h in handoff.find('h2') if h.get('id') == 'checklist-title'],
                                 ['checklist-title'])

    def test_pilot_readiness_example_opens_the_local_scorecard_criteria(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                name = f'app-selection-evidence-scorecard-2026{suffix}.html'
                target = (ROOT / name).read_text()
                self.assertEqual(Page(source).find('html')[0]['lang'], lang)
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual(source.count('id="pilot-readiness-gap"'), 1)
                gap = source.split('id="pilot-readiness-gap"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(gap).find('a'), [
                    {'href': '#pilot-privacy-title'},
                    {'href': name + '#scorecard-pilot-example', 'hreflang': lang},
                ])
                self.assertEqual(target.count('id="scorecard-pilot-example"'), 1)
                self.assertLess(target.index('id="scorecard-pilot-example"'), target.index('id="scorecard-form"'))

    def test_scorecard_returns_to_directory_resource_choices_in_the_same_language(self):
        layout = (ROOT / '_layouts/network_directory.html').read_text()
        self.assertIn('id="resource-paths-title"', layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                name = 'app-selection-evidence-scorecard-2026' + suffix + '.html'
                tag = guides.UI[locale]['lang']
                scorecard = (ROOT / name).read_text()
                href = '/zion-app-network/directory-' + locale + '.html#resource-paths-title'
                main = scorecard.split('</form>', 1)
                self.assertNotIn(href, main[0])
                self.assertEqual([a for a in Page(main[1]).find('a') if a.get('href') == href],
                                 [{'href': href, 'hreflang': tag}])
                directory = (ROOT / ('directory-' + locale + '.html')).read_text()
                self.assertIn('lang: ' + tag + '\n', directory)
                self.assertIn('scorecard_route: "/zion-app-network/' + name + '"', directory)

    def test_scorecard_language_landmark_and_keyboard_skip_are_accessible(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = {'en': 'Languages', 'pt': 'Idiomas', 'es': 'Idiomas',
                  'fr': 'Langues', 'de': 'Sprachen'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-selection-evidence-scorecard-2026{suffix}.html').read_text()
                page = Page(source)
                landmarks = [n for n in page.find('nav') if n.get('class') == 'lang']
                self.assertEqual(landmarks, [{'class': 'lang', 'aria-label': labels[locale]}])
                skip = [a for a in page.find('a') if a.get('class') == 'skip']
                self.assertEqual(skip, [{'class': 'skip', 'href': '#main'}])
                self.assertEqual(page.find('main'), [{'class': 'wrap', 'id': 'main', 'tabindex': '-1'}])
                nav = source.split('<nav class="lang"', 1)[1].split('</nav>', 1)[0]
                links = Page(nav).find('a')
                self.assertEqual(len(links), 5)
                self.assertEqual([a['hreflang'] for a in links if a.get('aria-current') == 'page'], [lang])
                self.assertTrue(all(a['lang'] == a['hreflang'] for a in links))

    def test_scorecard_opens_the_local_pilot_readiness_example_before_scoring(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                file = f'app-selection-evidence-scorecard-2026{suffix}.html'
                html = (ROOT / file).read_text()
                before_score = html.split('<form class="card" id="scorecard-form">', 1)[0]
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                guide = f'{guides.ORIGIN}/zion-app-network/{filename}'
                call_to_action = {'href': guide + '#pilot-readiness-gap', 'hreflang': lang}
                privacy = {'href': guide + '#pilot-privacy-title', 'hreflang': lang}
                self.assertEqual([a for a in Page(before_score).find('a')
                                  if a['href'].startswith(guide)], [call_to_action, privacy])
                page = Page(html)
                self.assertEqual(page.find('a').count(call_to_action), 1)
                self.assertIn({'href': guide, 'hreflang': lang}, page.find('a'))
                self.assertEqual(len(page.find('select')), 5)
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in target.find('section')
                                  if s.get('id') == 'pilot-readiness-gap'], ['pilot-readiness-gap'])

    def test_scorecard_privacy_opens_the_local_checklist_before_scoring(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-selection-evidence-scorecard-2026{suffix}.html').read_text(encoding='utf-8')
                marker = 'id="scorecard-pilot-example"'
                self.assertEqual(source.count(marker), 1)
                self.assertLess(source.index(marker), source.index('id="scorecard-form"'))
                prompt = source.split(marker, 1)[1].split('</p>', 1)[0]
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                href = f'{guides.ORIGIN}/zion-app-network/{filename}#pilot-privacy-title'
                self.assertEqual([a for a in Page(prompt).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags if attrs.get('id') == 'pilot-privacy-title'],
                                 ['h2'])

    def test_app_to_pilot_has_a_localized_keyboard_section_index(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        names = {'en': 'On this page', 'pt': 'Nesta página', 'es': 'En esta página',
                 'fr': 'Sur cette page', 'de': 'Auf dieser Seite'}
        targets = ('discovery-scope-example', 'pilot-acceptance-example',
                   'pilot-readiness-gap', 'pilot-privacy-title')
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual([m['id'] for m in page.find('main')], ['main-content'])
                self.assertEqual(page.find('main')[0].get('tabindex'), '-1')
                self.assertEqual([a.get('href') for a in page.find('a') if a.get('class') == 'skip-link'],
                                 ['#main-content'])
                landmark = [n for n in page.find('nav') if n.get('id') == 'pilot-contents']
                self.assertEqual([n['aria-label'] for n in landmark], [names[locale]])
                index = html.split('id="pilot-contents"', 1)[1].split('</nav>', 1)[0]
                self.assertEqual(Page(index).find('a'), [{'href': '#' + target} for target in targets])
                self.assertLess(html.index('id="pilot-contents"'), html.index('id="' + targets[0] + '"'))
                for target in targets:
                    self.assertEqual([a.get('tabindex') for _, a in page.tags if a.get('id') == target], ['-1'])

    def test_pilot_planner_directory_opens_the_questionnaire_in_each_section_language(self):
        html = (ROOT / "pilot-planner-languages.html").read_text(encoding="utf-8")
        expected = {
            "en": "/en/discovery/#dq",
            "pt-BR": "/discovery/#dq",
            "es": "/es/discovery/#dq",
            "fr": "/fr/discovery/#dq",
            "de": "/de/discovery/#dq",
        }
        page = Page(html)
        self.assertCountEqual([section.get("lang") for section in page.find("section")], expected)
        self.assertEqual(sum("/discovery/" in link.get("href", "") for link in page.find("a")), len(expected))
        for lang, href in expected.items():
            with self.subTest(locale=lang):
                section = re.search(rf'<section\b[^>]*\blang="{lang}"[^>]*>(.*?)</section>', html, re.S)
                self.assertIsNotNone(section)
                links = [link for link in Page(section[1]).find("a") if "/discovery/" in link.get("href", "")]
                self.assertEqual(links, [{"href": href, "hreflang": lang}])
        self.assertEqual(page.find("form"), [])

    def test_pilot_planner_directory_opens_the_matching_tool(self):
        html = (ROOT / "pilot-planner-languages.html").read_text(encoding="utf-8")
        labels = {
            "en": "Plan a 30-day pilot",
            "pt-BR": "Planeje um piloto de 30 dias",
            "es": "Planifica un piloto de 30 días",
            "fr": "Préparez un pilote de 30 jours",
            "de": "Pilotprojekt für 30 Tage planen",
        }
        for lang, label in labels.items():
            with self.subTest(locale=lang):
                block = re.search(rf'<section\b[^>]*\blang="{lang}"[^>]*>(.*?)</section>', html, re.S)
                self.assertIsNotNone(block)
                self.assertEqual(Page(block[1]).find("a")[0],
                                 {"href": ("" if lang == "pt-BR" else f"/{lang}") + "/automation-pilot-planner/", "hreflang": lang})
                link_text = re.search(r'<a\b[^>]*>([^<]+)</a>', block[1])
                self.assertIsNotNone(link_text)
                self.assertEqual(link_text[1], label)
        description = next(meta["content"] for meta in Page(html).find("meta")
                           if meta.get("name") == "description")
        self.assertIn("English, Portuguese, Spanish, French or German", description)
        self.assertNotIn("only in Portuguese", html)

    def test_pilot_planner_directory_links_to_a_localized_worked_stop_decision(self):
        html = (ROOT / "pilot-planner-languages.html").read_text(encoding="utf-8")
        suffixes = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                block = re.search(rf'<section\b[^>]*\blang="{lang}"[^>]*>(.*?)</section>', html, re.S)
                self.assertIsNotNone(block)
                evidence_suffix = "." + lang.lower() if lang != "en" else ""
                discovery_prefix = "" if lang == "pt-BR" else f"/{lang}"
                target = f"app-to-pilot-paths-2026{suffix}.html"
                href = f"/zion-app-network/{target}#pilot-acceptance-example"
                links = Page(block[1]).find("a")
                self.assertEqual([link.get("href") for link in links], [
                    f"{discovery_prefix}/automation-pilot-planner/",
                    f"{discovery_prefix}/discovery/#dq",
                    f"/apps/field-service-evidence-guide{evidence_suffix}.html",
                    href,
                ])
                self.assertEqual(links[-1].get("hreflang"), lang)
                destination = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(destination.find("html")[0].get("lang"), lang)
                self.assertEqual(
                    [(tag, attrs.get("tabindex")) for tag, attrs in destination.tags
                     if attrs.get("id") == "pilot-acceptance-example"],
                    [("section", "-1")],
                )

    def test_pilot_start_button_opens_the_local_free_discovery_questionnaire(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'pt' else f'/{locale}'
                route = f'{guides.ORIGIN}{prefix}/discovery/#dq'
                self.assertEqual([a for a in page.find('a') if '/discovery/' in a['href']], [
                    {'href': route, 'hreflang': guides.UI[locale]['lang']},
                    {'class': 'btn', 'href': route},
                ])
                self.assertEqual(page.find('form'), [])

    def test_discovery_scope_example_uses_each_local_first_result_guide(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                marker = 'id="discovery-scope-example" tabindex="-1" aria-labelledby="discovery-scope-title"'
                self.assertEqual(html.count(marker), 1)
                self.assertLess(html.index(marker), html.index('id="pilot-acceptance-example"'))
                card = Page(html.split(marker, 1)[1].split('</section>', 1)[0])
                self.assertEqual(card.find('h2'), [{'id': 'discovery-scope-title'}])
                self.assertEqual(len(card.find('strong')), 2)
                prefix = '/' if locale == 'en' else f'/{locale}/'
                questionnaire_prefix = '' if locale == 'pt' else f'/{locale}'
                self.assertEqual(card.find('a'), [
                    {'href': prefix + 'apps/discovery-first-win-guide.html#main',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'{guides.ORIGIN}{questionnaire_prefix}/discovery/#dq',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                self.assertEqual(card.find('form') + card.find('input'), [])

    def test_discovery_scope_example_can_continue_to_the_existing_locale_questionnaire(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text(encoding='utf-8')
                outline = source.split('id="discovery-scope-example"', 1)[1].split('</section>', 1)[0]
                route_prefix = '' if locale == 'pt' else f'/{locale}'
                href = f'{guides.ORIGIN}{route_prefix}/discovery/#dq'
                self.assertEqual([a for a in Page(outline).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == href], [
                    {'href': href, 'hreflang': lang}, {'class': 'btn', 'href': href},
                ])
                self.assertEqual(Page(outline).find('form') + Page(outline).find('input'), [])

    def test_stopped_pilot_opens_local_cost_comparison(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source_name = f'app-to-pilot-paths-2026{suffix}.html'
                source = (ROOT / source_name).read_text(encoding='utf-8')
                example = source.split('id="pilot-acceptance-example"', 1)[1].split('</section>', 1)[0]
                destination = f'app-network-batch40-sept25{suffix}.html'
                href = destination + '#more-planning'
                scorecard = f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html#criterion-4'
                self.assertEqual(Page(example).find('a'), [
                    {'href': href, 'hreflang': lang},
                    {'href': scorecard, 'hreflang': lang},
                ])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags
                                  if attrs.get('id') == 'more-planning'], ['section'])
                back = f'{guides.ORIGIN}/zion-app-network/{source_name}#pilot-acceptance-example'
                self.assertIn(back, [a['href'] for a in target.find('a')])

    def test_pilot_high_score_example_still_requires_data_review(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                path = ROOT / f'app-to-pilot-paths-2026{suffix}.html'
                html = path.read_text()
                marker = 'id="pilot-readiness-gap" tabindex="-1" aria-labelledby="pilot-readiness-gap-title"'
                self.assertEqual(html.count(marker), 1)
                block = html.split(marker, 1)[1].split('</section>', 1)[0]
                self.assertIn('16/20', block)
                self.assertIn('4 ', block)
                self.assertIn('0 ', block)
                card = Page(block)
                self.assertEqual(card.find('h2'), [{'id': 'pilot-readiness-gap-title'}])
                self.assertEqual(card.find('a'), [
                    {'href': '#pilot-privacy-title'},
                    {'href': f'app-selection-evidence-scorecard-2026{suffix}.html#scorecard-pilot-example',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                self.assertEqual(card.find('form') + card.find('input'), [])
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertTrue(any(h.get('id') == 'pilot-privacy-title' for h in page.find('h2')))
                self.assertTrue(any(s.get('id') == 'pilot-acceptance-example' for s in page.find('section')))

    def test_pilot_privacy_checklist_links_to_the_local_governance_tool(self):
        paths = {'en': ('', '/'), 'pt': ('-pt-br', '/pt/'), 'es': ('-es', '/es/'),
                 'fr': ('-fr', '/fr/'), 'de': ('-de', '/de/')}
        for locale, (suffix, prefix) in paths.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                marker = '<section class="card" aria-labelledby="pilot-privacy-title">'
                self.assertEqual(html.count(marker), 1)
                card = Page(html.split(marker, 1)[1].split('</section>', 1)[0])
                self.assertEqual(card.find('a'), [
                    {'href': f'{prefix}ai-governance-checklist/',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                self.assertEqual(len(card.find('li')), 3)
                self.assertEqual(card.find('form') + card.find('input'), [])

    def test_before_work_links_to_the_local_field_visit_checklist(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                checklist = f'field-visit-handoff-2026{suffix}.html'
                page = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                before = Page(page.split('<div class="card"><h2>', 1)[1].split('</div>', 1)[0])
                self.assertEqual(len(before.find('li')), 4)
                self.assertEqual(before.find('a'), [{'href': f'{checklist}#checklist-title', 'hreflang': lang}])
                handoff = Page((ROOT / checklist).read_text())
                self.assertEqual(handoff.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in handoff.find('h2')].count('checklist-title'), 1)
                self.assertEqual(len([el for el in handoff.find('input') if el.get('type') == 'checkbox']), 12)

    def test_before_closure_records_test_acceptance_and_next_update_separately(self):
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                html = (ROOT / ('app-network-operations-evidence-checklist-2026' + suffix + '.html')).read_text()
                block = html.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                example = block.split('<h3 id="acceptance-pending-example" tabindex="-1">', 1)[1].split('</dl>', 1)[0]
                labels.add(example.split('</h3>', 1)[0])
                self.assertRegex(example, r'14(?:[:h ]+)10')
                self.assertIn('16', example)
                parsed = Page(example)
                self.assertEqual(parsed.find('dl'), [{'aria-labelledby': 'acceptance-pending-example'}])
                self.assertEqual(len(parsed.find('dt')), 3)
                self.assertEqual(len(parsed.find('dd')), 3)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_before_closure_links_to_local_written_missing_evidence_request(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                page = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                related = f'field-documentation-readiness{suffix}.html'
                block = page.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                self.assertEqual(Page(block).find('a'), [
                    {'href': f'field-service-completion-pack-2026{suffix}.html#departure-example-title', 'hreflang': lang},
                    {'href': f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 'hreflang': lang},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': lang},
                    {'href': f'{related}#pedido-titulo', 'hreflang': lang},
                ])
                self.assertIn(related, [a.get('href') for a in Page(page).find('a')])
                destination = Page((ROOT / related).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == 'pedido-titulo'],
                                 [{'id': 'pedido-titulo'}])

    def test_pending_acceptance_opens_the_local_field_departure_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html'
                html = source.read_text(encoding='utf-8')
                example = html.split('id="acceptance-pending-example"', 1)[1].split(
                    f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 1
                )[0].split('</dl>', 1)[1]
                destination = f'field-service-completion-pack-2026{suffix}.html'
                href = destination + '#departure-example-title'
                self.assertEqual(Page(example).find('a'), [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(html).find('a')].count(href), 1)
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                anchors = [(tag, attrs) for tag, attrs in target.tags
                           if attrs.get('id') == 'departure-example-title']
                self.assertEqual([tag for tag, _ in anchors], ['h3'])
                backlink = source.name + '#acceptance-pending-example'
                self.assertIn(backlink, [a['href'] for a in target.find('a')])

    def test_written_evidence_request_returns_to_the_local_closeout_checks(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = ROOT / f'field-documentation-readiness{suffix}.html'
                checklist = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                html = source.read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                block = html.split('id="pedido"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(block).find('a'), [
                    {'href': checklist + '#before-closure', 'hreflang': lang},
                ])
                self.assertEqual([a for a in page.find('a') if a['href'] == checklist], [{'href': checklist}])
                destination = Page((ROOT / checklist).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == 'before-closure'],
                                 [{'id': 'before-closure'}])

    def test_tape_service_example_links_to_the_local_report(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                path = ROOT / f'field-service-completion-pack-2026{suffix}.html'
                html = path.read_text()
                anchor = 'troca-e-testes' if locale == 'pt' else 'replacement-and-tests'
                marker = f'<section aria-labelledby="{anchor}">'
                self.assertEqual(html.count(marker), 1)
                source = Page(html.split(marker, 1)[1].split('</section>', 1)[0])
                self.assertEqual(source.find('h2'), [{'id': anchor}])
                self.assertEqual(len(source.find('p')), 2)
                self.assertEqual(source.find('a'), [{'href': '#report'}])
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([section['id'] for section in page.find('section')
                                  if section.get('id') == 'report'], ['report'])

    def test_handoff_keyboard_skip_moves_to_the_local_main_landmark(self):
        editions = {
            'en': ('', 'Skip to main content'),
            'pt': ('-pt-br', 'Ir para o conteúdo principal'),
            'es': ('-es', 'Ir al contenido principal'),
            'fr': ('-fr', 'Aller au contenu principal'),
            'de': ('-de', 'Zum Hauptinhalt springen'),
        }
        for locale, (suffix, label) in editions.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(page.find('a')[0], {'class': 'skip', 'href': '#main'})
                self.assertIn(f'<a class="skip" href="#main">{label}</a>', html)
                self.assertEqual(page.find('main'), [{'id': 'main', 'class': 'wrap', 'tabindex': '-1'}])
                self.assertEqual(len([el for el in page.find('input') if el.get('type') == 'checkbox']), 12)

    def test_handoff_returns_to_the_local_directory_resource_choices(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                name = f'field-visit-handoff-2026{suffix}.html'
                handoff = (ROOT / name).read_text()
                related = handoff.split('aria-labelledby="handoff-resources-title"', 1)[1].split('</section>', 1)[0]
                directory_name = f'directory-{locale}.html'
                directory_url = f'{guides.ORIGIN}/zion-app-network/{directory_name}#resource-paths-title'
                directory_action = {'href': directory_url, 'hreflang': lang}
                links = Page(related).find('a')
                self.assertEqual(links.count(directory_action), 1)
                self.assertTrue(links[0]['href'].endswith('#report'))
                self.assertEqual(links[1], directory_action)
                self.assertEqual(len([i for i in Page(handoff).find('input') if i.get('type') == 'checkbox']), 12)
                directory = (ROOT / directory_name).read_text()
                self.assertIn(f'lang: {lang}\n', directory)
                self.assertIn(f'/zion-app-network/{name}#checklist-title]', directory)
                layout = Page((ROOT / '_layouts/network_directory.html').read_text())
                self.assertEqual([h['id'] for h in layout.find('h2') if h.get('id') == 'resource-paths-title'],
                                 ['resource-paths-title'])

    def test_assisted_visit_quote_links_directly_to_local_cost_evidence(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                start = 'aria-labelledby="assisted-installation"'
                section = Page(source.split(start, 1)[1].split('</section>', 1)[0])
                target = f'field-quote-readiness-2026{suffix}.html'
                quote = f'{guides.ORIGIN}/zion-app-network/{target}'
                self.assertEqual(section.find('a'), [{
                    'href': quote + '#quote-cost-evidence-example', 'hreflang': lang,
                }])
                destination = Page((ROOT / target).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in destination.find('section')
                                  if s.get('id') == 'quote-cost-evidence-example'],
                                 ['quote-cost-evidence-example'])
                self.assertIn(quote, [a['href'] for a in Page(source).find('a')])

    def test_handoff_stop_rule_returns_to_the_local_scope_section(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                handoff = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                marker = 'aria-labelledby="stop-title"'
                self.assertEqual(handoff.count(marker), 1)
                panel = Page(handoff.split(marker, 1)[1].split('</aside>', 1)[0])
                target = f'datacenter-service-request-guide-2026{suffix}.html'
                self.assertEqual(panel.find('a'), [{
                    'href': f'{guides.ORIGIN}/zion-app-network/{target}#define-request',
                    'hreflang': lang,
                }])
                destination = Page((ROOT / target).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in destination.find('section')
                                  if s.get('id') == 'define-request'], ['define-request'])

    def test_rack_readiness_example_keeps_four_local_evidence_and_owner_pairs(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = f'field-visit-handoff-2026{suffix}.html'
                text = (ROOT / filename).read_text()
                start = '<section class="card" id="rack-site-readiness" aria-labelledby="rack-readiness-title">'
                self.assertEqual(text.count(start), 1)
                section = Page(text.split(start, 1)[1].split('</section>', 1)[0])
                self.assertEqual(section.find('h2'), [{'id': 'rack-readiness-title'}])
                self.assertEqual(len(section.find('dt')), 4)
                self.assertEqual(len(section.find('dd')), 4)
                self.assertTrue(all(not tags for tags in [section.find('input'), section.find('form')]))
                prefix = '' if locale == 'pt' else '/' + locale
                report_path = f'field-service-completion-pack-2026{suffix}.html'
                report = Page((ROOT / report_path).read_text())
                self.assertEqual(report.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertIn('report', [a.get('id') for a in report.find('section') + report.find('h2')])
                self.assertEqual([a['href'] for a in section.find('a')], [
                    f'{guides.ORIGIN}/zion-app-network/{report_path}#report',
                    f'{guides.ORIGIN}{prefix}/discovery/#dq',
                ])
                self.assertEqual([a['hreflang'] for a in section.find('a')],
                                 [guides.UI[locale]['lang']] * 2)

    def test_service_request_rack_preparation_reaches_the_local_worked_example(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-visit-handoff-2026' + suffix + '.html'
                handoff = f'{guides.ORIGIN}/zion-app-network/{filename}'
                expected_lang = guides.UI[locale]['lang']
                html = guides.render(model, locale, self.models)
                quote = html.split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                general = html.split('id="review-handoff"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(quote).find('a') if a['href'].startswith(handoff)],
                                 [{'href': handoff + '#rack-readiness-title', 'hreflang': expected_lang}])
                self.assertEqual([a for a in Page(general).find('a') if a['href'].startswith(handoff)],
                                 [{'href': handoff + '#checklist-title', 'hreflang': expected_lang}])
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], expected_lang)
                for anchor in ('rack-readiness-title', 'checklist-title'):
                    self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == anchor], [anchor])

    def test_network_home_form_builder_card_opens_the_local_request_handoff(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                href = guides.route(form, locale) + '#request-to-completion'
                self.assertEqual(data['routes'][locale]['form_builder_planning'], href)
                html = (ROOT / language['file']).read_text(encoding='utf-8')
                card = html.split('id="form-builder-planning"', 1)[1].split('</article>', 1)[0]
                self.assertEqual(Page(card).find('a'), [{'href': href}])
                target = (ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], language['lang'])
                handoff = target.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(sum(a['href'].endswith('#report') for a in Page(handoff).find('a')), 1)

    def test_recent_clusters_open_the_local_agriculture_and_telecom_guides(self):
        agriculture = json.loads((ROOT / '_data/agriculture111.json').read_text(encoding='utf-8'))
        agriculture_routes = {item['key']: item for item in agriculture['locales']}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source_suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                target_suffix = '' if locale == 'en' else '-' + locale
                source = ROOT / f'app-network-q4-2026-recent-clusters{source_suffix}.html'
                page = Page(source.read_text(encoding='utf-8'))
                lang = guides.UI[locale]['lang']
                self.assertEqual(page.find('html')[0]['lang'], lang)
                telecom = f'app-network-batch112-oct07{target_suffix}.html'
                farming = f'app-network-batch111-oct07{target_suffix}.html'
                self.assertEqual(agriculture_routes[locale]['hub'], '/zion-app-network/' + farming)
                self.assertEqual(agriculture_routes[locale]['lang'], lang)
                self.assertIn(f'locale: {locale}', (ROOT / farming).read_text(encoding='utf-8'))
                self.assertEqual(Page((ROOT / telecom).read_text(encoding='utf-8')).find('html')[0]['lang'], lang)
                links = [a for a in page.find('a') if any(f'app-network-batch{n}-oct07' in a['href'] for n in (111, 112))]
                targets = [telecom] * 3 + [farming]
                self.assertEqual([a['href'] for a in links],
                                 [f'{guides.ORIGIN}/zion-app-network/{filename}' for filename in targets])
                if locale != 'en':
                    self.assertEqual([a['hreflang'] for a in links], [lang] * 4)

    def test_network_home_start_discovery_opens_the_local_questionnaire(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        overview = {'en': '/en/discovery/', 'pt': '/discovery/', 'es': '/es/discovery/',
                    'fr': '/fr/discovery/', 'de': '/de/discovery/'}
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                page = (ROOT / language['file']).read_text()
                hero = page.split('id="network-start-here"', 1)[1].split('</section>', 1)[0]
                banner = page.split('class="section discovery-banner"', 1)[1].split('</section>', 1)[0]
                for block in (hero, banner):
                    discovery = [a['href'] for a in Page(block).find('a') if '/discovery/' in a['href']]
                    self.assertEqual(discovery, [overview[locale] + '#dq'])
                header = page.split('<header', 1)[1].split('</header>', 1)[0]
                discovery = [a['href'] for a in Page(header).find('a') if '/discovery/' in a['href']]
                self.assertEqual(discovery, [overview[locale]])

    def test_network_entrance_names_the_general_app_verification_guide(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        expected = {
            'en': ('index.html', 'Verify what an app actually does', ''),
            'pt': ('home-pt.html', 'Verifique o que um app realmente faz', '/pt'),
            'es': ('home-es.html', 'Compruebe qué hace realmente una aplicación', '/es'),
            'fr': ('home-fr.html', 'Vérifiez ce qu’une application fait vraiment', '/fr'),
            'de': ('home-de.html', 'Prüfen Sie, was eine App tatsächlich kann', '/de'),
        }
        for locale, (filename, title, prefix) in expected.items():
            with self.subTest(locale=locale):
                card = next(c for c in data['locales'][locale]['collections']
                            if c['id'] == 'insurance-evidence-hub')
                target = prefix + '/apps/app-verification-guide.html'
                self.assertEqual(card['title'], title)
                self.assertEqual(data['routes'][locale][card['route']], target)
                page = (ROOT / filename).read_text()
                block = page.split('id="insurance-evidence-hub"', 1)[1].split('</article>', 1)[0]
                self.assertIn(f'>{title}</h3>', block)
                self.assertEqual(Page(block).find('a'), [{'href': target}])

    def test_network_entrance_opens_the_local_pilot_stop_example(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                route = f'/zion-app-network/{filename}#pilot-acceptance-example'
                home = (ROOT / language['file']).read_text()
                first_win = ('' if locale == 'en' else f'/{locale}') + '/apps/discovery-first-win-guide.html'
                scorecard = f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html'
                block = home.split('id="app-network-start-here-2026"', 1)[1].split('</section>', 1)[0]
                cards = [card.split('</article>', 1)[0]
                         for card in block.split('<article class="card path-card">')[1:]
                         if first_win in card.split('</article>', 1)[0]]
                self.assertEqual(len(cards), 1)
                self.assertEqual([link['href'] for link in Page(cards[0]).find('a')],
                                 [first_win, ('/' if locale == 'pt' else f'/{locale}/') + 'automation-pilot-planner/',
                                  scorecard, route])
                self.assertEqual([link['href'] for link in Page(home).find('a')].count(route), 1)
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                sections = [section for section in target.find('section')
                            if section.get('id') == 'pilot-acceptance-example']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0].get('tabindex'), '-1')

    def test_network_entrance_links_to_localized_industry_planning(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                path = guides.route(industry, locale)
                href = path + '#planning-paths'
                home = (ROOT / language['file']).read_text()
                card = home.split('id="industry-planning-collection"', 1)[1].split('</article>', 1)[0]
                self.assertEqual([a['href'] for a in Page(card).find('a')], [href])
                self.assertEqual([a['href'] for a in Page(home).find('a')
                                  if 'network-industry-planning' in a['href']], [href])
                target = Page((ROOT / path.removeprefix('/zion-app-network/')).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                self.assertEqual([s['id'] for s in target.find('section')
                                  if s.get('id') == 'planning-paths'], ['planning-paths'])

    def test_operations_evidence_starts_local_discovery_at_the_questionnaire(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                page = Page((ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text())
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'pt' else f'/{locale}'
                overview = f'https://ziontechgroup.com{prefix}/discovery/'
                discovery_links = [a for a in page.find('a') if '/discovery/' in a['href']]
                self.assertEqual(discovery_links, [
                    {'href': overview},
                    {'class': 'btn', 'href': overview + '#dq'},
                ])

    def test_operations_evidence_apps_link_opens_the_full_local_catalog(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'en' else f'/{locale}'
                catalog = f'https://ziontechgroup.com{prefix}/apps-network/'
                planning = f'https://ziontechgroup.com{prefix}/apps/'
                self.assertEqual(html.count(f'<a href="{catalog}">Apps</a>'), 1)
                self.assertNotIn(planning, [a['href'] for a in page.find('a')])
    def test_completion_report_and_closeout_evidence_link_to_the_corresponding_sections(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                report_name = f'field-service-completion-pack-2026{suffix}.html'
                checklist_name = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                report = Page((ROOT / report_name).read_text())
                checklist_html = (ROOT / checklist_name).read_text()
                checklist = Page(checklist_html)
                self.assertEqual(report.find('html')[0]['lang'], lang)
                self.assertEqual(checklist.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in checklist.find('h2')].count('before-closure'), 1)
                links = [a for a in report.find('a') if checklist_name in a['href']]
                self.assertEqual(links, [
                    {'href': checklist_name + '#acceptance-pending-example', 'hreflang': lang},
                    {'href': checklist_name + '#before-closure', 'hreflang': lang},
                ])
                closure = checklist_html.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                self.assertEqual(Page(closure).find('a'), [
                    {'href': report_name + '#departure-example-title', 'hreflang': lang},
                    {'href': f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 'hreflang': lang},
                    {'href': report_name + '#report', 'hreflang': lang},
                    {'href': f'field-documentation-readiness{suffix}.html#pedido-titulo', 'hreflang': lang},
                ])
                self.assertEqual([s.get('id') for s in report.find('section')].count('report'), 1)

    def test_datacenter_request_defines_inspection_without_implying_approval(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                definition = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'define-request')
                table = definition['table']
                captions.add(table['caption'])
                self.assertEqual(len(table['rows']), 3)
                for row in table['rows'][:2]:
                    self.assertIn('DC-04', row[1])
                html = guides.render(guide, locale, self.models)
                section = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                parsed = Page(section)
                self.assertEqual(parsed.find('th'), [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 3)
                self.assertEqual([a['href'] for a in parsed.find('a')],
                                 [r['href'] for r in definition['resources']])
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_field_completion_footer_uses_the_same_local_home_as_main_navigation(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                html = (ROOT / ('field-service-completion-pack-2026' + suffix + '.html')).read_text()
                main, footer = html.split('<footer>', 1)
                home = guides.ORIGIN + '/' + locale + '/'
                homes = {guides.ORIGIN + '/' + lang + '/' for lang in guides.LOCALES} | {guides.ORIGIN + '/'}
                self.assertEqual([a['href'] for a in Page(footer).find('a') if a['href'] in homes], [home])
                self.assertIn(home, [a['href'] for a in Page(main).find('a')])
                self.assertIn(guides.ORIGIN + '/pt/#instalacao-unidade-fita',
                              [a['href'] for a in Page(main).find('a')])

    def test_completion_report_distinguishes_asset_and_rental_accessory_return_paths(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'asset-return-verification-guide' + suffix + '.html'
                report = (ROOT / ('field-service-completion-pack-2026' + suffix + '.html')).read_text()
                section = report.split('id="report"', 1)[1].split('</section>', 1)[0]
                tag = guides.UI[locale]['lang']
                prefix = '/zion-app-network/' + filename + '#'
                self.assertEqual([a for a in Page(section).find('a') if a['href'].startswith(prefix)],
                                 [{'href': prefix + path, 'hreflang': tag}
                                  for path in ('verify-return', 'rental-kit')])
                guide = Page((ROOT / filename).read_text())
                self.assertEqual(guide.find('html')[0]['lang'], tag)
                self.assertTrue({'verify-return', 'rental-kit'} <= {a.get('id') for _, a in guide.tags})

    def test_completion_report_links_to_local_unverified_equipment_destination(self):
        suffixes = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                completion = f"field-service-completion-pack-2026{suffix}.html"
                lifecycle = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                html = (ROOT / completion).read_text(encoding="utf-8")
                report = html.split('id="report"', 1)[1].split("</section>", 1)[0]
                links = Page(report).find("a")
                destination = [a for a in links if "equipment-destination-example" in a.get("href", "")]
                self.assertEqual(destination, [{"href": f"/zion-app-network/{lifecycle}#equipment-destination-example",
                                                "hreflang": lang}])
                rental = next(a for a in links if a["href"].endswith("#rental-kit"))
                self.assertEqual(links.index(destination[0]), links.index(rental) + 1)
                other = (ROOT / lifecycle).read_text(encoding="utf-8")
                self.assertEqual(Page(other).find("html")[0]["lang"], lang)
                section = other.split('id="equipment-destination-example"', 1)[1].split("</section>", 1)[0]
                self.assertTrue(section.startswith(' tabindex="-1"'))
                self.assertIn({"href": f"{completion}#report", "hreflang": lang}, Page(section).find("a"))

    def test_completion_pack_has_incident_timing_example_in_every_locale(self):
        anchors = {'en': 'incident-timing', 'pt': 'tempos-do-incidente',
                   'es': 'incident-timing', 'fr': 'incident-timing', 'de': 'incident-timing'}
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = suffixes[locale]
                source = (ROOT / f'field-service-completion-pack-2026{suffix}.html').read_text()
                example = source.split(f'id="{anchors[locale]}"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(len(Page(example).find('li')), 3)
                for number in ('09', '11', '12', '35', '23'):
                    self.assertIn(number, example)
                handoff = f'field-visit-handoff-2026{suffix}.html'
                lang = guides.UI[locale]['lang']
                expected_link = {'href': handoff + '#checklist-title', 'hreflang': lang}
                evidence = f'app-network-batch57-sept27{suffix}.html'
                expected_return = {'href': evidence + '#incident-evidence', 'hreflang': lang}
                checklist = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                acceptance_anchor = 'acceptance-pending-example'
                acceptance = {'href': checklist + '#' + acceptance_anchor, 'hreflang': lang}
                self.assertEqual(Page(example).find('a'), [expected_link, acceptance, expected_return])
                destination = Page((ROOT / checklist).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h['id'] for h in destination.find('h3')
                                  if h.get('id') == acceptance_anchor], [acceptance_anchor])
                evidence_page = Page((ROOT / evidence).read_text())
                self.assertEqual(evidence_page.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in evidence_page.find('section')
                                  if s.get('id') == 'incident-evidence'], ['incident-evidence'])
                related = source.split('id="explore"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(related).find('a') if handoff in a['href']],
                                 [expected_link])
                target = Page((ROOT / handoff).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([a['id'] for _, a in target.tags if a.get('id') == 'checklist-title'],
                                 ['checklist-title'])
                self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == 'checklist-title'],
                                 ['checklist-title'])

    def test_network_entrance_opens_the_local_copyable_completion_report(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        for language in data['languages']:
            with self.subTest(locale=language['code']):
                href = data['routes'][language['code']]['completion']
                path, fragment = href.rsplit('#', 1)
                self.assertEqual(fragment, 'report')
                page = Page((ROOT / language['file']).read_text())
                references = [a['href'] for a in page.find('a') if 'field-service-completion-pack-2026' in a.get('href', '')]
                self.assertEqual(references, [href, href])
                target = Page((ROOT / path.removeprefix('/zion-app-network/')).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == fragment], [fragment])

    def test_datacenter_inspection_returns_to_local_field_intake(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                page = guides.render(request, locale, self.models)
                definition = page.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                expected = guides.route(field, locale) + '#service-intake'
                hrefs = Page(definition).find('a')
                self.assertEqual([a for a in hrefs if a['href'] == expected],
                                 [{'href': expected, 'hreflang': lang}])
                dest = guides.render(field, locale, self.models)
                self.assertEqual(Page(dest).find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in Page(dest).find('section')
                                  if s.get('id') == 'service-intake'], ['service-intake'])
                intake = dest.split('id="service-intake"', 1)[1].split('</section>', 1)[0]
                back = guides.ORIGIN + guides.route(request, locale) + '#define-request'
                self.assertEqual([a['hreflang'] for a in Page(intake).find('a') if a['href'] == back],
                                 [lang])

    def test_datacenter_intake_opens_the_local_form_builder_exercise(self):
        intake = next(g for g in self.models if g['id'] == 'service-request')
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                href = guides.route(form, locale) + '#practice'
                rendered = guides.render(intake, locale, self.models)
                committed = (ROOT / guides.local_path(intake, locale)).read_text(encoding='utf-8')
                for html in (rendered, committed):
                    definition = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                    scoped = [a for a in Page(definition).find('a') if 'form-builder-planning-guide' in a['href']]
                    self.assertEqual(scoped, [{'href': href, 'hreflang': lang}])
                    self.assertEqual([a for a in Page(html).find('a')
                                      if 'form-builder-planning-guide' in a['href']], scoped)
                target = Page((ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'practice'],
                                 ['practice'])

    def test_form_builder_routes_incomplete_requests_to_local_datacenter_intake(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        intake = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                form_html = guides.render(form, locale, self.models)
                handoff = form_html.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                links = Page(handoff).find('a')
                self.assertEqual(len(links), 3)
                self.assertTrue(links[0]['href'].endswith('/ai-form-builder/'))
                target = guides.route(intake, locale) + '#define-request'
                self.assertEqual(links[1], {'href': target, 'hreflang': guides.UI[locale]['lang']})
                self.assertTrue(links[2]['href'].endswith('#report'))
                self.assertIn('id="define-request"', guides.render(intake, locale, self.models))

    def test_form_builder_handoff_opens_the_local_completion_report_template(self):
        guide = next(g for g in self.models if g['id'] == 'form-builder-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                html = guides.render(guide, locale, self.models)
                handoff = html.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                matching = [a for a in Page(handoff).find('a') if filename in a['href']]
                self.assertEqual([a['href'] for a in matching], ['/zion-app-network/' + filename + '#report'])
                self.assertEqual(matching[0]['hreflang'], guides.UI[locale]['lang'])
                self.assertIn('id="report"', (ROOT / filename).read_text())

    def test_completion_report_opens_the_local_scope_change_template(self):
        suffixes = {'en': '', 'pt-BR': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                name = f'field-service-completion-pack-2026{suffix}.html'
                html = (ROOT / name).read_text(encoding='utf-8')
                report = html.split('id="report"', 1)[1].split('</section>', 1)[0]
                target_name = f'field-visit-handoff-2026{suffix}.html'
                href = f'/zion-app-network/{target_name}#scope-change-message'
                links = [a for a in Page(report).find('a') if a['href'].endswith('#scope-change-message')]
                self.assertEqual(links, [{'href': href, 'hreflang': lang}])
                target = (ROOT / target_name).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in Page(target).tags if attrs.get('id') == 'scope-change-message'], ['h3'])
                template = target.split('id="scope-change-message"', 1)[1].split('</section>', 1)[0]
                self.assertIn({'href': f'{name}#report', 'hreflang': lang}, Page(template).find('a'))

    def test_completion_report_returns_to_the_local_request_handoff(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                html = (ROOT / filename).read_text(encoding='utf-8')
                self.assertEqual(Page(html).find('html')[0]['lang'], lang)
                report = html.split('id="report"', 1)[1].split('</section>', 1)[0]
                href = guides.route(form, locale) + '#request-to-completion'
                scoped = [a for a in Page(report).find('a') if 'form-builder-planning-guide' in a['href']]
                self.assertEqual(scoped, [{'href': href, 'hreflang': lang}])
                self.assertEqual([a for a in Page(html).find('a')
                                  if 'form-builder-planning-guide' in a['href']], scoped)
                published = (ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8')
                for target in (guides.render(form, locale, self.models), published):
                    page = Page(target)
                    self.assertEqual(page.find('html')[0]['lang'], lang)
                    self.assertEqual([s['id'] for s in page.find('section')
                                      if s.get('id') == 'request-to-completion'], ['request-to-completion'])
                    handoff = target.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                    back = '/zion-app-network/' + filename + '#report'
                    self.assertEqual([a for a in Page(handoff).find('a') if a['href'] == back],
                                     [{'href': back, 'hreflang': lang}])

    def test_field_completion_step_opens_local_datacenter_review(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                steps = practice.split('<ol class="steps">', 1)[1].split('<li>')[1:]
                self.assertEqual(len(steps), 3)
                href = guides.route(request, locale) + '#review-handoff'
                expected = [{'href': href, 'hreflang': guides.UI[locale]['lang']}]
                self.assertEqual(Page(steps[-1]).find('a'), expected)
                self.assertEqual([a for a in Page(html).find('a') if a.get('href') == href], expected)
                target = Page((ROOT / guides.local_path(request, locale)).read_text())
                self.assertEqual(target.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'review-handoff'],
                                 ['review-handoff'])

    def test_datacenter_request_first_pt_step_links_to_the_copyable_email_template(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        target = '/pt/guias/preparar-chamado-de-campo/#modelo'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(guide, locale, self.models)
                practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                first_step = practice.split('<ol class="steps"><li>', 1)[1].split('</li>', 1)[0]
                matches = [a for a in Page(html).find('a') if a.get('href') == target]
                if locale == 'pt':
                    self.assertEqual(matches, [{'href': target, 'hreflang': 'pt-BR'}])
                    self.assertEqual(Page(first_step).find('a'), matches)
                    self.assertIn('>Copie o modelo de e-mail</a>', first_step)
                else:
                    self.assertEqual(matches, [])

    def test_datacenter_intake_opens_the_local_equipment_availability_example(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                base = guides.ORIGIN + '/zion-app-network/' + filename
                html = guides.render(guide, locale, self.models)
                scope = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(scope).find('a') if a['href'].startswith(base)],
                                 [{'href': base + '#equipment-availability-example', 'hreflang': lang}])
                dest = Page((ROOT / filename).read_text())
                self.assertEqual(dest.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in dest.find('section')
                                  if s.get('id') == 'equipment-availability-example'],
                                 ['equipment-availability-example'])

    def test_datacenter_intake_opens_the_local_free_discovery_questionnaire(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(guide, locale, self.models)
                intake = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                actions = [a for a in Page(intake).find('a') if '/discovery/' in a['href']]
                self.assertEqual(actions, [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                general = guide['locales'][locale].get('discoveryPath', f'/{locale}/discovery/')
                self.assertEqual(sum(a['href'] == general for a in Page(html).find('a')), 3)

    def test_quote_worksheet_app_links_open_the_full_local_catalog(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'en' else f'/{locale}'
                catalog = f'{guides.ORIGIN}{prefix}/apps-network/'
                guides_page = f'{guides.ORIGIN}{prefix}/apps/'
                directory = f'{guides.ORIGIN}/zion-app-network/directory-{locale}.html'
                header = Page(html.split('</header>', 1)[0])
                related = Page(html.split('</header>', 1)[1])
                for region in (header, related):
                    hrefs = [a['href'] for a in region.find('a')]
                    self.assertEqual(hrefs.count(catalog), 1)
                    self.assertEqual(hrefs.count(directory), 1)
                    self.assertNotIn(guides_page, hrefs)

    def test_quote_evidence_separates_estimated_volume_from_written_minimum(self):
        copy = {
            'en': ('an estimate is not a minimum order', 'confirmed in writing'),
            'pt': ('estimativa não é pedido mínimo', 'confirmado por escrito'),
            'es': ('una estimación no es un pedido mínimo', 'confirmado por escrito'),
            'fr': ('une estimation ne fixe pas un minimum de commande', 'confirmé par écrit'),
            'de': ('Eine Schätzung ist keine Mindestabnahme', 'schriftlich bestätigten Mindestmenge'),
        }
        for locale, (distinction, confirmation) in copy.items():
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                page = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text(encoding='utf-8')
                evidence = page.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                article = evidence.split('<article aria-labelledby="quote-volume-estimate-title">', 1)[1].split('</article>', 1)[0]
                self.assertEqual(Page(page).find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(Page(article).find('h3'), [{'id': 'quote-volume-estimate-title'}])
                self.assertEqual(len(Page(article).find('p')), 1)
                self.assertEqual(Page(article).find('a') + Page(article).find('input') + Page(article).find('button'), [])
                self.assertIn('12 ', article)
                self.assertIn(distinction, article)
                self.assertIn(confirmation, article)

    def test_quote_cost_example_returns_to_matching_datacenter_preparation(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                worksheet = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text()
                example = worksheet.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                target = guides.route(request, locale) + '#prepare-quote'
                self.assertEqual(Page(example).find('a'), [
                    {'href': target, 'hreflang': guides.UI[locale]['lang']},
                    {'href': f'field-visit-handoff-2026{suffix}.html#assisted-installation',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                lifecycle = Page((ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8'))
                self.assertEqual(lifecycle.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(sum(s.get('id') == 'equipment-availability-example' for s in lifecycle.find('section')), 1)
                destination = (ROOT / guides.local_path(request, locale)).read_text()
                self.assertIn('id="prepare-quote"', destination)
                self.assertEqual(Page(destination).find('html')[0]['lang'], guides.UI[locale]['lang'])

    def test_quote_cost_example_links_to_the_local_second_technician_handoff(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                worksheet = f'field-quote-readiness-2026{suffix}.html'
                source = (ROOT / worksheet).read_text(encoding='utf-8')
                block = source.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                handoff = f'field-visit-handoff-2026{suffix}.html'
                href = handoff + '#assisted-installation'
                self.assertEqual([a for a in Page(block).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = (ROOT / handoff).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in Page(target).tags
                                  if attrs.get('id') == 'assisted-installation'], ['h2'])
                example = target.split('aria-labelledby="assisted-installation"', 1)[1].split('</section>', 1)[0]
                return_href = f'{guides.ORIGIN}/zion-app-network/{worksheet}#quote-cost-evidence-example'
                self.assertEqual(Page(example).find('a'), [{'href': return_href, 'hreflang': lang}])

    def test_catalog_replaces_retired_agent_article_with_local_pilot_privacy_checklist(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        suffix = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="start-here-{locale}"', 1)[1].split('</section>', 1)[0]
                filename = f'app-to-pilot-paths-2026{suffix[locale]}.html'
                path = f'/zion-app-network/{filename}'
                links = [a for a in Page(section).find('a') if filename in a['href']]
                self.assertEqual([a['href'] for a in links], [
                    guides.ORIGIN + path, path + '#pilot-privacy-title',
                ])
                self.assertEqual([a['hreflang'] for a in links], [guides.UI[locale]['lang']] * 2)
                self.assertNotIn('enterprise-ai-agent-risk-checklist', section)
                destination = Page((ROOT / filename).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertIn('pilot-privacy-title', [a.get('id') for a in destination.find('h2')])

    def test_mining_sample_review_returns_to_the_matching_resource_collection(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        mining = next(g for g in self.models if g['id'] == 'mining-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(mining, locale, self.models)
                sample = html.split('id="sample-coverage"', 1)[1].split('</section>', 1)[0]
                links = Page(sample).find('a')
                section_id = f'resource-path-{locale}'
                expected = guides.route(catalog, locale) + '#' + section_id
                self.assertEqual(len(links), 2)
                self.assertEqual(links[0], {'href': expected, 'hreflang': guides.UI[locale]['lang']})
                self.assertTrue(links[1]['href'].endswith('CATALOG-MINING.md'))
                self.assertEqual(links[1]['hreflang'], 'en')
                catalog_html = guides.render(catalog, locale, self.models)
                section = catalog_html.split(f'id="{section_id}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.route(mining, locale) + '#sample-coverage',
                              [a['href'] for a in Page(section).find('a')])

    def test_catalog_opens_the_local_worked_productivity_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        example = (ROOT / 'CATALOG-PRODUCTIVITY-REVIEW.md').read_text(encoding='utf-8')
        origin = 'https://ziontechgroup.com/zion-app-network/CATALOG-PRODUCTIVITY-REVIEW.html'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section_id = f'resource-path-{locale}'
                section = guides.render(catalog, locale, self.models).split(f'id="{section_id}"', 1)[1].split('</section>', 1)[0]
                collection_links = [a for a in Page(section).find('a') if a['href'].startswith(origin + '#')]
                self.assertEqual([a['href'] for a in collection_links],
                                 [f'{origin}#{locale}', f'{origin}#workflow-{locale}'])
                self.assertEqual([a['hreflang'] for a in collection_links], [guides.UI[locale]['lang']] * 2)
                anchor = f'<a id="workflow-{locale}"></a>'
                self.assertEqual(example.count(anchor), 1)

    def test_catalog_replaces_retired_mining_guide_with_local_sample_review(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        mining = next(g for g in self.models if g['id'] == 'mining-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = guides.render(catalog, locale, self.models)
                section = source.split(f'id="resource-path-{locale}"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if 'mining-' in a['href']]
                expected = guides.route(mining, locale) + '#sample-coverage'
                self.assertEqual(links, [{'href': expected, 'hreflang': guides.UI[locale]['lang']}])
                self.assertNotIn('mining-discovery-guide.html', source)
                page = guides.render(mining, locale, self.models)
                target = page.split('id="sample-coverage"', 1)[1].split('</section>', 1)[0]
                self.assertIn('L-08', target)
                self.assertIn('4/6', target)
                self.assertIn('CATALOG-MINING.md', page)

    def test_catalog_field_guides_open_the_local_rental_return_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        returns = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(returns, locale) + '#rental-kit'
                page = guides.render(catalog, locale, self.models)
                field = page.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(field).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(returns, locale, self.models)
                self.assertIn('C-03', target.split('id="rental-kit"', 1)[1].split('</section>', 1)[0])

    def test_catalog_operational_planning_opens_the_local_supplier_governance_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(q4, locale) + '#governance'
                page = guides.render(catalog, locale, self.models)
                section = page.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(q4, locale, self.models)
                self.assertIn('DOC-05', target.split('id="governance"', 1)[1].split('</section>', 1)[0])

    def test_industry_planning_returns_to_local_translated_collections(self):
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(industry, locale, self.models)
                fallback = html.split('id="browse-collections"', 1)[1].split('</section>', 1)[0]
                anchor = f'translated-collections-{locale}'
                href = guides.route(catalog, locale) + '#' + anchor
                self.assertEqual([(a['href'], a['hreflang']) for a in Page(fallback).find('a')], [(href, guides.UI[locale]['lang'])])
                target = guides.render(catalog, locale, self.models).split(f'id="{anchor}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.route(industry, locale) + '#planning-paths', [a['href'] for a in Page(target).find('a')])

    def test_catalog_collections_open_the_local_industry_planning_paths(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = guides.render(catalog, locale, self.models).split(f'id="translated-collections-{locale}"', 1)[1].split('</section>', 1)[0]
                destination = guides.route(industry, locale) + '#planning-paths'
                direct = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                paths = guides.render(industry, locale, self.models).split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a['hreflang'] for a in Page(paths).find('a')], [guides.UI[locale]['lang']] * 3)

    def test_operational_planning_pairs_sla_calculation_with_local_incident_evidence(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        guide = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                href = guides.ORIGIN + guides.route(guide, locale) + '#incident-evidence'
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                calculator_url = guides.ORIGIN + ('/' if locale == 'en' else f'/{locale}/') + 'sla-calculator/'
                calculator = [a for a in links if a['href'] == calculator_url]
                evidence = [a for a in links if a['href'] == href]
                self.assertEqual(len(calculator), 1)
                self.assertEqual(evidence, [{'href': href, 'hreflang': lang}])
                self.assertEqual(links.index(evidence[0]), links.index(calculator[0]) + 1)
                target_html = guides.render(guide, locale, self.models)
                target = Page(target_html)
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([x.get('id') for x in target.find('section')].count('incident-evidence'), 1)
                return_href = guides.route(catalog, locale) + f'#operational-planning-{locale}'
                evidence_html = target_html.split(
                    'id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                evidence_links = Page(evidence_html).find('a')
                return_link = {'href': return_href, 'hreflang': lang}
                self.assertEqual([a for a in evidence_links if a['href'] == return_href], [return_link])
                timing_fragment = 'tempos-do-incidente' if locale == 'pt' else 'incident-timing'
                timing_links = [a for a in evidence_links if a['href'].endswith('#' + timing_fragment)]
                self.assertEqual(len(timing_links), 1)
                self.assertEqual(evidence_links.index(return_link), evidence_links.index(timing_links[0]) + 1)
                self.assertEqual([x.get('id') for x in Page(html).find('section')].count(
                    f'operational-planning-{locale}'), 1)

    def test_operational_planning_opens_local_monthly_cost_comparison(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        planning = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = guides.ORIGIN + guides.route(planning, locale) + '#more-planning'
                section = guides.render(catalog, locale, self.models).split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                direct = [a for a in links if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                manual = [a for a in links if a['href'].endswith('/roi-calc/')]
                self.assertEqual(len(manual), 1)
                self.assertLess(links.index(manual[0]), links.index(direct[0]))
                costs = next(s for s in planning['locales'][locale]['sections'] if s['id'] == 'more-planning')
                target = guides.render(planning, locale, self.models).split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(costs['table']), target)

    def test_operational_planning_opens_local_shift_guidance(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        people = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                route = 'https://ziontechgroup.com' + guides.route(people, locale)
                direct = [a for a in Page(section).find('a') if a['href'] == route + '#people-planning']
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                collections = html.split(f'id="translated-collections-{locale}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(route, [a['href'] for a in Page(collections).find('a')])
                target = guides.render(people, locale, self.models).split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn('Shift Scheduler AI', target)
                self.assertIn('#planning-tools', target)

    def test_infrastructure_capacity_opens_local_planning_calculators(self):
        infra = next(g for g in self.models if g['id'] == 'infrastructure')
        calculator = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(calculator, locale) + '#planning-tools'
                html = guides.render(infra, locale, self.models)
                section = html.split('id="reliability"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(calculator, locale, self.models)
                self.assertIn('id="planning-tools"', target)

    def test_form_builder_rental_intake_uses_the_local_checkout_example(self):
        form_builder = next(g for g in self.models if g['id'] == 'form-builder-planning')
        rental = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(form_builder, locale, self.models)
                intake = html.split('id="return-intake"', 1)[1].split('</section>', 1)[0]
                self.assertIn('C-03', intake)
                self.assertEqual(len([a for a in Page(html).find('a') if a['href'] == '#return-intake']), 1)
                href = guides.route(rental, locale) + '#rental-kit'
                links = [a for a in Page(intake).find('a') if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in links], [guides.UI[locale]['lang']])
                rental_html = guides.render(rental, locale, self.models)
                kit = rental_html.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
                self.assertIn('C-03', kit)

    def test_green_energy_audit_opens_local_meter_reading_example(self):
        showcase = next(g for g in self.models if g['id'] == 'green-education')
        energy = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(energy, locale) + '#energy-water'
                page = guides.render(showcase, locale, self.models)
                section = page.split('id="energy"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertLess(section.index('Energy Audit Copilot'), section.index(destination))
                target = guides.render(energy, locale, self.models)
                example = target.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                self.assertIn('M-07', example)
                self.assertIn('M-12', example)

    def test_batch96_returns_to_the_local_q4_property_section(self):
        real_estate = next(g for g in self.models if g['id'] == 'real-estate')
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = guides.render(real_estate, locale, self.models)
                references = source.split('id="original-references"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(references).find('a') if 'network-q4-2026-showcase' in a['href']]
                expected = guides.ORIGIN + guides.route(q4, locale) + '#property'
                self.assertEqual(links, [{'href': expected, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual(len(Page(references).find('a')), 5)
                q4_html = guides.render(q4, locale, self.models)
                property_section = q4_html.split('id="property"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.ORIGIN + guides.route(real_estate, locale) + '#property-resources',
                              [a['href'] for a in Page(property_section).find('a')])

    def test_q4_property_link_opens_the_local_batch96_resources(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        property_guide = next(g for g in self.models if g['id'] == 'real-estate')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                route = guides.ORIGIN + guides.route(property_guide, locale)
                html = guides.render(q4, locale, self.models)
                section = html.split('id="property"', 1)[1].split('</section>', 1)[0]
                direct = [a for a in Page(section).find('a') if a['href'] == route + '#property-resources']
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                self.assertNotIn(route, [a['href'] for a in Page(section).find('a')])
                target = guides.render(property_guide, locale, self.models)
                self.assertIn('id="property-resources"', target)

    def test_q4_platform_opens_the_local_controlled_change_guide(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        reliability = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(reliability, locale) + '#controlled-change'
                page = guides.render(q4, locale, self.models)
                section = page.split('id="platform"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(reliability, locale, self.models)
                self.assertIn('id="controlled-change"', target)
                self.assertLess(section.index('Zion DevOps Automation'), section.index(destination))
                self.assertLess(section.index(destination), section.index('Zion Agents'))

    def test_q4_education_opens_the_local_pilot_decision_section(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        education = next(g for g in self.models if g['id'] == 'green-education')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(education, locale) + '#pilot-decision'
                page = guides.render(q4, locale, self.models)
                section = page.split('id="education"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(education, locale, self.models)
                self.assertIn('id="pilot-decision"', target)

    def test_field_catalog_opens_local_two_ticket_example_without_replacing_report(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                anchor = 'dois-chamados' if locale == 'pt' else 'two-tickets'
                base = 'https://ziontechgroup.com/zion-app-network/' + filename
                html = guides.render(catalog, locale, self.models)
                workflow = html.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(workflow).find('a')
                practice = f'{guides.ORIGIN}/zion-app-network/practice/field-{locale}.html'
                for href in (base + '#report', base + '#' + anchor, practice):
                    self.assertEqual([a['hreflang'] for a in links if a['href'] == href], [guides.UI[locale]['lang']])
                target = Page((ROOT / filename).read_text())
                self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == anchor], [anchor])
                source = (ROOT / filename).read_text()
                example = source.split(f'<section aria-labelledby="{anchor}">', 1)[1].split('</section>', 1)[0]
                href = f'catalog-navigation{suffix}.html#field-ticket-{locale}'
                self.assertEqual([a for a in Page(example).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertIn('https://ziontechgroup.com/pt/#instalacao-unidade-fita',
                              [a['href'] for a in Page(example).find('a')])

    def test_field_workflow_report_card_opens_the_local_copyable_template(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = {
            'en': 'Open the copyable report template',
            'pt': 'Abrir o modelo copiável do relatório',
            'es': 'Abrir la plantilla de informe para copiar',
            'fr': 'Ouvrir le modèle de compte rendu à copier',
            'de': 'Kopierbare Berichtsvorlage öffnen',
        }
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                base = f'{guides.ORIGIN}/zion-app-network/{filename}'
                rendered = guides.render(field, locale, self.models)
                published = (ROOT / guides.local_path(field, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    workflow = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                    links = [a for a in Page(workflow).find('a') if a['href'].startswith(base)]
                    self.assertEqual(links, [
                        {'href': base + '#report', 'hreflang': lang},
                        {'href': base + '#departure-example-title', 'hreflang': lang},
                    ])
                    self.assertIn(f'>{labels[locale]}</a>', workflow)
                target = (ROOT / filename).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                report = target.split('id="report"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(report).find('pre'), [{'aria-labelledby': 'report-title'}])

    def test_field_workflow_opens_local_departure_and_acceptance_example(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                href = 'https://ziontechgroup.com/zion-app-network/' + filename + '#departure-example-title'
                html = guides.render(field, locale, self.models)
                workflow = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                direct = [a for a in Page(workflow).find('a') if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                self.assertIn(href.split('#', 1)[0] + '#report', [a['href'] for a in Page(workflow).find('a')])
                target = Page((ROOT / filename).read_text())
                self.assertEqual([h['id'] for h in target.find('h3') if h.get('id') == 'departure-example-title'], ['departure-example-title'])

    def test_service_request_opens_local_written_evidence_request(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-documentation-readiness' + suffix + '.html'
                href = guides.ORIGIN + '/zion-app-network/' + filename + '#pedido-titulo'
                section = guides.render(request, locale, self.models).split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                direct = [a for a in links if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                checklist = [a for a in links if 'operations-evidence-checklist' in a['href']]
                self.assertEqual(len(checklist), 1)
                self.assertLess(links.index(checklist[0]), links.index(direct[0]))
                target = Page((ROOT / filename).read_text())
                self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == 'pedido-titulo'], ['pedido-titulo'])

    def test_datacenter_quote_example_separates_waiting_and_a_return_visit(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        captions = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'prepare-quote')
                table = section['table']
                self.assertEqual(len(table['columns']), 2)
                self.assertEqual(len(table['rows']), 3)
                self.assertIn('PO', table['rows'][2][1])
                captions.add(table['caption'])
                lang = guides.UI[locale]['lang']
                name = f'field-quote-readiness-2026{suffix}.html'
                href = guides.ORIGIN + '/zion-app-network/' + name + '#quote-cost-evidence-example'
                block = guides.render(model, locale, self.models).split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), block)
                links = Page(block).find('a')
                self.assertEqual(links[0], {'href': href, 'hreflang': lang})
                self.assertEqual(links[1]['href'], href.split('#')[0])
                target = Page((ROOT / name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('id') for s in target.find('section')].count('quote-cost-evidence-example'), 1)
        self.assertEqual(len(captions), len(suffixes))

    def test_govtech_inspection_opens_the_local_field_documentation_example(self):
        govtech = next(g for g in self.models if g['id'] == 'govtech')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-documentation-readiness' + suffix + '.html'
                destination = 'https://ziontechgroup.com/zion-app-network/' + filename + '#report-handoff-example'
                html = guides.render(govtech, locale, self.models)
                section = html.split('id="operations"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertIn('id="report-handoff-example"', (ROOT / filename).read_text())

    def test_asset_return_links_to_the_local_destination_evidence_example(self):
        model = next(g for g in self.models if g['id'] == 'asset-return-verification')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'equipment-lifecycle-decision-guide-2026' + suffix + '.html'
                destination = '/zion-app-network/' + filename + '#equipment-destination-example'
                html = guides.render(model, locale, self.models)
                section = html.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertIn('id="equipment-destination-example"', (ROOT / filename).read_text())

    def test_project_planning_opens_the_portuguese_plans_without_english_fallback(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                expected_path = '/plans/' if locale == 'pt' else '/en/plans/'
                lang = 'pt-BR' if locale == 'pt' else 'en'
                html = guides.render(guide, locale, self.models)
                section = html.split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if a['href'].endswith('/plans/')]
                self.assertEqual([(a['href'], a['hreflang']) for a in links],
                                 [(guides.ORIGIN + expected_path, lang)])
                cards = section.split('<article class="card">')
                plan = next(card for card in cards if 'href="' + guides.ORIGIN + expected_path + '"' in card)
                self.assertEqual('class="language-note"' in plan, locale in {'es', 'fr', 'de'})

    def test_cost_example_links_to_a_local_operational_review_plan(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                prefix = '/' if locale == 'en' else f'/{locale}/'
                href = guides.ORIGIN + prefix + 'apps/operational-planning-tools.html#worked-example'
                html = guides.render(guide, locale, self.models)
                section = html.split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                self.assertEqual(len(links), 4)
                self.assertIn('roi-calculator/', links[0]['href'])
                self.assertTrue(links[1]['href'].endswith('/plans/'))
                self.assertEqual(links[2], {'href': href, 'hreflang': guides.UI[locale]['lang']})
                model = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                labels.add(model['resources'][2]['linkLabel'])
                finops = guides.ORIGIN + prefix + 'apps/finops-pilot-guide.html'
                self.assertEqual(links[3], {'href': finops, 'hreflang': guides.UI[locale]['lang']})
                resource = model['resources'][3]
                self.assertEqual(resource['language'], locale)
                self.assertIn(resource['linkLabel'], section)
                self.assertIn(guides.comparison_table(model['table']), section)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_planning_cost_example_compares_the_same_period_in_each_locale(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                table = section['table']
                self.assertEqual(len(table['rows']), 3)
                original, pilot, difference = table['rows']
                self.assertIn(str(10 * 40), original[2])
                self.assertIn(str(4 * 40 + 140), pilot[2])
                self.assertIn(str(10 * 40 - (4 * 40 + 140)), difference[2])
                captions.add(table['caption'])
                html = guides.render(guide, locale, self.models)
                costs = html.split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), costs)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_staffing_example_separates_weekly_capacity_from_peak_coverage(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'planning-tools')
                table = section['table']
                self.assertEqual(len(table['rows']), 2)
                self.assertEqual(table['rows'][0][1].count('40'), 2)
                captions.add(table['caption'])
                html = guides.render(guide, locale, self.models)
                planning = html.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), planning)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_calculator_model_cost_opens_local_pilot_stopping_example(self):
        planner = next(g for g in self.models if g['id'] == 'calculator-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'app-to-pilot-paths-2026' + suffix + '.html'
                destination = 'https://ziontechgroup.com/zion-app-network/' + filename + '#pilot-acceptance-example'
                html = guides.render(planner, locale, self.models)
                section = html.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertIn('id="pilot-acceptance-example"', (ROOT / filename).read_text())

    def test_generic_resource_links_identify_each_card(self):
        for model in self.models:
            for locale in guides.LOCALES:
                ui = guides.UI[locale]
                html = guides.render(model, locale, self.models)
                links = Page(html).find('a')
                names = [a.get('aria-label') for a in links]
                for section in model['locales'][locale]['sections']:
                    for resource in section['resources']:
                        if resource.get('linkLabel', ui['open']) == ui['open']:
                            self.assertIn(ui['open'] + ': ' + resource['name'], names)
                        if resource.get('source'):
                            self.assertIn(ui['source'] + ': ' + resource['name'], names)
                self.assertEqual(html.count(guides.esc(ui['relatedText'])), 1)

    def test_service_request_uses_distinct_localized_handoff_and_report_actions(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        labels = {
            'en': ('Open the field visit checklist', 'Open the completion report'),
            'pt': ('Abrir o checklist da visita técnica', 'Abrir o relatório de conclusão'),
            'es': ('Abrir la lista de la visita técnica', 'Abrir el informe de finalización'),
            'fr': ('Ouvrir la liste de la visite technique', 'Ouvrir le compte rendu de réalisation'),
            'de': ('Checkliste für den Vor-Ort-Einsatz öffnen', 'Abschlussbericht öffnen'),
        }
        for locale, names in labels.items():
            with self.subTest(locale=locale):
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'review-handoff')
                html = guides.render(model, locale, self.models)
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                lang = guides.UI[locale]['lang']
                for resource, (stem, fragment), label in zip(
                    section['resources'][:2],
                    [('field-visit-handoff-2026', 'checklist-title'), ('field-service-completion-pack-2026', 'report')],
                    names,
                ):
                    filename = stem + suffix + '.html'
                    href = guides.ORIGIN + '/zion-app-network/' + filename + '#' + fragment
                    self.assertEqual(resource['href'], href)
                    tag = f'<a href="{href}" hreflang="{lang}">{guides.esc(label)}</a>'
                    self.assertEqual(html.count(tag), 1)
                    target = Page((ROOT / filename).read_text())
                    self.assertEqual(target.find('html')[0]['lang'], lang)
                    ids = [attrs.get('id') for _, attrs in target.tags]
                    self.assertEqual(ids.count(fragment), 1)

    def test_catalog_opens_the_local_free_discovery_questionnaire(self):
        guide = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                expected = '/discovery/' if locale == 'pt' else f'/{locale}/discovery/'
                rendered = guides.render(guide, locale, self.models)
                questionnaire = guides.ORIGIN + expected + '#dq'
                all_discovery = [a['href'] for a in Page(rendered).find('a')
                                 if urlsplit(a['href']).path.endswith('/discovery/')]
                self.assertEqual(all_discovery, [expected, questionnaire, expected, expected])
                start = rendered.split(f'id="start-here-{locale}"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(start).find('a')
                           if urlsplit(a['href']).path.endswith('/discovery/')]
                self.assertEqual(actions, [{'href': questionnaire, 'hreflang': guides.UI[locale]['lang']}])

    def test_catalog_starting_point_links_to_localized_pilot_planning(self):
        guide = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = 'https://ziontechgroup.com/zion-app-network/app-to-pilot-paths-2026' + suffix + '.html'
                section = guide['locales'][locale]['sections'][0]
                self.assertEqual(section['id'], 'start-here-' + locale)
                links = [item['href'] for item in section['resources']]
                self.assertEqual(links.count(href), 1)
                self.assertIn('app-selection-evidence-scorecard-2026', links[links.index(href) - 1])
                self.assertEqual(section['resources'][links.index(href)]['language'], locale)

    def test_catalog_field_workflow_opens_the_local_service_milestone_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                self.assertEqual(len(links), 10)
                self.assertIn('operations-evidence-checklist', links[2]['href'])
                self.assertEqual(links[3], {'href': guides.route(field, locale) + '#service-workflow',
                                            'hreflang': guides.UI[locale]['lang']})
                self.assertIn('field-documentation-readiness', links[4]['href'])
                workflow = guides.render(field, locale, self.models).split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                self.assertIn('SW-07', workflow)
                field_catalog_target = guides.route(catalog, locale) + f'#field-ticket-{locale}'
                return_links = [a for a in Page(workflow).find('a')
                                if a.get('href') == field_catalog_target]
                self.assertEqual(return_links, [{'href': field_catalog_target,
                                                  'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual(Page(workflow).find('a')[-1], return_links[0])

    def test_catalog_field_workflow_opens_the_locale_checklist_and_report(self):
        guide = next(g for g in self.models if g['id'] == 'catalog-navigation')
        labels = {
            'en': ('Open the field visit checklist', 'Open the completion report'),
            'pt': ('Abrir o checklist da visita técnica', 'Abrir o relatório de conclusão'),
            'es': ('Abrir la lista de la visita técnica', 'Abrir el informe de finalización'),
            'fr': ('Ouvrir la liste de la visite technique', 'Ouvrir le compte rendu de réalisation'),
            'de': ('Checkliste für den Vor-Ort-Einsatz öffnen', 'Abschlussbericht öffnen'),
        }
        for locale, names in labels.items():
            with self.subTest(locale=locale):
                step_id = f'field-ticket-{locale}'
                step = next(s for s in guide['locales'][locale]['sections'] if s['id'] == step_id)
                rendered = guides.render(guide, locale, self.models)
                entry = rendered.index(f'id="{step_id}"')
                section_html = rendered[entry:rendered.index('</section>', entry)]
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                lang = guides.UI[locale]['lang']
                workflow = [('field-visit-handoff-2026', 'checklist-title'), ('field-service-completion-pack-2026', 'report')]
                positions = []
                for (stem, fragment), label in zip(workflow, names):
                    filename = stem + suffix + '.html'
                    href = guides.ORIGIN + '/zion-app-network/' + filename + '#' + fragment
                    matching = [i for i, resource in enumerate(step['resources']) if resource['href'] == href]
                    self.assertEqual(len(matching), 1)
                    positions.append(matching[0])
                    if len(positions) == 2:
                        self.assertLess(*positions)
                    tag = f'<a href="{href}" hreflang="{lang}">{guides.esc(label)}</a>'
                    self.assertEqual(section_html.count(tag), 1)
                    target = Page((ROOT / filename).read_text())
                    self.assertEqual(target.find('html')[0]['lang'], lang)
                    self.assertEqual(sum(attrs.get('id') == fragment for _, attrs in target.tags), 1)

    def test_rental_kit_reconciles_the_same_four_items_in_each_language(self):
        guide = next(g for g in self.models if g['id'] == 'asset-return-verification')
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'rental-kit')
            rows = section['table']['rows']
            self.assertEqual([row[1:3] for row in rows], [[1, 1], [1, 1], [1, 0], [0, 0]])
            self.assertEqual([row[0].split()[-1] for row in rows[:3]], ['M-07', 'T-02', 'C-03'])
            self.assertEqual(section['resources'][0]['href'], guides.route(form, locale) + '#return-intake')
            html = guides.render(guide, locale, self.models)
            section_html = html.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
            page = Page(section_html)
            self.assertEqual(len(page.find('caption')), 1)
            self.assertCountEqual([th['scope'] for th in page.find('th')], ['col']*4 + ['row']*4)
            self.assertIn(guides.comparison_table(section['table']), section_html)
            self.assertIn('#rental-kit', [a['href'] for a in Page(html).find('a')])

    def test_form_builder_and_asset_return_have_localized_round_trip(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        asset_return = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                form_page = Page(guides.render(form, locale, self.models))
                asset_html = guides.render(asset_return, locale, self.models)
                asset_page = Page(asset_html)
                kit = asset_html.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
                form_destination = guides.route(form, locale) + '#return-intake'
                direct = [link for link in Page(kit).find('a') if link['href'] == form_destination]
                self.assertEqual([link['hreflang'] for link in direct], [guides.UI[locale]['lang']])
                self.assertIn('id="return-intake"', guides.render(form, locale, self.models))
                self.assertEqual(
                    [a['href'] for a in form_page.find('a') if 'asset-return-verification-guide' in a['href']],
                    [guides.route(asset_return, locale) + '#rental-kit', guides.route(asset_return, locale)],
                )
                self.assertEqual(
                    [a['href'] for a in asset_page.find('a') if 'form-builder-planning-guide' in a['href']],
                    [guides.route(form, locale) + '#return-intake'],
                )

    def test_field_and_reliability_guides_link_to_each_other_in_the_same_locale(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        reliability = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, destination in ((field, reliability), (reliability, field)):
                    page = Page(guides.render(source, locale, self.models))
                    expected = guides.route(destination, locale)
                    siblings = {guides.route(destination, other) for other in guides.LOCALES}
                    self.assertEqual(
                        [a['href'] for a in page.find('a') if a['href'] in siblings],
                        [expected],
                    )

    def test_service_request_and_asset_return_guides_link_in_the_same_locale(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        returns = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, destination in ((request, returns), (returns, request)):
                    page = Page(guides.render(source, locale, self.models))
                    sibling_routes = {guides.route(destination, other) for other in guides.LOCALES}
                    self.assertEqual(
                        [a['href'] for a in page.find('a') if a['href'] in sibling_routes],
                        [guides.route(destination, locale)],
                    )

    def test_infrastructure_and_sre_guides_link_in_the_same_locale(self):
        infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
        reliability = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, destination in ((infrastructure, reliability), (reliability, infrastructure)):
                    page = Page(guides.render(source, locale, self.models))
                    sibling_routes = {guides.route(destination, other) for other in guides.LOCALES}
                    self.assertEqual(
                        [a['href'] for a in page.find('a') if a['href'] in sibling_routes],
                        [guides.route(destination, locale)],
                    )

    def test_showcase_contact_cards_open_discovery_in_the_same_language(self):
        for model in self.models:
            if model['id'] not in {'q4-showcase', 'real-estate'}:
                continue
            for locale in guides.LOCALES:
                with self.subTest(guide=model['id'], locale=locale):
                    html = guides.render(model, locale, self.models)
                    routes = [
                        urlsplit(a['href']).path for a in Page(html).find('a')
                        if urlsplit(a['href']).path.endswith('/discovery/')
                    ]
                    self.assertEqual(routes, [f'/{locale}/discovery/'] * 4)
                    self.assertEqual(
                        [a['href'] for a in Page(html).find('a') if a['href'].startswith('mailto:')],
                        ['mailto:commercial@ziontechgroup.com'],
                    )

    def test_energy_pilot_and_people_energy_guides_link_in_the_same_locale(self):
        pilot = next(g for g in self.models if g['id'] == 'green-education')
        planning = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, target in ((pilot, planning), (planning, pilot)):
                    siblings = {guides.route(target, lang) for lang in guides.LOCALES}
                    hrefs = Page(guides.render(source, locale, self.models)).find('a')
                    self.assertEqual(
                        [a['href'] for a in hrefs if a['href'] in siblings],
                        [guides.route(target, locale)],
                    )

    def test_legal_review_and_form_planning_link_in_the_same_locale(self):
        legal = next(g for g in self.models if g['id'] == 'legal-ops')
        forms = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, target in ((legal, forms), (forms, legal)):
                    siblings = {guides.route(target, lang) for lang in guides.LOCALES}
                    links = Page(guides.render(source, locale, self.models)).find('a')
                    self.assertEqual(
                        [a['href'] for a in links if a['href'] in siblings],
                        [guides.route(target, locale)],
                    )

    def test_planning_guide_links_to_manual_cost_calculator_in_each_locale(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                prefix = '' if locale == 'en' else '/' + locale
                href = 'https://ziontechgroup.com' + prefix + '/roi-calc/'
                resources = guide['locales'][locale]['sections'][0]['resources']
                self.assertEqual(guide['locales'][locale]['sections'][0]['id'], 'planning-tools')
                self.assertEqual([r['href'] for r in resources].count(href), 1)
                self.assertEqual(resources[1]['href'], href)
                self.assertEqual(resources[1]['language'], locale)

    def test_q4_governance_starts_with_the_localized_self_assessment(self):
        guide = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                target = 'https://ziontechgroup.com' + ('' if locale == 'en' else '/' + locale) + '/ai-governance-checklist/'
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'governance')
                self.assertEqual([r['href'] for r in section['resources']].count(target), 1)
                self.assertEqual(section['resources'][0]['href'], target)
                self.assertEqual(section['resources'][0]['language'], locale)

    def test_govtech_and_people_planning_link_back_in_the_same_locale(self):
        govtech = next(g for g in self.models if g['id'] == 'govtech')
        people = next(g for g in self.models if g['id'] == 'people-energy')
        self.assertFalse(govtech.get('legacyLinks'))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, target in ((govtech, people), (people, govtech)):
                    html = guides.render(source, locale, self.models)
                    related = html.split('<nav class="related"', 1)[1].split('</nav>', 1)[0]
                    target_href = guides.route(target, locale)
                    self.assertEqual([a['href'] for a in Page(related).find('a')].count(target_href), 1)

    def test_govtech_services_link_to_localized_intake_planning(self):
        guide = next(g for g in self.models if g['id'] == 'govtech')
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = '/zion-app-network/form-builder-planning-guide' + suffix + '.html#starting-point'
                services = guide['locales'][locale]['sections'][0]
                self.assertEqual(services['id'], 'services')
                self.assertEqual([a['href'] for a in services['resources']].count(href), 1)
                self.assertEqual(services['resources'][1]['href'], href)
                self.assertEqual(services['resources'][1]['language'], locale)
                self.assertEqual(form['locales'][locale]['sections'][0]['id'], 'starting-point')

    def test_q4_energy_links_to_matching_locale_meter_readings(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        meter = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(q4, locale, self.models)
                section = html.split('id="energy"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                href = guides.ORIGIN + guides.route(meter, locale) + '#energy-water'
                self.assertEqual(len(links), 7)
                self.assertEqual(links[-2]['href'], 'https://ziontechgroup.com/energy-audit-copilot/')
                self.assertEqual(links[-1], {'href': href, 'hreflang': guides.UI[locale]['lang']})
                dest = guides.render(meter, locale, self.models)
                example = dest.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                self.assertIn('420 kWh', example)
                self.assertIn('330 kWh', example)

    def test_green_energy_reports_missing_readings_without_claiming_savings(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                energy = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'energy')
                table = energy['table']
                captions.add(table['caption'])
                self.assertEqual(len(table['rows']), 3)
                self.assertIn('120, 118', table['rows'][0][1])
                for number in ('116', '117', '0 kWh'):
                    self.assertIn(number, table['rows'][1][1])
                self.assertRegex(table['rows'][2][1], r'\b2\D+3\b')
                html = guides.render(guide, locale, self.models)
                section = html.split('id="energy"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                parser = Page(section)
                self.assertEqual(parser.find('th'), [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 3)
                self.assertEqual([a['href'] for a in parser.find('a')],
                                 [resource['href'] for resource in energy['resources']])
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_green_education_pilot_reports_rubric_and_review_coverage_separately(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                education = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'education')
                table = education['table']
                captions.add(table['caption'])
                self.assertEqual(len(table['rows']), 4)
                self.assertTrue(table['rows'][2][1].startswith('4'))
                final_row = table['rows'][-1][1]
                for number in ('12/16', '16/20', '75', '80'):
                    self.assertIn(number, final_row)
                html = guides.render(guide, locale, self.models)
                section = html.split('id="education"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                self.assertEqual(Page(section).find('th'),
                                 [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 4)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_green_education_exposes_the_localized_pilot_stop_example(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = '/zion-app-network/app-to-pilot-paths-2026' + suffix + '.html#pilot-acceptance-example'
                sections = guide['locales'][locale]['sections']
                self.assertEqual([section['id'] for section in sections], ['energy', 'education', 'pilot-decision'])
                self.assertEqual([r['href'] for r in sections[-1]['resources']], [href])
                self.assertEqual(sections[-1]['resources'][0]['language'], locale)

    def test_field_decisions_prefers_portuguese_plans_when_available(self):
        module = importlib.util.spec_from_file_location('visit', ROOT / 'scripts/render_field_visit.py')
        visit = importlib.util.module_from_spec(module)
        module.loader.exec_module(visit)
        labels = {'en': 'Plans', 'pt': 'Planos', 'es': 'Planes en inglés',
                  'fr': 'Offres en anglais', 'de': 'Angebote auf Englisch'}
        for locale, label in labels.items():
            with self.subTest(locale=locale):
                href, lang = ('/plans/', 'pt-BR') if locale == 'pt' else ('/en/plans/', 'en')
                source = ROOT / visit.route(locale).removeprefix('/zion-app-network/')
                for html in (source.read_text(encoding='utf-8'), visit.render(locale)):
                    footer = html.split('<footer>', 1)[1].split('</footer>', 1)[0]
                    self.assertEqual([a for a in Page(footer).find('a') if a['href'].endswith('/plans/')],
                                     [{'href': href, 'hreflang': lang}])
                    self.assertIn(f'>{label}</a>', footer)

    def test_field_decisions_and_all_six_apps_preserve_language(self):
        module = importlib.util.spec_from_file_location('visit', ROOT / 'scripts/render_field_visit.py')
        visit = importlib.util.module_from_spec(module)
        module.loader.exec_module(visit)
        visit.build(check=True)
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            collection = visit.route(locale)
            landing = ROOT / ('index.html' if locale == 'en' else f'home-{locale}.html')
            self.assertIn(collection, [a['href'] for a in Page(landing.read_text()).find('a')])
            guide = Page(guides.render(field, locale, self.models))
            hub = Page(visit.render(locale))
            self.assertEqual(hub.find('html')[0]['lang'], guides.UI[locale]['lang'])
            self.assertIn(collection, [a['href'] for a in guide.find('a')])
            routes = {visit.route(locale, app) for app in visit.ORDER}
            self.assertEqual(len(routes), 6)
            self.assertTrue(routes <= {a['href'] for a in hub.find('a')})
            for app in visit.ORDER:
                path = visit.route(locale, app)
                entries = [a for a in guide.find('a') if a['href'] == guides.ORIGIN + path]
                self.assertEqual([a['hreflang'] for a in entries], [guides.UI[locale]['lang']])
                self.assertTrue(entries[0]['aria-label'].startswith(guides.UI[locale]['open']))
                page = Page(visit.render(locale, app))
                self.assertEqual(len(page.find('input')), 3)
                hrefs = {a['href'] for a in page.find('a')}
                self.assertTrue((routes - {path}) | {collection} <= hrefs)
                self.assertEqual({a['href'] for a in page.find('a') if 'lang' in a},
                                 {visit.route(lang, app) for lang in guides.LOCALES})

    def test_original_app_destinations_survive_in_every_language(self):
        for model in self.models:
            if model['id'] not in self.original:
                continue
            for locale in guides.LOCALES:
                hrefs={a['href'] for a in Page(guides.render(model,locale,self.models)).find('a')}
                expected = set(self.original[model['id']])
                if locale != 'en' and model['id'] in ('infrastructure', 'calculator-planning'):
                    for slug in ('ai-capacity-planner', 'ai-infrastructure-monitor'):
                        route = guides.ORIGIN + '/' + slug + '/'
                        if route in expected:
                            expected.remove(route)
                            expected.add(route + locale + '/')
                if model['id'] == 'field-service':
                    q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
                    # Keep the same six field applications in their published language.
                    if locale != 'en':
                        for slug in ('field-service-dispatch-ai', 'fe-ticket-triage', 'technician-scheduler-ai',
                                     'field-workforce-analytics', 'onsite-support-copilot', 'service-sla-tracker'):
                            path = guides.ORIGIN + '/' + slug + '/'
                            expected.remove(path)
                            expected.add(path + locale + '/')
                    # The Q4 resource survives as the exact equivalent in the visitor's language.
                    expected.remove('https://ziontechgroup.com' + guides.route(q4, 'en'))
                    expected.add('https://ziontechgroup.com' + guides.route(q4, locale))
                    # The homepage resource also survives in its canonical locale.
                    expected.remove(guides.ORIGIN)
                    expected.add(guides.ORIGIN + '/' + locale + '/')
                    # The former directory resource opens the actual localized planning section.
                    expected.remove(guides.ORIGIN + '/zion-app-network/')
                    expected.add('/zion-app-network/directory-' + locale + '.html#service-planning-title')
                self.assertTrue(expected <= hrefs, (model['id'], locale))

    def test_published_files_have_reciprocal_metadata_and_accessible_structure(self):
        for model in self.models:
            for locale in guides.LOCALES:
                text=(ROOT/guides.local_path(model,locale)).read_text()
                self.assertEqual(text,guides.render(model,locale,self.models),'Generated file differs from its model')
                p=Page(text)
                self.assertEqual(p.find('html')[0]['lang'],guides.UI[locale]['lang'])
                self.assertEqual(len(p.find('h1')),1)
                self.assertEqual(len(p.find('main')),1)
                self.assertEqual(p.find('main')[0]['id'],'main')
                ids=[a['id'] for _,a in p.tags if 'id' in a]
                self.assertEqual(len(ids),len(set(ids)))
                self.assertEqual([a['href'] for a in p.find('link') if a.get('rel')=='canonical'],[guides.ORIGIN+guides.route(model,locale)])
                alt={a['hreflang']:a['href'] for a in p.find('link') if a.get('rel')=='alternate'}
                self.assertEqual(len(alt),6)
                for target in guides.LOCALES:
                    self.assertEqual(alt[guides.UI[target]['lang']],guides.ORIGIN+guides.route(model,target))
                    self.assertTrue((ROOT/guides.local_path(model,target)).is_file())
                for anchor in p.find('a'):
                    if anchor['href'].startswith('#'):
                        self.assertIn(anchor['href'][1:],ids)
                self.assertFalse(p.find('form') or p.find('iframe'))
                scripts = [s for s in p.find('script') if s.get('type') != 'application/ld+json']
                if model['id'] == 'industry-planning':
                    self.assertEqual(scripts, [{'defer': None, 'src': '/zion-app-network/assets/preserve-planning-paths.js'}])
                elif model['id'] == 'asset-return-verification':
                    self.assertEqual(scripts, [{'defer': None, 'src': '/zion-app-network/assets/preserve-return-guide.js'}])
                else:
                    self.assertEqual(scripts, [])
                return_nav = [nav for nav in p.find('nav') if 'data-preserve-return-guide' in nav]
                if model['id'] == 'asset-return-verification':
                    self.assertEqual(len(return_nav), 1)
                    self.assertEqual(return_nav[0].get('class'), 'wrap languages')
                    self.assertTrue({'rental-kit', 'verify-return'} <= set(ids))
                else:
                    self.assertEqual(return_nav, [])

    def test_calculator_guide_explains_the_capacity_demo_growth_rates(self):
        model = next(guide for guide in self.models if guide['id'] == 'calculator-planning')
        expected_terms = {
            'en': ('25% annual VM growth', 'storage at 30%', 'bandwidth at 20%', '98 VMs, 44 TB and 17 Gbit/s'),
            'pt': ('25% de crescimento anual das máquinas virtuais', '30% ao armazenamento', '20% à banda', '98 máquinas, 44 TB e 17 Gbit/s'),
            'es': ('25 % de crecimiento anual para las máquinas virtuales', '30 % al almacenamiento', '20 % al ancho de banda', '98 máquinas, 44 TB y 17 Gbit/s'),
            'fr': ('25 % de croissance annuelle pour les machines virtuelles', '30 % au stockage', '20 % à la bande passante', '98 machines, 44 To et 17 Gbit/s'),
            'de': ('25 % jährliches Wachstum für virtuelle Maschinen', '30 % für Speicher', '20 % für Bandbreite', '98 Maschinen, 44 TB und 17 Gbit/s'),
        }
        for locale, terms in expected_terms.items():
            with self.subTest(locale=locale):
                href = guides.ORIGIN + '/ai-capacity-planner/' + (f'{locale}/' if locale != 'en' else '')
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for page in (rendered, published):
                    planning = page.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                    cards = [card for card in planning.split('</article>') if f'href="{href}"' in card]
                    self.assertEqual(len(cards), 1)
                    for term in terms:
                        self.assertIn(term, cards[0])

    def test_form_planning_rehearsal_includes_the_duplicate_acceptance_case(self):
        model = next(guide for guide in self.models if guide['id'] == 'form-builder-planning')
        one_task = {
            'en': 'only one task',
            'pt': 'só deve haver uma tarefa',
            'es': 'una sola tarea',
            'fr': 'sans qu’une seconde tâche soit créée',
            'de': 'nur eine Aufgabe',
        }
        for locale, proof in one_task.items():
            with self.subTest(locale=locale):
                local = model['locales'][locale]
                acceptance = next(s for s in local['sections'] if s['id'] == 'starting-point')['table']
                identifiers = [row[0].split(' · ')[0] for row in acceptance['rows']]
                self.assertEqual(identifiers, ['R-01', 'R-02', 'R-01'])
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                    steps, example = practice.split('<div class="example">', 1)
                    self.assertEqual(re.findall(r'R-0[12]', steps), identifiers)
                    self.assertIn(proof, example)
                    self.assertIn('R-02', example)
                    self.assertGreaterEqual(example.count('R-01'), 2)

    def test_storage_maintenance_closing_cta_opens_the_local_questionnaire(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        overviews = {'en': '/en/discovery/', 'pt': '/discovery/', 'es': '/es/discovery/',
                     'fr': '/fr/discovery/', 'de': '/de/discovery/'}
        self.assertEqual([g['id'] for g in self.models if g.get('directDiscoveryCta')],
                         ['storage-maintenance'])
        for locale, overview in overviews.items():
            with self.subTest(locale=locale):
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    closing = html.split('<section class="section discovery"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a['href'] for a in Page(closing).find('a') if a.get('class') == 'button'],
                                     [overview + '#dq'])
                    for shell in ('header', 'footer'):
                        outer = html.split(f'<{shell}>', 1)[1].split(f'</{shell}>', 1)[0]
                        self.assertEqual([a['href'] for a in Page(outer).find('a') if '/discovery/' in a['href']],
                                         [overview])
                    brief = html.split('id="maintenance-brief"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a['href'] for a in Page(brief).find('a') if '/discovery/' in a['href']],
                                     [guides.ORIGIN + overview + '#dq'])

    def test_shared_navigation_and_crosslinks_keep_the_selected_language(self):
        for model in self.models:
            for locale in guides.LOCALES:
                p=Page(guides.render(model,locale,self.models))
                hrefs={a['href'] for a in p.find('a')}
                prefix='/' if locale=='en' else '/'+locale+'/'
                expected_catalog = prefix + ('apps-network/' if model['id'] in {'catalog-navigation', 'asset-return-verification', 'form-builder-planning', 'service-request', 'field-service', 'calculator-planning', 'reliability-sre', 'govtech', 'infrastructure', 'q4-showcase', 'real-estate', 'green-education', 'legal-ops', 'people-energy', 'industry-planning', 'mining-planning', 'storage-maintenance'} else 'apps/')
                self.assertEqual(sum(a['href'] == expected_catalog for a in p.find('a')), 3)
                if model['id'] in {'catalog-navigation', 'asset-return-verification', 'form-builder-planning', 'service-request', 'field-service', 'calculator-planning', 'reliability-sre', 'govtech', 'infrastructure', 'q4-showcase', 'real-estate', 'green-education', 'legal-ops', 'people-energy', 'industry-planning', 'mining-planning', 'storage-maintenance'}:
                    self.assertNotIn(prefix + 'apps/', hrefs)
                self.assertEqual([a['href'] for a in p.find('a') if a.get('class') == 'brand'], [f'/{locale}/'])
                english_discovery = locale == 'en' and model['id'] in {'service-request', 'catalog-navigation', 'asset-return-verification'}
                discovery_path = model['locales'][locale].get('discoveryPath', f'/{locale}/discovery/')
                if english_discovery:
                    self.assertEqual(discovery_path, '/en/discovery/')
                self.assertIn(discovery_path,hrefs)
                anchors = p.find('a')
                contextual = []
                if model['id'] == 'form-builder-planning':
                    start = guides.render(model, locale, self.models).split('id="starting-point"', 1)[1].split('</section>', 1)[0]
                    contextual = [a for a in Page(start).find('a') if a['href'] == discovery_path]
                    self.assertEqual(len(contextual), 1)
                shared_overview_links = 2 if model['id'] == 'storage-maintenance' else 3
                self.assertEqual(sum(a['href'] == discovery_path for a in anchors) - len(contextual), shared_overview_links)
                if locale == 'en':
                    self.assertNotIn('/discovery/',hrefs)
                if english_discovery:
                    # The datacenter intake targets the questionnaire, not the landing page.
                    exact_discovery = guides.ORIGIN + discovery_path
                    if model['id'] in {'service-request', 'catalog-navigation'}:
                        self.assertNotIn(exact_discovery, hrefs)
                        exact_discovery += '#dq'
                    absolute_links = [a.get('hreflang') for a in anchors if a['href'] == exact_discovery]
                    expected = [] if model['id'] == 'asset-return-verification' else ['en']
                    self.assertEqual(absolute_links, expected)
                    self.assertTrue({'/discovery/',guides.ORIGIN+'/discovery/'}.isdisjoint(hrefs))
                self.assertIn('/zion-app-network/directory-'+locale+'.html',hrefs)
                for sibling in self.models:
                    if sibling['id']!=model['id'] and (sibling.get('showInRelatedGuides', True) or sibling['id'] in model.get('relatedGuideIds', [])):
                        self.assertIn(guides.route(sibling,locale),hrefs)

    def test_meter_baseline_opens_the_local_missing_reading_example(self):
        people = next(g for g in self.models if g['id'] == 'people-energy')
        energy = next(g for g in self.models if g['id'] == 'green-education')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                html = guides.render(people, locale, self.models)
                source = html.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                target_href = guides.route(energy, locale) + '#energy'
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == target_href],
                                 [{'href': target_href, 'hreflang': lang}])
                self.assertEqual(len(Page(source).find('article')), 6)
                self.assertEqual(len(Page(source).find('table')), 1)
                dest = guides.render(energy, locale, self.models)
                self.assertEqual(Page(dest).find('html')[0]['lang'], lang)
                target = dest.split('id="energy"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(len(Page(target).find('table')), 1)
                back = guides.ORIGIN + guides.route(people, locale) + '#energy-water'
                self.assertEqual([a['href'] for a in Page(target).find('a')].count(back), 1)

    def test_preserved_portuguese_paths_and_new_family_discovery(self):
        ids={'reliability-sre','people-energy','q4-showcase','real-estate'}
        hub=next(g for g in self.models if g['id']=='catalog-navigation')
        for locale in guides.LOCALES:
            hub_links={a['href'] for a in Page(guides.render(hub,locale,self.models)).find('a')}
            for model in self.models:
                if model['id'] not in ids:
                    continue
                self.assertIn(guides.ORIGIN+guides.route(model,locale),hub_links)
                self.assertFalse(model['showInRelatedGuides'])
                self.assertTrue(ids<=set(model['relatedGuideIds']))
                if model['id'] in {'q4-showcase','real-estate'}:
                    self.assertTrue(guides.route(model,'pt').endswith('-pt.html'))

    def test_unknown_language_and_contact_links_have_no_false_hreflang(self):
        for model in self.models:
            for locale in guides.LOCALES:
                text=guides.render(model,locale,self.models)
                anchors=Page(text).find('a')
                for section in model['locales'][locale]['sections']:
                    for resource in section['resources']:
                        if resource.get('language')!='und' and not resource['href'].startswith('mailto:'):
                            continue
                        matches=[a for a in anchors if a['href']==resource['href']]
                        self.assertTrue(matches)
                        self.assertTrue(all('hreflang' not in a for a in matches))
                        if resource.get('language')=='und' and not resource['href'].startswith('mailto:'):
                            self.assertIn(guides.UI[locale]['unverifiedLanguage'],text)
                for card in text.split('<article class="card">')[1:]:
                    card=card.split('</article>',1)[0]
                    if 'mailto:' in card:
                        self.assertNotIn('language-note',card)

    def test_every_internal_network_destination_exists(self):
        for model in self.models:
            for locale in guides.LOCALES:
                for anchor in Page(guides.render(model,locale,self.models)).find('a'):
                    url=urlsplit(anchor['href'])
                    if url.netloc not in ('','ziontechgroup.com') or not url.path.startswith('/zion-app-network/'):
                        continue
                    path=ROOT/url.path.removeprefix('/zion-app-network/')
                    if url.path.endswith('/'):
                        path=path/'index.html'
                    if not path.is_file() and path.suffix=='.html':
                        path=path.with_suffix('.md')
                    self.assertTrue(path.is_file(),(model['id'],locale,anchor['href']))

    def test_text_is_escaped_and_unsafe_urls_are_rejected(self):
        original=self.models[0]
        model=copy.deepcopy(original)
        model['locales']['en']['intro']='<img src=x onerror=alert(1)> & "test"'
        text=guides.render(model,'en',self.models)
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;',text)
        self.assertNotIn('<img src=x',text)
        self.assertEqual(guides.valid_href('mailto:commercial@ziontechgroup.com'),'mailto:commercial@ziontechgroup.com')
        for url in ('javascript:alert(1)','//example.com/','https://example.com/unverified','mailto:unapproved@example.com'):
            with self.assertRaises(ValueError):
                guides.valid_href(url)

    def test_discovery_copy_does_not_reintroduce_price_or_delivery_guarantees(self):
        for model in self.models:
            for locale in guides.LOCALES:
                text=guides.render(model,locale,self.models).lower()
                for claim in ('$99','710+','830+','850+','890+','160+','instant dual','same-day follow-up'):
                    self.assertNotIn(claim,text)

    def test_handoff_sample_connects_to_local_destination_evidence(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                target_name = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                href = target_name + '#equipment-destination-example'
                sample = source.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1].split('</aside>', 1)[0]
                self.assertEqual(source.count(f'href="{href}"'), 1)
                request = f'field-documentation-readiness{suffix}.html#pedido-titulo'
                self.assertEqual(Page(sample).find('a'), [
                    {'href': request, 'hreflang': lang}, {'href': href, 'hreflang': lang},
                ])
                target = Page((ROOT / target_name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual(sum(section.get('id') == 'equipment-destination-example'
                                     for section in target.find('section')), 1)


    def test_part_delivery_handoff_opens_local_written_evidence_request(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text(encoding='utf-8')
                sample = source.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1]
                sample = sample.split('</aside>', 1)[0]
                filename = f'field-documentation-readiness{suffix}.html'
                href = filename + '#pedido-titulo'
                self.assertEqual([a for a in Page(sample).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags if attrs.get('id') == 'pedido-titulo'], ['h2'])

    def test_destination_evidence_returns_to_the_local_visit_handoff_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source_name = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                source = (ROOT / source_name).read_text()
                handoff_name = f'field-visit-handoff-2026{suffix}.html'
                href = handoff_name + '#sample-handoff'
                self.assertEqual(source.count(f'href="{href}"'), 1)
                section = source.split('id="equipment-destination-example"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(section).find('a'), [
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                ])
                handoff = (ROOT / handoff_name).read_text()
                self.assertEqual(Page(handoff).find('html')[0]['lang'], lang)
                heading = [attrs for attrs in Page(handoff).find('h2') if attrs.get('id') == 'sample-handoff']
                self.assertEqual(heading, [{'id': 'sample-handoff', 'tabindex': '-1'}])
                sample = handoff.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1].split('</aside>', 1)[0]
                self.assertIn({'href': source_name + '#equipment-destination-example', 'hreflang': lang},
                              Page(sample).find('a'))


    def test_operations_hub_maintenance_card_opens_local_controlled_change(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                hub = (ROOT / f'app-network-operations-reliability-2026{suffix}.html').read_text()
                sre = f'app-network-batch57-sept27{suffix}.html'
                href = sre + '#controlled-change'
                self.assertEqual(hub.count(f'href="{href}"'), 1)
                card = hub.split('<div class="grid">', 1)[1].split('</article>', 3)[2]
                links = Page(card).find('a')
                self.assertEqual([a for a in links if a['href'].endswith('#controlled-change')],
                                 [{'href': href, 'hreflang': lang}])
                self.assertIn({'href': f'app-network-batch77-oct04{suffix}.html#reliability', 'hreflang': lang}, links)
                target = Page((ROOT / sre).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual(sum(s.get('id') == 'controlled-change' for s in target.find('section')), 1)


    def test_data_analytics_showcase_navigation_labels_match_locale(self):
        expected = {
            'en': ('❓ Natural-Language Q&A Agent', '📤 Push Insights & Alerts',
                   'Live app →', 'Repo', 'Part of the Zion AI App Network'),
            'pt': ('❓ Perguntas em linguagem natural', '📤 Insights e alertas automáticos',
                   'Abrir aplicativo →', 'Repositório', 'Parte da rede de aplicativos de IA da Zion'),
            'es': ('❓ Preguntas en lenguaje natural', '📤 Análisis y alertas automáticos',
                   'Abrir aplicación →', 'Repositorio', 'Parte de la red de aplicaciones de IA de Zion'),
            'fr': ('❓ Questions en langage naturel', '📤 Analyses et alertes automatiques',
                   'Ouvrir l’application →', 'Dépôt GitHub', 'Fait partie du réseau d’applications d’IA de Zion'),
            'de': ('❓ Fragen in natürlicher Sprache', '📤 Automatische Analysen und Warnmeldungen',
                   'App öffnen →', 'Repository', 'Teil des KI-App-Netzwerks von Zion'),
        }
        app = 'https://ziontechgroup.com/ai-data-analytics/'
        repo = 'https://github.com/Zion-support/zion-ai-data-analytics'
        for locale, (first, second, app_label, repo_label, footer) in expected.items():
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-' + locale
                source = (ROOT / f'app-network-ai-data-analytics-2026{suffix}.html').read_text()
                self.assertEqual(Page(source).find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(source.count(f'<h2>{first}</h2>'), 1)
                self.assertEqual(source.count(f'<h2>{second}</h2>'), 1)
                self.assertEqual(source.count(f'<a href="{app}">{app_label}</a>'), 6)
                self.assertEqual(source.count(f'<a href="{repo}">{repo_label}</a>'), 6)
                self.assertIn(f' · {footer}</footer>', source)


    def test_scorecard_stop_rule_opens_the_localized_pilot_acceptance_example(self):
        suffixes = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        base = "https://ziontechgroup.com/zion-app-network/"
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                scorecard = (ROOT / f"app-selection-evidence-scorecard-2026{suffix}.html").read_text(encoding="utf-8")
                guide_name = f"app-to-pilot-paths-2026{suffix}.html"
                target = Page((ROOT / guide_name).read_text(encoding="utf-8"))
                href = f"{base}{guide_name}#pilot-acceptance-example"
                fragment = scorecard.split('<label for="criterion-4">', 1)[1].split("</div>", 1)[0]
                self.assertIn('id="criterion-4-example"', fragment)
                self.assertEqual(Page(fragment).find("a"), [{"href": href, "hreflang": lang}])
                self.assertEqual(Page(scorecard).find("html")[0]["lang"], lang)
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual(sum(s.get("id") == "pilot-acceptance-example" for s in target.find("section")), 1)
                example = (ROOT / guide_name).read_text(encoding="utf-8").split('id="pilot-acceptance-example"', 1)[1].split("</section>", 1)[0]
                reverse = f"/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html#criterion-4"
                self.assertEqual([a for a in Page(example).find("a") if a["href"].endswith("#criterion-4")],
                                 [{"href": reverse, "hreflang": lang}])
                self.assertEqual(sum(s.get("id") == "criterion-4" for s in Page(scorecard).find("select")), 1)


if __name__=='__main__':
    unittest.main()
)
                target = Page((ROOT / f'catalog-navigation{suffix}.html').read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(sum(s.get('id') == f'translated-collections-{locale}' for s in target.find('section')), 1)

    def test_consolidated_showcase_homepage_links_keep_the_language(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'app-network-consolidated-2026-10-23' + suffix + '.html'
                html = (ROOT / filename).read_text()
                parsed = Page(html)
                self.assertEqual(parsed.find('html')[0]['lang'], guides.UI[locale]['lang'])
                homes = {guides.ORIGIN + '/' + lang + '/' for lang in guides.LOCALES}
                homes.add(guides.ORIGIN + '/')
                actual = [a['href'] for a in parsed.find('a') if a.get('href') in homes]
                self.assertEqual(actual, [guides.ORIGIN + '/' + locale + '/'] * 2)

    def test_consolidated_showcase_opens_the_local_discovery_use_case_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-network-consolidated-2026-10-23{suffix}.html').read_text(encoding='utf-8')
                page = Page(source)
                links = page.find('a')
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                href = filename + '#discovery-scope-example'
                actions = [a for a in links if a['href'] == href]
                self.assertEqual(actions, [{'href': href, 'hreflang': lang}])
                route = f'{guides.ORIGIN}/' + ('' if locale == 'en' else locale + '/') + 'discovery/'
                first_cta = next(i for i, a in enumerate(links)
                                 if a['href'] == route and a.get('class') in ('btn green', 'button'))
                self.assertEqual(links[first_cta + 1], actions[0])
                self.assertIn(filename, [a['href'] for a in links])
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([(tag, attrs.get('tabindex')) for tag, attrs in target.tags
                                  if attrs.get('id') == 'discovery-scope-example'], [('section', '-1')])

    def test_start_here_header_and_footer_keep_the_homepage_language(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                html = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text()
                home = '/' + locale + '/'
                for landmark in ('header', 'footer'):
                    section = html.split('<' + landmark, 1)[1].split('</' + landmark + '>', 1)[0]
                    self.assertIn(f'<a href="{home}">Zion Tech Group</a>', section)
                    self.assertNotIn('<a href="/">Zion Tech Group</a>', section)

    def test_equipment_lifecycle_skip_targets_focusable_main(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'equipment-lifecycle-decision-guide-2026' + suffix + '.html'
                page = Page((ROOT / filename).read_text())
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(len([a for a in page.find('a') if a.get('href') == '#content']), 1)
                main, = page.find('main')
                self.assertEqual(main.get('id'), 'content')
                self.assertEqual(main.get('tabindex'), '-1')

    def test_start_here_keyboard_skip_targets_focusable_local_main(self):
        locales = {
            'en': ('', 'Skip to main content', 'Languages'),
            'pt': ('-pt-br', 'Ir para o conteúdo principal', 'Idiomas'),
            'es': ('-es', 'Saltar al contenido principal', 'Idiomas'),
            'fr': ('-fr', 'Aller au contenu principal', 'Langues'),
            'de': ('-de', 'Zum Hauptinhalt springen', 'Sprachauswahl'),
        }
        for locale, (suffix, label, languages) in locales.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text()
                self.assertIn(f'<body><a class="skip" href="#main">{label}</a>', html)
                page = Page(html)
                self.assertEqual(page.find('a')[0], {'class': 'skip', 'href': '#main'})
                self.assertEqual(page.find('main'), [{'class': 'wrap', 'id': 'main', 'tabindex': '-1'}])
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([a['aria-label'] for a in page.find('nav') if a.get('class') == 'lang'],
                                 [languages])

    def test_form_planning_tests_complete_incomplete_and_duplicate_requests(self):
        model = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = model['locales'][locale]['sections'][0]
                self.assertEqual(source['id'], 'starting-point')
                table = source['table']
                self.assertEqual([r[0].split(' · ')[0] for r in table['rows']], ['R-01', 'R-02', 'R-01'])
                self.assertEqual(len({r[2] for r in table['rows']}), 3)
                html = guides.render(model, locale, self.models)
                section = html.split('id="starting-point"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                page = Page(section)
                self.assertEqual(page.find('th'), [{'scope': 'col'}] * 3 + [{'scope': 'row'}] * 3)
                self.assertEqual(page.find('input') + page.find('form'), [])
                self.assertEqual(len(page.find('a')), 3)

    def test_sre_incident_evidence_opens_the_matching_timing_example(self):
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                anchor = 'tempos-do-incidente' if locale == 'pt' else 'incident-timing'
                html = guides.render(sre, locale, self.models)
                evidence = html.split('id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                links = Page(evidence).find('a')
                href = f'{guides.ORIGIN}/zion-app-network/{filename}#{anchor}'
                self.assertEqual([a for a in links if a['href'].split('#')[0].endswith(filename)],
                                 [{'href': href, 'hreflang': lang}])
                self.assertIn('network-industry-planning', links[-1]['href'])
                destination = Page((ROOT / filename).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h['id'] for h in destination.find('h2') if h.get('id') == anchor],
                                 [anchor])

    def test_sre_rehearsal_opens_local_operations_practice(self):
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(sre, locale, self.models)
                practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                target = f'/zion-app-network/practice/operations-{locale}.html'
                links = [a for a in Page(practice).find('a') if a['href'].startswith('/zion-app-network/practice/')]
                self.assertEqual(links, [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                route = ROOT / f'practice/operations-{locale}.html'
                self.assertIn(f'locale: {locale}\ntopic: operations\n', route.read_text())

    def test_operations_practice_returns_to_local_incident_evidence(self):
        topics = json.loads((ROOT / '_data/practice_topics.json').read_text())
        self.assertEqual([slug for slug, topic in topics.items() if 'guide' in topic], ['operations'])
        self.assertEqual(set(topics['operations']['guide']), set(guides.LOCALES))
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale, link in topics['operations']['guide'].items():
            with self.subTest(locale=locale):
                self.assertTrue(link['label'].strip())
                self.assertEqual(link['path'], guides.local_path(sre, locale) + '#incident-evidence')
                html = guides.render(sre, locale, self.models)
                self.assertIn('id="incident-evidence"', html)
                self.assertEqual(Page(html).find('html')[0]['lang'], guides.UI[locale]['lang'])
        layout = (ROOT / '_layouts/practice.html').read_text()
        self.assertIn('{% assign follow_up_guide = topic.guide[locale] %}', layout)
        self.assertIn('{% if follow_up_guide %}<p><a href="{{ base }}{{ follow_up_guide.path | escape }}"'
                      ' hreflang="{{ common.lang }}">{{ follow_up_guide.label | escape }}</a></p>{% endif %}', layout)

    def test_equipment_lifecycle_opens_the_free_local_discovery_questionnaire(self):
        locales = {
            'en': ('', '/en/discovery/#dq', 'Open the free Discovery questionnaire'),
            'pt-BR': ('-pt-br', '/discovery/#dq', 'Abrir o questionário gratuito do Discovery'),
            'es': ('-es', '/es/discovery/#dq', 'Abrir el cuestionario gratuito de Discovery'),
            'fr': ('-fr', '/fr/discovery/#dq', 'Ouvrir le questionnaire Discovery gratuit'),
            'de': ('-de', '/de/discovery/#dq', 'Kostenlosen Discovery-Fragebogen öffnen'),
        }
        for lang, (suffix, href, label) in locales.items():
            with self.subTest(locale=lang):
                source = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8')
                page = Page(source)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertEqual([a['href'] for a in page.find('a') if '/discovery/' in a.get('href', '')], [href])
                self.assertIn(f'href="{href}">{label}</a>', source)

    def test_equipment_lifecycle_returns_to_local_directory_service_planning(self):
        layout = (ROOT / '_layouts/network_directory.html').read_text()
        self.assertIn('id="service-planning-title"', layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'equipment-lifecycle-decision-guide-2026' + suffix + '.html'
                tag = guides.UI[locale]['lang']
                html = (ROOT / filename).read_text()
                actions = html.split('<nav class="actions"', 1)[1].split('</nav>', 1)[0]
                directory = 'directory-' + locale + '.html'
                self.assertEqual([a for a in Page(actions).find('a') if 'directory-' in a['href']],
                                 [{'href': directory + '#service-planning-title',
                                   'hreflang': tag, 'class': 'button alt'}])
                source = (ROOT / directory).read_text()
                self.assertIn('lang: ' + tag + '\n', source)
                self.assertIn('/zion-app-network/' + filename, source)

    def test_equipment_lifecycle_opens_the_full_local_app_catalog(self):
        routes = {
            'en': ('', 'Explore App Network'),
            'pt': ('-pt-br', 'Explorar rede de apps'),
            'es': ('-es', 'Explorar la red de apps'),
            'fr': ('-fr', 'Explorer le réseau d’apps'),
            'de': ('-de', 'App-Netzwerk erkunden'),
        }
        for locale, (suffix, label) in routes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'en' else f'/{locale}'
                self.assertEqual(html.count(f'href="{prefix}/apps-network/">{label}</a>'), 1)
                self.assertNotIn(f'{prefix}/apps/', [a['href'] for a in page.find('a')])

    def test_lifecycle_compares_temporary_availability_in_five_locales(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text()
                marker = 'id="equipment-availability-example" aria-labelledby="equipment-availability-title"'
                self.assertEqual(html.count(marker), 1)
                block = html.split(marker, 1)[1].split('</section>', 1)[0]
                for number in ('3 ', '7 ', '10 '):
                    self.assertIn(number, block)
                example = Page(block)
                self.assertEqual(example.find('h2'), [{'id': 'equipment-availability-title'}])
                self.assertEqual(len(example.find('li')), 3)
                self.assertEqual(example.find('form') + example.find('input'), [])
                lang = guides.UI[locale]['lang']
                target_name = f'asset-return-verification-guide{suffix}.html'
                request_name = f'datacenter-service-request-guide-2026{suffix}.html'
                self.assertEqual(example.find('a'), [
                    {'href': f'field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example',
                     'hreflang': lang},
                    {'href': target_name + '#rental-kit', 'hreflang': lang},
                    {'href': request_name + '#define-request', 'hreflang': lang},
                ])
                request = Page((ROOT / request_name).read_text())
                self.assertEqual(request.find('html')[0]['lang'], lang)
                self.assertEqual([section['id'] for section in request.find('section')
                                  if section.get('id') == 'define-request'], ['define-request'])
                lifecycle_href = f'{guides.ORIGIN}/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example'
                self.assertIn({'href': lifecycle_href, 'hreflang': lang}, request.find('a'))
                target = Page((ROOT / target_name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([attrs['id'] for _, attrs in target.tags if attrs.get('id') == 'rental-kit'],
                                 ['rental-kit'])
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'rental-kit'],
                                 ['rental-kit'])
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertTrue(any(s.get('id') == 'equipment-destination-example' for s in page.find('section')))

    def test_equipment_availability_opens_the_same_language_unconfirmed_cost_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8')
                section = source.split('id="equipment-availability-example"', 1)[1].split('</section>', 1)[0]
                filename = f'field-quote-readiness-2026{suffix}.html'
                href = filename + '#quote-cost-evidence-example'
                self.assertEqual([a for a in Page(section).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags
                                  if attrs.get('id') == 'quote-cost-evidence-example'], ['section'])

    def test_directory_separates_visit_preparation_from_operational_evidence(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                directory = (ROOT / f'directory-{locale}.html').read_text()
                line = next(line for line in directory.splitlines() if line.startswith('routes: ['))
                routes = line.removeprefix('routes: [').removesuffix(']').split(', ')
                self.assertEqual(len(routes), 4)
                handoff_name = f'field-visit-handoff-2026{suffix}.html'
                evidence_name = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                self.assertEqual(routes[-1], f'/zion-app-network/{handoff_name}#checklist-title')
                self.assertIn(f'    - /zion-app-network/{evidence_name}', directory)
                self.assertNotIn(f'/zion-app-network/{evidence_name}', routes)
                handoff = Page((ROOT / handoff_name).read_text())
                self.assertEqual(handoff.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([h['id'] for h in handoff.find('h2') if h.get('id') == 'checklist-title'],
                                 ['checklist-title'])

    def test_pilot_readiness_example_opens_the_local_scorecard_criteria(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                name = f'app-selection-evidence-scorecard-2026{suffix}.html'
                target = (ROOT / name).read_text()
                self.assertEqual(Page(source).find('html')[0]['lang'], lang)
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual(source.count('id="pilot-readiness-gap"'), 1)
                gap = source.split('id="pilot-readiness-gap"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(gap).find('a'), [
                    {'href': '#pilot-privacy-title'},
                    {'href': name + '#scorecard-pilot-example', 'hreflang': lang},
                ])
                self.assertEqual(target.count('id="scorecard-pilot-example"'), 1)
                self.assertLess(target.index('id="scorecard-pilot-example"'), target.index('id="scorecard-form"'))

    def test_scorecard_returns_to_directory_resource_choices_in_the_same_language(self):
        layout = (ROOT / '_layouts/network_directory.html').read_text()
        self.assertIn('id="resource-paths-title"', layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                name = 'app-selection-evidence-scorecard-2026' + suffix + '.html'
                tag = guides.UI[locale]['lang']
                scorecard = (ROOT / name).read_text()
                href = '/zion-app-network/directory-' + locale + '.html#resource-paths-title'
                main = scorecard.split('</form>', 1)
                self.assertNotIn(href, main[0])
                self.assertEqual([a for a in Page(main[1]).find('a') if a.get('href') == href],
                                 [{'href': href, 'hreflang': tag}])
                directory = (ROOT / ('directory-' + locale + '.html')).read_text()
                self.assertIn('lang: ' + tag + '\n', directory)
                self.assertIn('scorecard_route: "/zion-app-network/' + name + '"', directory)

    def test_scorecard_language_landmark_and_keyboard_skip_are_accessible(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = {'en': 'Languages', 'pt': 'Idiomas', 'es': 'Idiomas',
                  'fr': 'Langues', 'de': 'Sprachen'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-selection-evidence-scorecard-2026{suffix}.html').read_text()
                page = Page(source)
                landmarks = [n for n in page.find('nav') if n.get('class') == 'lang']
                self.assertEqual(landmarks, [{'class': 'lang', 'aria-label': labels[locale]}])
                skip = [a for a in page.find('a') if a.get('class') == 'skip']
                self.assertEqual(skip, [{'class': 'skip', 'href': '#main'}])
                self.assertEqual(page.find('main'), [{'class': 'wrap', 'id': 'main', 'tabindex': '-1'}])
                nav = source.split('<nav class="lang"', 1)[1].split('</nav>', 1)[0]
                links = Page(nav).find('a')
                self.assertEqual(len(links), 5)
                self.assertEqual([a['hreflang'] for a in links if a.get('aria-current') == 'page'], [lang])
                self.assertTrue(all(a['lang'] == a['hreflang'] for a in links))

    def test_scorecard_opens_the_local_pilot_readiness_example_before_scoring(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                file = f'app-selection-evidence-scorecard-2026{suffix}.html'
                html = (ROOT / file).read_text()
                before_score = html.split('<form class="card" id="scorecard-form">', 1)[0]
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                guide = f'{guides.ORIGIN}/zion-app-network/{filename}'
                call_to_action = {'href': guide + '#pilot-readiness-gap', 'hreflang': lang}
                privacy = {'href': guide + '#pilot-privacy-title', 'hreflang': lang}
                self.assertEqual([a for a in Page(before_score).find('a')
                                  if a['href'].startswith(guide)], [call_to_action, privacy])
                page = Page(html)
                self.assertEqual(page.find('a').count(call_to_action), 1)
                self.assertIn({'href': guide, 'hreflang': lang}, page.find('a'))
                self.assertEqual(len(page.find('select')), 5)
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in target.find('section')
                                  if s.get('id') == 'pilot-readiness-gap'], ['pilot-readiness-gap'])

    def test_scorecard_privacy_opens_the_local_checklist_before_scoring(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-selection-evidence-scorecard-2026{suffix}.html').read_text(encoding='utf-8')
                marker = 'id="scorecard-pilot-example"'
                self.assertEqual(source.count(marker), 1)
                self.assertLess(source.index(marker), source.index('id="scorecard-form"'))
                prompt = source.split(marker, 1)[1].split('</p>', 1)[0]
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                href = f'{guides.ORIGIN}/zion-app-network/{filename}#pilot-privacy-title'
                self.assertEqual([a for a in Page(prompt).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags if attrs.get('id') == 'pilot-privacy-title'],
                                 ['h2'])

    def test_app_to_pilot_has_a_localized_keyboard_section_index(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        names = {'en': 'On this page', 'pt': 'Nesta página', 'es': 'En esta página',
                 'fr': 'Sur cette page', 'de': 'Auf dieser Seite'}
        targets = ('discovery-scope-example', 'pilot-acceptance-example',
                   'pilot-readiness-gap', 'pilot-privacy-title')
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual([m['id'] for m in page.find('main')], ['main-content'])
                self.assertEqual(page.find('main')[0].get('tabindex'), '-1')
                self.assertEqual([a.get('href') for a in page.find('a') if a.get('class') == 'skip-link'],
                                 ['#main-content'])
                landmark = [n for n in page.find('nav') if n.get('id') == 'pilot-contents']
                self.assertEqual([n['aria-label'] for n in landmark], [names[locale]])
                index = html.split('id="pilot-contents"', 1)[1].split('</nav>', 1)[0]
                self.assertEqual(Page(index).find('a'), [{'href': '#' + target} for target in targets])
                self.assertLess(html.index('id="pilot-contents"'), html.index('id="' + targets[0] + '"'))
                for target in targets:
                    self.assertEqual([a.get('tabindex') for _, a in page.tags if a.get('id') == target], ['-1'])

    def test_pilot_planner_directory_opens_the_questionnaire_in_each_section_language(self):
        html = (ROOT / "pilot-planner-languages.html").read_text(encoding="utf-8")
        expected = {
            "en": "/en/discovery/#dq",
            "pt-BR": "/discovery/#dq",
            "es": "/es/discovery/#dq",
            "fr": "/fr/discovery/#dq",
            "de": "/de/discovery/#dq",
        }
        page = Page(html)
        self.assertCountEqual([section.get("lang") for section in page.find("section")], expected)
        self.assertEqual(sum("/discovery/" in link.get("href", "") for link in page.find("a")), len(expected))
        for lang, href in expected.items():
            with self.subTest(locale=lang):
                section = re.search(rf'<section\b[^>]*\blang="{lang}"[^>]*>(.*?)</section>', html, re.S)
                self.assertIsNotNone(section)
                links = [link for link in Page(section[1]).find("a") if "/discovery/" in link.get("href", "")]
                self.assertEqual(links, [{"href": href, "hreflang": lang}])
        self.assertEqual(page.find("form"), [])

    def test_pilot_planner_directory_opens_the_matching_tool(self):
        html = (ROOT / "pilot-planner-languages.html").read_text(encoding="utf-8")
        labels = {
            "en": "Plan a 30-day pilot",
            "pt-BR": "Planeje um piloto de 30 dias",
            "es": "Planifica un piloto de 30 días",
            "fr": "Préparez un pilote de 30 jours",
            "de": "Pilotprojekt für 30 Tage planen",
        }
        for lang, label in labels.items():
            with self.subTest(locale=lang):
                block = re.search(rf'<section\b[^>]*\blang="{lang}"[^>]*>(.*?)</section>', html, re.S)
                self.assertIsNotNone(block)
                self.assertEqual(Page(block[1]).find("a")[0],
                                 {"href": ("" if lang == "pt-BR" else f"/{lang}") + "/automation-pilot-planner/", "hreflang": lang})
                link_text = re.search(r'<a\b[^>]*>([^<]+)</a>', block[1])
                self.assertIsNotNone(link_text)
                self.assertEqual(link_text[1], label)
        description = next(meta["content"] for meta in Page(html).find("meta")
                           if meta.get("name") == "description")
        self.assertIn("English, Portuguese, Spanish, French or German", description)
        self.assertNotIn("only in Portuguese", html)

    def test_pilot_planner_directory_links_to_a_localized_worked_stop_decision(self):
        html = (ROOT / "pilot-planner-languages.html").read_text(encoding="utf-8")
        suffixes = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                block = re.search(rf'<section\b[^>]*\blang="{lang}"[^>]*>(.*?)</section>', html, re.S)
                self.assertIsNotNone(block)
                evidence_suffix = "." + lang.lower() if lang != "en" else ""
                discovery_prefix = "" if lang == "pt-BR" else f"/{lang}"
                target = f"app-to-pilot-paths-2026{suffix}.html"
                href = f"/zion-app-network/{target}#pilot-acceptance-example"
                links = Page(block[1]).find("a")
                self.assertEqual([link.get("href") for link in links], [
                    f"{discovery_prefix}/automation-pilot-planner/",
                    f"{discovery_prefix}/discovery/#dq",
                    f"/apps/field-service-evidence-guide{evidence_suffix}.html",
                    href,
                ])
                self.assertEqual(links[-1].get("hreflang"), lang)
                destination = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(destination.find("html")[0].get("lang"), lang)
                self.assertEqual(
                    [(tag, attrs.get("tabindex")) for tag, attrs in destination.tags
                     if attrs.get("id") == "pilot-acceptance-example"],
                    [("section", "-1")],
                )

    def test_pilot_start_button_opens_the_local_free_discovery_questionnaire(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'pt' else f'/{locale}'
                route = f'{guides.ORIGIN}{prefix}/discovery/#dq'
                self.assertEqual([a for a in page.find('a') if '/discovery/' in a['href']], [
                    {'href': route, 'hreflang': guides.UI[locale]['lang']},
                    {'class': 'btn', 'href': route},
                ])
                self.assertEqual(page.find('form'), [])

    def test_discovery_scope_example_uses_each_local_first_result_guide(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                marker = 'id="discovery-scope-example" tabindex="-1" aria-labelledby="discovery-scope-title"'
                self.assertEqual(html.count(marker), 1)
                self.assertLess(html.index(marker), html.index('id="pilot-acceptance-example"'))
                card = Page(html.split(marker, 1)[1].split('</section>', 1)[0])
                self.assertEqual(card.find('h2'), [{'id': 'discovery-scope-title'}])
                self.assertEqual(len(card.find('strong')), 2)
                prefix = '/' if locale == 'en' else f'/{locale}/'
                questionnaire_prefix = '' if locale == 'pt' else f'/{locale}'
                self.assertEqual(card.find('a'), [
                    {'href': prefix + 'apps/discovery-first-win-guide.html#main',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'{guides.ORIGIN}{questionnaire_prefix}/discovery/#dq',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                self.assertEqual(card.find('form') + card.find('input'), [])

    def test_discovery_scope_example_can_continue_to_the_existing_locale_questionnaire(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text(encoding='utf-8')
                outline = source.split('id="discovery-scope-example"', 1)[1].split('</section>', 1)[0]
                route_prefix = '' if locale == 'pt' else f'/{locale}'
                href = f'{guides.ORIGIN}{route_prefix}/discovery/#dq'
                self.assertEqual([a for a in Page(outline).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == href], [
                    {'href': href, 'hreflang': lang}, {'class': 'btn', 'href': href},
                ])
                self.assertEqual(Page(outline).find('form') + Page(outline).find('input'), [])

    def test_stopped_pilot_opens_local_cost_comparison(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source_name = f'app-to-pilot-paths-2026{suffix}.html'
                source = (ROOT / source_name).read_text(encoding='utf-8')
                example = source.split('id="pilot-acceptance-example"', 1)[1].split('</section>', 1)[0]
                destination = f'app-network-batch40-sept25{suffix}.html'
                href = destination + '#more-planning'
                scorecard = f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html#criterion-4'
                self.assertEqual(Page(example).find('a'), [
                    {'href': href, 'hreflang': lang},
                    {'href': scorecard, 'hreflang': lang},
                ])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags
                                  if attrs.get('id') == 'more-planning'], ['section'])
                back = f'{guides.ORIGIN}/zion-app-network/{source_name}#pilot-acceptance-example'
                self.assertIn(back, [a['href'] for a in target.find('a')])

    def test_pilot_high_score_example_still_requires_data_review(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                path = ROOT / f'app-to-pilot-paths-2026{suffix}.html'
                html = path.read_text()
                marker = 'id="pilot-readiness-gap" tabindex="-1" aria-labelledby="pilot-readiness-gap-title"'
                self.assertEqual(html.count(marker), 1)
                block = html.split(marker, 1)[1].split('</section>', 1)[0]
                self.assertIn('16/20', block)
                self.assertIn('4 ', block)
                self.assertIn('0 ', block)
                card = Page(block)
                self.assertEqual(card.find('h2'), [{'id': 'pilot-readiness-gap-title'}])
                self.assertEqual(card.find('a'), [
                    {'href': '#pilot-privacy-title'},
                    {'href': f'app-selection-evidence-scorecard-2026{suffix}.html#scorecard-pilot-example',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                self.assertEqual(card.find('form') + card.find('input'), [])
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertTrue(any(h.get('id') == 'pilot-privacy-title' for h in page.find('h2')))
                self.assertTrue(any(s.get('id') == 'pilot-acceptance-example' for s in page.find('section')))

    def test_pilot_privacy_checklist_links_to_the_local_governance_tool(self):
        paths = {'en': ('', '/'), 'pt': ('-pt-br', '/pt/'), 'es': ('-es', '/es/'),
                 'fr': ('-fr', '/fr/'), 'de': ('-de', '/de/')}
        for locale, (suffix, prefix) in paths.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-to-pilot-paths-2026{suffix}.html').read_text()
                marker = '<section class="card" aria-labelledby="pilot-privacy-title">'
                self.assertEqual(html.count(marker), 1)
                card = Page(html.split(marker, 1)[1].split('</section>', 1)[0])
                self.assertEqual(card.find('a'), [
                    {'href': f'{prefix}ai-governance-checklist/',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                self.assertEqual(len(card.find('li')), 3)
                self.assertEqual(card.find('form') + card.find('input'), [])

    def test_before_work_links_to_the_local_field_visit_checklist(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                checklist = f'field-visit-handoff-2026{suffix}.html'
                page = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                before = Page(page.split('<div class="card"><h2>', 1)[1].split('</div>', 1)[0])
                self.assertEqual(len(before.find('li')), 4)
                self.assertEqual(before.find('a'), [{'href': f'{checklist}#checklist-title', 'hreflang': lang}])
                handoff = Page((ROOT / checklist).read_text())
                self.assertEqual(handoff.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in handoff.find('h2')].count('checklist-title'), 1)
                self.assertEqual(len([el for el in handoff.find('input') if el.get('type') == 'checkbox']), 12)

    def test_before_closure_records_test_acceptance_and_next_update_separately(self):
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                html = (ROOT / ('app-network-operations-evidence-checklist-2026' + suffix + '.html')).read_text()
                block = html.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                example = block.split('<h3 id="acceptance-pending-example" tabindex="-1">', 1)[1].split('</dl>', 1)[0]
                labels.add(example.split('</h3>', 1)[0])
                self.assertRegex(example, r'14(?:[:h ]+)10')
                self.assertIn('16', example)
                parsed = Page(example)
                self.assertEqual(parsed.find('dl'), [{'aria-labelledby': 'acceptance-pending-example'}])
                self.assertEqual(len(parsed.find('dt')), 3)
                self.assertEqual(len(parsed.find('dd')), 3)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_before_closure_links_to_local_written_missing_evidence_request(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                page = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                related = f'field-documentation-readiness{suffix}.html'
                block = page.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                self.assertEqual(Page(block).find('a'), [
                    {'href': f'field-service-completion-pack-2026{suffix}.html#departure-example-title', 'hreflang': lang},
                    {'href': f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 'hreflang': lang},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': lang},
                    {'href': f'{related}#pedido-titulo', 'hreflang': lang},
                ])
                self.assertIn(related, [a.get('href') for a in Page(page).find('a')])
                destination = Page((ROOT / related).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == 'pedido-titulo'],
                                 [{'id': 'pedido-titulo'}])

    def test_pending_acceptance_opens_the_local_field_departure_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html'
                html = source.read_text(encoding='utf-8')
                example = html.split('id="acceptance-pending-example"', 1)[1].split(
                    f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 1
                )[0].split('</dl>', 1)[1]
                destination = f'field-service-completion-pack-2026{suffix}.html'
                href = destination + '#departure-example-title'
                self.assertEqual(Page(example).find('a'), [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(html).find('a')].count(href), 1)
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                anchors = [(tag, attrs) for tag, attrs in target.tags
                           if attrs.get('id') == 'departure-example-title']
                self.assertEqual([tag for tag, _ in anchors], ['h3'])
                backlink = source.name + '#acceptance-pending-example'
                self.assertIn(backlink, [a['href'] for a in target.find('a')])

    def test_written_evidence_request_returns_to_the_local_closeout_checks(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = ROOT / f'field-documentation-readiness{suffix}.html'
                checklist = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                html = source.read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                block = html.split('id="pedido"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(block).find('a'), [
                    {'href': checklist + '#before-closure', 'hreflang': lang},
                ])
                self.assertEqual([a for a in page.find('a') if a['href'] == checklist], [{'href': checklist}])
                destination = Page((ROOT / checklist).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == 'before-closure'],
                                 [{'id': 'before-closure'}])

    def test_tape_service_example_links_to_the_local_report(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                path = ROOT / f'field-service-completion-pack-2026{suffix}.html'
                html = path.read_text()
                anchor = 'troca-e-testes' if locale == 'pt' else 'replacement-and-tests'
                marker = f'<section aria-labelledby="{anchor}">'
                self.assertEqual(html.count(marker), 1)
                source = Page(html.split(marker, 1)[1].split('</section>', 1)[0])
                self.assertEqual(source.find('h2'), [{'id': anchor}])
                self.assertEqual(len(source.find('p')), 2)
                self.assertEqual(source.find('a'), [{'href': '#report'}])
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([section['id'] for section in page.find('section')
                                  if section.get('id') == 'report'], ['report'])

    def test_handoff_keyboard_skip_moves_to_the_local_main_landmark(self):
        editions = {
            'en': ('', 'Skip to main content'),
            'pt': ('-pt-br', 'Ir para o conteúdo principal'),
            'es': ('-es', 'Ir al contenido principal'),
            'fr': ('-fr', 'Aller au contenu principal'),
            'de': ('-de', 'Zum Hauptinhalt springen'),
        }
        for locale, (suffix, label) in editions.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(page.find('a')[0], {'class': 'skip', 'href': '#main'})
                self.assertIn(f'<a class="skip" href="#main">{label}</a>', html)
                self.assertEqual(page.find('main'), [{'id': 'main', 'class': 'wrap', 'tabindex': '-1'}])
                self.assertEqual(len([el for el in page.find('input') if el.get('type') == 'checkbox']), 12)

    def test_handoff_returns_to_the_local_directory_resource_choices(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                name = f'field-visit-handoff-2026{suffix}.html'
                handoff = (ROOT / name).read_text()
                related = handoff.split('aria-labelledby="handoff-resources-title"', 1)[1].split('</section>', 1)[0]
                directory_name = f'directory-{locale}.html'
                directory_url = f'{guides.ORIGIN}/zion-app-network/{directory_name}#resource-paths-title'
                directory_action = {'href': directory_url, 'hreflang': lang}
                links = Page(related).find('a')
                self.assertEqual(links.count(directory_action), 1)
                self.assertTrue(links[0]['href'].endswith('#report'))
                self.assertEqual(links[1], directory_action)
                self.assertEqual(len([i for i in Page(handoff).find('input') if i.get('type') == 'checkbox']), 12)
                directory = (ROOT / directory_name).read_text()
                self.assertIn(f'lang: {lang}\n', directory)
                self.assertIn(f'/zion-app-network/{name}#checklist-title]', directory)
                layout = Page((ROOT / '_layouts/network_directory.html').read_text())
                self.assertEqual([h['id'] for h in layout.find('h2') if h.get('id') == 'resource-paths-title'],
                                 ['resource-paths-title'])

    def test_assisted_visit_quote_links_directly_to_local_cost_evidence(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                start = 'aria-labelledby="assisted-installation"'
                section = Page(source.split(start, 1)[1].split('</section>', 1)[0])
                target = f'field-quote-readiness-2026{suffix}.html'
                quote = f'{guides.ORIGIN}/zion-app-network/{target}'
                self.assertEqual(section.find('a'), [{
                    'href': quote + '#quote-cost-evidence-example', 'hreflang': lang,
                }])
                destination = Page((ROOT / target).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in destination.find('section')
                                  if s.get('id') == 'quote-cost-evidence-example'],
                                 ['quote-cost-evidence-example'])
                self.assertIn(quote, [a['href'] for a in Page(source).find('a')])

    def test_handoff_stop_rule_returns_to_the_local_scope_section(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                handoff = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                marker = 'aria-labelledby="stop-title"'
                self.assertEqual(handoff.count(marker), 1)
                panel = Page(handoff.split(marker, 1)[1].split('</aside>', 1)[0])
                target = f'datacenter-service-request-guide-2026{suffix}.html'
                self.assertEqual(panel.find('a'), [{
                    'href': f'{guides.ORIGIN}/zion-app-network/{target}#define-request',
                    'hreflang': lang,
                }])
                destination = Page((ROOT / target).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in destination.find('section')
                                  if s.get('id') == 'define-request'], ['define-request'])

    def test_rack_readiness_example_keeps_four_local_evidence_and_owner_pairs(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = f'field-visit-handoff-2026{suffix}.html'
                text = (ROOT / filename).read_text()
                start = '<section class="card" id="rack-site-readiness" aria-labelledby="rack-readiness-title">'
                self.assertEqual(text.count(start), 1)
                section = Page(text.split(start, 1)[1].split('</section>', 1)[0])
                self.assertEqual(section.find('h2'), [{'id': 'rack-readiness-title'}])
                self.assertEqual(len(section.find('dt')), 4)
                self.assertEqual(len(section.find('dd')), 4)
                self.assertTrue(all(not tags for tags in [section.find('input'), section.find('form')]))
                prefix = '' if locale == 'pt' else '/' + locale
                report_path = f'field-service-completion-pack-2026{suffix}.html'
                report = Page((ROOT / report_path).read_text())
                self.assertEqual(report.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertIn('report', [a.get('id') for a in report.find('section') + report.find('h2')])
                self.assertEqual([a['href'] for a in section.find('a')], [
                    f'{guides.ORIGIN}/zion-app-network/{report_path}#report',
                    f'{guides.ORIGIN}{prefix}/discovery/#dq',
                ])
                self.assertEqual([a['hreflang'] for a in section.find('a')],
                                 [guides.UI[locale]['lang']] * 2)

    def test_service_request_rack_preparation_reaches_the_local_worked_example(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-visit-handoff-2026' + suffix + '.html'
                handoff = f'{guides.ORIGIN}/zion-app-network/{filename}'
                expected_lang = guides.UI[locale]['lang']
                html = guides.render(model, locale, self.models)
                quote = html.split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                general = html.split('id="review-handoff"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(quote).find('a') if a['href'].startswith(handoff)],
                                 [{'href': handoff + '#rack-readiness-title', 'hreflang': expected_lang}])
                self.assertEqual([a for a in Page(general).find('a') if a['href'].startswith(handoff)],
                                 [{'href': handoff + '#checklist-title', 'hreflang': expected_lang}])
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], expected_lang)
                for anchor in ('rack-readiness-title', 'checklist-title'):
                    self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == anchor], [anchor])

    def test_network_home_form_builder_card_opens_the_local_request_handoff(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                href = guides.route(form, locale) + '#request-to-completion'
                self.assertEqual(data['routes'][locale]['form_builder_planning'], href)
                html = (ROOT / language['file']).read_text(encoding='utf-8')
                card = html.split('id="form-builder-planning"', 1)[1].split('</article>', 1)[0]
                self.assertEqual(Page(card).find('a'), [{'href': href}])
                target = (ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], language['lang'])
                handoff = target.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(sum(a['href'].endswith('#report') for a in Page(handoff).find('a')), 1)

    def test_recent_clusters_open_the_local_agriculture_and_telecom_guides(self):
        agriculture = json.loads((ROOT / '_data/agriculture111.json').read_text(encoding='utf-8'))
        agriculture_routes = {item['key']: item for item in agriculture['locales']}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source_suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                target_suffix = '' if locale == 'en' else '-' + locale
                source = ROOT / f'app-network-q4-2026-recent-clusters{source_suffix}.html'
                page = Page(source.read_text(encoding='utf-8'))
                lang = guides.UI[locale]['lang']
                self.assertEqual(page.find('html')[0]['lang'], lang)
                telecom = f'app-network-batch112-oct07{target_suffix}.html'
                farming = f'app-network-batch111-oct07{target_suffix}.html'
                self.assertEqual(agriculture_routes[locale]['hub'], '/zion-app-network/' + farming)
                self.assertEqual(agriculture_routes[locale]['lang'], lang)
                self.assertIn(f'locale: {locale}', (ROOT / farming).read_text(encoding='utf-8'))
                self.assertEqual(Page((ROOT / telecom).read_text(encoding='utf-8')).find('html')[0]['lang'], lang)
                links = [a for a in page.find('a') if any(f'app-network-batch{n}-oct07' in a['href'] for n in (111, 112))]
                targets = [telecom] * 3 + [farming]
                self.assertEqual([a['href'] for a in links],
                                 [f'{guides.ORIGIN}/zion-app-network/{filename}' for filename in targets])
                if locale != 'en':
                    self.assertEqual([a['hreflang'] for a in links], [lang] * 4)

    def test_network_home_start_discovery_opens_the_local_questionnaire(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        overview = {'en': '/en/discovery/', 'pt': '/discovery/', 'es': '/es/discovery/',
                    'fr': '/fr/discovery/', 'de': '/de/discovery/'}
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                page = (ROOT / language['file']).read_text()
                hero = page.split('id="network-start-here"', 1)[1].split('</section>', 1)[0]
                banner = page.split('class="section discovery-banner"', 1)[1].split('</section>', 1)[0]
                for block in (hero, banner):
                    discovery = [a['href'] for a in Page(block).find('a') if '/discovery/' in a['href']]
                    self.assertEqual(discovery, [overview[locale] + '#dq'])
                header = page.split('<header', 1)[1].split('</header>', 1)[0]
                discovery = [a['href'] for a in Page(header).find('a') if '/discovery/' in a['href']]
                self.assertEqual(discovery, [overview[locale]])

    def test_network_entrance_names_the_general_app_verification_guide(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        expected = {
            'en': ('index.html', 'Verify what an app actually does', ''),
            'pt': ('home-pt.html', 'Verifique o que um app realmente faz', '/pt'),
            'es': ('home-es.html', 'Compruebe qué hace realmente una aplicación', '/es'),
            'fr': ('home-fr.html', 'Vérifiez ce qu’une application fait vraiment', '/fr'),
            'de': ('home-de.html', 'Prüfen Sie, was eine App tatsächlich kann', '/de'),
        }
        for locale, (filename, title, prefix) in expected.items():
            with self.subTest(locale=locale):
                card = next(c for c in data['locales'][locale]['collections']
                            if c['id'] == 'insurance-evidence-hub')
                target = prefix + '/apps/app-verification-guide.html'
                self.assertEqual(card['title'], title)
                self.assertEqual(data['routes'][locale][card['route']], target)
                page = (ROOT / filename).read_text()
                block = page.split('id="insurance-evidence-hub"', 1)[1].split('</article>', 1)[0]
                self.assertIn(f'>{title}</h3>', block)
                self.assertEqual(Page(block).find('a'), [{'href': target}])

    def test_network_entrance_opens_the_local_pilot_stop_example(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                route = f'/zion-app-network/{filename}#pilot-acceptance-example'
                home = (ROOT / language['file']).read_text()
                first_win = ('' if locale == 'en' else f'/{locale}') + '/apps/discovery-first-win-guide.html'
                scorecard = f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html'
                block = home.split('id="app-network-start-here-2026"', 1)[1].split('</section>', 1)[0]
                cards = [card.split('</article>', 1)[0]
                         for card in block.split('<article class="card path-card">')[1:]
                         if first_win in card.split('</article>', 1)[0]]
                self.assertEqual(len(cards), 1)
                self.assertEqual([link['href'] for link in Page(cards[0]).find('a')],
                                 [first_win, ('/' if locale == 'pt' else f'/{locale}/') + 'automation-pilot-planner/',
                                  scorecard, route])
                self.assertEqual([link['href'] for link in Page(home).find('a')].count(route), 1)
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                sections = [section for section in target.find('section')
                            if section.get('id') == 'pilot-acceptance-example']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0].get('tabindex'), '-1')

    def test_network_entrance_links_to_localized_industry_planning(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        for language in data['languages']:
            locale = language['code']
            with self.subTest(locale=locale):
                path = guides.route(industry, locale)
                href = path + '#planning-paths'
                home = (ROOT / language['file']).read_text()
                card = home.split('id="industry-planning-collection"', 1)[1].split('</article>', 1)[0]
                self.assertEqual([a['href'] for a in Page(card).find('a')], [href])
                self.assertEqual([a['href'] for a in Page(home).find('a')
                                  if 'network-industry-planning' in a['href']], [href])
                target = Page((ROOT / path.removeprefix('/zion-app-network/')).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                self.assertEqual([s['id'] for s in target.find('section')
                                  if s.get('id') == 'planning-paths'], ['planning-paths'])

    def test_operations_evidence_starts_local_discovery_at_the_questionnaire(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                page = Page((ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text())
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'pt' else f'/{locale}'
                overview = f'https://ziontechgroup.com{prefix}/discovery/'
                discovery_links = [a for a in page.find('a') if '/discovery/' in a['href']]
                self.assertEqual(discovery_links, [
                    {'href': overview},
                    {'class': 'btn', 'href': overview + '#dq'},
                ])

    def test_operations_evidence_apps_link_opens_the_full_local_catalog(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'en' else f'/{locale}'
                catalog = f'https://ziontechgroup.com{prefix}/apps-network/'
                planning = f'https://ziontechgroup.com{prefix}/apps/'
                self.assertEqual(html.count(f'<a href="{catalog}">Apps</a>'), 1)
                self.assertNotIn(planning, [a['href'] for a in page.find('a')])
    def test_completion_report_and_closeout_evidence_link_to_the_corresponding_sections(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                report_name = f'field-service-completion-pack-2026{suffix}.html'
                checklist_name = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                report = Page((ROOT / report_name).read_text())
                checklist_html = (ROOT / checklist_name).read_text()
                checklist = Page(checklist_html)
                self.assertEqual(report.find('html')[0]['lang'], lang)
                self.assertEqual(checklist.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in checklist.find('h2')].count('before-closure'), 1)
                links = [a for a in report.find('a') if checklist_name in a['href']]
                self.assertEqual(links, [
                    {'href': checklist_name + '#acceptance-pending-example', 'hreflang': lang},
                    {'href': checklist_name + '#before-closure', 'hreflang': lang},
                ])
                closure = checklist_html.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                self.assertEqual(Page(closure).find('a'), [
                    {'href': report_name + '#departure-example-title', 'hreflang': lang},
                    {'href': f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 'hreflang': lang},
                    {'href': report_name + '#report', 'hreflang': lang},
                    {'href': f'field-documentation-readiness{suffix}.html#pedido-titulo', 'hreflang': lang},
                ])
                self.assertEqual([s.get('id') for s in report.find('section')].count('report'), 1)

    def test_datacenter_request_defines_inspection_without_implying_approval(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                definition = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'define-request')
                table = definition['table']
                captions.add(table['caption'])
                self.assertEqual(len(table['rows']), 3)
                for row in table['rows'][:2]:
                    self.assertIn('DC-04', row[1])
                html = guides.render(guide, locale, self.models)
                section = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                parsed = Page(section)
                self.assertEqual(parsed.find('th'), [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 3)
                self.assertEqual([a['href'] for a in parsed.find('a')],
                                 [r['href'] for r in definition['resources']])
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_field_completion_footer_uses_the_same_local_home_as_main_navigation(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                html = (ROOT / ('field-service-completion-pack-2026' + suffix + '.html')).read_text()
                main, footer = html.split('<footer>', 1)
                home = guides.ORIGIN + '/' + locale + '/'
                homes = {guides.ORIGIN + '/' + lang + '/' for lang in guides.LOCALES} | {guides.ORIGIN + '/'}
                self.assertEqual([a['href'] for a in Page(footer).find('a') if a['href'] in homes], [home])
                self.assertIn(home, [a['href'] for a in Page(main).find('a')])
                self.assertIn(guides.ORIGIN + '/pt/#instalacao-unidade-fita',
                              [a['href'] for a in Page(main).find('a')])

    def test_completion_report_distinguishes_asset_and_rental_accessory_return_paths(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = 'asset-return-verification-guide' + suffix + '.html'
                report = (ROOT / ('field-service-completion-pack-2026' + suffix + '.html')).read_text()
                section = report.split('id="report"', 1)[1].split('</section>', 1)[0]
                tag = guides.UI[locale]['lang']
                prefix = '/zion-app-network/' + filename + '#'
                self.assertEqual([a for a in Page(section).find('a') if a['href'].startswith(prefix)],
                                 [{'href': prefix + path, 'hreflang': tag}
                                  for path in ('verify-return', 'rental-kit')])
                guide = Page((ROOT / filename).read_text())
                self.assertEqual(guide.find('html')[0]['lang'], tag)
                self.assertTrue({'verify-return', 'rental-kit'} <= {a.get('id') for _, a in guide.tags})

    def test_completion_report_links_to_local_unverified_equipment_destination(self):
        suffixes = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                completion = f"field-service-completion-pack-2026{suffix}.html"
                lifecycle = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                html = (ROOT / completion).read_text(encoding="utf-8")
                report = html.split('id="report"', 1)[1].split("</section>", 1)[0]
                links = Page(report).find("a")
                destination = [a for a in links if "equipment-destination-example" in a.get("href", "")]
                self.assertEqual(destination, [{"href": f"/zion-app-network/{lifecycle}#equipment-destination-example",
                                                "hreflang": lang}])
                rental = next(a for a in links if a["href"].endswith("#rental-kit"))
                self.assertEqual(links.index(destination[0]), links.index(rental) + 1)
                other = (ROOT / lifecycle).read_text(encoding="utf-8")
                self.assertEqual(Page(other).find("html")[0]["lang"], lang)
                section = other.split('id="equipment-destination-example"', 1)[1].split("</section>", 1)[0]
                self.assertTrue(section.startswith(' tabindex="-1"'))
                self.assertIn({"href": f"{completion}#report", "hreflang": lang}, Page(section).find("a"))

    def test_completion_pack_has_incident_timing_example_in_every_locale(self):
        anchors = {'en': 'incident-timing', 'pt': 'tempos-do-incidente',
                   'es': 'incident-timing', 'fr': 'incident-timing', 'de': 'incident-timing'}
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = suffixes[locale]
                source = (ROOT / f'field-service-completion-pack-2026{suffix}.html').read_text()
                example = source.split(f'id="{anchors[locale]}"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(len(Page(example).find('li')), 3)
                for number in ('09', '11', '12', '35', '23'):
                    self.assertIn(number, example)
                handoff = f'field-visit-handoff-2026{suffix}.html'
                lang = guides.UI[locale]['lang']
                expected_link = {'href': handoff + '#checklist-title', 'hreflang': lang}
                evidence = f'app-network-batch57-sept27{suffix}.html'
                expected_return = {'href': evidence + '#incident-evidence', 'hreflang': lang}
                checklist = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                acceptance_anchor = 'acceptance-pending-example'
                acceptance = {'href': checklist + '#' + acceptance_anchor, 'hreflang': lang}
                self.assertEqual(Page(example).find('a'), [expected_link, acceptance, expected_return])
                destination = Page((ROOT / checklist).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h['id'] for h in destination.find('h3')
                                  if h.get('id') == acceptance_anchor], [acceptance_anchor])
                evidence_page = Page((ROOT / evidence).read_text())
                self.assertEqual(evidence_page.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in evidence_page.find('section')
                                  if s.get('id') == 'incident-evidence'], ['incident-evidence'])
                related = source.split('id="explore"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(related).find('a') if handoff in a['href']],
                                 [expected_link])
                target = Page((ROOT / handoff).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([a['id'] for _, a in target.tags if a.get('id') == 'checklist-title'],
                                 ['checklist-title'])
                self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == 'checklist-title'],
                                 ['checklist-title'])

    def test_network_entrance_opens_the_local_copyable_completion_report(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        for language in data['languages']:
            with self.subTest(locale=language['code']):
                href = data['routes'][language['code']]['completion']
                path, fragment = href.rsplit('#', 1)
                self.assertEqual(fragment, 'report')
                page = Page((ROOT / language['file']).read_text())
                references = [a['href'] for a in page.find('a') if 'field-service-completion-pack-2026' in a.get('href', '')]
                self.assertEqual(references, [href, href])
                target = Page((ROOT / path.removeprefix('/zion-app-network/')).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == fragment], [fragment])

    def test_datacenter_inspection_returns_to_local_field_intake(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                page = guides.render(request, locale, self.models)
                definition = page.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                expected = guides.route(field, locale) + '#service-intake'
                hrefs = Page(definition).find('a')
                self.assertEqual([a for a in hrefs if a['href'] == expected],
                                 [{'href': expected, 'hreflang': lang}])
                dest = guides.render(field, locale, self.models)
                self.assertEqual(Page(dest).find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in Page(dest).find('section')
                                  if s.get('id') == 'service-intake'], ['service-intake'])
                intake = dest.split('id="service-intake"', 1)[1].split('</section>', 1)[0]
                back = guides.ORIGIN + guides.route(request, locale) + '#define-request'
                self.assertEqual([a['hreflang'] for a in Page(intake).find('a') if a['href'] == back],
                                 [lang])

    def test_datacenter_intake_opens_the_local_form_builder_exercise(self):
        intake = next(g for g in self.models if g['id'] == 'service-request')
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                href = guides.route(form, locale) + '#practice'
                rendered = guides.render(intake, locale, self.models)
                committed = (ROOT / guides.local_path(intake, locale)).read_text(encoding='utf-8')
                for html in (rendered, committed):
                    definition = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                    scoped = [a for a in Page(definition).find('a') if 'form-builder-planning-guide' in a['href']]
                    self.assertEqual(scoped, [{'href': href, 'hreflang': lang}])
                    self.assertEqual([a for a in Page(html).find('a')
                                      if 'form-builder-planning-guide' in a['href']], scoped)
                target = Page((ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'practice'],
                                 ['practice'])

    def test_form_builder_routes_incomplete_requests_to_local_datacenter_intake(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        intake = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                form_html = guides.render(form, locale, self.models)
                handoff = form_html.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                links = Page(handoff).find('a')
                self.assertEqual(len(links), 3)
                self.assertTrue(links[0]['href'].endswith('/ai-form-builder/'))
                target = guides.route(intake, locale) + '#define-request'
                self.assertEqual(links[1], {'href': target, 'hreflang': guides.UI[locale]['lang']})
                self.assertTrue(links[2]['href'].endswith('#report'))
                self.assertIn('id="define-request"', guides.render(intake, locale, self.models))

    def test_form_builder_handoff_opens_the_local_completion_report_template(self):
        guide = next(g for g in self.models if g['id'] == 'form-builder-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                html = guides.render(guide, locale, self.models)
                handoff = html.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                matching = [a for a in Page(handoff).find('a') if filename in a['href']]
                self.assertEqual([a['href'] for a in matching], ['/zion-app-network/' + filename + '#report'])
                self.assertEqual(matching[0]['hreflang'], guides.UI[locale]['lang'])
                self.assertIn('id="report"', (ROOT / filename).read_text())

    def test_completion_report_opens_the_local_scope_change_template(self):
        suffixes = {'en': '', 'pt-BR': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                name = f'field-service-completion-pack-2026{suffix}.html'
                html = (ROOT / name).read_text(encoding='utf-8')
                report = html.split('id="report"', 1)[1].split('</section>', 1)[0]
                target_name = f'field-visit-handoff-2026{suffix}.html'
                href = f'/zion-app-network/{target_name}#scope-change-message'
                links = [a for a in Page(report).find('a') if a['href'].endswith('#scope-change-message')]
                self.assertEqual(links, [{'href': href, 'hreflang': lang}])
                target = (ROOT / target_name).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in Page(target).tags if attrs.get('id') == 'scope-change-message'], ['h3'])
                template = target.split('id="scope-change-message"', 1)[1].split('</section>', 1)[0]
                self.assertIn({'href': f'{name}#report', 'hreflang': lang}, Page(template).find('a'))

    def test_completion_report_returns_to_the_local_request_handoff(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                html = (ROOT / filename).read_text(encoding='utf-8')
                self.assertEqual(Page(html).find('html')[0]['lang'], lang)
                report = html.split('id="report"', 1)[1].split('</section>', 1)[0]
                href = guides.route(form, locale) + '#request-to-completion'
                scoped = [a for a in Page(report).find('a') if 'form-builder-planning-guide' in a['href']]
                self.assertEqual(scoped, [{'href': href, 'hreflang': lang}])
                self.assertEqual([a for a in Page(html).find('a')
                                  if 'form-builder-planning-guide' in a['href']], scoped)
                published = (ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8')
                for target in (guides.render(form, locale, self.models), published):
                    page = Page(target)
                    self.assertEqual(page.find('html')[0]['lang'], lang)
                    self.assertEqual([s['id'] for s in page.find('section')
                                      if s.get('id') == 'request-to-completion'], ['request-to-completion'])
                    handoff = target.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                    back = '/zion-app-network/' + filename + '#report'
                    self.assertEqual([a for a in Page(handoff).find('a') if a['href'] == back],
                                     [{'href': back, 'hreflang': lang}])

    def test_field_completion_step_opens_local_datacenter_review(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                steps = practice.split('<ol class="steps">', 1)[1].split('<li>')[1:]
                self.assertEqual(len(steps), 3)
                href = guides.route(request, locale) + '#review-handoff'
                expected = [{'href': href, 'hreflang': guides.UI[locale]['lang']}]
                self.assertEqual(Page(steps[-1]).find('a'), expected)
                self.assertEqual([a for a in Page(html).find('a') if a.get('href') == href], expected)
                target = Page((ROOT / guides.local_path(request, locale)).read_text())
                self.assertEqual(target.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'review-handoff'],
                                 ['review-handoff'])

    def test_datacenter_request_first_pt_step_links_to_the_copyable_email_template(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        target = '/pt/guias/preparar-chamado-de-campo/#modelo'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(guide, locale, self.models)
                practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                first_step = practice.split('<ol class="steps"><li>', 1)[1].split('</li>', 1)[0]
                matches = [a for a in Page(html).find('a') if a.get('href') == target]
                if locale == 'pt':
                    self.assertEqual(matches, [{'href': target, 'hreflang': 'pt-BR'}])
                    self.assertEqual(Page(first_step).find('a'), matches)
                    self.assertIn('>Copie o modelo de e-mail</a>', first_step)
                else:
                    self.assertEqual(matches, [])

    def test_datacenter_intake_opens_the_local_equipment_availability_example(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                base = guides.ORIGIN + '/zion-app-network/' + filename
                html = guides.render(guide, locale, self.models)
                scope = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(scope).find('a') if a['href'].startswith(base)],
                                 [{'href': base + '#equipment-availability-example', 'hreflang': lang}])
                dest = Page((ROOT / filename).read_text())
                self.assertEqual(dest.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in dest.find('section')
                                  if s.get('id') == 'equipment-availability-example'],
                                 ['equipment-availability-example'])

    def test_datacenter_intake_opens_the_local_free_discovery_questionnaire(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(guide, locale, self.models)
                intake = html.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                actions = [a for a in Page(intake).find('a') if '/discovery/' in a['href']]
                self.assertEqual(actions, [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                general = guide['locales'][locale].get('discoveryPath', f'/{locale}/discovery/')
                self.assertEqual(sum(a['href'] == general for a in Page(html).find('a')), 3)

    def test_quote_worksheet_app_links_open_the_full_local_catalog(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                html = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text()
                page = Page(html)
                self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                prefix = '' if locale == 'en' else f'/{locale}'
                catalog = f'{guides.ORIGIN}{prefix}/apps-network/'
                guides_page = f'{guides.ORIGIN}{prefix}/apps/'
                directory = f'{guides.ORIGIN}/zion-app-network/directory-{locale}.html'
                header = Page(html.split('</header>', 1)[0])
                related = Page(html.split('</header>', 1)[1])
                for region in (header, related):
                    hrefs = [a['href'] for a in region.find('a')]
                    self.assertEqual(hrefs.count(catalog), 1)
                    self.assertEqual(hrefs.count(directory), 1)
                    self.assertNotIn(guides_page, hrefs)

    def test_quote_evidence_separates_estimated_volume_from_written_minimum(self):
        copy = {
            'en': ('an estimate is not a minimum order', 'confirmed in writing'),
            'pt': ('estimativa não é pedido mínimo', 'confirmado por escrito'),
            'es': ('una estimación no es un pedido mínimo', 'confirmado por escrito'),
            'fr': ('une estimation ne fixe pas un minimum de commande', 'confirmé par écrit'),
            'de': ('Eine Schätzung ist keine Mindestabnahme', 'schriftlich bestätigten Mindestmenge'),
        }
        for locale, (distinction, confirmation) in copy.items():
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                page = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text(encoding='utf-8')
                evidence = page.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                article = evidence.split('<article aria-labelledby="quote-volume-estimate-title">', 1)[1].split('</article>', 1)[0]
                self.assertEqual(Page(page).find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(Page(article).find('h3'), [{'id': 'quote-volume-estimate-title'}])
                self.assertEqual(len(Page(article).find('p')), 1)
                self.assertEqual(Page(article).find('a') + Page(article).find('input') + Page(article).find('button'), [])
                self.assertIn('12 ', article)
                self.assertIn(distinction, article)
                self.assertIn(confirmation, article)

    def test_quote_cost_example_returns_to_matching_datacenter_preparation(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                worksheet = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text()
                example = worksheet.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                target = guides.route(request, locale) + '#prepare-quote'
                self.assertEqual(Page(example).find('a'), [
                    {'href': target, 'hreflang': guides.UI[locale]['lang']},
                    {'href': f'field-visit-handoff-2026{suffix}.html#assisted-installation',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example',
                     'hreflang': guides.UI[locale]['lang']},
                ])
                lifecycle = Page((ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8'))
                self.assertEqual(lifecycle.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(sum(s.get('id') == 'equipment-availability-example' for s in lifecycle.find('section')), 1)
                destination = (ROOT / guides.local_path(request, locale)).read_text()
                self.assertIn('id="prepare-quote"', destination)
                self.assertEqual(Page(destination).find('html')[0]['lang'], guides.UI[locale]['lang'])

    def test_quote_cost_example_links_to_the_local_second_technician_handoff(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                worksheet = f'field-quote-readiness-2026{suffix}.html'
                source = (ROOT / worksheet).read_text(encoding='utf-8')
                block = source.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                handoff = f'field-visit-handoff-2026{suffix}.html'
                href = handoff + '#assisted-installation'
                self.assertEqual([a for a in Page(block).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = (ROOT / handoff).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in Page(target).tags
                                  if attrs.get('id') == 'assisted-installation'], ['h2'])
                example = target.split('aria-labelledby="assisted-installation"', 1)[1].split('</section>', 1)[0]
                return_href = f'{guides.ORIGIN}/zion-app-network/{worksheet}#quote-cost-evidence-example'
                self.assertEqual(Page(example).find('a'), [{'href': return_href, 'hreflang': lang}])

    def test_catalog_replaces_retired_agent_article_with_local_pilot_privacy_checklist(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        suffix = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="start-here-{locale}"', 1)[1].split('</section>', 1)[0]
                filename = f'app-to-pilot-paths-2026{suffix[locale]}.html'
                path = f'/zion-app-network/{filename}'
                links = [a for a in Page(section).find('a') if filename in a['href']]
                self.assertEqual([a['href'] for a in links], [
                    guides.ORIGIN + path, path + '#pilot-privacy-title',
                ])
                self.assertEqual([a['hreflang'] for a in links], [guides.UI[locale]['lang']] * 2)
                self.assertNotIn('enterprise-ai-agent-risk-checklist', section)
                destination = Page((ROOT / filename).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertIn('pilot-privacy-title', [a.get('id') for a in destination.find('h2')])

    def test_mining_sample_review_returns_to_the_matching_resource_collection(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        mining = next(g for g in self.models if g['id'] == 'mining-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(mining, locale, self.models)
                sample = html.split('id="sample-coverage"', 1)[1].split('</section>', 1)[0]
                links = Page(sample).find('a')
                section_id = f'resource-path-{locale}'
                expected = guides.route(catalog, locale) + '#' + section_id
                self.assertEqual(len(links), 2)
                self.assertEqual(links[0], {'href': expected, 'hreflang': guides.UI[locale]['lang']})
                self.assertTrue(links[1]['href'].endswith('CATALOG-MINING.md'))
                self.assertEqual(links[1]['hreflang'], 'en')
                catalog_html = guides.render(catalog, locale, self.models)
                section = catalog_html.split(f'id="{section_id}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.route(mining, locale) + '#sample-coverage',
                              [a['href'] for a in Page(section).find('a')])

    def test_catalog_opens_the_local_worked_productivity_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        example = (ROOT / 'CATALOG-PRODUCTIVITY-REVIEW.md').read_text(encoding='utf-8')
        origin = 'https://ziontechgroup.com/zion-app-network/CATALOG-PRODUCTIVITY-REVIEW.html'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section_id = f'resource-path-{locale}'
                section = guides.render(catalog, locale, self.models).split(f'id="{section_id}"', 1)[1].split('</section>', 1)[0]
                collection_links = [a for a in Page(section).find('a') if a['href'].startswith(origin + '#')]
                self.assertEqual([a['href'] for a in collection_links],
                                 [f'{origin}#{locale}', f'{origin}#workflow-{locale}'])
                self.assertEqual([a['hreflang'] for a in collection_links], [guides.UI[locale]['lang']] * 2)
                anchor = f'<a id="workflow-{locale}"></a>'
                self.assertEqual(example.count(anchor), 1)

    def test_catalog_replaces_retired_mining_guide_with_local_sample_review(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        mining = next(g for g in self.models if g['id'] == 'mining-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = guides.render(catalog, locale, self.models)
                section = source.split(f'id="resource-path-{locale}"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if 'mining-' in a['href']]
                expected = guides.route(mining, locale) + '#sample-coverage'
                self.assertEqual(links, [{'href': expected, 'hreflang': guides.UI[locale]['lang']}])
                self.assertNotIn('mining-discovery-guide.html', source)
                page = guides.render(mining, locale, self.models)
                target = page.split('id="sample-coverage"', 1)[1].split('</section>', 1)[0]
                self.assertIn('L-08', target)
                self.assertIn('4/6', target)
                self.assertIn('CATALOG-MINING.md', page)

    def test_catalog_field_guides_open_the_local_rental_return_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        returns = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(returns, locale) + '#rental-kit'
                page = guides.render(catalog, locale, self.models)
                field = page.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(field).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(returns, locale, self.models)
                self.assertIn('C-03', target.split('id="rental-kit"', 1)[1].split('</section>', 1)[0])

    def test_catalog_operational_planning_opens_the_local_supplier_governance_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(q4, locale) + '#governance'
                page = guides.render(catalog, locale, self.models)
                section = page.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(q4, locale, self.models)
                self.assertIn('DOC-05', target.split('id="governance"', 1)[1].split('</section>', 1)[0])

    def test_industry_planning_returns_to_local_translated_collections(self):
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(industry, locale, self.models)
                fallback = html.split('id="browse-collections"', 1)[1].split('</section>', 1)[0]
                anchor = f'translated-collections-{locale}'
                href = guides.route(catalog, locale) + '#' + anchor
                self.assertEqual([(a['href'], a['hreflang']) for a in Page(fallback).find('a')], [(href, guides.UI[locale]['lang'])])
                target = guides.render(catalog, locale, self.models).split(f'id="{anchor}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.route(industry, locale) + '#planning-paths', [a['href'] for a in Page(target).find('a')])

    def test_catalog_collections_open_the_local_industry_planning_paths(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        industry = next(g for g in self.models if g['id'] == 'industry-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = guides.render(catalog, locale, self.models).split(f'id="translated-collections-{locale}"', 1)[1].split('</section>', 1)[0]
                destination = guides.route(industry, locale) + '#planning-paths'
                direct = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                paths = guides.render(industry, locale, self.models).split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a['hreflang'] for a in Page(paths).find('a')], [guides.UI[locale]['lang']] * 3)

    def test_operational_planning_pairs_sla_calculation_with_local_incident_evidence(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        guide = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                href = guides.ORIGIN + guides.route(guide, locale) + '#incident-evidence'
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                calculator_url = guides.ORIGIN + ('/' if locale == 'en' else f'/{locale}/') + 'sla-calculator/'
                calculator = [a for a in links if a['href'] == calculator_url]
                evidence = [a for a in links if a['href'] == href]
                self.assertEqual(len(calculator), 1)
                self.assertEqual(evidence, [{'href': href, 'hreflang': lang}])
                self.assertEqual(links.index(evidence[0]), links.index(calculator[0]) + 1)
                target_html = guides.render(guide, locale, self.models)
                target = Page(target_html)
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([x.get('id') for x in target.find('section')].count('incident-evidence'), 1)
                return_href = guides.route(catalog, locale) + f'#operational-planning-{locale}'
                evidence_html = target_html.split(
                    'id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                evidence_links = Page(evidence_html).find('a')
                return_link = {'href': return_href, 'hreflang': lang}
                self.assertEqual([a for a in evidence_links if a['href'] == return_href], [return_link])
                timing_fragment = 'tempos-do-incidente' if locale == 'pt' else 'incident-timing'
                timing_links = [a for a in evidence_links if a['href'].endswith('#' + timing_fragment)]
                self.assertEqual(len(timing_links), 1)
                self.assertEqual(evidence_links.index(return_link), evidence_links.index(timing_links[0]) + 1)
                self.assertEqual([x.get('id') for x in Page(html).find('section')].count(
                    f'operational-planning-{locale}'), 1)

    def test_operational_planning_opens_local_monthly_cost_comparison(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        planning = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = guides.ORIGIN + guides.route(planning, locale) + '#more-planning'
                section = guides.render(catalog, locale, self.models).split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                direct = [a for a in links if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                manual = [a for a in links if a['href'].endswith('/roi-calc/')]
                self.assertEqual(len(manual), 1)
                self.assertLess(links.index(manual[0]), links.index(direct[0]))
                costs = next(s for s in planning['locales'][locale]['sections'] if s['id'] == 'more-planning')
                target = guides.render(planning, locale, self.models).split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(costs['table']), target)

    def test_operational_planning_opens_local_shift_guidance(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        people = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                route = 'https://ziontechgroup.com' + guides.route(people, locale)
                direct = [a for a in Page(section).find('a') if a['href'] == route + '#people-planning']
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                collections = html.split(f'id="translated-collections-{locale}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(route, [a['href'] for a in Page(collections).find('a')])
                target = guides.render(people, locale, self.models).split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn('Shift Scheduler AI', target)
                self.assertIn('#planning-tools', target)

    def test_infrastructure_capacity_opens_local_planning_calculators(self):
        infra = next(g for g in self.models if g['id'] == 'infrastructure')
        calculator = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(calculator, locale) + '#planning-tools'
                html = guides.render(infra, locale, self.models)
                section = html.split('id="reliability"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(calculator, locale, self.models)
                self.assertIn('id="planning-tools"', target)

    def test_form_builder_rental_intake_uses_the_local_checkout_example(self):
        form_builder = next(g for g in self.models if g['id'] == 'form-builder-planning')
        rental = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(form_builder, locale, self.models)
                intake = html.split('id="return-intake"', 1)[1].split('</section>', 1)[0]
                self.assertIn('C-03', intake)
                self.assertEqual(len([a for a in Page(html).find('a') if a['href'] == '#return-intake']), 1)
                href = guides.route(rental, locale) + '#rental-kit'
                links = [a for a in Page(intake).find('a') if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in links], [guides.UI[locale]['lang']])
                rental_html = guides.render(rental, locale, self.models)
                kit = rental_html.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
                self.assertIn('C-03', kit)

    def test_green_energy_audit_opens_local_meter_reading_example(self):
        showcase = next(g for g in self.models if g['id'] == 'green-education')
        energy = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(energy, locale) + '#energy-water'
                page = guides.render(showcase, locale, self.models)
                section = page.split('id="energy"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertLess(section.index('Energy Audit Copilot'), section.index(destination))
                target = guides.render(energy, locale, self.models)
                example = target.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                self.assertIn('M-07', example)
                self.assertIn('M-12', example)

    def test_batch96_returns_to_the_local_q4_property_section(self):
        real_estate = next(g for g in self.models if g['id'] == 'real-estate')
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = guides.render(real_estate, locale, self.models)
                references = source.split('id="original-references"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(references).find('a') if 'network-q4-2026-showcase' in a['href']]
                expected = guides.ORIGIN + guides.route(q4, locale) + '#property'
                self.assertEqual(links, [{'href': expected, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual(len(Page(references).find('a')), 5)
                q4_html = guides.render(q4, locale, self.models)
                property_section = q4_html.split('id="property"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.ORIGIN + guides.route(real_estate, locale) + '#property-resources',
                              [a['href'] for a in Page(property_section).find('a')])

    def test_q4_property_link_opens_the_local_batch96_resources(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        property_guide = next(g for g in self.models if g['id'] == 'real-estate')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                route = guides.ORIGIN + guides.route(property_guide, locale)
                html = guides.render(q4, locale, self.models)
                section = html.split('id="property"', 1)[1].split('</section>', 1)[0]
                direct = [a for a in Page(section).find('a') if a['href'] == route + '#property-resources']
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                self.assertNotIn(route, [a['href'] for a in Page(section).find('a')])
                target = guides.render(property_guide, locale, self.models)
                self.assertIn('id="property-resources"', target)

    def test_q4_platform_opens_the_local_controlled_change_guide(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        reliability = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(reliability, locale) + '#controlled-change'
                page = guides.render(q4, locale, self.models)
                section = page.split('id="platform"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(reliability, locale, self.models)
                self.assertIn('id="controlled-change"', target)
                self.assertLess(section.index('Zion DevOps Automation'), section.index(destination))
                self.assertLess(section.index(destination), section.index('Zion Agents'))

    def test_q4_education_opens_the_local_pilot_decision_section(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        education = next(g for g in self.models if g['id'] == 'green-education')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                destination = 'https://ziontechgroup.com' + guides.route(education, locale) + '#pilot-decision'
                page = guides.render(q4, locale, self.models)
                section = page.split('id="education"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                target = guides.render(education, locale, self.models)
                self.assertIn('id="pilot-decision"', target)

    def test_field_catalog_opens_local_two_ticket_example_without_replacing_report(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                anchor = 'dois-chamados' if locale == 'pt' else 'two-tickets'
                base = 'https://ziontechgroup.com/zion-app-network/' + filename
                html = guides.render(catalog, locale, self.models)
                workflow = html.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(workflow).find('a')
                practice = f'{guides.ORIGIN}/zion-app-network/practice/field-{locale}.html'
                for href in (base + '#report', base + '#' + anchor, practice):
                    self.assertEqual([a['hreflang'] for a in links if a['href'] == href], [guides.UI[locale]['lang']])
                target = Page((ROOT / filename).read_text())
                self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == anchor], [anchor])
                source = (ROOT / filename).read_text()
                example = source.split(f'<section aria-labelledby="{anchor}">', 1)[1].split('</section>', 1)[0]
                href = f'catalog-navigation{suffix}.html#field-ticket-{locale}'
                self.assertEqual([a for a in Page(example).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertIn('https://ziontechgroup.com/pt/#instalacao-unidade-fita',
                              [a['href'] for a in Page(example).find('a')])

    def test_field_workflow_report_card_opens_the_local_copyable_template(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = {
            'en': 'Open the copyable report template',
            'pt': 'Abrir o modelo copiável do relatório',
            'es': 'Abrir la plantilla de informe para copiar',
            'fr': 'Ouvrir le modèle de compte rendu à copier',
            'de': 'Kopierbare Berichtsvorlage öffnen',
        }
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                base = f'{guides.ORIGIN}/zion-app-network/{filename}'
                rendered = guides.render(field, locale, self.models)
                published = (ROOT / guides.local_path(field, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    workflow = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                    links = [a for a in Page(workflow).find('a') if a['href'].startswith(base)]
                    self.assertEqual(links, [
                        {'href': base + '#report', 'hreflang': lang},
                        {'href': base + '#departure-example-title', 'hreflang': lang},
                    ])
                    self.assertIn(f'>{labels[locale]}</a>', workflow)
                target = (ROOT / filename).read_text(encoding='utf-8')
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                report = target.split('id="report"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(report).find('pre'), [{'aria-labelledby': 'report-title'}])

    def test_field_workflow_opens_local_departure_and_acceptance_example(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-service-completion-pack-2026' + suffix + '.html'
                href = 'https://ziontechgroup.com/zion-app-network/' + filename + '#departure-example-title'
                html = guides.render(field, locale, self.models)
                workflow = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                direct = [a for a in Page(workflow).find('a') if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                self.assertIn(href.split('#', 1)[0] + '#report', [a['href'] for a in Page(workflow).find('a')])
                target = Page((ROOT / filename).read_text())
                self.assertEqual([h['id'] for h in target.find('h3') if h.get('id') == 'departure-example-title'], ['departure-example-title'])

    def test_service_request_opens_local_written_evidence_request(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-documentation-readiness' + suffix + '.html'
                href = guides.ORIGIN + '/zion-app-network/' + filename + '#pedido-titulo'
                section = guides.render(request, locale, self.models).split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                direct = [a for a in links if a['href'] == href]
                self.assertEqual([a['hreflang'] for a in direct], [guides.UI[locale]['lang']])
                checklist = [a for a in links if 'operations-evidence-checklist' in a['href']]
                self.assertEqual(len(checklist), 1)
                self.assertLess(links.index(checklist[0]), links.index(direct[0]))
                target = Page((ROOT / filename).read_text())
                self.assertEqual([h['id'] for h in target.find('h2') if h.get('id') == 'pedido-titulo'], ['pedido-titulo'])

    def test_datacenter_quote_example_separates_waiting_and_a_return_visit(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        captions = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'prepare-quote')
                table = section['table']
                self.assertEqual(len(table['columns']), 2)
                self.assertEqual(len(table['rows']), 3)
                self.assertIn('PO', table['rows'][2][1])
                captions.add(table['caption'])
                lang = guides.UI[locale]['lang']
                name = f'field-quote-readiness-2026{suffix}.html'
                href = guides.ORIGIN + '/zion-app-network/' + name + '#quote-cost-evidence-example'
                block = guides.render(model, locale, self.models).split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), block)
                links = Page(block).find('a')
                self.assertEqual(links[0], {'href': href, 'hreflang': lang})
                self.assertEqual(links[1]['href'], href.split('#')[0])
                target = Page((ROOT / name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('id') for s in target.find('section')].count('quote-cost-evidence-example'), 1)
        self.assertEqual(len(captions), len(suffixes))

    def test_govtech_inspection_opens_the_local_field_documentation_example(self):
        govtech = next(g for g in self.models if g['id'] == 'govtech')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-documentation-readiness' + suffix + '.html'
                destination = 'https://ziontechgroup.com/zion-app-network/' + filename + '#report-handoff-example'
                html = guides.render(govtech, locale, self.models)
                section = html.split('id="operations"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertIn('id="report-handoff-example"', (ROOT / filename).read_text())

    def test_asset_return_links_to_the_local_destination_evidence_example(self):
        model = next(g for g in self.models if g['id'] == 'asset-return-verification')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'equipment-lifecycle-decision-guide-2026' + suffix + '.html'
                destination = '/zion-app-network/' + filename + '#equipment-destination-example'
                html = guides.render(model, locale, self.models)
                section = html.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertIn('id="equipment-destination-example"', (ROOT / filename).read_text())

    def test_project_planning_opens_the_portuguese_plans_without_english_fallback(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                expected_path = '/plans/' if locale == 'pt' else '/en/plans/'
                lang = 'pt-BR' if locale == 'pt' else 'en'
                html = guides.render(guide, locale, self.models)
                section = html.split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if a['href'].endswith('/plans/')]
                self.assertEqual([(a['href'], a['hreflang']) for a in links],
                                 [(guides.ORIGIN + expected_path, lang)])
                cards = section.split('<article class="card">')
                plan = next(card for card in cards if 'href="' + guides.ORIGIN + expected_path + '"' in card)
                self.assertEqual('class="language-note"' in plan, locale in {'es', 'fr', 'de'})

    def test_cost_example_links_to_a_local_operational_review_plan(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                prefix = '/' if locale == 'en' else f'/{locale}/'
                href = guides.ORIGIN + prefix + 'apps/operational-planning-tools.html#worked-example'
                html = guides.render(guide, locale, self.models)
                section = html.split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                self.assertEqual(len(links), 4)
                self.assertIn('roi-calculator/', links[0]['href'])
                self.assertTrue(links[1]['href'].endswith('/plans/'))
                self.assertEqual(links[2], {'href': href, 'hreflang': guides.UI[locale]['lang']})
                model = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                labels.add(model['resources'][2]['linkLabel'])
                finops = guides.ORIGIN + prefix + 'apps/finops-pilot-guide.html'
                self.assertEqual(links[3], {'href': finops, 'hreflang': guides.UI[locale]['lang']})
                resource = model['resources'][3]
                self.assertEqual(resource['language'], locale)
                self.assertIn(resource['linkLabel'], section)
                self.assertIn(guides.comparison_table(model['table']), section)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_planning_cost_example_compares_the_same_period_in_each_locale(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                table = section['table']
                self.assertEqual(len(table['rows']), 3)
                original, pilot, difference = table['rows']
                self.assertIn(str(10 * 40), original[2])
                self.assertIn(str(4 * 40 + 140), pilot[2])
                self.assertIn(str(10 * 40 - (4 * 40 + 140)), difference[2])
                captions.add(table['caption'])
                html = guides.render(guide, locale, self.models)
                costs = html.split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), costs)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_staffing_example_separates_weekly_capacity_from_peak_coverage(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'planning-tools')
                table = section['table']
                self.assertEqual(len(table['rows']), 2)
                self.assertEqual(table['rows'][0][1].count('40'), 2)
                captions.add(table['caption'])
                html = guides.render(guide, locale, self.models)
                planning = html.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), planning)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_calculator_model_cost_opens_local_pilot_stopping_example(self):
        planner = next(g for g in self.models if g['id'] == 'calculator-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'app-to-pilot-paths-2026' + suffix + '.html'
                destination = 'https://ziontechgroup.com/zion-app-network/' + filename + '#pilot-acceptance-example'
                html = guides.render(planner, locale, self.models)
                section = html.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(section).find('a') if a['href'] == destination]
                self.assertEqual([a['hreflang'] for a in actions], [guides.UI[locale]['lang']])
                self.assertIn('id="pilot-acceptance-example"', (ROOT / filename).read_text())

    def test_generic_resource_links_identify_each_card(self):
        for model in self.models:
            for locale in guides.LOCALES:
                ui = guides.UI[locale]
                html = guides.render(model, locale, self.models)
                links = Page(html).find('a')
                names = [a.get('aria-label') for a in links]
                for section in model['locales'][locale]['sections']:
                    for resource in section['resources']:
                        if resource.get('linkLabel', ui['open']) == ui['open']:
                            self.assertIn(ui['open'] + ': ' + resource['name'], names)
                        if resource.get('source'):
                            self.assertIn(ui['source'] + ': ' + resource['name'], names)
                self.assertEqual(html.count(guides.esc(ui['relatedText'])), 1)

    def test_service_request_uses_distinct_localized_handoff_and_report_actions(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        labels = {
            'en': ('Open the field visit checklist', 'Open the completion report'),
            'pt': ('Abrir o checklist da visita técnica', 'Abrir o relatório de conclusão'),
            'es': ('Abrir la lista de la visita técnica', 'Abrir el informe de finalización'),
            'fr': ('Ouvrir la liste de la visite technique', 'Ouvrir le compte rendu de réalisation'),
            'de': ('Checkliste für den Vor-Ort-Einsatz öffnen', 'Abschlussbericht öffnen'),
        }
        for locale, names in labels.items():
            with self.subTest(locale=locale):
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'review-handoff')
                html = guides.render(model, locale, self.models)
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                lang = guides.UI[locale]['lang']
                for resource, (stem, fragment), label in zip(
                    section['resources'][:2],
                    [('field-visit-handoff-2026', 'checklist-title'), ('field-service-completion-pack-2026', 'report')],
                    names,
                ):
                    filename = stem + suffix + '.html'
                    href = guides.ORIGIN + '/zion-app-network/' + filename + '#' + fragment
                    self.assertEqual(resource['href'], href)
                    tag = f'<a href="{href}" hreflang="{lang}">{guides.esc(label)}</a>'
                    self.assertEqual(html.count(tag), 1)
                    target = Page((ROOT / filename).read_text())
                    self.assertEqual(target.find('html')[0]['lang'], lang)
                    ids = [attrs.get('id') for _, attrs in target.tags]
                    self.assertEqual(ids.count(fragment), 1)

    def test_catalog_opens_the_local_free_discovery_questionnaire(self):
        guide = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                expected = '/discovery/' if locale == 'pt' else f'/{locale}/discovery/'
                rendered = guides.render(guide, locale, self.models)
                questionnaire = guides.ORIGIN + expected + '#dq'
                all_discovery = [a['href'] for a in Page(rendered).find('a')
                                 if urlsplit(a['href']).path.endswith('/discovery/')]
                self.assertEqual(all_discovery, [expected, questionnaire, expected, expected])
                start = rendered.split(f'id="start-here-{locale}"', 1)[1].split('</section>', 1)[0]
                actions = [a for a in Page(start).find('a')
                           if urlsplit(a['href']).path.endswith('/discovery/')]
                self.assertEqual(actions, [{'href': questionnaire, 'hreflang': guides.UI[locale]['lang']}])

    def test_catalog_starting_point_links_to_localized_pilot_planning(self):
        guide = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = 'https://ziontechgroup.com/zion-app-network/app-to-pilot-paths-2026' + suffix + '.html'
                section = guide['locales'][locale]['sections'][0]
                self.assertEqual(section['id'], 'start-here-' + locale)
                links = [item['href'] for item in section['resources']]
                self.assertEqual(links.count(href), 1)
                self.assertIn('app-selection-evidence-scorecard-2026', links[links.index(href) - 1])
                self.assertEqual(section['resources'][links.index(href)]['language'], locale)

    def test_catalog_field_workflow_opens_the_local_service_milestone_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                self.assertEqual(len(links), 10)
                self.assertIn('operations-evidence-checklist', links[2]['href'])
                self.assertEqual(links[3], {'href': guides.route(field, locale) + '#service-workflow',
                                            'hreflang': guides.UI[locale]['lang']})
                self.assertIn('field-documentation-readiness', links[4]['href'])
                workflow = guides.render(field, locale, self.models).split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                self.assertIn('SW-07', workflow)
                field_catalog_target = guides.route(catalog, locale) + f'#field-ticket-{locale}'
                return_links = [a for a in Page(workflow).find('a')
                                if a.get('href') == field_catalog_target]
                self.assertEqual(return_links, [{'href': field_catalog_target,
                                                  'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual(Page(workflow).find('a')[-1], return_links[0])

    def test_catalog_field_workflow_opens_the_locale_checklist_and_report(self):
        guide = next(g for g in self.models if g['id'] == 'catalog-navigation')
        labels = {
            'en': ('Open the field visit checklist', 'Open the completion report'),
            'pt': ('Abrir o checklist da visita técnica', 'Abrir o relatório de conclusão'),
            'es': ('Abrir la lista de la visita técnica', 'Abrir el informe de finalización'),
            'fr': ('Ouvrir la liste de la visite technique', 'Ouvrir le compte rendu de réalisation'),
            'de': ('Checkliste für den Vor-Ort-Einsatz öffnen', 'Abschlussbericht öffnen'),
        }
        for locale, names in labels.items():
            with self.subTest(locale=locale):
                step_id = f'field-ticket-{locale}'
                step = next(s for s in guide['locales'][locale]['sections'] if s['id'] == step_id)
                rendered = guides.render(guide, locale, self.models)
                entry = rendered.index(f'id="{step_id}"')
                section_html = rendered[entry:rendered.index('</section>', entry)]
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                lang = guides.UI[locale]['lang']
                workflow = [('field-visit-handoff-2026', 'checklist-title'), ('field-service-completion-pack-2026', 'report')]
                positions = []
                for (stem, fragment), label in zip(workflow, names):
                    filename = stem + suffix + '.html'
                    href = guides.ORIGIN + '/zion-app-network/' + filename + '#' + fragment
                    matching = [i for i, resource in enumerate(step['resources']) if resource['href'] == href]
                    self.assertEqual(len(matching), 1)
                    positions.append(matching[0])
                    if len(positions) == 2:
                        self.assertLess(*positions)
                    tag = f'<a href="{href}" hreflang="{lang}">{guides.esc(label)}</a>'
                    self.assertEqual(section_html.count(tag), 1)
                    target = Page((ROOT / filename).read_text())
                    self.assertEqual(target.find('html')[0]['lang'], lang)
                    self.assertEqual(sum(attrs.get('id') == fragment for _, attrs in target.tags), 1)

    def test_rental_kit_reconciles_the_same_four_items_in_each_language(self):
        guide = next(g for g in self.models if g['id'] == 'asset-return-verification')
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'rental-kit')
            rows = section['table']['rows']
            self.assertEqual([row[1:3] for row in rows], [[1, 1], [1, 1], [1, 0], [0, 0]])
            self.assertEqual([row[0].split()[-1] for row in rows[:3]], ['M-07', 'T-02', 'C-03'])
            self.assertEqual(section['resources'][0]['href'], guides.route(form, locale) + '#return-intake')
            html = guides.render(guide, locale, self.models)
            section_html = html.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
            page = Page(section_html)
            self.assertEqual(len(page.find('caption')), 1)
            self.assertCountEqual([th['scope'] for th in page.find('th')], ['col']*4 + ['row']*4)
            self.assertIn(guides.comparison_table(section['table']), section_html)
            self.assertIn('#rental-kit', [a['href'] for a in Page(html).find('a')])

    def test_form_builder_and_asset_return_have_localized_round_trip(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        asset_return = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                form_page = Page(guides.render(form, locale, self.models))
                asset_html = guides.render(asset_return, locale, self.models)
                asset_page = Page(asset_html)
                kit = asset_html.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
                form_destination = guides.route(form, locale) + '#return-intake'
                direct = [link for link in Page(kit).find('a') if link['href'] == form_destination]
                self.assertEqual([link['hreflang'] for link in direct], [guides.UI[locale]['lang']])
                self.assertIn('id="return-intake"', guides.render(form, locale, self.models))
                self.assertEqual(
                    [a['href'] for a in form_page.find('a') if 'asset-return-verification-guide' in a['href']],
                    [guides.route(asset_return, locale) + '#rental-kit', guides.route(asset_return, locale)],
                )
                self.assertEqual(
                    [a['href'] for a in asset_page.find('a') if 'form-builder-planning-guide' in a['href']],
                    [guides.route(form, locale) + '#return-intake'],
                )

    def test_field_and_reliability_guides_link_to_each_other_in_the_same_locale(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        reliability = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, destination in ((field, reliability), (reliability, field)):
                    page = Page(guides.render(source, locale, self.models))
                    expected = guides.route(destination, locale)
                    siblings = {guides.route(destination, other) for other in guides.LOCALES}
                    self.assertEqual(
                        [a['href'] for a in page.find('a') if a['href'] in siblings],
                        [expected],
                    )

    def test_service_request_and_asset_return_guides_link_in_the_same_locale(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        returns = next(g for g in self.models if g['id'] == 'asset-return-verification')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, destination in ((request, returns), (returns, request)):
                    page = Page(guides.render(source, locale, self.models))
                    sibling_routes = {guides.route(destination, other) for other in guides.LOCALES}
                    self.assertEqual(
                        [a['href'] for a in page.find('a') if a['href'] in sibling_routes],
                        [guides.route(destination, locale)],
                    )

    def test_infrastructure_and_sre_guides_link_in_the_same_locale(self):
        infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
        reliability = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, destination in ((infrastructure, reliability), (reliability, infrastructure)):
                    page = Page(guides.render(source, locale, self.models))
                    sibling_routes = {guides.route(destination, other) for other in guides.LOCALES}
                    self.assertEqual(
                        [a['href'] for a in page.find('a') if a['href'] in sibling_routes],
                        [guides.route(destination, locale)],
                    )

    def test_showcase_contact_cards_open_discovery_in_the_same_language(self):
        for model in self.models:
            if model['id'] not in {'q4-showcase', 'real-estate'}:
                continue
            for locale in guides.LOCALES:
                with self.subTest(guide=model['id'], locale=locale):
                    html = guides.render(model, locale, self.models)
                    routes = [
                        urlsplit(a['href']).path for a in Page(html).find('a')
                        if urlsplit(a['href']).path.endswith('/discovery/')
                    ]
                    self.assertEqual(routes, [f'/{locale}/discovery/'] * 4)
                    self.assertEqual(
                        [a['href'] for a in Page(html).find('a') if a['href'].startswith('mailto:')],
                        ['mailto:commercial@ziontechgroup.com'],
                    )

    def test_energy_pilot_and_people_energy_guides_link_in_the_same_locale(self):
        pilot = next(g for g in self.models if g['id'] == 'green-education')
        planning = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, target in ((pilot, planning), (planning, pilot)):
                    siblings = {guides.route(target, lang) for lang in guides.LOCALES}
                    hrefs = Page(guides.render(source, locale, self.models)).find('a')
                    self.assertEqual(
                        [a['href'] for a in hrefs if a['href'] in siblings],
                        [guides.route(target, locale)],
                    )

    def test_legal_review_and_form_planning_link_in_the_same_locale(self):
        legal = next(g for g in self.models if g['id'] == 'legal-ops')
        forms = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, target in ((legal, forms), (forms, legal)):
                    siblings = {guides.route(target, lang) for lang in guides.LOCALES}
                    links = Page(guides.render(source, locale, self.models)).find('a')
                    self.assertEqual(
                        [a['href'] for a in links if a['href'] in siblings],
                        [guides.route(target, locale)],
                    )

    def test_planning_guide_links_to_manual_cost_calculator_in_each_locale(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                prefix = '' if locale == 'en' else '/' + locale
                href = 'https://ziontechgroup.com' + prefix + '/roi-calc/'
                resources = guide['locales'][locale]['sections'][0]['resources']
                self.assertEqual(guide['locales'][locale]['sections'][0]['id'], 'planning-tools')
                self.assertEqual([r['href'] for r in resources].count(href), 1)
                self.assertEqual(resources[1]['href'], href)
                self.assertEqual(resources[1]['language'], locale)

    def test_q4_governance_starts_with_the_localized_self_assessment(self):
        guide = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                target = 'https://ziontechgroup.com' + ('' if locale == 'en' else '/' + locale) + '/ai-governance-checklist/'
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'governance')
                self.assertEqual([r['href'] for r in section['resources']].count(target), 1)
                self.assertEqual(section['resources'][0]['href'], target)
                self.assertEqual(section['resources'][0]['language'], locale)

    def test_govtech_and_people_planning_link_back_in_the_same_locale(self):
        govtech = next(g for g in self.models if g['id'] == 'govtech')
        people = next(g for g in self.models if g['id'] == 'people-energy')
        self.assertFalse(govtech.get('legacyLinks'))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for source, target in ((govtech, people), (people, govtech)):
                    html = guides.render(source, locale, self.models)
                    related = html.split('<nav class="related"', 1)[1].split('</nav>', 1)[0]
                    target_href = guides.route(target, locale)
                    self.assertEqual([a['href'] for a in Page(related).find('a')].count(target_href), 1)

    def test_govtech_services_link_to_localized_intake_planning(self):
        guide = next(g for g in self.models if g['id'] == 'govtech')
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = '/zion-app-network/form-builder-planning-guide' + suffix + '.html#starting-point'
                services = guide['locales'][locale]['sections'][0]
                self.assertEqual(services['id'], 'services')
                self.assertEqual([a['href'] for a in services['resources']].count(href), 1)
                self.assertEqual(services['resources'][1]['href'], href)
                self.assertEqual(services['resources'][1]['language'], locale)
                self.assertEqual(form['locales'][locale]['sections'][0]['id'], 'starting-point')

    def test_q4_energy_links_to_matching_locale_meter_readings(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        meter = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(q4, locale, self.models)
                section = html.split('id="energy"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                href = guides.ORIGIN + guides.route(meter, locale) + '#energy-water'
                self.assertEqual(len(links), 7)
                self.assertEqual(links[-2]['href'], 'https://ziontechgroup.com/energy-audit-copilot/')
                self.assertEqual(links[-1], {'href': href, 'hreflang': guides.UI[locale]['lang']})
                dest = guides.render(meter, locale, self.models)
                example = dest.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                self.assertIn('420 kWh', example)
                self.assertIn('330 kWh', example)

    def test_green_energy_reports_missing_readings_without_claiming_savings(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                energy = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'energy')
                table = energy['table']
                captions.add(table['caption'])
                self.assertEqual(len(table['rows']), 3)
                self.assertIn('120, 118', table['rows'][0][1])
                for number in ('116', '117', '0 kWh'):
                    self.assertIn(number, table['rows'][1][1])
                self.assertRegex(table['rows'][2][1], r'\b2\D+3\b')
                html = guides.render(guide, locale, self.models)
                section = html.split('id="energy"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                parser = Page(section)
                self.assertEqual(parser.find('th'), [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 3)
                self.assertEqual([a['href'] for a in parser.find('a')],
                                 [resource['href'] for resource in energy['resources']])
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_green_education_pilot_reports_rubric_and_review_coverage_separately(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                education = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'education')
                table = education['table']
                captions.add(table['caption'])
                self.assertEqual(len(table['rows']), 4)
                self.assertTrue(table['rows'][2][1].startswith('4'))
                final_row = table['rows'][-1][1]
                for number in ('12/16', '16/20', '75', '80'):
                    self.assertIn(number, final_row)
                html = guides.render(guide, locale, self.models)
                section = html.split('id="education"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                self.assertEqual(Page(section).find('th'),
                                 [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 4)
        self.assertEqual(len(captions), len(guides.LOCALES))

    def test_green_education_exposes_the_localized_pilot_stop_example(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = '/zion-app-network/app-to-pilot-paths-2026' + suffix + '.html#pilot-acceptance-example'
                sections = guide['locales'][locale]['sections']
                self.assertEqual([section['id'] for section in sections], ['energy', 'education', 'pilot-decision'])
                self.assertEqual([r['href'] for r in sections[-1]['resources']], [href])
                self.assertEqual(sections[-1]['resources'][0]['language'], locale)

    def test_field_decisions_prefers_portuguese_plans_when_available(self):
        module = importlib.util.spec_from_file_location('visit', ROOT / 'scripts/render_field_visit.py')
        visit = importlib.util.module_from_spec(module)
        module.loader.exec_module(visit)
        labels = {'en': 'Plans', 'pt': 'Planos', 'es': 'Planes en inglés',
                  'fr': 'Offres en anglais', 'de': 'Angebote auf Englisch'}
        for locale, label in labels.items():
            with self.subTest(locale=locale):
                href, lang = ('/plans/', 'pt-BR') if locale == 'pt' else ('/en/plans/', 'en')
                source = ROOT / visit.route(locale).removeprefix('/zion-app-network/')
                for html in (source.read_text(encoding='utf-8'), visit.render(locale)):
                    footer = html.split('<footer>', 1)[1].split('</footer>', 1)[0]
                    self.assertEqual([a for a in Page(footer).find('a') if a['href'].endswith('/plans/')],
                                     [{'href': href, 'hreflang': lang}])
                    self.assertIn(f'>{label}</a>', footer)

    def test_field_decisions_and_all_six_apps_preserve_language(self):
        module = importlib.util.spec_from_file_location('visit', ROOT / 'scripts/render_field_visit.py')
        visit = importlib.util.module_from_spec(module)
        module.loader.exec_module(visit)
        visit.build(check=True)
        field = next(g for g in self.models if g['id'] == 'field-service')
        for locale in guides.LOCALES:
            collection = visit.route(locale)
            landing = ROOT / ('index.html' if locale == 'en' else f'home-{locale}.html')
            self.assertIn(collection, [a['href'] for a in Page(landing.read_text()).find('a')])
            guide = Page(guides.render(field, locale, self.models))
            hub = Page(visit.render(locale))
            self.assertEqual(hub.find('html')[0]['lang'], guides.UI[locale]['lang'])
            self.assertIn(collection, [a['href'] for a in guide.find('a')])
            routes = {visit.route(locale, app) for app in visit.ORDER}
            self.assertEqual(len(routes), 6)
            self.assertTrue(routes <= {a['href'] for a in hub.find('a')})
            for app in visit.ORDER:
                path = visit.route(locale, app)
                entries = [a for a in guide.find('a') if a['href'] == guides.ORIGIN + path]
                self.assertEqual([a['hreflang'] for a in entries], [guides.UI[locale]['lang']])
                self.assertTrue(entries[0]['aria-label'].startswith(guides.UI[locale]['open']))
                page = Page(visit.render(locale, app))
                self.assertEqual(len(page.find('input')), 3)
                hrefs = {a['href'] for a in page.find('a')}
                self.assertTrue((routes - {path}) | {collection} <= hrefs)
                self.assertEqual({a['href'] for a in page.find('a') if 'lang' in a},
                                 {visit.route(lang, app) for lang in guides.LOCALES})

    def test_original_app_destinations_survive_in_every_language(self):
        for model in self.models:
            if model['id'] not in self.original:
                continue
            for locale in guides.LOCALES:
                hrefs={a['href'] for a in Page(guides.render(model,locale,self.models)).find('a')}
                expected = set(self.original[model['id']])
                if locale != 'en' and model['id'] in ('infrastructure', 'calculator-planning'):
                    for slug in ('ai-capacity-planner', 'ai-infrastructure-monitor'):
                        route = guides.ORIGIN + '/' + slug + '/'
                        if route in expected:
                            expected.remove(route)
                            expected.add(route + locale + '/')
                if model['id'] == 'field-service':
                    q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
                    # Keep the same six field applications in their published language.
                    if locale != 'en':
                        for slug in ('field-service-dispatch-ai', 'fe-ticket-triage', 'technician-scheduler-ai',
                                     'field-workforce-analytics', 'onsite-support-copilot', 'service-sla-tracker'):
                            path = guides.ORIGIN + '/' + slug + '/'
                            expected.remove(path)
                            expected.add(path + locale + '/')
                    # The Q4 resource survives as the exact equivalent in the visitor's language.
                    expected.remove('https://ziontechgroup.com' + guides.route(q4, 'en'))
                    expected.add('https://ziontechgroup.com' + guides.route(q4, locale))
                    # The homepage resource also survives in its canonical locale.
                    expected.remove(guides.ORIGIN)
                    expected.add(guides.ORIGIN + '/' + locale + '/')
                    # The former directory resource opens the actual localized planning section.
                    expected.remove(guides.ORIGIN + '/zion-app-network/')
                    expected.add('/zion-app-network/directory-' + locale + '.html#service-planning-title')
                self.assertTrue(expected <= hrefs, (model['id'], locale))

    def test_published_files_have_reciprocal_metadata_and_accessible_structure(self):
        for model in self.models:
            for locale in guides.LOCALES:
                text=(ROOT/guides.local_path(model,locale)).read_text()
                self.assertEqual(text,guides.render(model,locale,self.models),'Generated file differs from its model')
                p=Page(text)
                self.assertEqual(p.find('html')[0]['lang'],guides.UI[locale]['lang'])
                self.assertEqual(len(p.find('h1')),1)
                self.assertEqual(len(p.find('main')),1)
                self.assertEqual(p.find('main')[0]['id'],'main')
                ids=[a['id'] for _,a in p.tags if 'id' in a]
                self.assertEqual(len(ids),len(set(ids)))
                self.assertEqual([a['href'] for a in p.find('link') if a.get('rel')=='canonical'],[guides.ORIGIN+guides.route(model,locale)])
                alt={a['hreflang']:a['href'] for a in p.find('link') if a.get('rel')=='alternate'}
                self.assertEqual(len(alt),6)
                for target in guides.LOCALES:
                    self.assertEqual(alt[guides.UI[target]['lang']],guides.ORIGIN+guides.route(model,target))
                    self.assertTrue((ROOT/guides.local_path(model,target)).is_file())
                for anchor in p.find('a'):
                    if anchor['href'].startswith('#'):
                        self.assertIn(anchor['href'][1:],ids)
                self.assertFalse(p.find('form') or p.find('iframe'))
                scripts = [s for s in p.find('script') if s.get('type') != 'application/ld+json']
                if model['id'] == 'industry-planning':
                    self.assertEqual(scripts, [{'defer': None, 'src': '/zion-app-network/assets/preserve-planning-paths.js'}])
                elif model['id'] == 'asset-return-verification':
                    self.assertEqual(scripts, [{'defer': None, 'src': '/zion-app-network/assets/preserve-return-guide.js'}])
                else:
                    self.assertEqual(scripts, [])
                return_nav = [nav for nav in p.find('nav') if 'data-preserve-return-guide' in nav]
                if model['id'] == 'asset-return-verification':
                    self.assertEqual(len(return_nav), 1)
                    self.assertEqual(return_nav[0].get('class'), 'wrap languages')
                    self.assertTrue({'rental-kit', 'verify-return'} <= set(ids))
                else:
                    self.assertEqual(return_nav, [])

    def test_calculator_guide_explains_the_capacity_demo_growth_rates(self):
        model = next(guide for guide in self.models if guide['id'] == 'calculator-planning')
        expected_terms = {
            'en': ('25% annual VM growth', 'storage at 30%', 'bandwidth at 20%', '98 VMs, 44 TB and 17 Gbit/s'),
            'pt': ('25% de crescimento anual das máquinas virtuais', '30% ao armazenamento', '20% à banda', '98 máquinas, 44 TB e 17 Gbit/s'),
            'es': ('25 % de crecimiento anual para las máquinas virtuales', '30 % al almacenamiento', '20 % al ancho de banda', '98 máquinas, 44 TB y 17 Gbit/s'),
            'fr': ('25 % de croissance annuelle pour les machines virtuelles', '30 % au stockage', '20 % à la bande passante', '98 machines, 44 To et 17 Gbit/s'),
            'de': ('25 % jährliches Wachstum für virtuelle Maschinen', '30 % für Speicher', '20 % für Bandbreite', '98 Maschinen, 44 TB und 17 Gbit/s'),
        }
        for locale, terms in expected_terms.items():
            with self.subTest(locale=locale):
                href = guides.ORIGIN + '/ai-capacity-planner/' + (f'{locale}/' if locale != 'en' else '')
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for page in (rendered, published):
                    planning = page.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                    cards = [card for card in planning.split('</article>') if f'href="{href}"' in card]
                    self.assertEqual(len(cards), 1)
                    for term in terms:
                        self.assertIn(term, cards[0])

    def test_form_planning_rehearsal_includes_the_duplicate_acceptance_case(self):
        model = next(guide for guide in self.models if guide['id'] == 'form-builder-planning')
        one_task = {
            'en': 'only one task',
            'pt': 'só deve haver uma tarefa',
            'es': 'una sola tarea',
            'fr': 'sans qu’une seconde tâche soit créée',
            'de': 'nur eine Aufgabe',
        }
        for locale, proof in one_task.items():
            with self.subTest(locale=locale):
                local = model['locales'][locale]
                acceptance = next(s for s in local['sections'] if s['id'] == 'starting-point')['table']
                identifiers = [row[0].split(' · ')[0] for row in acceptance['rows']]
                self.assertEqual(identifiers, ['R-01', 'R-02', 'R-01'])
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                    steps, example = practice.split('<div class="example">', 1)
                    self.assertEqual(re.findall(r'R-0[12]', steps), identifiers)
                    self.assertIn(proof, example)
                    self.assertIn('R-02', example)
                    self.assertGreaterEqual(example.count('R-01'), 2)

    def test_storage_maintenance_closing_cta_opens_the_local_questionnaire(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        overviews = {'en': '/en/discovery/', 'pt': '/discovery/', 'es': '/es/discovery/',
                     'fr': '/fr/discovery/', 'de': '/de/discovery/'}
        self.assertEqual([g['id'] for g in self.models if g.get('directDiscoveryCta')],
                         ['storage-maintenance'])
        for locale, overview in overviews.items():
            with self.subTest(locale=locale):
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    closing = html.split('<section class="section discovery"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a['href'] for a in Page(closing).find('a') if a.get('class') == 'button'],
                                     [overview + '#dq'])
                    for shell in ('header', 'footer'):
                        outer = html.split(f'<{shell}>', 1)[1].split(f'</{shell}>', 1)[0]
                        self.assertEqual([a['href'] for a in Page(outer).find('a') if '/discovery/' in a['href']],
                                         [overview])
                    brief = html.split('id="maintenance-brief"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a['href'] for a in Page(brief).find('a') if '/discovery/' in a['href']],
                                     [guides.ORIGIN + overview + '#dq'])

    def test_shared_navigation_and_crosslinks_keep_the_selected_language(self):
        for model in self.models:
            for locale in guides.LOCALES:
                p=Page(guides.render(model,locale,self.models))
                hrefs={a['href'] for a in p.find('a')}
                prefix='/' if locale=='en' else '/'+locale+'/'
                expected_catalog = prefix + ('apps-network/' if model['id'] in {'catalog-navigation', 'asset-return-verification', 'form-builder-planning', 'service-request', 'field-service', 'calculator-planning', 'reliability-sre', 'govtech', 'infrastructure', 'q4-showcase', 'real-estate', 'green-education', 'legal-ops', 'people-energy', 'industry-planning', 'mining-planning', 'storage-maintenance'} else 'apps/')
                self.assertEqual(sum(a['href'] == expected_catalog for a in p.find('a')), 3)
                if model['id'] in {'catalog-navigation', 'asset-return-verification', 'form-builder-planning', 'service-request', 'field-service', 'calculator-planning', 'reliability-sre', 'govtech', 'infrastructure', 'q4-showcase', 'real-estate', 'green-education', 'legal-ops', 'people-energy', 'industry-planning', 'mining-planning', 'storage-maintenance'}:
                    self.assertNotIn(prefix + 'apps/', hrefs)
                self.assertEqual([a['href'] for a in p.find('a') if a.get('class') == 'brand'], [f'/{locale}/'])
                english_discovery = locale == 'en' and model['id'] in {'service-request', 'catalog-navigation', 'asset-return-verification'}
                discovery_path = model['locales'][locale].get('discoveryPath', f'/{locale}/discovery/')
                if english_discovery:
                    self.assertEqual(discovery_path, '/en/discovery/')
                self.assertIn(discovery_path,hrefs)
                anchors = p.find('a')
                contextual = []
                if model['id'] == 'form-builder-planning':
                    start = guides.render(model, locale, self.models).split('id="starting-point"', 1)[1].split('</section>', 1)[0]
                    contextual = [a for a in Page(start).find('a') if a['href'] == discovery_path]
                    self.assertEqual(len(contextual), 1)
                shared_overview_links = 2 if model['id'] == 'storage-maintenance' else 3
                self.assertEqual(sum(a['href'] == discovery_path for a in anchors) - len(contextual), shared_overview_links)
                if locale == 'en':
                    self.assertNotIn('/discovery/',hrefs)
                if english_discovery:
                    # The datacenter intake targets the questionnaire, not the landing page.
                    exact_discovery = guides.ORIGIN + discovery_path
                    if model['id'] in {'service-request', 'catalog-navigation'}:
                        self.assertNotIn(exact_discovery, hrefs)
                        exact_discovery += '#dq'
                    absolute_links = [a.get('hreflang') for a in anchors if a['href'] == exact_discovery]
                    expected = [] if model['id'] == 'asset-return-verification' else ['en']
                    self.assertEqual(absolute_links, expected)
                    self.assertTrue({'/discovery/',guides.ORIGIN+'/discovery/'}.isdisjoint(hrefs))
                self.assertIn('/zion-app-network/directory-'+locale+'.html',hrefs)
                for sibling in self.models:
                    if sibling['id']!=model['id'] and (sibling.get('showInRelatedGuides', True) or sibling['id'] in model.get('relatedGuideIds', [])):
                        self.assertIn(guides.route(sibling,locale),hrefs)

    def test_meter_baseline_opens_the_local_missing_reading_example(self):
        people = next(g for g in self.models if g['id'] == 'people-energy')
        energy = next(g for g in self.models if g['id'] == 'green-education')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                html = guides.render(people, locale, self.models)
                source = html.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                target_href = guides.route(energy, locale) + '#energy'
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == target_href],
                                 [{'href': target_href, 'hreflang': lang}])
                self.assertEqual(len(Page(source).find('article')), 6)
                self.assertEqual(len(Page(source).find('table')), 1)
                dest = guides.render(energy, locale, self.models)
                self.assertEqual(Page(dest).find('html')[0]['lang'], lang)
                target = dest.split('id="energy"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(len(Page(target).find('table')), 1)
                back = guides.ORIGIN + guides.route(people, locale) + '#energy-water'
                self.assertEqual([a['href'] for a in Page(target).find('a')].count(back), 1)

    def test_preserved_portuguese_paths_and_new_family_discovery(self):
        ids={'reliability-sre','people-energy','q4-showcase','real-estate'}
        hub=next(g for g in self.models if g['id']=='catalog-navigation')
        for locale in guides.LOCALES:
            hub_links={a['href'] for a in Page(guides.render(hub,locale,self.models)).find('a')}
            for model in self.models:
                if model['id'] not in ids:
                    continue
                self.assertIn(guides.ORIGIN+guides.route(model,locale),hub_links)
                self.assertFalse(model['showInRelatedGuides'])
                self.assertTrue(ids<=set(model['relatedGuideIds']))
                if model['id'] in {'q4-showcase','real-estate'}:
                    self.assertTrue(guides.route(model,'pt').endswith('-pt.html'))

    def test_unknown_language_and_contact_links_have_no_false_hreflang(self):
        for model in self.models:
            for locale in guides.LOCALES:
                text=guides.render(model,locale,self.models)
                anchors=Page(text).find('a')
                for section in model['locales'][locale]['sections']:
                    for resource in section['resources']:
                        if resource.get('language')!='und' and not resource['href'].startswith('mailto:'):
                            continue
                        matches=[a for a in anchors if a['href']==resource['href']]
                        self.assertTrue(matches)
                        self.assertTrue(all('hreflang' not in a for a in matches))
                        if resource.get('language')=='und' and not resource['href'].startswith('mailto:'):
                            self.assertIn(guides.UI[locale]['unverifiedLanguage'],text)
                for card in text.split('<article class="card">')[1:]:
                    card=card.split('</article>',1)[0]
                    if 'mailto:' in card:
                        self.assertNotIn('language-note',card)

    def test_every_internal_network_destination_exists(self):
        for model in self.models:
            for locale in guides.LOCALES:
                for anchor in Page(guides.render(model,locale,self.models)).find('a'):
                    url=urlsplit(anchor['href'])
                    if url.netloc not in ('','ziontechgroup.com') or not url.path.startswith('/zion-app-network/'):
                        continue
                    path=ROOT/url.path.removeprefix('/zion-app-network/')
                    if url.path.endswith('/'):
                        path=path/'index.html'
                    if not path.is_file() and path.suffix=='.html':
                        path=path.with_suffix('.md')
                    self.assertTrue(path.is_file(),(model['id'],locale,anchor['href']))

    def test_text_is_escaped_and_unsafe_urls_are_rejected(self):
        original=self.models[0]
        model=copy.deepcopy(original)
        model['locales']['en']['intro']='<img src=x onerror=alert(1)> & "test"'
        text=guides.render(model,'en',self.models)
        self.assertIn('&lt;img src=x onerror=alert(1)&gt;',text)
        self.assertNotIn('<img src=x',text)
        self.assertEqual(guides.valid_href('mailto:commercial@ziontechgroup.com'),'mailto:commercial@ziontechgroup.com')
        for url in ('javascript:alert(1)','//example.com/','https://example.com/unverified','mailto:unapproved@example.com'):
            with self.assertRaises(ValueError):
                guides.valid_href(url)

    def test_discovery_copy_does_not_reintroduce_price_or_delivery_guarantees(self):
        for model in self.models:
            for locale in guides.LOCALES:
                text=guides.render(model,locale,self.models).lower()
                for claim in ('$99','710+','830+','850+','890+','160+','instant dual','same-day follow-up'):
                    self.assertNotIn(claim,text)

    def test_handoff_sample_connects_to_local_destination_evidence(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text()
                target_name = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                href = target_name + '#equipment-destination-example'
                sample = source.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1].split('</aside>', 1)[0]
                self.assertEqual(source.count(f'href="{href}"'), 1)
                request = f'field-documentation-readiness{suffix}.html#pedido-titulo'
                self.assertEqual(Page(sample).find('a'), [
                    {'href': request, 'hreflang': lang}, {'href': href, 'hreflang': lang},
                ])
                target = Page((ROOT / target_name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual(sum(section.get('id') == 'equipment-destination-example'
                                     for section in target.find('section')), 1)


    def test_part_delivery_handoff_opens_local_written_evidence_request(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text(encoding='utf-8')
                sample = source.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1]
                sample = sample.split('</aside>', 1)[0]
                filename = f'field-documentation-readiness{suffix}.html'
                href = filename + '#pedido-titulo'
                self.assertEqual([a for a in Page(sample).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': lang}])
                self.assertEqual([a['href'] for a in Page(source).find('a')].count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in target.tags if attrs.get('id') == 'pedido-titulo'], ['h2'])

    def test_destination_evidence_returns_to_the_local_visit_handoff_example(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source_name = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                source = (ROOT / source_name).read_text()
                handoff_name = f'field-visit-handoff-2026{suffix}.html'
                href = handoff_name + '#sample-handoff'
                self.assertEqual(source.count(f'href="{href}"'), 1)
                section = source.split('id="equipment-destination-example"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(section).find('a'), [
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                ])
                handoff = (ROOT / handoff_name).read_text()
                self.assertEqual(Page(handoff).find('html')[0]['lang'], lang)
                heading = [attrs for attrs in Page(handoff).find('h2') if attrs.get('id') == 'sample-handoff']
                self.assertEqual(heading, [{'id': 'sample-handoff', 'tabindex': '-1'}])
                sample = handoff.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1].split('</aside>', 1)[0]
                self.assertIn({'href': source_name + '#equipment-destination-example', 'hreflang': lang},
                              Page(sample).find('a'))


    def test_operations_hub_maintenance_card_opens_local_controlled_change(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                hub = (ROOT / f'app-network-operations-reliability-2026{suffix}.html').read_text()
                sre = f'app-network-batch57-sept27{suffix}.html'
                href = sre + '#controlled-change'
                self.assertEqual(hub.count(f'href="{href}"'), 1)
                card = hub.split('<div class="grid">', 1)[1].split('</article>', 3)[2]
                links = Page(card).find('a')
                self.assertEqual([a for a in links if a['href'].endswith('#controlled-change')],
                                 [{'href': href, 'hreflang': lang}])
                self.assertIn({'href': f'app-network-batch77-oct04{suffix}.html#reliability', 'hreflang': lang}, links)
                target = Page((ROOT / sre).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual(sum(s.get('id') == 'controlled-change' for s in target.find('section')), 1)


    def test_data_analytics_showcase_navigation_labels_match_locale(self):
        expected = {
            'en': ('❓ Natural-Language Q&A Agent', '📤 Push Insights & Alerts',
                   'Live app →', 'Repo', 'Part of the Zion AI App Network'),
            'pt': ('❓ Perguntas em linguagem natural', '📤 Insights e alertas automáticos',
                   'Abrir aplicativo →', 'Repositório', 'Parte da rede de aplicativos de IA da Zion'),
            'es': ('❓ Preguntas en lenguaje natural', '📤 Análisis y alertas automáticos',
                   'Abrir aplicación →', 'Repositorio', 'Parte de la red de aplicaciones de IA de Zion'),
            'fr': ('❓ Questions en langage naturel', '📤 Analyses et alertes automatiques',
                   'Ouvrir l’application →', 'Dépôt GitHub', 'Fait partie du réseau d’applications d’IA de Zion'),
            'de': ('❓ Fragen in natürlicher Sprache', '📤 Automatische Analysen und Warnmeldungen',
                   'App öffnen →', 'Repository', 'Teil des KI-App-Netzwerks von Zion'),
        }
        app = 'https://ziontechgroup.com/ai-data-analytics/'
        repo = 'https://github.com/Zion-support/zion-ai-data-analytics'
        for locale, (first, second, app_label, repo_label, footer) in expected.items():
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-' + locale
                source = (ROOT / f'app-network-ai-data-analytics-2026{suffix}.html').read_text()
                self.assertEqual(Page(source).find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(source.count(f'<h2>{first}</h2>'), 1)
                self.assertEqual(source.count(f'<h2>{second}</h2>'), 1)
                self.assertEqual(source.count(f'<a href="{app}">{app_label}</a>'), 6)
                self.assertEqual(source.count(f'<a href="{repo}">{repo_label}</a>'), 6)
                self.assertIn(f' · {footer}</footer>', source)


    def test_scorecard_stop_rule_opens_the_localized_pilot_acceptance_example(self):
        suffixes = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        base = "https://ziontechgroup.com/zion-app-network/"
        for lang, suffix in suffixes.items():
            with self.subTest(locale=lang):
                scorecard = (ROOT / f"app-selection-evidence-scorecard-2026{suffix}.html").read_text(encoding="utf-8")
                guide_name = f"app-to-pilot-paths-2026{suffix}.html"
                target = Page((ROOT / guide_name).read_text(encoding="utf-8"))
                href = f"{base}{guide_name}#pilot-acceptance-example"
                fragment = scorecard.split('<label for="criterion-4">', 1)[1].split("</div>", 1)[0]
                self.assertIn('id="criterion-4-example"', fragment)
                self.assertEqual(Page(fragment).find("a"), [{"href": href, "hreflang": lang}])
                self.assertEqual(Page(scorecard).find("html")[0]["lang"], lang)
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual(sum(s.get("id") == "pilot-acceptance-example" for s in target.find("section")), 1)
                example = (ROOT / guide_name).read_text(encoding="utf-8").split('id="pilot-acceptance-example"', 1)[1].split("</section>", 1)[0]
                reverse = f"/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html#criterion-4"
                self.assertEqual([a for a in Page(example).find("a") if a["href"].endswith("#criterion-4")],
                                 [{"href": reverse, "hreflang": lang}])
                self.assertEqual(sum(s.get("id") == "criterion-4" for s in Page(scorecard).find("select")), 1)


if __name__=='__main__':
    unittest.main()
