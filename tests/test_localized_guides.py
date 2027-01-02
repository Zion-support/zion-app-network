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

    def test_subscription_renewal_generator_matches_five_published_files(self):
        spec = importlib.util.spec_from_file_location("subscription_guide", ROOT / "gen_roi.py")
        generator = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(generator)
        self.assertEqual(list(generator.PAGES), ["en", "pt", "es", "fr", "de"])
        for code in generator.PAGES:
            with self.subTest(code=code):
                suffix = "" if code == "en" else "-" + code
                name = f"app-network-saas-optimization-2026{suffix}.html"
                self.assertEqual(generator.render(code), (ROOT / name).read_text(encoding="utf-8"))

    def test_reporting_sections_open_the_same_language_roi_calculator(self):
        page = (ROOT / 'reporting-resources.html').read_text(encoding='utf-8')
        base = 'https://ziontechgroup.com/roi-calculator/'
        for code, lang, label in [["en","en","Open the ROI Calculator"],["pt","pt-BR","Abrir a calculadora de ROI"],["es","es","Abrir la calculadora de ROI"],["fr","fr","Ouvrir le calculateur de retour sur investissement"],["de","de","ROI-Rechner öffnen"]]:
            with self.subTest(locale=code):
                section = page.split(f'<section id="{code}" lang="{lang}" tabindex="-1" aria-labelledby="reporting-{code}-title">', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(section).find('h2'), [{'id': f'reporting-{code}-title'}])
                destination = base if code == 'en' else base + code + '/'
                links = Page(section).find('a')
                self.assertEqual([a for a in links if a.get('href', '').startswith(base)],
                                 [{'href': destination, 'hreflang': lang}])
                self.assertIn(f'>{label}</a>', section)
                discovery = f'https://ziontechgroup.com/{code}/discovery/'
                self.assertEqual(links, [
                    {'href': destination, 'hreflang': lang},
                    {'href': discovery},
                ])
                notes = [p for p in Page(section).find('p') if 'data-reporting-comparison-note' in p]
                self.assertEqual(len(notes), 1)

    def test_reporting_release_notes_link_to_existing_language_sections(self):
        page = (ROOT / 'reporting-resources.html').read_text(encoding='utf-8')
        notes = (ROOT / 'CATALOG-REPORTING-RESOURCES.md').read_text(encoding='utf-8')
        base = 'https://ziontechgroup.com/zion-app-network/reporting-resources.html'
        locales = ['en', 'pt', 'es', 'fr', 'de']
        self.assertEqual([s.get('id') for s in Page(page).find('section')], locales)
        self.assertEqual([a['href'] for a in Page(page).find('a') if a.get('href', '').startswith('#')],
                         ['#' + code for code in locales])
        self.assertEqual(re.findall(r'\]\(([^)]+)\)', notes),
                         [base] + [base + '#' + code for code in locales])
        for source in (page, notes):
            self.assertNotIn('reporting-resource-guide.html', source)

    def test_completion_report_returns_to_the_local_directory_service_planning_section(self):
        for locale, suffix, lang in (('en', '', 'en'), ('pt', '-pt-br', 'pt-BR'), ('es', '-es', 'es'),
                                     ('fr', '-fr', 'fr'), ('de', '-de', 'de')):
            with self.subTest(locale=locale):
                filename = f'field-service-completion-pack-2026{suffix}.html'
                page = (ROOT / filename).read_text(encoding='utf-8')
                section = page.split('<section id="report"', 1)[1].split('</section>', 1)[0]
                href = f'/zion-app-network/directory-{locale}.html#service-planning-title'
                links = Page(section).find('a')
                self.assertEqual([a for a in links if a.get('href') == href], [{'href': href, 'hreflang': lang}])
                self.assertEqual(links[-1], {'href': href, 'hreflang': lang})
                self.assertEqual(links[-2], {'href': '#shared-ticket-time', 'data-shared-time-example': None})
                self.assertIn({'href': '#partial-verification'}, links)
                directory = (ROOT / f'directory-{locale}.html').read_text(encoding='utf-8')
                self.assertIn(f'/zion-app-network/{filename}#report', directory)

    def test_completion_report_links_to_the_local_planned_access_and_extra_wait_example(self):
        base = 'https://ziontechgroup.com/zion-app-network/'
        for suffix, locale in (('', 'en'), ('-pt-br', 'pt-BR'), ('-es', 'es'), ('-fr', 'fr'), ('-de', 'de')):
            with self.subTest(locale=locale):
                completion = (ROOT / f'field-service-completion-pack-2026{suffix}.html').read_text(encoding='utf-8')
                target = f'field-quote-readiness-2026{suffix}.html'
                section = completion.split('<section id="report"', 1)[1].split('</section>', 1)[0]
                self.assertIn({'href': target + '#quote-fixed-and-extra', 'hreflang': locale},
                              Page(section).find('a'))
                self.assertEqual(section.count('#quote-fixed-and-extra'), 1)
                self.assertIn({'href': '#partial-verification'}, Page(section).find('a'))
                quote = Page((ROOT / target).read_text(encoding='utf-8'))
                self.assertEqual(quote.find('html')[0]['lang'], locale)
                self.assertIn({'rel': 'canonical', 'href': base + target}, quote.find('link'))
                self.assertEqual([a for a in quote.find('article') if a.get('id') == 'quote-fixed-and-extra'],
                                 [{'id': 'quote-fixed-and-extra', 'tabindex': '-1', 'aria-labelledby': 'quote-fixed-and-extra-title'}])
                example = (ROOT / target).read_text(encoding='utf-8').split('<article id="quote-fixed-and-extra"', 1)[1].split('</article>', 1)[0]
                return_href = f'field-service-completion-pack-2026{suffix}.html#report'
                self.assertEqual([a for a in Page(example).find('a') if a.get('href') == return_href],
                                 [{'href': return_href, 'hreflang': locale}])
                self.assertTrue(any(a.get('id') == 'report' and a.get('tabindex') == '-1'
                                    for a in Page(completion).find('section')))

    def test_catalog_field_report_card_links_directly_to_partial_verification_in_the_same_language(self):
        base = 'https://ziontechgroup.com/zion-app-network/'
        for locale, suffix, lang in (('en', '', 'en'), ('pt', '-pt-br', 'pt-BR'), ('es', '-es', 'es'),
                                     ('fr', '-fr', 'fr'), ('de', '-de', 'de')):
            with self.subTest(locale=locale):
                catalog = (ROOT / f'catalog-navigation{suffix}.html').read_text(encoding='utf-8')
                completion = f'field-service-completion-pack-2026{suffix}.html'
                section = catalog.split(f'id="field-ticket-{locale}"', 1)[1].split('</section>', 1)[0]
                cards = [card for card in section.split('</article>') if completion + '#report' in card]
                self.assertEqual(len(cards), 1)
                self.assertEqual(Page(cards[0]).find('a'), [
                    {'href': base + completion + '#report', 'hreflang': lang},
                    {'href': base + completion + '#partial-verification', 'hreflang': lang},
                ])
                self.assertEqual(section.count('#partial-verification'), 1)
                target = Page((ROOT / completion).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertTrue(any(a.get('id') == 'partial-verification' and a.get('tabindex') == '-1'
                                    for a in target.find('section')))

    def test_completion_report_and_partial_verification_example_link_both_ways(self):
        for suffix, locale in (('', 'en'), ('-pt-br', 'pt-BR'), ('-es', 'es'), ('-fr', 'fr'), ('-de', 'de')):
            with self.subTest(locale=locale):
                name = f'field-service-completion-pack-2026{suffix}.html'
                source = (ROOT / name).read_text(encoding='utf-8')
                report, example = [source.split(f'<section {prefix}', 1)[1].split('</section>', 1)[0]
                                   for prefix in ('id="report"', 'class="card" id="partial-verification"')]
                self.assertIn({'href': '#partial-verification'}, Page(report).find('a'))
                handoff = f'field-visit-handoff-2026{suffix}.html'
                request = f'field-documentation-readiness{suffix}.html'
                self.assertEqual(Page(example).find('a'), [
                    {'href': '#report'},
                    {'href': f'{handoff}#rack-access-evidence', 'hreflang': locale,
                     'data-partial-verification-access': None},
                    {'href': f'{request}#pedido-titulo', 'hreflang': locale,
                     'data-partial-verification-request': None},
                    {'href': f'storage-maintenance-briefing-2026{suffix}.html#client-review',
                     'hreflang': locale, 'data-partial-limited-acceptance': None},
                ])
                storage = Page((ROOT / f'storage-maintenance-briefing-2026{suffix}.html').read_text(encoding='utf-8'))
                self.assertEqual(storage.find('html')[0]['lang'], locale)
                self.assertEqual([section.get('tabindex') for section in storage.find('section')
                                  if section.get('id') == 'client-review'], ['-1'])
                handoff_page = Page((ROOT / handoff).read_text(encoding='utf-8'))
                self.assertEqual(handoff_page.find('html')[0]['lang'], locale)
                self.assertEqual([section.get('tabindex') for section in handoff_page.find('section')
                                  if section.get('id') == 'rack-access-evidence'], ['-1'])
                request_source = (ROOT / request).read_text(encoding='utf-8')
                destination = Page(request_source)
                request_block = request_source.split('id="pedido"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(request_block).find('a') if a.get('class') == 'field-documentation-partial-return'],
                                 [{'class': 'field-documentation-partial-return',
                                   'href': name + '#partial-verification', 'hreflang': locale}])
                self.assertEqual(destination.find('html')[0]['lang'], locale)
                self.assertEqual([a.get('tabindex') for a in destination.find('h2')
                                  if a.get('id') == 'pedido-titulo'], ['-1'])
                self.assertEqual(len(Page(example).find('li')), 3)
                self.assertIn('tabindex="-1" aria-labelledby="partial-verification-title"', example)
                self.assertIn('preserve-field-guide-fragments-v2.js?v=completion-departure', source)
                self.assertIn('2 ', example)
                self.assertIn('3 ', example)

    def test_a_to_z_showcases_keep_directory_links_in_the_current_language(self):
        generator_spec = importlib.util.spec_from_file_location(
            'directory_az', ROOT / 'scripts/render_master_directory_az_link.py'
        )
        directory_az = importlib.util.module_from_spec(generator_spec)
        generator_spec.loader.exec_module(directory_az)
        base = 'https://ziontechgroup.com/zion-app-network/app/'
        for code, locale in (('en', 'en'), ('pt', 'pt-BR'), ('es', 'es'), ('fr', 'fr'), ('de', 'de')):
            with self.subTest(locale=locale):
                suffix = '' if code == 'en' else '-' + code
                source = f'network-complete-a-z-2026-showcase{suffix}.html'
                destination = f'network-master-directory-2026{suffix}.html'
                showcase = Page((ROOT / 'app' / source).read_text(encoding='utf-8'))
                directory_source = (ROOT / 'app' / destination).read_text(encoding='utf-8')
                directory = Page(directory_source)
                self.assertEqual(showcase.find('html')[0]['lang'], locale)
                self.assertEqual(directory.find('html')[0]['lang'], locale)
                self.assertIn({'rel': 'canonical', 'href': base + destination}, directory.find('link'))
                links = [a for a in showcase.find('a') if 'network-master-directory-2026' in a['href']]
                self.assertEqual(links, [{'href': base + destination, 'hreflang': locale}] * 2)
                back_links = [a for a in directory.find('a') if 'network-complete-a-z-2026-showcase' in a['href']]
                self.assertEqual(back_links, [{'href': base + source, 'hreflang': locale}])
                self.assertEqual(directory_az.render(directory_source, code), directory_source)
                untouched = directory_az.GENERATED.sub('', directory_source)
                self.assertEqual(directory_az.render(untouched, code), directory_source)

    def test_master_directory_conversion_and_return_links_keep_the_visitor_language(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"network-master-directory-2026{suffix}.html"
                source = (ROOT / "app" / name).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                expected = {"href": discovery, "hreflang": lang}
                self.assertEqual([a for a in page.find("a") if "/discovery/" in a.get("href", "")],
                                 [expected, {"class": "cta", **expected}, expected])
                nav = Page(source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0])
                footer = Page(source.split("<footer>", 1)[1].split("</footer>", 1)[0])
                self.assertEqual([a for a in nav.find("a") if "/discovery/" in a.get("href", "")], [expected])
                self.assertEqual([a for a in footer.find("a") if "/discovery/" in a.get("href", "")], [expected])
                directory = f"/zion-app-network/directory-{code}.html#more-guides"
                self.assertEqual([a for a in footer.find("a") if "directory-" in a.get("href", "")],
                                 [{"href": directory, "hreflang": lang}])
                self.assertFalse(any(a.get("href") == "https://ziontechgroup.com/zion-app-network/"
                                     for a in footer.find("a")))
                self.assertIn({"href": "https://ziontechgroup.com/zion-app-network/"}, nav.find("a"))
                self.assertIn(f"lang: {lang}", (ROOT / f"directory-{code}.html").read_text().splitlines())
                groups = json.loads((ROOT / "_data/more_guides.json").read_text())["groups"]
                entries = [link["href"][code] for group in groups for link in group["links"]]
                self.assertEqual(entries.count(f"/zion-app-network/app/{name}"), 1)

    def test_next_wave_conversion_and_directory_footer_parity(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"network-next-wave-2026-showcase{suffix}.html"
                source = (ROOT / "app" / name).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                expected = {"href": discovery, "hreflang": lang}
                self.assertEqual([a for a in page.find("a") if "/discovery/" in a.get("href", "")],
                                 [expected, {"class": "cta", **expected}, expected])
                nav = Page(source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0])
                footer = Page(source.split("<footer>", 1)[1].split("</footer>", 1)[0])
                self.assertEqual([a for a in nav.find("a") if "/discovery/" in a.get("href", "")], [expected])
                directory = f"/zion-app-network/directory-{code}.html#more-guides"
                self.assertEqual(footer.find("a"), [
                    {"href": "https://ziontechgroup.com"},
                    {"href": "mailto:commercial@ziontechgroup.com"},
                    {"href": "https://github.com/Zion-support/zion-app-network"},
                    {"href": directory, "hreflang": lang},
                    expected,
                ])
                self.assertIn({"href": "https://ziontechgroup.com/zion-app-network/"}, nav.find("a"))
                self.assertIn(f"lang: {lang}", (ROOT / f"directory-{code}.html").read_text().splitlines())
                groups = json.loads((ROOT / "_data/more_guides.json").read_text())["groups"]
                entries = [link["href"][code] for group in groups for link in group["links"]]
                self.assertEqual(entries.count(f"/zion-app-network/app/{name}"), 1)

    def test_growth_media_showcase_navigation_keeps_the_visitor_language(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"network-growth-media-experience-2026-showcase{suffix}.html"
                source = (ROOT / "app" / name).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                site = "https://ziontechgroup.com/" + ("" if code == "en" else f"{code}/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                master_file = f"network-master-directory-2026{suffix}.html"
                master = "https://ziontechgroup.com/zion-app-network/app/" + master_file
                nav = Page(source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0])
                self.assertEqual(nav.find("a")[:3], [
                    {"href": site, "hreflang": lang},
                    {"href": hub, "hreflang": lang},
                    {"href": discovery, "hreflang": lang},
                ])
                self.assertEqual([a for a in page.find("a") if "/discovery/" in a.get("href", "")], [
                    {"href": discovery, "hreflang": lang},
                    {"class": "cta", "href": discovery, "hreflang": lang},
                ])
                main = Page(source.split("<main>", 1)[1].split("</main>", 1)[0])
                self.assertEqual([a for a in main.find("a") if "network-master-directory-2026" in a.get("href", "")],
                                 [{"href": master, "hreflang": lang}])
                self.assertFalse(any(a.get("href") == "https://ziontechgroup.com/zion-app-network/"
                                     for a in main.find("a")))
                self.assertEqual(Page((ROOT / "app" / master_file).read_text()).find("html"), [{"lang": lang}])
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                self.assertIn(f"lang: {lang}", (ROOT / f"directory-{code}.html").read_text().splitlines())
                groups = json.loads((ROOT / "_data/more_guides.json").read_text())["groups"]
                entries = [link["href"][code] for group in groups for link in group["links"]]
                self.assertEqual(entries.count(f"/zion-app-network/app/{name}"), 1)

    def test_october_showcase_home_and_hub_links_keep_the_visitor_language(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                source = (ROOT / "app" / f"network-october-2026-cross-showcase{suffix}.html").read_text()
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                site = "https://ziontechgroup.com/" + ("" if code == "en" else f"{code}/")
                footer = "https://ziontechgroup.com" if code == "en" else site
                main = Page(source.split("<main>", 1)[1].split("</main>", 1)[0])
                self.assertEqual([a for a in main.find("a") if a.get("class") == "cta"],
                                 [{"class": "cta", "href": hub, "hreflang": lang}])
                home_links = [a for a in main.find("a") if a.get("class") == "cta alt"
                              and a.get("href") in ("https://ziontechgroup.com/", site)]
                self.assertEqual(home_links, [{"class": "cta alt", "href": site, "hreflang": lang}])
                self.assertEqual(Page(source.split("<footer>", 1)[1].split("</footer>", 1)[0]).find("a"),
                                 [{"href": footer, "hreflang": lang}])
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                finder = f"/zion-app-network/projects-{code}.html#search"
                self.assertEqual([a.get("hreflang") for a in main.find("a") if a.get("href") == finder], [lang])
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                self.assertEqual([a.get("hreflang") for a in main.find("a") if a.get("href") == discovery], [lang])

    def test_merged_release_showcase_navigation_keeps_the_visitor_language(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"network-merged-release-2026-showcase{suffix}.html"
                source = (ROOT / "app" / name).read_text()
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                root = "https://ziontechgroup.com/zion-app-network/"
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = root + ("" if code == "en" else home_file)
                site = f"https://ziontechgroup.com/{code}/"
                discovery = site + "discovery/"
                header = Page(source.split("<header>", 1)[1].split("</header>", 1)[0])
                self.assertEqual(header.find("a"), [
                    {"class": "btn green", "href": discovery, "hreflang": lang},
                    {"class": "btn alt", "href": hub, "hreflang": lang},
                    {"class": "btn", "href": site, "hreflang": lang},
                ])
                self.assertEqual([a for a in page.find("a") if a.get("class") == "btn green"],
                                 [{"class": "btn green", "href": discovery, "hreflang": lang}] * 2)
                main = Page(source.split('<main class="wrap">', 1)[1].split("</main>", 1)[0])
                self.assertEqual([a for a in main.find("a") if a.get("href") in
                                  ("https://ziontechgroup.com/", site)], [{"href": site, "hreflang": lang}])
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                for target in (root + f"directory-{code}.html",
                               root + f"app/network-restored-a-e-2026-showcase{suffix}.html"):
                    self.assertEqual([a for a in main.find("a") if a.get("href") == target], [{"href": target}])

    def test_restored_a_e_showcase_navigation_keeps_the_visitor_language(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"network-restored-a-e-2026-showcase{suffix}.html"
                source = (ROOT / "app" / name).read_text()
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                root = "https://ziontechgroup.com/zion-app-network/"
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = root + ("" if code == "en" else home_file)
                site = "https://ziontechgroup.com/" + ("" if code == "en" else f"{code}/")
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                nav = Page(source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0])
                self.assertEqual(nav.find("a")[:3], [
                    {"href": site, "hreflang": lang},
                    {"href": hub, "hreflang": lang},
                    {"href": discovery, "hreflang": lang},
                ])
                main = Page(source.split("<main>", 1)[1].split("</main>", 1)[0])
                self.assertEqual([a for a in main.find("a") if a.get("class") == "cta"],
                                 [{"class": "cta", "href": discovery, "hreflang": lang}])
                self.assertEqual(Page(source.split("<footer>", 1)[1].split("</footer>", 1)[0]).find("a"), [
                    {"href": hub, "hreflang": lang},
                    {"href": "mailto:commercial@ziontechgroup.com"},
                ])
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                incoming = Page((ROOT / "app" / f"network-merged-release-2026-showcase{suffix}.html").read_text())
                self.assertEqual([a for a in incoming.find("a") if a.get("href") == root + "app/" + name],
                                 [{"href": root + "app/" + name}])

    def test_a_to_z_showcase_institutional_links_keep_the_visitor_language(self):
        labels = {"en": "Homepage", "pt-BR": "Página inicial", "es": "Página principal",
                  "fr": "Accueil", "de": "Startseite"}
        for lang, label in labels.items():
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"network-complete-a-z-2026-showcase{suffix}.html"
                source = (ROOT / "app" / name).read_text()
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                site = "https://ziontechgroup.com/" + ("" if code == "en" else f"{code}/")
                footer = "https://ziontechgroup.com" if code == "en" else site
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else f"home-{code}.html")
                nav = Page(source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0])
                self.assertEqual(nav.find("a")[:2], [
                    {"href": site, "hreflang": lang}, {"href": hub, "hreflang": lang},
                ])
                main = Page(source.split("<main>", 1)[1].split("</main>", 1)[0])
                institution = ("https://ziontechgroup.com/", "https://ziontechgroup.com", site)
                self.assertEqual([a for a in main.find("a") if a.get("href") in institution],
                                 [{"href": site, "hreflang": lang}] * 2)
                self.assertIn(f'<li><a href="{site}" hreflang="{lang}">{label}</a></li>', source)
                foot = Page(source.split("<footer>", 1)[1].split("</footer>", 1)[0])
                self.assertEqual(foot.find("a")[:2], [
                    {"href": footer, "hreflang": lang}, {"href": "mailto:commercial@ziontechgroup.com"},
                ])
                self.assertEqual([a for a in page.find("a") if a.get("href") in institution],
                                 [{"href": site, "hreflang": lang}] * 3 + [{"href": footer, "hreflang": lang}])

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
                    switch = [a for a in page.find("a") if "lang" in a and "#" not in a["href"]]
                    self.assertEqual(len(switch), len(routes))
                    self.assertEqual({(a["lang"], a["hreflang"]): a["href"] for a in switch},
                                     {(tag, tag): url for tag, url in routes.items()})
                    self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [lang])

    def test_sales_leadgen_replaces_unavailable_destinations_with_local_triage(self):
        generator_spec = importlib.util.spec_from_file_location('leadgen', ROOT / 'gen_leadgen.py')
        leadgen = importlib.util.module_from_spec(generator_spec)
        generator_spec.loader.exec_module(leadgen)
        for code in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=code):
                suffix = '' if code == 'en' else '-' + code
                name = f'app-network-sales-leadgen-2026{suffix}.html'
                source = (ROOT / name).read_text(encoding='utf-8')
                self.assertEqual(source, leadgen.assemble(code))
                page = Page(source)
                locale = 'pt-BR' if code == 'pt' else code
                sections = [a for a in page.find('section') if a.get('id') == 'lead-triage-example']
                self.assertEqual(sections, [{'class': 'card', 'id': 'lead-triage-example',
                                             'tabindex': '-1', 'aria-labelledby': 'lead-triage-title'}])
                self.assertIn({'id': 'lead-triage-title'}, page.find('h2'))
                self.assertIn({'href': '#lead-triage-example'}, page.find('a'))
                score = 'https://ziontechgroup.com/lead-score-copilot/' + (code + '/' if suffix else '')
                self.assertIn({'href': score, 'hreflang': locale}, page.find('a'))
                self.assertNotIn('https://ziontechgroup.com/sales-leadgen/', source)
                self.assertNotIn('https://github.com/Zion-support/zion-sales-leadgen', source)
                self.assertIn({'id': 'manual-triage-scope'}, page.find('p'))
                descriptions = {a['name']: a['content'] for a in page.find('meta')
                                if a.get('name') == 'description'}
                self.assertEqual([a['content'] for a in page.find('meta')
                                  if a.get('property') == 'og:description'], [descriptions['description']])
                self.assertIn('Lead Score Copilot', descriptions['description'])
                manual_labels = {
                    'en': "Open the Lead Score Copilot manual review guide",
                    'pt': "Abrir o guia de avaliação manual do Lead Score Copilot",
                    'es': "Abrir la guía de evaluación manual de Lead Score Copilot",
                    'fr': "Ouvrir le guide d’évaluation manuelle de Lead Score Copilot",
                    'de': "Leitfaden zur manuellen Prüfung in Lead Score Copilot öffnen",
                }
                self.assertIn(manual_labels[code], source)
                limits = {
                    'en': 'does not read your inbox, send messages, or write to a CRM',
                    'pt': 'não acessa sua caixa de entrada, não envia mensagens e não grava dados no CRM',
                    'es': 'no lee su bandeja de entrada, no envía mensajes ni registra datos en el CRM',
                    'fr': 'n’accède pas à votre messagerie, n’envoie aucun message et n’écrit rien dans un CRM',
                    'de': 'liest keine E-Mails, versendet keine Nachrichten und schreibt nichts ins CRM',
                }
                self.assertIn(limits[code], source)
                self.assertNotIn('HubSpot', source)
                self.assertNotIn('commercial@ziontechgroup.com', source)
                self.assertEqual([a['href'] for a in page.find('a') if a.get('class') == 'cta green'],
                                 [f'https://ziontechgroup.com/{code}/discovery/'])
                network = 'https://ziontechgroup.com/zion-app-network' + ('/' if code == 'en'
                                                                          else f'/home-{code}.html')
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta alt'],
                                 [{'class': 'cta alt', 'href': network, 'hreflang': locale}])
                home = 'https://ziontechgroup.com' if code == 'en' else f'https://ziontechgroup.com/{code}/'
                self.assertEqual([a for a in page.find('a') if a.get('href') == home],
                                 [{'href': home, 'hreflang': locale}] * 2)
                if code != 'en':
                    self.assertFalse(any(a.get('href') == 'https://ziontechgroup.com'
                                         for a in page.find('a')))

    def test_sales_leadgen_field_request_opens_local_service_intake_before_triage(self):
        spec = importlib.util.spec_from_file_location('leadgen', ROOT / 'gen_leadgen.py')
        leadgen = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(leadgen)
        for code in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=code):
                suffix = '' if code == 'en' else '-' + code
                lang = 'pt-BR' if code == 'pt' else code
                field_suffix = '-pt-br' if code == 'pt' else suffix
                source = (ROOT / f'app-network-sales-leadgen-2026{suffix}.html').read_text(encoding='utf-8')
                self.assertEqual(source, leadgen.assemble(code))
                marker = '<p id="lead-field-request" tabindex="-1">'
                self.assertEqual(source.count(marker), 1)
                self.assertLess(source.index(marker), source.index('<section class="card" id="lead-triage-example"'))
                page = Page(source)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertEqual([p for p in page.find('p') if p.get('id') == 'lead-field-request'],
                                 [{'id': 'lead-field-request', 'tabindex': '-1'}])
                case = source.split(marker, 1)[1].split('</p>', 1)[0]
                target = f'datacenter-service-request-guide-2026{field_suffix}.html'
                href = f'/zion-app-network/{target}#define-request'
                description, label = leadgen.FIELD_REQUEST[code]
                self.assertEqual(case, f'{leadgen.escape(description)} <a href="{href}" hreflang="{lang}" '
                                       f'data-lead-field-request>{leadgen.escape(label)}</a>.')
                self.assertEqual(Page(case).find('a'),
                                 [{'href': href, 'hreflang': lang, 'data-lead-field-request': None}])
                self.assertEqual(Page(case).find('form') + Page(case).find('input'), [])
                self.assertEqual(source.count(href), 1)
                destination = Page((ROOT / target).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([s for s in destination.find('section') if s.get('id') == 'define-request'],
                                 [{'class': 'section', 'id': 'define-request', 'tabindex': '-1',
                                   'aria-labelledby': 'define-request-title'}])


    def test_sales_outreach_is_a_local_manual_review_guide_without_live_agent_claims(self):
        generator_spec = importlib.util.spec_from_file_location('outreach', ROOT / 'gen_outreach.py')
        outreach = importlib.util.module_from_spec(generator_spec)
        generator_spec.loader.exec_module(outreach)
        for code in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=code):
                suffix = '' if code == 'en' else '-' + code
                name = f'app-network-ai-sales-outreach-2026{suffix}.html'
                source = (ROOT / name).read_text(encoding='utf-8')
                self.assertEqual(source, outreach.assemble(code))
                page = Page(source)
                locale = 'pt-BR' if code == 'pt' else code
                self.assertEqual(page.find('html'), [{'lang': locale}])
                for tag in ('form', 'input', 'textarea', 'button', 'script', 'iframe'):
                    self.assertFalse(page.find(tag), tag)
                self.assertEqual(len(page.find('h3')), 6)
                self.assertIn({'id': 'manual-outreach-scope'}, page.find('p'))
                self.assertIn(guides.esc(outreach.BODY[code]['scope']), source)
                self.assertIn(guides.esc(outreach.BODY[code]['example'][2]), source)
                self.assertIn({'class': 'card', 'id': 'outreach-review-example', 'tabindex': '-1',
                               'aria-labelledby': 'outreach-review-title'}, page.find('section'))
                self.assertIn({'href': '#outreach-review-example'}, page.find('a'))
                descriptions = [a['content'] for a in page.find('meta') if a.get('name') == 'description']
                self.assertEqual(descriptions, [outreach.BODY[code]['desc']])
                self.assertEqual([a['content'] for a in page.find('meta')
                                  if a.get('property') == 'og:description'], descriptions)
                triage = f'app-network-sales-leadgen-2026{suffix}.html'
                target = Page((ROOT / triage).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html'), [{'lang': locale}])
                self.assertEqual([a.get('tabindex') for a in target.find('section')
                                  if a.get('id') == 'lead-triage-example'], ['-1'])
                self.assertEqual([a for a in page.find('a') if 'sales-leadgen-2026' in a['href']],
                                 [{'href': f'https://ziontechgroup.com/zion-app-network/{triage}#lead-triage-example',
                                   'hreflang': locale}])
                network = 'https://ziontechgroup.com/zion-app-network' + ('/' if code == 'en'
                                                                          else f'/home-{code}.html')
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta green'],
                                 [{'class': 'cta green', 'href': f'https://ziontechgroup.com/{code}/discovery/',
                                   'hreflang': locale}])
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta alt'],
                                 [{'class': 'cta alt', 'href': network, 'hreflang': locale}])
                for unavailable in ('/ai-sales-outreach/', 'github.com/Zion-support/zion-ai-sales-outreach',
                                    '24/7', 'Apollo', 'ZoomInfo', 'Surfe', 'Seamless', 'HubSpot',
                                    'commercial@ziontechgroup.com', 'Live app →'):
                    self.assertNotIn(unavailable, source)

    def test_stack_matcher_is_a_local_manual_evidence_guide_without_automated_verdict(self):
        generator_spec = importlib.util.spec_from_file_location('stack', ROOT / 'gen_stack.py')
        stack = importlib.util.module_from_spec(generator_spec)
        generator_spec.loader.exec_module(stack)
        for code in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=code):
                suffix = '' if code == 'en' else '-' + code
                guide_suffix = '-pt-br' if code == 'pt' else suffix
                name = f'app-network-ai-stack-matcher-2026{suffix}.html'
                source = (ROOT / name).read_text(encoding='utf-8')
                self.assertEqual(source, stack.assemble(code))
                page = Page(source)
                locale = 'pt-BR' if code == 'pt' else code
                self.assertEqual(page.find('html'), [{'lang': locale}])
                for tag in ('form', 'input', 'textarea', 'button', 'script', 'iframe'):
                    self.assertFalse(page.find(tag), tag)
                self.assertEqual(len(page.find('h3')), 6)
                self.assertIn({'id': 'manual-stack-scope'}, page.find('p'))
                self.assertIn(guides.esc(stack.BODY[code]['scope']), source)
                self.assertIn(guides.esc(stack.BODY[code]['example'][2]), source)
                self.assertIn({'class': 'card', 'id': 'stack-review-example', 'tabindex': '-1',
                               'aria-labelledby': 'stack-review-title'}, page.find('section'))
                self.assertIn({'href': '#stack-review-example'}, page.find('a'))
                descriptions = [a['content'] for a in page.find('meta') if a.get('name') == 'description']
                self.assertEqual(descriptions, [stack.BODY[code]['desc']])
                self.assertEqual([a['content'] for a in page.find('meta')
                                  if a.get('property') == 'og:description'], descriptions)
                targets = [(f'app-selection-evidence-scorecard-2026{guide_suffix}.html', 'scorecard-pilot-example', 'p'),
                           (f'app-to-pilot-paths-2026{guide_suffix}.html', 'discovery-scope-example', 'section')]
                expected = []
                for filename, anchor, tag in targets:
                    target = Page((ROOT / filename).read_text(encoding='utf-8'))
                    self.assertEqual(target.find('html')[0]['lang'], locale)
                    self.assertEqual([a.get('tabindex') for a in target.find(tag)
                                      if a.get('id') == anchor], ['-1'])
                    expected.append({'href': f'https://ziontechgroup.com/zion-app-network/{filename}#{anchor}',
                                     'hreflang': locale})
                self.assertEqual([a for a in page.find('a') if any(a['href'].endswith('#' + anchor)
                                  for _, anchor, _ in targets)], expected)
                network = 'https://ziontechgroup.com/zion-app-network' + ('/' if code == 'en'
                                                                          else f'/home-{code}.html')
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta green'],
                                 [{'class': 'cta green', 'href': f'https://ziontechgroup.com/{code}/discovery/',
                                   'hreflang': locale}])
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta alt'],
                                 [{'class': 'cta alt', 'href': network, 'hreflang': locale}])
                for unavailable in ('/ai-stack-matcher/', 'github.com/Zion-support/zion-ai-stack-matcher',
                                    '24/7', 'Live app →', 'LangChain', 'LangGraph', 'crewAI',
                                    'commercial@ziontechgroup.com', 'get a scored recommendation'):
                    self.assertNotIn(unavailable, source)

    def test_recruiting_pipeline_is_a_local_manual_coverage_guide_without_person_selection(self):
        generator_spec = importlib.util.spec_from_file_location('recruit', ROOT / 'gen_recruit.py')
        recruit = importlib.util.module_from_spec(generator_spec)
        generator_spec.loader.exec_module(recruit)
        for code in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=code):
                suffix = '' if code == 'en' else '-' + code
                guide_suffix = '-pt-br' if code == 'pt' else suffix
                name = f'app-network-ai-recruiting-pipeline-2026{suffix}.html'
                source = (ROOT / name).read_text(encoding='utf-8')
                self.assertEqual(source, recruit.assemble(code))
                page = Page(source)
                locale = 'pt-BR' if code == 'pt' else code
                self.assertEqual(page.find('html'), [{'lang': locale}])
                for tag in ('form', 'input', 'textarea', 'button', 'script', 'iframe'):
                    self.assertFalse(page.find(tag), tag)
                self.assertEqual(len(page.find('h3')), 6)
                self.assertIn({'id': 'manual-coverage-scope'}, page.find('p'))
                self.assertIn(guides.esc(recruit.BODY[code]['scope']), source)
                self.assertIn(guides.esc(recruit.BODY[code]['example'][2]), source)
                self.assertIn({'class': 'card', 'id': 'coverage-review-example', 'tabindex': '-1',
                               'aria-labelledby': 'coverage-review-title'}, page.find('section'))
                self.assertIn({'href': '#coverage-review-example'}, page.find('a'))
                descriptions = [a['content'] for a in page.find('meta') if a.get('name') == 'description']
                self.assertEqual(descriptions, [recruit.BODY[code]['desc']])
                self.assertEqual([a['content'] for a in page.find('meta')
                                  if a.get('property') == 'og:description'], descriptions)
                targets = [(f'app-network-batch78-oct04{guide_suffix}.html', 'shift-qualification-example', 'article'),
                           (f'app/network-field-service-showcase{guide_suffix}.html', 'service-intake', 'section')]
                expected = []
                for filename, anchor, tag in targets:
                    target = Page((ROOT / filename).read_text(encoding='utf-8'))
                    self.assertEqual(target.find('html')[0]['lang'], locale)
                    self.assertEqual([a.get('tabindex') for a in target.find(tag)
                                      if a.get('id') == anchor], ['-1'])
                    expected.append({'href': f'https://ziontechgroup.com/zion-app-network/{filename}#{anchor}',
                                     'hreflang': locale})
                self.assertEqual([a for a in page.find('a') if any(a['href'].endswith('#' + anchor)
                                  for _, anchor, _ in targets)], expected)
                network = 'https://ziontechgroup.com/zion-app-network' + ('/' if code == 'en'
                                                                          else f'/home-{code}.html')
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta green'],
                                 [{'class': 'cta green', 'href': f'https://ziontechgroup.com/{code}/discovery/',
                                   'hreflang': locale}])
                self.assertEqual([a for a in page.find('a') if a.get('class') == 'cta alt'],
                                 [{'class': 'cta alt', 'href': network, 'hreflang': locale}])
                for unavailable in ('/ai-recruiting-pipeline/', 'github.com/Zion-support/zion-ai-recruiting-pipeline',
                                    '24/7', 'Live app →', 'LinkedIn', 'HubSpot',
                                    'commercial@ziontechgroup.com', 'scores candidates'):
                    self.assertNotIn(unavailable, source)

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
                    focus = "#dq" if family == "operations-diagnostic" else ""
                    self.assertEqual(links, ["https://ziontechgroup.com" + path + focus])

    def test_consolidation_and_vertical_suites_discovery_keeps_the_visitor_language(self):
        families = ("network-consolidation-2026-showcase", "network-vertical-suites-2026-showcase")
        for stem in families:
            for lang in ("en", "pt-BR", "es", "fr", "de"):
                with self.subTest(family=stem, locale=lang):
                    code = lang[:2]
                    suffix = "" if code == "en" else f"-{code}"
                    source = (ROOT / "app" / f"{stem}{suffix}.html").read_text(encoding="utf-8")
                    page = Page(source)
                    self.assertEqual(page.find("html")[0]["lang"], lang)
                    url = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                    expected = {"href": url, "hreflang": lang}
                    links = [a for a in page.find("a") if "/discovery/" in a.get("href", "")]
                    self.assertEqual(links, [expected, {"class": "cta", **expected}, expected])
                    nav = source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0]
                    footer = source.split("<footer>", 1)[1].split("</footer>", 1)[0]
                    for section in (nav, footer):
                        self.assertEqual([a for a in Page(section).find("a") if "/discovery/" in a.get("href", "")], [expected])
                    copilot = [a for a in page.find("a") if "/e-discovery-copilot/" in a.get("href", "")]
                    self.assertEqual(copilot, [{"href": "https://ziontechgroup.com/e-discovery-copilot/"}]
                                     if stem == families[1] else [])
                    directory = f"/zion-app-network/directory-{code}.html#more-guides"
                    foot = Page(footer)
                    self.assertEqual([a for a in foot.find("a") if "directory-" in a.get("href", "")],
                                     [{"href": directory, "hreflang": lang}])
                    self.assertFalse(any(a.get("href") == "https://ziontechgroup.com/zion-app-network/"
                                         for a in foot.find("a")))
                    self.assertIn({"href": "https://ziontechgroup.com/zion-app-network/"}, Page(nav).find("a"))
                    self.assertIn(f"lang: {lang}", (ROOT / f"directory-{code}.html").read_text().splitlines())
                    groups = json.loads((ROOT / "_data/more_guides.json").read_text())["groups"]
                    entries = [link["href"][code] for group in groups for link in group["links"]]
                    self.assertEqual(entries.count(f"/zion-app-network/app/{stem}{suffix}.html"), 1)

    def test_people_process_trust_showcase_discovery_keeps_the_visitor_language(self):
        stem = "network-people-process-trust-2026-showcase"
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                source = (ROOT / "app" / f"{stem}{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                url = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                expected = {"href": url, "hreflang": lang}
                self.assertEqual([a for a in page.find("a") if "/discovery/" in a.get("href", "")],
                                 [expected, {"class": "cta", **expected}])
                nav = source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0]
                main = source.split("<main", 1)[1].split("</main>", 1)[0]
                footer = source.split("<footer>", 1)[1].split("</footer>", 1)[0]
                for section, links in ((nav, [expected]), (main, [{"class": "cta", **expected}]), (footer, [])):
                    self.assertEqual([a for a in Page(section).find("a") if "/discovery/" in a.get("href", "")], links)

    def test_platform_operations_showcase_discovery_keeps_the_visitor_language(self):
        stem = "network-ops-platform-2026-showcase"
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                source = (ROOT / "app" / f"{stem}{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                url = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                expected = [{"href": url, "hreflang": lang}]
                links = [a for a in page.find("a") if "/discovery/" in a.get("href", "")]
                self.assertEqual(links, expected + [{"class": "cta", **expected[0]}] + expected)
                nav = source.split('<nav class="top">', 1)[1].split("</nav>", 1)[0]
                footer = source.split("<footer>", 1)[1].split("</footer>", 1)[0]
                for section in (nav, footer):
                    self.assertEqual([a for a in Page(section).find("a") if "/discovery/" in a.get("href", "")], expected)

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
                home = "https://ziontechgroup.com" if tag == "en" else f"https://ziontechgroup.com/{tag[:2]}/"
                self.assertEqual([a for a in page.find("a") if a.get("href") == home],
                                 [{"href": home, "hreflang": tag}] * 2)
                if tag != "en":
                    self.assertFalse(any(a.get("href") == "https://ziontechgroup.com"
                                         for a in page.find("a")))
                if tag == "de":
                    source = (ROOT / f"{stem}{suffix}.html").read_text()
                    self.assertIn("Kostenlose Entdeckung — immer online", source)
                    self.assertIn(">Kostenlose Entdeckung starten</a>", source)
                    self.assertNotIn("Kostenloser Entdeckung", source)
                    self.assertNotIn("Kostenlosen Entdeckung", source)

    def test_finops_pilot_header_and_footer_link_to_apps_in_the_same_language(self):
        locales = {"en": ("", "/apps/"), "pt-BR": (".pt-br", "/pt/apps/"),
                   "es": (".es", "/es/apps/"), "fr": (".fr", "/fr/apps/"),
                   "de": (".de", "/de/apps/")}
        for lang, (suffix, target) in locales.items():
            with self.subTest(locale=lang):
                source = (ROOT / f"finops-pilot-path{suffix}.html").read_text(encoding="utf-8")
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                for element in ("header", "footer"):
                    region = source.split(f"<{element}>", 1)[1].split(f"</{element}>", 1)[0]
                    links = [a["href"] for a in Page(region).find("a")
                             if a.get("href", "").endswith("/apps/")]
                    self.assertEqual(links, [target])
                    discovery = [a["href"] for a in Page(region).find("a")
                                 if a.get("href", "").endswith("/discovery/")]
                    discovery_path = "/pt/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/"
                    self.assertEqual(discovery, [discovery_path])

    def test_customer_success_ticket_triage_is_a_local_read_only_guide(self):
        cases = (
            ("", "en", "",
             "A read-only guide for recording impact, checking missing evidence and assigning a reviewer. The guide does not create, classify or route tickets.",
             "Open the field ticket triage guide →",
             "Automatically classify and route support tickets to the right team, reducing handle time and ensuring priority issues are escalated instantly.",
             "Do not mark the case as accepted just because the fix works."),
            ("-pt", "pt-BR", "index-pt-br.html",
             "Guia de leitura para registrar impactos, conferir evidências pendentes e indicar quem deve revisar. O guia não cria, classifica nem encaminha chamados.",
             "Abrir o guia de triagem de chamados de campo →",
             "Classifica automaticamente os tickets de suporte e os encaminha para a equipe certa, reduzindo o tempo de atendimento e garantindo que questões prioritárias sejam escaladas imediatamente.",
             "Não marque o chamado como aceito só porque a correção funciona."),
            ("-es", "es", "index-es.html",
             "Guía de consulta para registrar el impacto, comprobar las pruebas pendientes y asignar a una persona responsable. La guía no crea, clasifica ni deriva incidencias.",
             "Abrir la guía de triaje de incidencias de campo →",
             "Clasifica automáticamente los tickets de soporte y los enruta al equipo adecuado, reduciendo el tiempo de atención y garantizando que las cuestiones prioritarias sean escaladas al instante.",
             "No marques el caso como aceptado solo porque la corrección funcione."),
            ("-fr", "fr", "index-fr.html",
             "Ce guide de consultation aide à noter l’impact, à vérifier les preuves manquantes et à désigner une personne pour la revue. Le guide ne crée, ne classe et n’achemine aucune demande.",
             "Ouvrir le guide de tri des demandes d’intervention →",
             "Classe automatiquement les tickets de support et les dirige vers l'équipe appropriée, réduisant le temps de traitement et assurant que les problèmesprioritaires soient escaladés immédiatement.",
             "Une correction qui fonctionne ne vaut pas acceptation."),
            ("-de", "de", "index-de.html",
             "Dieser Leitfaden hilft, Auswirkungen festzuhalten, fehlende Nachweise zu prüfen und Zuständigkeiten zu benennen. Der Leitfaden erstellt, klassifiziert oder leitet keine Tickets weiter.",
             "Leitfaden zur Ersteinstufung von Außendiensttickets öffnen →",
             "Klassifiziert Tickets automatisch und leitet sie an das richtige Team weiter, wodurch die Bearbeitungszeit reduziert wird undprioritäre Fragen sofort eskaliert werden.",
             "Eine funktionierende Korrektur gilt nicht als Abnahme."),
        )
        base = "https://ziontechgroup.com/ticket-triage-ai/"
        stem = "app-network-customer-success-suite-2026"
        for suffix, tag, resource, description, label, obsolete, acceptance in cases:
            with self.subTest(locale=tag):
                source = (ROOT / f"{stem}{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], tag)
                cards = re.findall(r'<div class="card">\s*<h3>🚦[^<]*</h3>(.*?)</div>', source, re.S)
                self.assertEqual(len(cards), 1)
                card = cards[0]
                self.assertIn(f"<p>{description}</p>", card)
                self.assertNotIn(obsolete, card)
                self.assertIn(f'>{label}</a>', card)
                self.assertEqual(Page(card).find("a"), [
                    {"href": base + resource, "hreflang": tag},
                    {"href": "https://github.com/Zion-support/ticket-triage-ai"},
                ])
                self.assertFalse(Page(card).find("form"))
                sections = re.findall(
                    r'<section class="card" aria-labelledby="customer-case-acceptance-title">(.*?)</section>',
                    source, re.S)
                self.assertEqual(len(sections), 1)
                self.assertIn(acceptance, sections[0])
                self.assertEqual([a for a in Page(sections[0]).find("a") if "data-customer-acceptance-guide" in a],
                                 [{"href": f"/zion-app-network/app-network-operations-evidence-checklist-2026{'-pt-br' if tag == 'pt-BR' else suffix}.html#acceptance-pending-example",
                                   "hreflang": tag, "data-customer-acceptance-guide": None}])

    def test_customer_success_triage_summary_and_workflow_preserve_human_review(self):
        cases = (
            ("app-network-customer-success-suite-2026.html", "en",
             "A coordinated suite of AI tools for support teams: triage tickets, draft support answers, build a knowledge base, prevent escalations, and close the feedback loop.",
             "A read-only guide supports human review of tickets. Other AI tools for support teams help draft support answers, build a knowledge base, prevent escalations, and close the feedback loop.",
             "🚦 Ticket Triage AI — read-only guide",
             "When a customer contacts you, Ticket Triage AI routes the ticket. Support Copilot AI drafts the response while the Knowledge Base Gen suggests relevant articles. If the conversation shows signs of frustration, the CS Escalation Radar flags it for human review. The Feedback Loop AI captures the outcome and transforms it into a knowledge article or product improvement idea.",
             "Illustrative workflow, not a connected automation: when a customer contacts you, consult the read-only Ticket Triage AI guide to record the impact and missing evidence and name a reviewer. A person decides how to classify, route or escalate the ticket. Evaluate Support Copilot AI and Knowledge Base Gen separately for response drafts and relevant articles, CS Escalation Radar for human review of escalation risk, and Feedback Loop AI for reviewing outcomes and improvement ideas. Verify each resource before relying on it; do not assume automatic transfer of ticket data."),
            ("app-network-customer-success-suite-2026-pt.html", "pt-BR",
             "Uma suite coordenada de ferramentas de IA para equipes de suporte: triagem de tickets, rascunho de respostas de suporte, criação de base de conhecimento, prevenção de escalas e fechamento do loop de feedback.",
             "Um guia de leitura orienta a revisão humana de chamados. Outras ferramentas de IA para equipes de suporte apoiam rascunho de respostas de suporte, criação de base de conhecimento, prevenção de escalas e fechamento do loop de feedback.",
             "🚦 Triagem de Tickets IA — guia de leitura",
             "Quando um cliente entra em contato, o Ticket Triage AI encaminha o ticket. O Support Copilot AI rascunha a resposta enquanto o Knowledge Base Gen sugere artigos relevantes. Se a conversa mostrar sinais de frustração, o CS Escalation Radar o sinaliza para revisão humana. O Feedback Loop AI captura o resultado e o transforma em um artigo de conhecimento ou melhoria de produto.",
             "Fluxo ilustrativo, não uma automação integrada: quando um cliente entra em contato, consulte o guia de leitura Ticket Triage AI para registrar o impacto e as evidências pendentes e indicar quem deve revisar. Uma pessoa decide como classificar, encaminhar ou escalar o chamado. Avalie separadamente Support Copilot AI e Knowledge Base Gen para rascunhos de respostas e artigos relevantes, CS Escalation Radar para revisão humana do risco de escalada e Feedback Loop AI para revisar resultados e ideias de melhoria. Verifique cada recurso antes de utilizá-lo; não presuma transferência automática de dados dos chamados."),
            ("app-network-customer-success-suite-2026-es.html", "es",
             "Una suite coordinada de herramientas de IA para equipos de soporte: clasificación de tickets, borradores de respuestas de soporte, creación de base de conocimiento, prevención de escaladas y cierre del bucle de retroalimentación.",
             "Una guía de consulta orienta la revisión humana de incidencias. Otras herramientas de IA para equipos de soporte abarcan borradores de respuestas de soporte, creación de base de conocimiento, prevención de escaladas y cierre del bucle de retroalimentación.",
             "🚦 Clasificación de Tickets IA — guía de consulta",
             "Cuando un cliente entra en contacto, Ticket Triage AI enruta el ticket. Support Copilot AI redacta la respuesta mientras Knowledge Base Gen sugiere artículos relevantes. Si la conversación muestra señales de frustración, CS Escalation Radar lo señala para revisión humana. Feedback Loop AI captura el resultado y lo transforma en un artículo de conocimiento o mejora de producto.",
             "Flujo ilustrativo, no una automatización integrada: cuando un cliente entra en contacto, consulte la guía de consulta Ticket Triage AI para registrar el impacto y las pruebas pendientes y asignar a una persona responsable. Una persona decide cómo clasificar, derivar o escalar la incidencia. Evalúe por separado Support Copilot AI y Knowledge Base Gen para borradores de respuestas y artículos pertinentes, CS Escalation Radar para la revisión humana del riesgo de escalamiento y Feedback Loop AI para revisar resultados e ideas de mejora. Verifique cada recurso antes de utilizarlo; no presuponga la transferencia automática de datos de incidencias."),
            ("app-network-customer-success-suite-2026-fr.html", "fr",
             "Une suite coordonnée d'outils IA pour les équipes de support : tri des tickets, rédaction de réponses, création de base de connaissances, prévention des escalades et fermeture de la boucle de rétroaction.",
             "Un guide de consultation aide à la revue humaine des demandes. D'autres outils IA pour les équipes de support couvrent la rédaction de réponses, création de base de connaissances, prévention des escalades et fermeture de la boucle de rétroaction.",
             "🚦 Tri des Tickets IA — guide de consultation",
             "Lorsqu'un client entre en contact, le tri des tickets (Ticket Triage AI) oriente le ticket. Support Copilot IA rédige la réponse, tandis que Knowledge Base Gen suggère des articles pertinents. Si la conversation montre des signes de frustration, le CS Escalation Radar le signale pour une révision humaine. La boucle de rétroaction (Feedback Loop AI) capture le résultat et le transforme en article de connaissance ou amélioration de produit.",
             "Flux de travail illustratif, et non une automatisation intégrée : lorsqu’un client entre en contact, consultez le guide Ticket Triage AI pour noter l’impact et les preuves manquantes et désigner une personne pour la revue. Une personne décide comment classer, acheminer ou escalader la demande. Évaluez séparément Support Copilot AI et Knowledge Base Gen pour les brouillons de réponse et les articles pertinents, CS Escalation Radar pour la revue humaine du risque d’escalade, et Feedback Loop AI pour examiner les résultats et pistes d’amélioration. Vérifiez chaque ressource avant de vous y fier ; ne présumez aucun transfert automatique des données des demandes."),
            ("app-network-customer-success-suite-2026-de.html", "de",
             "Eine koordinierte Suite KI-Tools für Support-Teams: Ticket-Triage, Support-Antworten entwerfen, Wissensdatenbank erstellen, Eskalationsrisiken erkennen und Feedback-Schleifen schließen.",
             "Ein Leitfaden zur menschlichen Ersteinstufung von Tickets dient nur der Information. Weitere KI-Tools für Support-Teams: Support-Antworten entwerfen, Wissensdatenbank erstellen, Eskalationsrisiken erkennen und Feedback-Schleifen schließen.",
             "🚦 Ticket-Triage KI — Leitfaden zur Ersteinstufung",
             "Wenn ein Kunde Kontakt aufnimmt, leitet Ticket-Triage KI das Ticket weiter. Support-Copilot KI entwirft die Antwort, während Knowledge Base Gen relevante Artikel vorschlägt. Zeigt die Unterhaltung Anzeichen von Frustration, weist CS-Eskalationsradar zur menschlichen Überprüfung. Feedback-Schleife KI erfasst das Ergebnis und wandelt es in ein Wissensartikel oder Produktverbesserung um.",
             "Beispielhafter Arbeitsablauf, keine integrierte Automatisierung: Wenn ein Kunde Kontakt aufnimmt, nutzen Sie den Leitfaden Ticket Triage AI, um Auswirkungen und fehlende Nachweise zu erfassen und die zuständige Person für die Prüfung zu benennen. Ein Mensch entscheidet, wie das Ticket klassifiziert, weitergeleitet oder eskaliert wird. Bewerten Sie Support Copilot AI und Knowledge Base Gen separat für Antwortentwürfe und relevante Artikel, CS Escalation Radar für die menschliche Prüfung von Eskalationsrisiken und Feedback Loop AI für die Auswertung von Ergebnissen und Verbesserungsideen. Prüfen Sie jede Ressource, bevor Sie sich darauf verlassen; setzen Sie keine automatische Übertragung von Ticketdaten voraus."),
        )
        for filename, locale, obsolete_summary, summary, heading, obsolete_flow, flow in cases:
            with self.subTest(locale=locale):
                source = (ROOT / filename).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], locale)
                self.assertEqual([m.get("content") for m in page.find("meta") if m.get("name") == "description"],
                                 [summary])
                self.assertEqual([m.get("content") for m in page.find("meta") if m.get("property") == "og:description"],
                                 [summary])
                self.assertIn(f"<p>{summary}</p>", source.split("<header>", 1)[1].split("</header>", 1)[0])
                self.assertNotIn(obsolete_summary, source)
                self.assertIn(f"<h3>{heading}</h3>", source)
                self.assertIn(f"<p>{flow}</p>", source)
                self.assertNotIn(obsolete_flow, source)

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
                self.assertEqual([x.get("tabindex") for x in page.find("h2")
                                  if x.get("id") == "customer-case-acceptance-title"], ["-1"])
                self.assertEqual([x for x in evidence.find("a") if "data-customer-acceptance-return" in x],
                                 [{"href": f"{stem}{suffix}.html#customer-case-acceptance-title",
                                   "hreflang": tag, "data-customer-acceptance-return": None}])

    def test_customer_success_missing_visit_report_opens_local_written_evidence_request(self):
        translations = {
            "en": ("Fictional example: visit recorded, report outstanding",
                       "The attendance record confirms that a visit took place, but the agreed signed report has not arrived and no other technical evidence is available. Record attendance as confirmed; leave the documentation, technical verification and customer acceptance pending. Request the missing report in writing, assigning an owner and a time for the next update. Attendance alone does not close the case. If a return visit or purchase is required, obtain written customer acceptance of the scope, the matching purchase order and Zion’s separate operational release before proceeding.",
                       "Open the written request for missing evidence"),
            "pt-BR": ("Exemplo fictício: visita registrada, relatório pendente",
                       "O registro de presença confirma que houve uma visita, mas o relatório assinado acordado ainda não chegou e não há outra evidência técnica disponível. Registre a presença como confirmada; mantenha a documentação, a verificação técnica e o aceite do cliente pendentes. Solicite por escrito o relatório que falta, definindo responsável e horário da próxima atualização. A presença por si só não encerra o chamado. Se for necessário retorno ao local ou compra, obtenha o aceite escrito do escopo pelo cliente, a ordem de compra correspondente e a liberação operacional separada da Zion antes de prosseguir.",
                       "Abra o modelo de solicitação escrita de evidências faltantes"),
            "es": ("Ejemplo ficticio: visita registrada, informe pendiente",
                       "El registro de asistencia confirma que se realizó una visita, pero el informe firmado acordado todavía no ha llegado y no hay otras evidencias técnicas disponibles. Registra la asistencia como confirmada; deja pendientes la documentación, la verificación técnica y la aceptación del cliente. Solicita por escrito el informe que falta, asignando una persona responsable y una hora para la próxima actualización. La asistencia por sí sola no cierra el caso. Si hace falta otra visita o una compra, obtén la aceptación escrita del alcance por el cliente, la orden de compra correspondiente y la autorización operativa independiente de Zion antes de proceder.",
                       "Abre el modelo escrito para solicitar las evidencias que faltan"),
            "fr": ("Exemple fictif : visite consignée, rapport en attente",
                       "Le relevé de présence confirme qu’une visite a eu lieu, mais le rapport signé convenu n’est pas encore arrivé et aucune autre preuve technique n’est disponible. Consignez la présence comme confirmée ; laissez la documentation, la vérification technique et l’acceptation du client en attente. Demandez par écrit le rapport manquant, en désignant un responsable et l’heure de la prochaine mise à jour. La présence seule ne clôt pas le dossier. Si une nouvelle intervention sur site ou un achat est nécessaire, obtenez l’accord écrit du client sur le périmètre, le bon de commande correspondant et l’autorisation opérationnelle distincte de Zion avant de poursuivre.",
                       "Ouvrir le modèle écrit de demande de preuves manquantes"),
            "de": ("Fiktives Beispiel: Einsatz dokumentiert, Bericht ausstehend",
                       "Der Anwesenheitsnachweis bestätigt, dass ein Vor-Ort-Einsatz stattgefunden hat, doch der vereinbarte unterzeichnete Bericht steht noch aus und weitere technische Nachweise fehlen. Erfassen Sie die Anwesenheit als bestätigt; lassen Sie Dokumentation, technische Prüfung und Kundenabnahme offen. Fordern Sie den fehlenden Bericht schriftlich an und benennen Sie eine verantwortliche Person sowie den Zeitpunkt der nächsten Rückmeldung. Die Anwesenheit allein schließt den Vorgang nicht ab. Ist ein weiterer Einsatz oder Kauf erforderlich, holen Sie zuvor die schriftliche Kundenzusage zum Leistungsumfang, die passende Bestellung und die separate operative Freigabe von Zion ein.",
                       "Musternachfrage für fehlende Nachweise öffnen"),
        }
        suffixes = {"en": ("", ""), "pt-BR": ("-pt", "-pt-br"), "es": ("-es", "-es"),
                    "fr": ("-fr", "-fr"), "de": ("-de", "-de")}
        marker = '<section class="card" aria-labelledby="customer-documentation-pending-title">'
        for lang, (suffix, field_suffix) in suffixes.items():
            with self.subTest(locale=lang):
                source = (ROOT / f"app-network-customer-success-suite-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                self.assertEqual(source.count(marker), 1)
                self.assertEqual(source.count('id="customer-documentation-pending-title"'), 1)
                section = source.split(marker, 1)[1].split("</section>", 1)[0]
                title, description, label = translations[lang]
                target = f"field-documentation-readiness{field_suffix}.html"
                href = f"/zion-app-network/{target}#pedido-titulo"
                self.assertEqual(section, f'<h2 id="customer-documentation-pending-title" tabindex="-1">{title}</h2>'
                                 f'<p>{description}</p><p><a href="{href}" hreflang="{lang}" '
                                 f'data-customer-missing-evidence>{label}</a></p>')
                card = Page(section)
                self.assertEqual(card.find("h2"), [{"id": "customer-documentation-pending-title", "tabindex": "-1"}])
                self.assertEqual(card.find("a"), [{"href": href, "hreflang": lang, "data-customer-missing-evidence": None}])
                self.assertEqual(card.find("form") + card.find("input") + card.find("button"), [])
                self.assertEqual(source.count(href), 1)
                self.assertEqual(source.count('data-customer-acceptance-guide'), 1)
                destination = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(destination.find("html")[0]["lang"], lang)
                self.assertEqual([h for h in destination.find("h2") if h.get("id") == "pedido-titulo"],
                                 [{"id": "pedido-titulo", "tabindex": "-1"}])

    def test_discovery_first_test_card_opens_a_same_language_readiness_case(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                source_suffix = "" if locale == "en" else f".{locale}"
                target_suffix = {"en": "", "pt": "-pt-br"}.get(locale, f"-{locale}")
                source = (ROOT / f"app-network-oct06-discovery{source_suffix}.html").read_text(encoding="utf-8")
                case = f"app-to-pilot-paths-2026{target_suffix}.html"
                expected = f"/zion-app-network/{case}#pilot-readiness-gap"
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                self.assertEqual([a for a in page.find("a") if "data-first-pilot-readiness" in a],
                                 [{"href": expected, "hreflang": lang, "data-first-pilot-readiness": None}])
                benefits = source.split('<div class="grid">', 1)[1].split('</section>', 1)[0]
                cards = benefits.split('<div class="card">')
                self.assertEqual(len(cards), 7)
                self.assertEqual(Page(cards[4].split("</div>", 1)[0]).find("a"),
                                 [{"href": expected, "hreflang": lang, "data-first-pilot-readiness": None}])
                self.assertFalse(page.find("form"))
                target = Page((ROOT / case).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual([s.get("tabindex") for s in target.find("section")
                                  if s.get("id") == "pilot-readiness-gap"], ["-1"])

    def test_supplier_coverage_routes_to_the_local_field_quote_example(self):
        html = (ROOT / "supplier-coverage.html").read_text(encoding="utf-8")
        page = Page(html)
        self.assertFalse(page.find("form"))
        workbenches = {"en": "", "pt": ".pt-br", "es": ".es", "fr": ".fr", "de": ".de"}
        self.assertEqual([a.get("href") for a in page.find("a") if "supplier-quote-" in a.get("href", "")],
                         [f"/apps/supplier-quote-evidence-workbench{workbenches[code]}.html"
                          for code in guides.LOCALES])
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = {"en": "", "pt": "-pt-br"}.get(locale, f"-{locale}")
                guide = f"field-quote-readiness-2026{suffix}.html"
                block = html.split(f'<section id="{locale}"', 1)[1].split("</section>", 1)[0]
                self.assertIn(f'lang="{lang}" class="card" tabindex="-1" '
                              f'aria-labelledby="supplier-coverage-{locale}"', block)
                self.assertIn('data-coverage-comparison', block)
                self.assertIn('500', block)
                self.assertIn('620', block)
                self.assertEqual(Page(block).find("a")[0], {
                    "href": f"/zion-app-network/{guide}#quote-cost-evidence-example",
                    "hreflang": lang,
                    "data-coverage-field-quote": None,
                })
                self.assertEqual(Page(block).find("a")[1], {
                    "href": f"/apps/supplier-quote-evidence-workbench{workbenches[locale]}.html",
                    "hreflang": lang,
                })
                destination = Page((ROOT / guide).read_text(encoding="utf-8"))
                self.assertEqual(destination.find("html")[0]["lang"], lang)
                self.assertEqual([s.get("tabindex") for s in destination.find("section")
                                  if s.get("id") == "quote-cost-evidence-example"], ["-1"])

    def test_field_evidence_language_jumps_preserve_all_five_complete_guides(self):
        page = Page((ROOT / "field-evidence-languages.html").read_text(encoding="utf-8"))
        locales = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr", "de": "de"}
        menu, = [n for n in page.find("nav") if n.get("id") == "guide-languages"]
        self.assertEqual(menu["tabindex"], "-1")
        self.assertEqual({a["href"]: a["lang"] for a in page.find("a") if "lang" in a},
                         {"#" + code: lang for code, lang in locales.items()})
        for code, lang in locales.items():
            with self.subTest(locale=lang):
                section, = [s for s in page.find("section") if s.get("id") == code]
                self.assertEqual((section["lang"], section["tabindex"], section["aria-labelledby"]),
                                 (lang, "-1", f"field-evidence-{code}-title"))
                self.assertIn({"id": f"field-evidence-{code}-title"}, page.find("h2"))
                suffix = "" if code == "en" else "." + lang.lower()
                expected = f"https://ziontechgroup.com/apps/field-service-evidence-guide{suffix}.html"
                self.assertEqual([a["href"] for a in page.find("a") if a["href"] == expected],
                                 [expected])
                html = (ROOT / "field-evidence-languages.html").read_text(encoding="utf-8")
                block = html.split(f'<section id="{code}"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a["href"] for a in Page(block).find("a")], [
                    expected, f"https://ziontechgroup.com/{code}/discovery/", "#guide-languages",
                ])
        self.assertEqual([a["href"] for a in page.find("a") if "data-field-evidence-language-return" in a],
                         ["#guide-languages"] * 5)

    def test_insurance_evidence_wires_worked_examples_to_local_sections(self):
        html = (ROOT / "insurance-evidence-network.html").read_text(encoding="utf-8")
        page = Page(html)
        locales = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr", "de": "de"}
        for code, lang in locales.items():
            with self.subTest(locale=lang):
                sec, = [s for s in page.find("section") if s.get("id") == code]
                self.assertEqual((sec["lang"], sec["tabindex"], sec["aria-labelledby"]),
                                 (lang, "-1", f"{code}-title"))
                target = f"claims-evidence-{code}"
                example, = [a for a in page.find("article") if a.get("id") == target]
                self.assertEqual((example["tabindex"], example["aria-labelledby"]),
                                 ("-1", target + "-title"))
                self.assertEqual([a["href"] for a in page.find("a")
                                  if "data-claims-example" in a and a["href"] == "#" + target],
                                 ["#" + target])
                suffix = "" if code == "en" else "-" + code
                path = f"app-network-batch113-oct07{suffix}.html"
                self.assertIn(
                    {"href": "/zion-app-network/" + path, "hreflang": lang,
                     "data-insurance-planning": None},
                    page.find("a"))
                planning = Page((ROOT / path).read_text(encoding="utf-8"))
                self.assertEqual(planning.find("html")[0]["lang"], lang)
                back = [a for a in planning.find("a") if "data-insurance-evidence-example" in a]
                workbench = [a["href"] for a in planning.find("a")
                             if "insurance-evidence-workbench" in a["href"]]
                if code == "en":
                    self.assertEqual(back, [])
                    self.assertEqual(workbench, ["/apps/insurance-evidence-workbench.html"])
                else:
                    self.assertEqual(back, [{
                        "href": f"/zion-app-network/insurance-evidence-network.html#{target}",
                        "hreflang": lang, "data-insurance-evidence-example": None,
                    }])
                    self.assertEqual(workbench, [])
        self.assertEqual(sum("data-claims-example" in a for a in page.find("a")), 5)
        self.assertEqual(len(page.find("article")), 5)
        self.assertFalse(page.find("form"))
        self.assertNotIn("insurance-evidence-workbench.html", html)
        self.assertNotIn("insurance-finance-guide.html", html)

    def test_localization_hub_routes_to_matching_published_directory_languages(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        stem = "app-network-multilingual-localization-2026"
        locales = {"en": ("", "en"), "pt-BR": ("-pt", "pt"), "es": ("-es", "es"),
                   "fr": ("-fr", "fr"), "de": ("-de", "de")}
        routes = {tag: f"{base}{stem}{pair[0]}.html" for tag, pair in locales.items()}
        scope = {
            "en": "Six checks for reviewing a website in five languages. This is a checklist, not a translation app.",
            "pt-BR": "Seis verificações para revisar um site em cinco idiomas. Esta página é um checklist, não um aplicativo de tradução.",
            "es": "Seis comprobaciones para revisar un sitio web en cinco idiomas. Esta página es una lista de verificación, no una aplicación de traducción.",
            "fr": "Six contrôles pour vérifier un site en cinq langues. Cette page est une liste de vérification, pas une application de traduction.",
            "de": "Sechs Prüfschritte für eine Website in fünf Sprachen. Diese Seite bietet eine Checkliste und ist keine Übersetzungs-App.",
        }
        for tag, (suffix, directory) in locales.items():
            with self.subTest(locale=tag):
                html = (ROOT / f"{stem}{suffix}.html").read_text(encoding="utf-8")
                page = Page(html)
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
                prefix = "" if tag == "pt-BR" else f"/{directory}"
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta green"], [
                    {"class": "cta green", "href": f"https://ziontechgroup.com{prefix}/discovery/#dq",
                     "hreflang": tag},
                ])
                self.assertIn(f"<p data-localization-scope>{scope[tag]}</p>", html)
                self.assertEqual(len(page.find("h3")), 6)
                self.assertFalse(any("/multilingual-localization/" in a["href"] or
                                     a["href"] == "https://github.com/Zion-support/zion-multilingual-localization"
                                     for a in page.find("a")))
                hub_file = "index.html" if tag == "en" else f"home-{directory}.html"
                hub_url = base if tag == "en" else f"{base}{hub_file}"
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta alt"], [
                    {"class": "cta alt", "href": hub_url, "hreflang": tag},
                ])
                self.assertEqual(Page((ROOT / hub_file).read_text()).find("html"), [{"lang": tag}])
                home = "https://ziontechgroup.com" if tag == "en" else f"https://ziontechgroup.com/{directory}/"
                self.assertEqual([a for a in page.find("a") if a.get("href") == home],
                                 [{"href": home, "hreflang": tag}] * 2)
                if tag != "en":
                    self.assertFalse(any(a.get("href") == "https://ziontechgroup.com"
                                         for a in page.find("a")))
                docs = "https://github.com/Zion-support/zion-app-network/blob/main/"
                doc_urls = [docs + "SPOTLIGHT-multilingual-localization-2026.md",
                            docs + "APPS_INDEX-BATCH124-LOCALE.md"]
                self.assertEqual([a for a in page.find("a") if a.get("href") in doc_urls],
                                 [{"href": href, "hreflang": "en"} for href in doc_urls])
                home_label, concept, collection, footer = {
                    "en": ("Zion homepage", "Concept notes (English)", "Collection notes (English)", "Part of the Zion AI App Network"),
                    "pt-BR": ("Página inicial da Zion", "Notas do conceito (em inglês)", "Notas da coleção (em inglês)", "Parte da rede de aplicativos de IA da Zion"),
                    "es": ("Página de inicio de Zion", "Notas del concepto (en inglés)", "Notas de la colección (en inglés)", "Parte de la red de aplicaciones de IA de Zion"),
                    "fr": ("Page d’accueil de Zion", "Notes du concept (en anglais)", "Notes de la collection (en anglais)", "Fait partie du réseau d’applications IA de Zion"),
                    "de": ("Zion-Startseite", "Konzeptnotizen (Englisch)", "Sammlungsnotizen (Englisch)", "Teil des KI-App-Netzwerks von Zion"),
                }[tag]
                self.assertIn(f">← {home_label}</a>", html)
                self.assertIn(f">{home_label}</a> · {footer}</footer>", html)
                self.assertIn(f' href="{doc_urls[0]}" hreflang="en">{concept}</a>', html)
                self.assertIn(f' href="{doc_urls[1]}" hreflang="en">{collection}</a>', html)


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
                top = html.split('<nav class="langbar"', 1)[1].split('</nav>', 1)[0]
                switch = Page(top).find("a")
                self.assertEqual(len(switch), len(routes))
                companion = html.split('<nav class="diagnostic-rework-languages"', 1)[1].split('</nav>', 1)[0]
                local_switches = Page(companion).find("a")
                self.assertEqual(len(local_switches), len(routes) - 1)
                self.assertEqual({(a['lang'], a['hreflang']): a['href'] for a in local_switches},
                                 {(l, l): u.rsplit('/', 1)[-1] + '#diagnostic-rework-example'
                                  for l, u in routes.items() if l != lang})
                self.assertEqual({(a["lang"], a["hreflang"]): a["href"] for a in switch}, {(l, l): u for l, u in routes.items()})
                self.assertEqual([a["lang"] for a in switch if a.get("aria-current") == "page"], [lang])
                target = f"app-to-pilot-paths-2026{'-pt-br' if lang == 'pt-BR' else suffix}.html"
                guide = [a for a in page.find("a") if "data-diagnostic-pilot-guide" in a]
                self.assertEqual(guide, [{"href": f"/zion-app-network/{target}#pilot-acceptance-example", "hreflang": lang, "data-diagnostic-pilot-guide": None}])
                target_page = Page((ROOT / target).read_text())
                self.assertEqual(target_page.find("html")[0]["lang"], lang)
                self.assertEqual([s["tabindex"] for s in target_page.find("section") if s.get("id") == "pilot-acceptance-example"], ["-1"])
                self.assertFalse([a for a in page.find("a") if "ops-diagnostic-sprint" in a["href"]])
                prefix = "/" if lang == "en" else f"/{lang[:2]}/"
                self.assertEqual([a for a in page.find("a") if "data-diagnostic-cost-tool" in a],
                                 [{"href": prefix + "roi-calc/", "hreflang": lang, "data-diagnostic-cost-tool": None}])
                home = "/zion-app-network/" + ("" if lang == "en" else f"home-{lang[:2]}.html")
                self.assertEqual([a for a in page.find("a") if "data-diagnostic-network" in a],
                                 [{"class": "cta alt", "href": home, "hreflang": lang, "data-diagnostic-network": None}])
                discovery_path = "/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/"
                cta = [a for a in page.find("a") if "data-diagnostic-discovery" in a]
                self.assertEqual(cta, [{"class": "cta green", "href": guides.ORIGIN + discovery_path + "#dq",
                                        "hreflang": lang, "data-diagnostic-discovery": None}])
                notice = html.split('<div class="disc">', 1)[1].split('</p>', 1)[0]
                expected = {
                    "en": "Enter your name and email in the free questionnaire to see recommendations on screen and request a copy for you and Zion’s commercial team. Email delivery is not guaranteed.",
                    "pt-BR": "Informe seu nome e e-mail no questionário gratuito para ver recomendações na tela e solicitar uma cópia para você e para o Comercial da Zion. A entrega por e-mail não é garantida.",
                    "es": "Indique su nombre y correo electrónico en el cuestionario gratuito para ver recomendaciones en pantalla y solicitar una copia para usted y el equipo comercial de Zion. No se garantiza la entrega por correo.",
                    "fr": "Indiquez votre nom et votre adresse e-mail dans le questionnaire gratuit pour voir les recommandations à l’écran et demander une copie pour vous et l’équipe commerciale de Zion. La remise par e-mail n’est pas garantie.",
                    "de": "Geben Sie im kostenlosen Fragebogen Ihren Namen und Ihre E-Mail-Adresse an, um Empfehlungen auf dem Bildschirm zu sehen und eine Kopie für sich und das Vertriebsteam von Zion anzufordern. Die Zustellung per E-Mail ist nicht garantiert.",
                }
                self.assertIn(expected[lang], notice)
                self.assertNotRegex(html, r"(?i)48[- ]?(?:hours?|horas?|heures?|stunden)")
                self.assertNotIn("40%", html)
                institution = "https://ziontechgroup.com" if lang == "en" else f"https://ziontechgroup.com/{lang[:2]}/"
                self.assertEqual([a for a in page.find("a") if a.get("href") == institution],
                                 [{"href": institution, "hreflang": lang}] * 2)
                if lang != "en":
                    self.assertFalse(any(a.get("href") == "https://ziontechgroup.com"
                                         for a in page.find("a")))
                label = {
                    "en": "Zion homepage",
                    "pt-BR": "Página inicial da Zion",
                    "es": "Página de inicio de Zion",
                    "fr": "Page d’accueil de Zion",
                    "de": "Zion-Startseite",
                }[lang]
                self.assertIn(f' href="{institution}" hreflang="{lang}">← {label}</a>', html)
                self.assertIn(f' href="{institution}" hreflang="{lang}">{label}</a>', html)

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
                hrefs = [a["href"] for a in page.find("a")]
                self.assertNotIn("https://ziontechgroup.com/voice-field-automation/", hrefs)
                self.assertNotIn("https://github.com/Zion-support/zion-voice-field-automation", hrefs)
                html = report.read_text()
                self.assertEqual(html.count('<p class="guide-status">'), 1)
                self.assertLess(html.index("data-field-handoff-guide"), html.index('id="voice-intake-ideas"'))
                self.assertEqual(html.count('<div class="card"><h3>'), 6)
                self.assertNotIn("Live app", html)
                discovery_path = "/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/"
                discovery_links = [a["href"] for a in page.find("a") if "/discovery/" in a.get("href", "")]
                self.assertEqual(discovery_links, ["https://ziontechgroup.com" + discovery_path])
                self.assertNotIn("40%", report.read_text())
                network = base if lang == "en" else base + f"home{suffix}.html"
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta alt"],
                                 [{"class": "cta alt", "href": network, "hreflang": lang}])
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta green"],
                                 [{"class": "cta green", "href": "https://ziontechgroup.com" + discovery_path,
                                   "hreflang": lang}])
                approval, delivery = {
                    "en": ("the matching PO and separate Zion operational release", "does not submit it or guarantee email delivery"),
                    "pt-BR": ("o PO correspondente e a liberação operacional separada da Zion", "não o envia nem garante a entrega por e-mail"),
                    "es": ("el PO correspondiente y la autorización operativa independiente de Zion", "no lo envía ni garantiza la entrega por correo electrónico"),
                    "fr": ("le PO correspondant et l’autorisation opérationnelle distincte de Zion", "ne le soumet pas et ne garantit pas la remise par e-mail"),
                    "de": ("die passende Bestellnummer (PO) und die separate operative Freigabe von Zion", "sendet ihn nicht ab und garantiert keine E-Mail-Zustellung"),
                }[lang]
                self.assertIn(approval, html)
                self.assertIn(delivery, html)
                self.assertNotIn("commercial@ziontechgroup.com", html)
                self.assertFalse(page.find("form"))

    def test_marketing_campaign_discovery_opens_the_same_language_questionnaire(self):
        for code in ("en", "pt", "es", "fr", "de"):
            with self.subTest(locale=code):
                lang = "pt-BR" if code == "pt" else code
                suffix = "" if code == "en" else "-" + code
                source = (ROOT / f"app-network-ai-marketing-campaign-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html"), [{"lang": lang}])
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta green"],
                                 [{"class": "cta green", "href": discovery, "hreflang": lang}])
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta alt"],
                                 [{"class": "cta alt", "href": f"/zion-app-network/directory-{code}.html#more-guides",
                                   "hreflang": lang}])
                self.assertTrue(any("data-campaign-concept" in p for p in page.find("p")))
                self.assertFalse(page.find("form"))

    def test_power_nameplate_evidence_links_to_the_local_part_quote_example(self):
        for suffix, lang in (("", "en"), ("-pt-br", "pt-BR"), ("-es", "es"), ("-fr", "fr"), ("-de", "de")):
            with self.subTest(locale=lang):
                source = (ROOT / f"power-service-readiness{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html"), [{"lang": lang}])
                self.assertIn({"id": "nameplate-evidence", "tabindex": "-1"}, page.find("h3"))
                section = source.split('id="nameplate-evidence"', 1)[1].split("</section>", 1)[0]
                target_name = f"field-quote-readiness-2026{suffix}.html"
                link = {"data-nameplate-quote-example": None,
                        "href": f"/zion-app-network/{target_name}#quote-part-identification-example",
                        "hreflang": lang}
                self.assertEqual([a for a in Page(section).find("a") if "data-nameplate-quote-example" in a], [link])
                self.assertEqual([a for a in page.find("a") if "data-nameplate-quote-example" in a], [link])
                evidence_name = f"field-documentation-readiness{suffix}.html"
                photo = {"data-nameplate-photo-restriction": None,
                         "href": f"/zion-app-network/{evidence_name}#photo-restriction",
                         "hreflang": lang}
                self.assertEqual(Page(section).find("a"), [link, photo])
                self.assertEqual([a for a in page.find("a") if "data-nameplate-photo-restriction" in a], [photo])
                evidence = Page((ROOT / evidence_name).read_text(encoding="utf-8"))
                self.assertEqual(evidence.find("html"), [{"lang": lang}])
                self.assertEqual([a.get("tabindex") for a in evidence.find("section")
                                  if a.get("id") == "photo-restriction"], ["-1"])
                self.assertFalse(evidence.find("form"))
                target = Page((ROOT / target_name).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html"), [{"lang": lang}])
                self.assertEqual([a.get("tabindex") for a in target.find("section")
                                  if a.get("id") == "quote-part-identification-example"], ["-1"])
                quote_example = (ROOT / target_name).read_text(encoding="utf-8").split(
                    'id="quote-part-identification-example"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(Page(quote_example).find("a"), [{
                    "data-part-identification-next": None,
                    "href": f"storage-maintenance-briefing-2026{suffix}.html#spare-readiness",
                    "hreflang": lang,
                }, {
                    "data-part-identification-power": None,
                    "href": f"/zion-app-network/power-service-readiness{suffix}.html#nameplate-evidence",
                    "hreflang": lang,
                }])
                self.assertFalse(page.find("form"))
                self.assertFalse(page.find("script"))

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
                showcase = f'app-network-batch99-oct08{showcase_suffix}.html'
                source = (ROOT / showcase).read_text()
                launch = Page(source)
                self.assertEqual(launch.find('html')[0]['lang'], lang)
                self.assertIn({'rel': 'canonical', 'href': guides.ORIGIN + '/zion-app-network/' + showcase},
                              launch.find('link'))
                guide_file = f'asset-return-verification-guide{guide_suffix}.html'
                expected = f'/zion-app-network/{guide_file}#verify-return'
                cards = [part for part in source.splitlines() if 'https://ziontechgroup.com/stockout-predictor/' in part]
                self.assertEqual(len(cards), 1)
                self.assertIn('https://github.com/Zion-support/stockout-predictor', cards[0])
                self.assertTrue(cards[0].startswith('<div class="card" id="stock-availability-card" tabindex="-1">'))
                self.assertEqual(source.count('id="stock-availability-card"'), 1)
                self.assertIn(f'<a href="{expected}" hreflang="{lang}">{labels[lang]}</a>', cards[0])
                self.assertEqual(source.count(expected), 1)
                calculator_file = f'app-network-batch73-oct03{showcase_suffix}.html'
                calculator_href = f'/zion-app-network/{calculator_file}#calculator'
                equipment_file = f'equipment-lifecycle-decision-guide-2026{guide_suffix}.html'
                purchase_href = f'/zion-app-network/{equipment_file}#equipment-purchase-lot'
                self.assertEqual(Page(cards[0]).find('a')[-3:], [
                    {'href': expected, 'hreflang': lang},
                    {'href': calculator_href, 'hreflang': lang, 'data-usable-stock-calculator': None},
                    {'href': purchase_href, 'hreflang': lang, 'data-stock-purchase-lot': None},
                ])
                self.assertEqual(source.count(calculator_href), 1)
                self.assertEqual(source.count(purchase_href), 1)
                purchase_conditions = {
                    "en": "Supplier-advertised stock and confirmed future deliveries are not usable stock on site. Verify the matching quantity and expected arrival separately; do not purchase or dispatch without written client acceptance, the matching purchase order and Zion’s separate operational release.",
                    "pt-BR": "Estoque anunciado pelo fornecedor e entregas futuras confirmadas não são estoque utilizável no local. Confira separadamente a quantidade compatível e a previsão de chegada; não compre nem mobilize sem o aceite escrito do cliente, a ordem de compra correspondente e a liberação operacional separada da Zion.",
                    "es": "Las existencias anunciadas por el proveedor y las entregas futuras confirmadas no son inventario utilizable en el sitio. Comprueba por separado la cantidad compatible y la llegada prevista; no compres ni movilices sin la aceptación escrita del cliente, la orden de compra correspondiente y la autorización operativa independiente de Zion.",
                    "fr": "Le stock annoncé par le fournisseur et les livraisons futures confirmées ne constituent pas du stock utilisable sur site. Vérifiez séparément la quantité compatible et la date d’arrivée prévue ; ne procédez à aucun achat ni déplacement sans l’accord écrit du client, le bon de commande correspondant et l’autorisation opérationnelle distincte de Zion.",
                    "de": "Vom Lieferanten angegebener Bestand und bestätigte künftige Lieferungen sind kein einsatzbereiter Bestand vor Ort. Prüfen Sie die passende Stückzahl und die voraussichtliche Ankunft getrennt; bestellen Sie nichts und entsenden Sie niemanden ohne schriftliche Kundenfreigabe, passende Bestellung und gesonderte operative Freigabe von Zion.",
                }
                purchase_labels = {
                    "en": "Review the fictional partial-batch confirmation",
                    "pt-BR": "Veja a confirmação parcial de um lote fictício",
                    "es": "Consulta la confirmación parcial de un lote ficticio",
                    "fr": "Voir la confirmation partielle d’un lot fictif",
                    "de": "Die fiktive Teilbestätigung einer Charge ansehen",
                }
                self.assertIn(f'<p>{purchase_conditions[lang]} <a href="{purchase_href}" '
                              f'hreflang="{lang}" data-stock-purchase-lot>{purchase_labels[lang]}</a>.</p>',
                              cards[0])
                equipment = Page((ROOT / equipment_file).read_text(encoding='utf-8'))
                self.assertEqual(equipment.find('html')[0]['lang'], lang)
                self.assertEqual([attrs for attrs in equipment.find('section')
                                  if attrs.get('id') == 'equipment-purchase-lot'],
                                 [{'class': 'panel', 'id': 'equipment-purchase-lot', 'tabindex': '-1',
                                   'aria-labelledby': 'equipment-purchase-lot-title'}])
                calculator = Page((ROOT / calculator_file).read_text(encoding='utf-8'))
                self.assertEqual(calculator.find('html')[0]['lang'], lang)
                self.assertEqual([a.get('tabindex') for a in calculator.find('section')
                                  if a.get('id') == 'calculator'], ['-1'])
                destination = Page((ROOT / guide_file).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                target = [s for s in destination.find('section') if s.get('id') == 'verify-return']
                self.assertEqual([s.get('tabindex') for s in target], ['-1'])
                model = next(g for g in self.models if g['id'] == 'asset-return-verification')
                locale = 'pt' if lang == 'pt-BR' else lang
                output = guides.render(model, locale, self.models)
                section = output.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(section).find('a') if 'data-guide-section-return' in a],
                                 [{'href': f'/zion-app-network/{showcase}#stock-availability-card',
                                   'hreflang': lang, 'data-guide-section-return': None}])
                self.assertEqual(output, (ROOT / guide_file).read_text())

    def test_agent_marketplace_conversion_links_keep_the_visitor_language(self):
        import ast

        generator = ast.parse((ROOT / "gen_mp.py").read_text(encoding="utf-8"))
        # Historical generator writes files at import; evaluate only its pure definitions.
        names = {"BASE", "CANON", "L", "LANGS", "BODY", "CSS"}
        definitions = [
            node for node in generator.body
            if isinstance(node, ast.FunctionDef)
            or (isinstance(node, ast.Assign)
                and all(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
        ]
        namespace = {}
        exec(compile(ast.Module(body=definitions, type_ignores=[]), "gen_mp.py", "exec"), namespace)
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-agent-marketplace-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                expected = [
                    {"class": "cta green", "href": discovery, "hreflang": lang},
                    {"class": "cta alt", "href": hub, "hreflang": lang},
                ]
                for html in (source, namespace["assemble"](code)):
                    panel = Page(html.split('<div class="disc">', 1)[1].split("</div>", 1)[0])
                    self.assertEqual(panel.find("a"), expected)
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])

    def test_ai_sdr_multi_agent_conversion_links_keep_the_visitor_language(self):
        import ast

        generator = ast.parse((ROOT / "gen_sdr.py").read_text(encoding="utf-8"))
        # Historical generator writes files at import; evaluate only its pure definitions.
        names = {"BASE", "CANON", "L", "LANGS", "BODY", "CSS"}
        definitions = [
            node for node in generator.body
            if isinstance(node, ast.FunctionDef)
            or (isinstance(node, ast.Assign)
                and all(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
        ]
        namespace = {}
        exec(compile(ast.Module(body=definitions, type_ignores=[]), "gen_sdr.py", "exec"), namespace)
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-ai-sdr-multi-agent-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                expected = [
                    {"class": "cta green", "href": discovery, "hreflang": lang},
                    {"class": "cta alt", "href": hub, "hreflang": lang},
                ]
                for html in (source, namespace["assemble"](code)):
                    panel = Page(html.split('<div class="disc">', 1)[1].split("</div>", 1)[0])
                    self.assertEqual(panel.find("a"), expected)
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])

    def test_content_intelligence_geo_agent_conversion_links_keep_the_visitor_language(self):
        import ast

        generator = ast.parse((ROOT / "gen_geoagent.py").read_text(encoding="utf-8"))
        # Historical generator writes files at import; evaluate only its pure definitions.
        names = {"BASE", "CANON", "L", "LANGS", "BODY", "CSS"}
        definitions = [
            node for node in generator.body
            if isinstance(node, ast.FunctionDef)
            or (isinstance(node, ast.Assign)
                and all(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
        ]
        namespace = {}
        exec(compile(ast.Module(body=definitions, type_ignores=[]), "gen_geoagent.py", "exec"), namespace)
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-content-intelligence-geo-agent-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                expected = [
                    {"class": "cta green", "href": discovery, "hreflang": lang},
                    {"class": "cta alt", "href": hub, "hreflang": lang},
                ]
                for html in (source, namespace["assemble"](code)):
                    panel = Page(html.split('<div class="disc">', 1)[1].split("</div>", 1)[0])
                    self.assertEqual(panel.find("a"), expected)
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])

    def test_content_intelligence_geo_agent_manual_guide_has_no_unverified_app_links(self):
        import ast
        from html import unescape

        generator = ast.parse((ROOT / "gen_geoagent.py").read_text(encoding="utf-8"))
        names = {"BASE", "CANON", "L", "LANGS", "BODY", "CSS"}
        definitions = [
            node for node in generator.body
            if isinstance(node, ast.FunctionDef)
            or (isinstance(node, ast.Assign)
                and all(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
        ]
        namespace = {}
        exec(compile(ast.Module(body=definitions, type_ignores=[]), "gen_geoagent.py", "exec"), namespace)
        expected = [
            ("en", "Concept only — app availability not verified", "Use this guide to plan a manual review of content and AI-answer visibility. Free Discovery offers up to four suggested resources and lets you request an email summary; delivery, a GEO playbook, and citations or rankings in third-party AI answers are not guaranteed.", "Plan a manual evidence-based review of published content, AI-answer mentions and briefs for human review. App availability is not verified."),
            ("pt", "Apenas conceito — disponibilidade do app não verificada", "Use este guia para planejar uma revisão manual do conteúdo e da visibilidade nas respostas de IA. O Discovery gratuito oferece até quatro recursos sugeridos e permite solicitar um resumo por e-mail; a entrega, um plano GEO e citações ou posições em respostas de IA de terceiros não são garantidos.", "Planeje uma revisão manual, baseada em evidências, de conteúdo publicado, menções em respostas de IA e briefings para revisão humana. A disponibilidade do app não foi verificada."),
            ("es", "Solo concepto — disponibilidad de la aplicación sin verificar", "Use esta guía para planificar una revisión manual del contenido y de la visibilidad en respuestas de IA. El Discovery gratuito ofrece hasta cuatro recursos sugeridos y permite solicitar un resumen por correo; no garantiza la entrega, un plan GEO ni citas o posiciones en respuestas de IA de terceros.", "Planifique una revisión manual basada en evidencias del contenido publicado, las menciones en respuestas de IA y las propuestas para revisión humana. La disponibilidad de la aplicación no está verificada."),
            ("fr", "Concept uniquement — disponibilité de l’application non vérifiée", "Utilisez ce guide pour planifier une analyse manuelle du contenu et de sa visibilité dans les réponses de l’IA. Le Discovery gratuit propose jusqu’à quatre ressources et permet de demander un récapitulatif par courriel ; ni sa réception, ni un plan GEO, ni les citations ou classements dans les réponses d’IA tierces ne sont garantis.", "Planifiez une analyse manuelle fondée sur des preuves du contenu publié, des mentions dans les réponses de l’IA et des propositions à faire relire. La disponibilité de l’application n’est pas vérifiée."),
            ("de", "Nur Konzept – App-Verfügbarkeit nicht bestätigt", "Nutzen Sie diesen Leitfaden zur Planung einer manuellen Prüfung von Inhalten und ihrer Sichtbarkeit in KI-Antworten. Das kostenlose Discovery bietet bis zu vier vorgeschlagene Ressourcen und ermöglicht die Anforderung einer Zusammenfassung per E-Mail. Die Zustellung, ein GEO-Plan sowie Zitate oder Platzierungen in KI-Antworten Dritter sind nicht garantiert.", "Planen Sie eine manuelle, beleggestützte Prüfung veröffentlichter Inhalte, Erwähnungen in KI-Antworten und Briefings zur menschlichen Prüfung. Die App-Verfügbarkeit ist nicht bestätigt."),
        ]
        for code, status, discovery, pitch in expected:
            with self.subTest(locale=code):
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-content-intelligence-geo-agent-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                generated = namespace["assemble"](code)
                lang = "pt-BR" if code == "pt" else code
                for html in (source, generated):
                    nav = Page(re.search(r'<nav class="langbar"[^>]*>.*?</nav>', html, re.S).group())
                    links = nav.find("a")
                    self.assertEqual(len(links), 5)
                    active = [a for a in links if "active" in a.get("class", "").split()]
                    self.assertEqual(len(active), 1)
                    self.assertEqual(active[0]["href"].rsplit("/", 1)[-1], name)
                    if html is source:
                        self.assertEqual(active[0]["href"], "https://ziontechgroup.com/zion-app-network/" + name)
                        self.assertEqual(active[0].get("lang"), lang)
                        self.assertEqual(active[0].get("hreflang"), lang)
                        self.assertEqual(active[0].get("aria-current"), "page")
                for html in (source, generated):
                    self.assertNotIn("https://ziontechgroup.com/content-intelligence-geo-agent/", html)
                    self.assertNotIn("https://github.com/Zion-support/zion-content-intelligence-geo-agent", html)
                    cards = re.findall(r'<div class="card">(.*?)</div>', html, re.S)
                    self.assertEqual(len(cards), 6)
                    for card in cards:
                        self.assertEqual(Page(card).find("a"), [])
                        self.assertEqual(Page(card).find("span"), [{"class": "app-availability"}])
                        self.assertEqual(unescape(re.search(r'<span class="app-availability">(.*?)</span>', card).group(1)), status)
                    panel = html.split('<div class="disc">', 1)[1].split('</div>', 1)[0]
                    self.assertEqual(unescape(re.search(r'<p>(.*?)</p>', panel).group(1)), discovery)
                    header = html.split('<header>', 1)[1].split('</header>', 1)[0]
                    self.assertEqual(unescape(re.search(r'<p>(.*?)</p>', header).group(1)), pitch)
                # The generator and tracked guide must agree on all six manual cards.
                self.assertEqual(re.findall(r'<div class="card">(.*?)</div>', source, re.S),
                                 re.findall(r'<div class="card">(.*?)</div>', generated, re.S))

    def test_geo_agent_historical_documentation_distinguishes_concept_from_deployment(self):
        from html import unescape

        docs = ("SPOTLIGHT-content-intelligence-geo-agent-2026.md",
                "APPS_INDEX-BATCH126-GEOAGENT.md",
                "app-network-content-intelligence-geo-agent-2026.md")
        for doc in docs:
            with self.subTest(document=doc):
                text = (ROOT / doc).read_text(encoding="utf-8")
                self.assertIn("Five-language guide published.", text)
                self.assertIn("have not been verified as available", text)
                self.assertIn("does not establish a deployed scanner, monitor, automation or integration", text)
                self.assertNotIn("https://ziontechgroup.com/content-intelligence-geo-agent/", text)
                self.assertNotIn("40% markup", text)
                self.assertNotIn("get cited in AI answers", text)
        expected = [
            ("en", "A manual guide to reviewing content and AI-answer visibility. App availability is not verified.", "Historical concept notes (EN)", "Historical batch rollup (EN)"),
            ("pt", "Guia manual para revisar conteúdo e visibilidade nas respostas de IA. Disponibilidade do app não verificada.", "Notas históricas do conceito (EN)", "Resumo histórico do lote (EN)"),
            ("es", "Guía manual para revisar contenido y visibilidad en respuestas de IA. Disponibilidad de la aplicación sin verificar.", "Notas históricas del concepto (EN)", "Resumen histórico del lote (EN)"),
            ("fr", "Guide manuel pour examiner le contenu et sa visibilité dans les réponses de l’IA. Disponibilité de l’application non vérifiée.", "Notes historiques du concept (EN)", "Récapitulatif historique du lot (EN)"),
            ("de", "Manueller Leitfaden zur Prüfung von Inhalten und Sichtbarkeit in KI-Antworten. App-Verfügbarkeit nicht bestätigt.", "Historische Konzeptnotizen (EN)", "Historische Chargenübersicht (EN)"),
        ]
        for code, description, notes, rollup in expected:
            with self.subTest(locale=code):
                suffix = "" if code == "en" else f"-{code}"
                source = (ROOT / f"app-network-content-intelligence-geo-agent-2026{suffix}.html").read_text(encoding="utf-8")
                self.assertIn(description, unescape(source))
                self.assertIn(f'/{docs[0]}">{notes}</a>', source)
                self.assertIn(f'/{docs[1]}">{rollup}</a>', source)

    def test_geotopics_manual_guide_has_no_unverified_app_links(self):
        import ast
        from html import unescape

        generator = ast.parse((ROOT / "gen_geo.py").read_text(encoding="utf-8"))
        names = {"BASE", "CANON", "L", "LANGS", "BODY", "CSS"}
        definitions = [
            node for node in generator.body
            if isinstance(node, ast.FunctionDef)
            or (isinstance(node, ast.Assign)
                and all(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
        ]
        namespace = {}
        exec(compile(ast.Module(body=definitions, type_ignores=[]), "gen_geo.py", "exec"), namespace)
        expected = [
            ("en", "Concept only — app availability not verified", "GEO Topic Clusters — Manual Planning Guide", "A manual guide to organizing GEO topics and reviewing content evidence. App availability is not verified.", "Plan topic clusters, direct answers and evidence-based comparisons for human review. App availability is not verified.", "Free Discovery offers up to four suggested resources and lets you request an email summary. Delivery, a GEO audit or report, and citations or rankings in third-party AI answers are not guaranteed.", "Historical concept notes (EN)", "Historical batch rollup (EN)"),
            ("pt", "Apenas conceito — disponibilidade do app não verificada", "Clusters de tópicos GEO — Guia de planejamento manual", "Guia manual para organizar tópicos GEO e revisar evidências de conteúdo. Disponibilidade do app não verificada.", "Planeje clusters de tópicos, respostas diretas e comparações baseadas em evidências para revisão humana. A disponibilidade do app não foi verificada.", "O Discovery gratuito oferece até quatro recursos sugeridos e permite solicitar um resumo por e-mail. A entrega, uma auditoria ou relatório GEO e citações ou posições em respostas de IA de terceiros não são garantidos.", "Notas históricas do conceito (EN)", "Resumo histórico do lote (EN)"),
            ("es", "Solo concepto — disponibilidad de la aplicación sin verificar", "Clústeres de temas GEO — Guía de planificación manual", "Guía manual para organizar temas GEO y revisar evidencias de contenido. Disponibilidad de la aplicación sin verificar.", "Planifique clústeres de temas, respuestas directas y comparaciones basadas en evidencias para revisión humana. La disponibilidad de la aplicación no está verificada.", "El Discovery gratuito ofrece hasta cuatro recursos sugeridos y permite solicitar un resumen por correo. No se garantizan la entrega, una auditoría o informe GEO ni citas o posiciones en respuestas de IA de terceros.", "Notas históricas del concepto (EN)", "Resumen histórico del lote (EN)"),
            ("fr", "Concept uniquement — disponibilité de l’application non vérifiée", "Groupes thématiques GEO — Guide de planification manuelle", "Guide manuel pour organiser les sujets GEO et examiner les preuves relatives au contenu. Disponibilité de l’application non vérifiée.", "Planifiez des groupes thématiques, des réponses directes et des comparaisons fondées sur des preuves, à faire relire. La disponibilité de l’application n’est pas vérifiée.", "Le Discovery gratuit propose jusqu’à quatre ressources et permet de demander un récapitulatif par courriel. Ni sa réception, ni un audit ou rapport GEO, ni les citations ou classements dans les réponses d’IA tierces ne sont garantis.", "Notes historiques du concept (EN)", "Récapitulatif historique du lot (EN)"),
            ("de", "Nur Konzept – App-Verfügbarkeit nicht bestätigt", "GEO-Themencluster — Leitfaden zur manuellen Planung", "Manueller Leitfaden zur Gliederung von GEO-Themen und Prüfung von Inhaltsbelegen. App-Verfügbarkeit nicht bestätigt.", "Planen Sie Themencluster, direkte Antworten und beleggestützte Vergleiche zur menschlichen Prüfung. Die App-Verfügbarkeit ist nicht bestätigt.", "Das kostenlose Discovery bietet bis zu vier vorgeschlagene Ressourcen und ermöglicht die Anforderung einer Zusammenfassung per E-Mail. Die Zustellung, ein GEO-Audit oder -Bericht sowie Zitate oder Platzierungen in KI-Antworten Dritter sind nicht garantiert.", "Historische Konzeptnotizen (EN)", "Historische Chargenübersicht (EN)"),
        ]
        for code, status, title, description, pitch, discovery, notes, rollup in expected:
            with self.subTest(locale=code):
                lang = "pt-BR" if code == "pt" else code
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-geotopics-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                generated = namespace["assemble"](code)
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                canonical = "https://ziontechgroup.com/zion-app-network/" + name
                self.assertEqual([a["href"] for a in Page(source).find("link") if a.get("rel") == "canonical"], [canonical])
                discovery_href = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                for html in (source, generated):
                    nav = Page(re.search(r'<nav class="langbar"[^>]*>.*?</nav>', html, re.S).group())
                    links = nav.find("a")
                    self.assertEqual(len(links), 5)
                    active = [a for a in links if "active" in a.get("class", "").split()]
                    self.assertEqual(len(active), 1)
                    self.assertEqual(active[0]["href"].rsplit("/", 1)[-1], name)
                    if html is source:
                        self.assertEqual(active[0]["href"], canonical)
                        self.assertEqual(active[0].get("lang"), lang)
                        self.assertEqual(active[0].get("hreflang"), lang)
                        self.assertEqual(active[0].get("aria-current"), "page")
                    self.assertNotIn("https://ziontechgroup.com/geo-topics/", html)
                    self.assertNotIn("https://github.com/Zion-support/zion-geo-topics", html)
                    self.assertEqual(unescape(re.search(r'<title>(.*?)</title>', html).group(1)),
                                     title + " — Zion Tech Group")
                    self.assertEqual([m["content"] for m in Page(html).find("meta") if m.get("name") == "description"],
                                     [f"[{description}] — Zion Tech Group · Part of the Zion AI App Network"])
                    self.assertEqual([m["content"] for m in Page(html).find("meta") if m.get("property") == "og:description"],
                                     [f"[{description}]"])
                    self.assertEqual([m["content"] for m in Page(html).find("meta") if m.get("property") == "og:title"],
                                     [f"[{title} — Zion Tech Group]"])
                    header = html.split('<header>', 1)[1].split('</header>', 1)[0]
                    self.assertEqual(unescape(re.search(r'<h1>(.*?)</h1>', header).group(1)), "🌐 " + title)
                    self.assertEqual(unescape(re.search(r'<p>(.*?)</p>', header).group(1)), pitch)
                    cards = re.findall(r'<div class="card">(.*?)</div>', html, re.S)
                    self.assertEqual(len(cards), 6)
                    for card in cards:
                        self.assertEqual(Page(card).find("a"), [])
                        self.assertEqual(Page(card).find("span"), [{"class": "app-availability"}])
                        self.assertEqual(unescape(re.search(r'<span class="app-availability">(.*?)</span>', card).group(1)), status)
                    panel = html.split('<div class="disc">', 1)[1].split('</div>', 1)[0]
                    self.assertEqual(unescape(re.search(r'<p>(.*?)</p>', panel).group(1)), discovery)
                    self.assertEqual(Page(panel).find("a"), [
                        {"class": "cta green", "href": discovery_href, "hreflang": lang},
                        {"class": "cta alt", "href": hub, "hreflang": lang},
                    ])
                    self.assertIn(f'/SPOTLIGHT-geotopics-2026.md">{notes}</a>', html)
                    self.assertIn(f'/APPS_INDEX-BATCH120-GEO.md">{rollup}</a>', html)
                self.assertEqual(re.findall(r'<div class="card">(.*?)</div>', source, re.S),
                                 re.findall(r'<div class="card">(.*?)</div>', generated, re.S))

    def test_geotopics_historical_documentation_distinguishes_concept_from_deployment(self):
        docs = ("SPOTLIGHT-geotopics-2026.md",
                "APPS_INDEX-BATCH120-GEO.md",
                "app-network-geotopics-2026.md")
        for doc in docs:
            with self.subTest(document=doc):
                text = (ROOT / doc).read_text(encoding="utf-8")
                self.assertIn("Five-language guide published.", text)
                self.assertIn("have not been verified as available", text)
                self.assertIn("does not establish a deployed audit tool, scanner, automation or integration", text)
                self.assertNotIn("https://ziontechgroup.com/geo-topics/", text)
                self.assertNotIn("https://github.com/Zion-support/zion-geo-topics", text)
                self.assertNotIn("40% markup", text)
                self.assertIn("Acceptance of a request is not proof of delivery.", text)
                self.assertIn("A GEO audit or report, citations and rankings are not guaranteed.", text)
                self.assertIn("formal written acceptance, matching PO and separate Zion operational release", text)
        spec = (ROOT / docs[-1]).read_text(encoding="utf-8")
        for suffix in ("", "-pt", "-es", "-fr", "-de"):
            self.assertIn(f"https://ziontechgroup.com/zion-app-network/app-network-geotopics-2026{suffix}.html", spec)

    def test_vertical_trust_manual_guide_has_no_unverified_app_links(self):
        import ast
        from html import unescape

        generator = ast.parse((ROOT / "gen_trust.py").read_text(encoding="utf-8"))
        names = {"BASE", "CANON", "L", "LANGS", "BODY", "CSS"}
        definitions = [
            node for node in generator.body
            if isinstance(node, ast.FunctionDef)
            or (isinstance(node, ast.Assign)
                and all(isinstance(target, ast.Name) and target.id in names
                        for target in node.targets))
        ]
        namespace = {}
        exec(compile(ast.Module(body=definitions, type_ignores=[]), "gen_trust.py", "exec"), namespace)
        expected = [
            ("en", "Concept only — app availability not verified", "Vertical Trust — Manual Governance Planning Guide", "A manual guide to discussing governance and evidence requirements for AI projects. App availability is not verified; this is not legal advice or a compliance assessment.", "Plan questions for qualified security, privacy and legal reviewers. This guide does not assess compliance, certify a system or access real client data. App availability is not verified.", "Free Discovery offers up to four suggested resources and lets you request an email summary. Delivery, a compliance-readiness report, certification or compliance outcomes are not guaranteed. Do not submit regulated or confidential data.", "Historical concept notes (EN)", "Historical batch rollup (EN)"),
            ("pt", "Apenas conceito — disponibilidade do app não verificada", "Vertical Trust — Guia de planejamento manual de governança", "Guia manual para discutir requisitos de governança e evidências em projetos de IA. Disponibilidade do app não verificada; não é assessoria jurídica nem avaliação de conformidade.", "Planeje perguntas para profissionais qualificados de segurança, privacidade e direito. Este guia não avalia conformidade, certifica sistemas nem acessa dados reais de clientes. A disponibilidade do app não foi verificada.", "O Discovery gratuito oferece até quatro recursos sugeridos e permite solicitar um resumo por e-mail. A entrega, um relatório de preparação para conformidade, certificações ou resultados de conformidade não são garantidos. Não envie dados regulados ou confidenciais.", "Notas históricas do conceito (EN)", "Resumo histórico do lote (EN)"),
            ("es", "Solo concepto — disponibilidad de la aplicación sin verificar", "Vertical Trust — Guía de planificación manual de gobernanza", "Guía manual para discutir requisitos de gobernanza y evidencias en proyectos de IA. Disponibilidad de la aplicación sin verificar; no es asesoramiento jurídico ni evaluación de cumplimiento.", "Planifique preguntas para profesionales cualificados de seguridad, privacidad y derecho. Esta guía no evalúa el cumplimiento, certifica sistemas ni accede a datos reales de clientes. La disponibilidad de la aplicación no está verificada.", "El Discovery gratuito ofrece hasta cuatro recursos sugeridos y permite solicitar un resumen por correo. No se garantizan la entrega, un informe de preparación para el cumplimiento, una certificación ni los resultados de cumplimiento. No envíe datos regulados o confidenciales.", "Notas históricas del concepto (EN)", "Resumen histórico del lote (EN)"),
            ("fr", "Concept uniquement — disponibilité de l’application non vérifiée", "Vertical Trust — Guide de planification manuelle de la gouvernance", "Guide manuel pour examiner les exigences de gouvernance et les preuves relatives aux projets d’IA. Disponibilité de l’application non vérifiée ; ni conseil juridique ni évaluation de conformité.", "Préparez des questions à adresser aux professionnels qualifiés en sécurité, protection des données et droit. Ce guide n’évalue pas la conformité, ne certifie aucun système et n’accède pas aux données réelles des clients. La disponibilité de l’application n’est pas vérifiée.", "Le Discovery gratuit propose jusqu’à quatre ressources et permet de demander un récapitulatif par courriel. Ni sa réception, ni un rapport de préparation à la conformité, ni une certification ou un résultat de conformité ne sont garantis. Ne transmettez pas de données réglementées ou confidentielles.", "Notes historiques du concept (EN)", "Récapitulatif historique du lot (EN)"),
            ("de", "Nur Konzept – App-Verfügbarkeit nicht bestätigt", "Vertical Trust — Leitfaden zur manuellen Governance-Planung", "Manueller Leitfaden zur Erörterung von Governance- und Nachweisanforderungen bei KI-Projekten. App-Verfügbarkeit nicht bestätigt; keine Rechtsberatung oder Konformitätsprüfung.", "Planen Sie Fragen an qualifizierte Fachleute für Sicherheit, Datenschutz und Recht. Dieser Leitfaden prüft keine Konformität, zertifiziert keine Systeme und greift nicht auf reale Kundendaten zu. Die App-Verfügbarkeit ist nicht bestätigt.", "Das kostenlose Discovery bietet bis zu vier vorgeschlagene Ressourcen und ermöglicht die Anforderung einer Zusammenfassung per E-Mail. Die Zustellung, ein Bericht zur Konformitätsbereitschaft, eine Zertifizierung oder Konformitätsergebnisse sind nicht garantiert. Übermitteln Sie keine regulierten oder vertraulichen Daten.", "Historische Konzeptnotizen (EN)", "Historische Chargenübersicht (EN)"),
        ]
        for code, status, title, description, pitch, discovery, notes, rollup in expected:
            with self.subTest(locale=code):
                lang = "pt-BR" if code == "pt" else code
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-vertical-trust-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                generated = namespace["assemble"](code)
                self.assertEqual(generated, source, "Generator must reproduce the tracked locale exactly")
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                canonical = "https://ziontechgroup.com/zion-app-network/" + name
                self.assertEqual([a["href"] for a in Page(source).find("link") if a.get("rel") == "canonical"], [canonical])
                discovery_href = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                for html in (source, generated):
                    nav = Page(re.search(r'<nav class="langbar"[^>]*>.*?</nav>', html, re.S).group())
                    links = nav.find("a")
                    self.assertEqual(len(links), 5)
                    active = [a for a in links if "active" in a.get("class", "").split()]
                    self.assertEqual(len(active), 1)
                    self.assertEqual(active[0]["href"].rsplit("/", 1)[-1], name)
                    if html is source:
                        self.assertEqual(active[0]["href"], canonical)
                        self.assertEqual(active[0].get("lang"), lang)
                        self.assertEqual(active[0].get("hreflang"), lang)
                        self.assertEqual(active[0].get("aria-current"), "page")
                    self.assertNotIn("https://ziontechgroup.com/vertical-trust/", html)
                    self.assertNotIn("https://github.com/Zion-support/zion-vertical-trust", html)
                    self.assertEqual(unescape(re.search(r'<title>(.*?)</title>', html).group(1)),
                                     title + " — Zion Tech Group")
                    self.assertEqual([m["content"] for m in Page(html).find("meta") if m.get("name") == "description"],
                                     [f"[{description}] — Zion Tech Group · Part of the Zion AI App Network"])
                    self.assertEqual([m["content"] for m in Page(html).find("meta") if m.get("property") == "og:description"],
                                     [f"[{description}]"])
                    self.assertEqual([m["content"] for m in Page(html).find("meta") if m.get("property") == "og:title"],
                                     [f"[{title} — Zion Tech Group]"])
                    header = html.split('<header>', 1)[1].split('</header>', 1)[0]
                    self.assertEqual(unescape(re.search(r'<h1>(.*?)</h1>', header).group(1)), "🛡️ " + title)
                    self.assertEqual(unescape(re.search(r'<p>(.*?)</p>', header).group(1)), pitch)
                    cards = re.findall(r'<div class="card">(.*?)</div>', html, re.S)
                    self.assertEqual(len(cards), 6)
                    for card in cards:
                        self.assertEqual(Page(card).find("a"), [])
                        self.assertEqual(Page(card).find("span"), [{"class": "app-availability"}])
                        self.assertEqual(unescape(re.search(r'<span class="app-availability">(.*?)</span>', card).group(1)), status)
                    panel = html.split('<div class="disc">', 1)[1].split('</div>', 1)[0]
                    self.assertEqual(unescape(re.search(r'<p>(.*?)</p>', panel).group(1)), discovery)
                    self.assertEqual(Page(panel).find("a"), [
                        {"class": "cta green", "href": discovery_href, "hreflang": lang},
                        {"class": "cta alt", "href": hub, "hreflang": lang},
                    ])
                    self.assertIn(f'/SPOTLIGHT-vertical-trust-2026.md">{notes}</a>', html)
                    self.assertIn(f'/APPS_INDEX-BATCH122-TRUST.md">{rollup}</a>', html)
                self.assertEqual(re.findall(r'<div class="card">(.*?)</div>', source, re.S),
                                 re.findall(r'<div class="card">(.*?)</div>', generated, re.S))

    def test_vertical_trust_historical_documentation_distinguishes_concept_from_deployment(self):
        docs = ("SPOTLIGHT-vertical-trust-2026.md",
                "APPS_INDEX-BATCH122-TRUST.md",
                "app-network-vertical-trust-2026.md")
        for doc in docs:
            with self.subTest(document=doc):
                text = (ROOT / doc).read_text(encoding="utf-8")
                self.assertIn("Five-language guide published.", text)
                self.assertIn("have not been verified as available", text)
                self.assertIn("does not establish deployed controls, audit logging, certification, compliance or automated integration", text)
                self.assertNotIn("https://ziontechgroup.com/vertical-trust/", text)
                self.assertNotIn("https://github.com/Zion-support/zion-vertical-trust", text)
                self.assertNotIn("40% markup", text)
                self.assertNotIn("45%", text)
                self.assertNotIn("70%", text)
                self.assertIn("not legal advice or a compliance assessment", text)
                self.assertIn("Do not submit regulated or confidential data.", text)
                self.assertIn("Acceptance of a request is not proof of delivery.", text)
                self.assertIn("A compliance-readiness report, certification or compliance outcome is not guaranteed.", text)
                self.assertIn("formal written acceptance, matching PO and separate Zion operational release", text)
        spec = (ROOT / docs[-1]).read_text(encoding="utf-8")
        for suffix in ("", "-pt", "-es", "-fr", "-de"):
            self.assertIn(f"https://ziontechgroup.com/zion-app-network/app-network-vertical-trust-2026{suffix}.html", spec)

    def test_batch98_discovery_panel_keeps_the_visitor_language(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        claims = {
            "en": "Delivery is not guaranteed; a suggested resource is not proof of deployment.",
            "pt-BR": "A entrega não é garantida; um recurso sugerido não comprova a implantação.",
            "es": "La entrega no está garantizada; un recurso sugerido no demuestra que esté desplegado.",
            "fr": "La livraison n’est pas garantie ; une ressource suggérée ne prouve pas son déploiement.",
            "de": "Die Zustellung ist nicht garantiert; ein Ressourcenvorschlag belegt keine Bereitstellung.",
        }
        apps = ("athlete-performance-analyzer", "injury-risk-predictor", "match-day-ops-planner",
                "fan-engagement-ai", "ticket-dynamic-pricing", "venue-demand-forecaster",
                "team-performance-analytics", "sports-video-highlights")
        for lang in claims:
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                source = (ROOT / f"app-network-batch98-oct06{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                panel = source.split('<div class="disc">', 1)[1].split("</div>", 1)[0]
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home = base + ("" if code == "en" else f"home-{code}.html")
                self.assertEqual(Page(panel).find("a"), [
                    {"class": "cta", "href": discovery, "hreflang": lang},
                    {"class": "cta", "href": home, "hreflang": lang, "style": "background:#0f172a"},
                ])
                self.assertIn(claims[lang], panel)
                self.assertNotIn("800+", panel)
                self.assertNotIn("mailto:", panel)
                grid = source.split('<div class="grid">', 1)[1].split('<div class="disc">', 1)[0]
                self.assertEqual([a["href"] for a in Page(grid).find("a")], [
                    href for app in apps for href in (
                        f"https://ziontechgroup.com/{app}/",
                        f"https://github.com/Zion-support/{app}",
                    )
                ])

    def test_batch98_footer_returns_to_the_local_planning_directory(self):
        labels = {
            "en": "More planning guides",
            "pt-BR": "Mais guias de planejamento",
            "es": "Más guías de planificación",
            "fr": "Autres guides de planification",
            "de": "Weitere Planungsleitfäden",
        }
        data = json.loads((ROOT / "_data/more_guides.json").read_text(encoding="utf-8"))
        for lang, label in labels.items():
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-batch98-oct06{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(Page(source).find("html")[0]["lang"], lang)
                footer = source.split('<p style="margin-top:24px">', 1)[1].split("</p>", 1)[0]
                directory = f"https://ziontechgroup.com/zion-app-network/directory-{code}.html#more-guides"
                self.assertEqual(Page(footer).find("a"), [
                    {"href": "https://ziontechgroup.com"},
                    {"href": directory, "hreflang": lang},
                ])
                self.assertIn(f'>{label}</a>', footer)
                self.assertNotIn("SPOTLIGHT-2026-10-06-BATCH98.md", source)
                self.assertEqual(len([
                    link for group in data["groups"] for link in group["links"]
                    if link["href"].get(code) == f"/zion-app-network/{name}"
                ]), 1)

    def test_logistics_collection_conversion_links_keep_the_visitor_language(self):
        for lang in ("en", "pt-BR", "es", "fr", "de"):
            with self.subTest(locale=lang):
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                name = f"app-network-batch99-oct08{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                discovery = "https://ziontechgroup.com" + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                home_file = "index.html" if code == "en" else f"home-{code}.html"
                hub = "https://ziontechgroup.com/zion-app-network/" + ("" if code == "en" else home_file)
                panel = Page(source.split('<div class="disc">', 1)[1].split("</div>", 1)[0])
                self.assertEqual([a for a in panel.find("a") if a.get("class") == "cta"], [
                    {"class": "cta", "href": discovery, "hreflang": lang},
                    {"class": "cta", "href": hub, "hreflang": lang, "style": "background:#0f172a"},
                ])
                self.assertEqual(Page((ROOT / home_file).read_text()).find("html"), [{"lang": lang}])
                self.assertIn(f"lang: {lang}", (ROOT / f"directory-{code}.html").read_text().splitlines())
                groups = json.loads((ROOT / "_data/more_guides.json").read_text())["groups"]
                entries = [link["href"][code] for group in groups for link in group["links"]]
                self.assertEqual(entries.count(f"/zion-app-network/{name}"), 1)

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

    def test_storage_acceptance_matches_only_the_verified_scope(self):
        guide = next(model for model in self.models if model["id"] == "storage-maintenance")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                model = next(section for section in guide["locales"][locale]["sections"]
                             if section["id"] == "client-review")
                table = model["table"]
                self.assertEqual(len(table["columns"]), 3)
                self.assertEqual(len(table["rows"]), 2)
                self.assertIn("ST-12", table["caption"])
                for letter in ("A", "B"):
                    self.assertRegex(table["rows"][0][1], rf"\b{letter}\b")
                self.assertRegex(table["rows"][1][1], r"\bA\b")
                self.assertNotRegex(table["rows"][1][1], r"\bB\b")
                self.assertRegex(table["rows"][1][2], r"\bB\b")
                html = guides.render(guide, locale, self.models)
                self.assertEqual(html, (ROOT / guides.local_path(guide, locale)).read_text(encoding="utf-8"))
                page = Page(html)
                self.assertEqual([a for a in page.find("section") if a.get("id") == "client-review"],
                                 [{"class": "section", "id": "client-review", "tabindex": "-1",
                                   "aria-labelledby": "client-review-title"}])
                source = html.split('id="client-review"', 1)[1].split("</section>", 1)[0]
                self.assertIn(guides.comparison_table(table), source)
                self.assertEqual(len(Page(source).find("article")), 2)
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                example_href = f"/zion-app-network/field-service-completion-pack-2026{suffix}.html#representative-test"
                self.assertEqual([a for a in Page(source).find("a") if a.get("href") == example_href],
                                 [{"href": example_href, "hreflang": guides.UI[locale]["lang"]}])
                target_name = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                acceptance_href = f"/zion-app-network/{target_name}#acceptance-pending-example"
                self.assertEqual([a for a in Page(source).find("a") if a.get("href") == acceptance_href],
                                 [{"href": acceptance_href, "hreflang": guides.UI[locale]["lang"]}])
                target = Page((ROOT / target_name).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([h for h in target.find("h3") if h.get("id") == "acceptance-pending-example"],
                                 [{"id": "acceptance-pending-example", "tabindex": "-1"}])
                self.assertIn('href="#client-review"', html)
                partial_name = f"field-service-completion-pack-2026{suffix}.html"
                partial_href = f"/zion-app-network/{partial_name}#partial-verification"
                language = guides.UI[locale]["lang"]
                self.assertEqual(Page(source).find("a"), [
                    {"href": f"/zion-app-network/app-network-batch77-oct04{suffix}.html#reliability", "hreflang": language},
                    {"href": example_href, "hreflang": language},
                    {"href": f"/zion-app-network/form-builder-planning-guide{suffix}.html#request-to-completion", "hreflang": language},
                    {"href": acceptance_href, "hreflang": language},
                    {"href": partial_href, "hreflang": language},
                ])
                infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
                return_href = guides.route(guide, locale) + '#client-review'
                for rendered in (guides.render(infrastructure, locale, self.models),
                                 (ROOT / guides.local_path(infrastructure, locale)).read_text(encoding='utf-8')):
                    reliability = rendered.split('id="reliability"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(reliability).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': language}])
                    self.assertEqual(reliability.count('DR-18'), 1)
                    self.assertEqual(len(Page(reliability).find('article')), 9)
                partial_text = (ROOT / partial_name).read_text(encoding="utf-8")
                partial_page = Page(partial_text)
                self.assertEqual(partial_page.find("html")[0]["lang"], language)
                self.assertEqual([section.get("tabindex") for section in partial_page.find("section")
                                  if section.get("id") == "partial-verification"], ["-1"])
                partial = partial_text.split('id="partial-verification"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([link for link in Page(partial).find("a") if "data-partial-limited-acceptance" in link], [{
                    "href": f"storage-maintenance-briefing-2026{suffix}.html#client-review",
                    "hreflang": language, "data-partial-limited-acceptance": None,
                }])


    def test_service_request_contents_focus_the_local_practice_section(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                expected = [{'href': f'/zion-app-network/practice/field-{locale}.html#batch67-sept27',
                             'hreflang': lang}]
                if locale == 'pt':
                    expected.insert(0, {'href': '/pt/guias/preparar-chamado-de-campo/#modelo',
                                        'hreflang': lang})
                rendered = guides.render(guide, locale, self.models)
                committed = (ROOT / guides.local_path(guide, locale)).read_text(encoding='utf-8')
                self.assertEqual(rendered, committed)
                page = Page(committed)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                contents = committed.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(contents).find('a')],
                                 ['#define-request', '#prepare-quote', '#rescheduled-installation',
                                  '#review-handoff', '#gdc-air-gapped-readiness',
                                  '#azure-arc-agent-certificate-readiness', '#ibm-hpcs-private-pki-readiness', '#amazon-workmail-continuity-readiness', '#ibm-maas360-support-channel-readiness', '#azure-apss-continuity-readiness', '#practice'])
                self.assertEqual([s for s in page.find('section') if s.get('id') == 'practice'],
                                 [{'class': 'section', 'id': 'practice', 'tabindex': '-1',
                                   'aria-labelledby': 'practice-title'}])
                practice = committed.split('id="practice"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(practice).find('a'), expected)


    def test_gdc_readiness_remains_localized_and_nonbinding(self):
        guide = next(g for g in self.models if g['id'] == 'service-request')
        dates = {'en': '21 December 2026', 'pt': '21 de dezembro de 2026',
                 'es': '21 de diciembre de 2026', 'fr': '21 décembre 2026',
                 'de': '21. Dezember 2026'}
        source = 'https://docs.cloud.google.com/distributed-cloud/hosted/docs/latest/gdcag/resources/release-notes-1171'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                model = next(s for s in guide['locales'][locale]['sections']
                             if s['id'] == 'gdc-air-gapped-readiness')
                original_discovery = next(r['href'] for r in guide['locales'][locale]['sections'][0]['resources']
                                          if '/discovery/' in r['href'])
                self.assertEqual(len(model['resources']), 1)
                self.assertTrue(all(term in model['intro'] for term in
                                    (dates[locale], '1.16.2', '1.17.1', 'Hotfix 1', 'Rocky Linux 8', '9.6', source)))
                rendered = guides.render(guide, locale, self.models)
                self.assertEqual(rendered, (ROOT / guides.local_path(guide, locale)).read_text(encoding='utf-8'))
                section = rendered.split('id="gdc-air-gapped-readiness"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(section).find('a'), [{'href': original_discovery,
                                                            'hreflang': guides.UI[locale]['lang']}])
                self.assertFalse(Page(section).find('form'))
                self.assertIn(source, section)  # Provenance is text; the approved URL policy is unchanged.


    def test_service_request_handoff_keeps_revised_quote_pending(self):
        guide = next(model for model in self.models if model["id"] == "service-request")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                model = next(section for section in guide["locales"][locale]["sections"]
                             if section["id"] == "review-handoff")
                table = model["table"]
                self.assertEqual(len(table["columns"]), 3)
                self.assertEqual(len(table["rows"]), 2)
                self.assertIn("V2", table["rows"][0][0])
                self.assertIn("PO", table["rows"][0][1])
                self.assertIn("V3", table["rows"][1][0])
                self.assertIn("Zion", table["rows"][1][2])
                html = guides.render(guide, locale, self.models)
                self.assertEqual(html, (ROOT / guides.local_path(guide, locale)).read_text(encoding="utf-8"))
                page = Page(html)
                self.assertEqual([a for a in page.find("section") if a.get("id") == "review-handoff"],
                                 [{"class": "section", "id": "review-handoff", "tabindex": "-1",
                                   "aria-labelledby": "review-handoff-title"}])
                source = html.split('id="review-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertIn(guides.comparison_table(table), source)
                self.assertEqual(len(Page(source).find("article")), 6)
                href = f"{guides.ORIGIN}/zion-app-network/cases-{locale}.html#dispatch"
                self.assertEqual([a for a in Page(source).find("a") if a["href"].endswith("#dispatch")],
                                 [{"href": href, "hreflang": guides.UI[locale]["lang"]}])
                self.assertEqual([a["href"] for a in page.find("a")].count(href), 1)
                self.assertEqual(model["resources"][3]["href"], href)
                self.assertTrue(model["resources"][3]["linkLabel"].strip())
                self.assertIn('href="#review-handoff"', html)
                suffix = "-pt-br" if locale == "pt" else "" if locale == "en" else f"-{locale}"
                quote = f"field-quote-readiness-2026{suffix}.html"
                return_href = f"/zion-app-network/{quote}#quote-fixed-and-extra"
                self.assertEqual(model["resources"][5]["href"], return_href)
                acceptance = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                acceptance_href = f"/zion-app-network/{acceptance}#acceptance-pending-example"
                lang = guides.UI[locale]["lang"]
                self.assertEqual(model["resources"][1]["relatedLink"]["href"], acceptance_href)
                self.assertEqual(Page(source).find("a")[3], {"href": acceptance_href, "hreflang": lang})
                self.assertEqual(source.count(f'href="{acceptance_href}"'), 1)
                target = (ROOT / acceptance).read_text(encoding="utf-8")
                self.assertEqual(Page(target).find("html")[0]["lang"], lang)
                self.assertEqual([h for h in Page(target).find("h3") if h.get("id") == "acceptance-pending-example"],
                                 [{"id": "acceptance-pending-example", "tabindex": "-1"}])
                block = target.split('id="acceptance-pending-example"', 1)[1].split("</div>", 1)[0]
                back = guides.route(guide, locale) + "#review-handoff"
                self.assertEqual(Page(block).find("a")[-1], {"href": back, "hreflang": lang})
                self.assertEqual(target.count(f'href="{back}"'), 1)
                self.assertFalse(Page(block).find("form") or Page(block).find("input") or Page(block).find("script"))

                self.assertEqual(Page(source).find("a")[-1], {"href": return_href, "hreflang": guides.UI[locale]["lang"]})
                self.assertEqual([a["href"] for a in Page(source).find("a")].count(return_href), 1)
                quote_page = Page((ROOT / quote).read_text(encoding="utf-8"))
                self.assertEqual([a.get("tabindex") for a in quote_page.find("article") if a.get("id") == "quote-fixed-and-extra"], ["-1"])
                filename = f"field-visit-handoff-2026{suffix}.html"
                destination = f"/zion-app-network/{filename}#scope-change-title"
                self.assertEqual(model["followUpLink"]["href"], destination)
                self.assertEqual(Page(source).find("a")[0], {
                    "href": destination, "hreflang": guides.UI[locale]["lang"],
                    "data-guide-section-follow-up": None,
                })
                target = Page((ROOT / filename).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([h.get("tabindex") for h in target.find("h2")
                                  if h.get("id") == "scope-change-title"], ["-1"])


    def test_release_causality_question_links_to_comparable_local_observations(self):
        layout = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        scoped = layout.split("{% if key == 'spotlight' %}", 1)[1].split("</div>", 1)[0]
        self.assertIn('app-network-batch57-sept27{{ change_suffix }}.html#controlled-change" hreflang="{{ common.lang }}"', scoped)
        self.assertIn("{{ ui.compareChange | escape }}", scoped)
        self.assertIn("assign change_suffix = '-pt-br'", scoped)
        self.assertIn('{{ ui.back | escape }}', scoped)
        self.assertIn('{{ ui.next | escape }}', scoped)
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(topics["operations"]["items"]), 6)
        self.assertEqual(topics["operations"]["items"].count("spotlight"), 1)
        labels = json.loads((ROOT / "_data/practice_ui.json").read_text(encoding="utf-8"))
        self.assertEqual(len({labels[locale]["compareChange"] for locale in guides.LOCALES}), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                target = (ROOT / f"app-network-batch57-sept27{suffix}.html").read_text(encoding="utf-8")
                self.assertEqual(Page(target).find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(target.count('id="controlled-change" tabindex="-1"'), 1)
                self.assertIn("CH-07", target.split('id="controlled-change"', 1)[1].split("</section>", 1)[0])


    def test_service_request_separates_po_site_mismatch_from_written_release(self):
        guide = next(model for model in self.models if model["id"] == "service-request")
        cases = {
            "en": ("If the provisional hold expired, check what to reconfirm", "Site A", "Site B", "matching PO"),
            "pt": ("Se a reserva provisória venceu, veja o que precisa reconfirmar", "Local A", "Local B", "PO correspondente"),
            "es": ("Si venció la reserva provisional, revise qué debe reconfirmar", "Sitio A", "Sitio B", "orden correspondiente"),
            "fr": ("Si la réservation provisoire a expiré, vérifiez les points à reconfirmer", "site A", "site B", "bon correspondant"),
            "de": ("Wenn die vorläufige Reservierung abgelaufen ist: prüfen, was neu zu bestätigen ist", "Standort A", "Standort B", "passende Bestellung"),
        }
        for locale, (action_label, *terms) in cases.items():
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                lang = guides.UI[locale]["lang"]
                review = next(s for s in guide["locales"][locale]["sections"] if s["id"] == "review-handoff")
                card = review["resources"][4]
                self.assertEqual(card["anchorId"], "po-site-mismatch-example")
                self.assertEqual(card["language"], locale)
                self.assertEqual(card["linkLabel"], action_label)
                for term in terms:
                    self.assertIn(term, card["description"])
                output = guides.render(guide, locale, self.models)
                self.assertEqual(output, (ROOT / guides.local_path(guide, locale)).read_text(encoding="utf-8"))
                section = output.split('id="review-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(Page(section).find("article")[4], {
                    "class": "card", "id": "po-site-mismatch-example", "tabindex": "-1",
                    "aria-labelledby": "po-site-mismatch-example-title",
                })
                anchor = "late-po-window-example"
                related = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                href = f"/zion-app-network/{related}#{anchor}"
                sample = section.split('id="po-site-mismatch-example"', 1)[1].split("</article>", 1)[0]
                self.assertIn(guides.esc(card["description"]), sample)
                self.assertEqual(Page(sample).find("h3"), [{"id": "po-site-mismatch-example-title"}])
                self.assertEqual(Page(sample).find("a"), [{"href": href, "hreflang": lang}])
                self.assertIn(f'>{guides.esc(action_label)}</a>', sample)
                self.assertFalse(Page(sample).find("form") or Page(sample).find("input"))
                check = Page((ROOT / related).read_text(encoding="utf-8"))
                self.assertEqual(check.find("html")[0]["lang"], lang)
                self.assertEqual([attrs for attrs in check.find("h3") if attrs.get("id") == anchor],
                                 [{"id": anchor, "tabindex": "-1"}])

    def test_field_handoff_exercise_opens_local_ownership_and_next_check(self):
        layout = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        scoped = layout.split("{% if key == 'batch74-oct04' %}", 1)[1].split("</div>", 1)[0]
        self.assertIn('app/network-industry-planning{{ role_suffix }}.html#logistics-shift-handoff" hreflang="{{ common.lang }}"', scoped)
        self.assertIn("{{ ui.handoffOwner | escape }}", scoped)
        self.assertIn("assign role_suffix = '-pt-br'", scoped)
        self.assertIn('{{ ui.back | escape }}', scoped)
        self.assertIn('{{ ui.finish | escape }}', scoped)
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(topics["field"]["items"]), 6)
        self.assertEqual(topics["field"]["items"].count("batch74-oct04"), 1)
        labels = json.loads((ROOT / "_data/practice_ui.json").read_text(encoding="utf-8"))
        self.assertEqual(len({labels[locale]["handoffOwner"] for locale in guides.LOCALES}), len(guides.LOCALES))
        model = next(guide for guide in self.models if guide["id"] == "industry-planning")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                target = (ROOT / guides.local_path(model, locale)).read_text(encoding="utf-8")
                self.assertEqual(target, guides.render(model, locale, self.models))
                self.assertEqual(Page(target).find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(target.count('id="logistics-shift-handoff" tabindex="-1"'), 1)
                source = target.split('id="logistics-shift-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertIn("L-204", source)
                parsed = Page(source)
                self.assertEqual(len(parsed.find("table")), 1)
                self.assertEqual(len(parsed.find("article")), 3)
                lang = guides.UI[locale]["lang"]
                suffix = f"-{locale}"
                guide_suffix = {"en": "", "pt": "-pt-br"}.get(locale, suffix)
                prefix = f"/{locale}" if locale != "en" else ""
                review = f"app-network-operations-evidence-checklist-2026{guide_suffix}.html"
                acceptance_link = {"href": f"/zion-app-network/{review}#acceptance-pending-example",
                                   "hreflang": lang}
                self.assertEqual(parsed.find("a"), [
                    {"href": prefix + "/logistics-ai-suite/", "hreflang": lang},
                    {"href": f"/zion-app-network/asset-return-verification-guide{guide_suffix}.html#split-custody",
                     "hreflang": lang},
                    {"href": f"/zion-app-network/form-builder-planning-guide{guide_suffix}.html", "hreflang": lang},
                    {"href": f"/zion-app-network/field-documentation-readiness{guide_suffix}.html#pedido-titulo",
                     "hreflang": lang},
                    acceptance_link,
                    {"href": f"/zion-app-network/practice/field{suffix}.html#batch74-oct04", "hreflang": lang},
                    {"href": f"/zion-app-network/catalog-navigation{guide_suffix}.html#resource-path-{locale}",
                     "hreflang": lang},
                ])
                acceptance = Page((ROOT / review).read_text(encoding="utf-8"))
                self.assertEqual(acceptance.find("html")[0]["lang"], lang)
                self.assertEqual([h.get("tabindex") for h in acceptance.find("h3")
                                  if h.get("id") == "acceptance-pending-example"], ["-1"])
                returned = Page((ROOT / f"asset-return-verification-guide{guide_suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(returned.find("html")[0]["lang"], lang)
                self.assertEqual([section.get("tabindex") for section in returned.find("section")
                                  if section.get("id") == "split-custody"], ["-1"])
                requested = (ROOT / f"field-documentation-readiness{guide_suffix}.html").read_text(encoding="utf-8")
                outgoing = Page(requested)
                self.assertEqual(outgoing.find("html")[0]["lang"], lang)
                self.assertEqual([h.get("tabindex") for h in outgoing.find("h2") if h.get("id") == "pedido-titulo"],
                                 ["-1"])
                workbook = (ROOT / f"practice/field{suffix}.html").read_text(encoding="utf-8")
                self.assertIn(f"locale: {locale}", workbook)
                self.assertIn("topic: field", workbook)
                self.assertIn('<article id="{{ key }}" tabindex="-1"', layout)


    def test_shop_stock_exercise_opens_local_reservations_case(self):
        practice = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        scoped = practice.split("{% if key == 'batch44-sept26' %}", 1)[1].split("</div>", 1)[0]
        expected = 'cases-{{ locale }}.html#store" hreflang="{{ common.lang }}"'
        self.assertEqual(practice.count(expected), 1)
        self.assertIn(expected, scoped.split("{% endif %}", 1)[0])
        self.assertIn("{{ ui.stockReservations | escape }}", scoped)
        self.assertIn("{{ ui.back | escape }}", scoped)
        self.assertIn("{{ ui.next | escape }}", scoped)
        topic = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))["shop"]
        labels = json.loads((ROOT / "_data/practice_ui.json").read_text(encoding="utf-8"))
        store = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["store"]
        self.assertEqual(len(topic["items"]), 6)
        self.assertEqual(topic["items"].count("batch44-sept26"), 1)
        self.assertEqual(len({labels[locale]["stockReservations"] for locale in guides.LOCALES}), 5)
        case_layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', case_layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                workbook = (ROOT / f"practice/shop-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: practice\nlocale: {locale}\ntopic: shop\n", workbook)
                target = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", target)
                self.assertIn("12", store["result"][locale])
                self.assertEqual(len(store["steps"]), 3)


    def test_disputed_receipts_case_opens_local_source_evidence(self):
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        review = cases["review"]
        self.assertEqual(len(review["steps"]), 3)
        self.assertEqual(set(review["receiptEvidenceLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(review["receiptEvidenceLabel"].values())), 5)
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        marker = "{% elsif pair[0] == 'review' %}"
        self.assertEqual(layout.count(marker), 1)
        block = layout.split(marker, 1)[1].split("{% elsif pair[0]", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", block)
        self.assertIn("{{ story.receiptEvidenceLabel[c] | escape }}", block)
        self.assertIn("assign evidence_suffix = '-pt-br'", block)
        self.assertIn('app-network-batch80-oct05{{ evidence_suffix }}.html#documents" hreflang="{{ ui.lang }}"',
                      block)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertTrue(review["result"][locale])
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                guide = Page((ROOT / f"app-network-batch80-oct05{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(guide.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a.get("tabindex") for a in guide.find("section") if a.get("id") == "documents"],
                                 ["-1"])


    def test_report_migration_case_opens_local_cutoff_exercise(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        marker = "{% elsif pair[0] == 'release' %}"
        self.assertEqual(layout.count(marker), 1)
        block = layout.split(marker, 1)[1].split("{% elsif", 1)[0].strip()
        self.assertEqual(block.splitlines(), [
            "<p><strong>{{ ui.example | escape }}:</strong> {{ story.result[c] | escape }}</p>",
            '<div class="card-links"><a href="{{ base }}practice/data-{{ c }}.html#sept26-data-observability" '
            'hreflang="{{ ui.lang }}">{{ story.reportCutoffLabel[c] | escape }}</a></div>',
        ])
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
        practice = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        self.assertIn('<article id="{{ key }}" tabindex="-1"', practice)
        reciprocal = "{% if key == 'sept26-data-observability' %}"
        self.assertEqual(practice.count(reciprocal), 1)
        actions = practice.split(reciprocal, 1)[1].split("</div>", 1)[0]
        self.assertIn('cases-{{ locale }}.html#release" hreflang="{{ common.lang }}"', actions)
        self.assertIn("{{ ui.migrationMidnight | escape }}", actions)
        self.assertIn("{{ ui.back | escape }}", actions)
        self.assertIn("{{ ui.next | escape }}", actions)
        labels = json.loads((ROOT / "_data/practice_ui.json").read_text(encoding="utf-8"))
        self.assertEqual(len({labels[locale]["migrationMidnight"] for locale in guides.LOCALES}), 5)
        terms = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        self.assertEqual(terms["data"]["items"].count("sept26-data-observability"), 1)
        self.assertEqual(len(terms["data"]["items"]), 6)
        case = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["release"]
        self.assertEqual(set(case["reportCutoffLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(case["reportCutoffLabel"].values())), 5)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertEqual(re.findall(r"\b\d+\b", case["result"][locale]), ["31", "30"])
                workbook = (ROOT / f"practice/data-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: practice\nlocale: {locale}\ntopic: data\n", workbook)
                case_page = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", case_page)


    def test_stock_case_displays_existing_localized_availability_result(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        marker = "{% elsif pair[0] == 'store' %}"
        self.assertEqual(layout.count(marker), 1)
        branch = layout.split(marker, 1)[1].split("{% endif %}", 1)[0].strip()
        self.assertEqual(branch.splitlines(), [
            "<p><strong>{{ ui.example | escape }}:</strong> {{ story.result[c] | escape }}</p>",
            '<div class="card-links"><a href="{{ base }}practice/shop-{{ c }}.html#batch44-sept26" '
            'hreflang="{{ ui.lang }}">{{ story.stockPracticeLabel[c] | escape }}</a></div>',
        ])
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
        self.assertIn('<nav id="case-list" class="case-menu" tabindex="-1"', layout)
        self.assertIn('<a href="#case-list"><span aria-hidden="true">↑</span> {{ labels.backToCases | escape }}</a>', layout)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        result = cases["store"]["result"]
        labels = cases["store"]["stockPracticeLabel"]
        self.assertEqual(set(labels), set(guides.LOCALES))
        self.assertEqual(len(set(labels.values())), len(guides.LOCALES))
        self.assertEqual(set(result), set(guides.LOCALES))
        self.assertEqual(len(set(result.values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertEqual(re.findall(r"\b\d+\b", result[locale]), ["12", "9", "3", "4"])
                workbook = (ROOT / f"practice/shop-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: practice\nlocale: {locale}\ntopic: shop\n", workbook)


    def test_support_cost_per_resolution_question_opens_local_pilot_unit_cost(self):
        layout = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        scoped = layout.split("{% if key == 'sept25-batch31' %}", 1)[1].split("</div>", 1)[0]
        self.assertIn('app-to-pilot-paths-2026{{ unit_cost_suffix }}.html#pilot-unit-cost-example" hreflang="{{ common.lang }}"', scoped)
        self.assertIn("{{ ui.compareCorrectResult | escape }}", scoped)
        self.assertIn("assign unit_cost_suffix = '-pt-br'", scoped)
        self.assertIn('{{ ui.back | escape }}', scoped)
        self.assertIn('{{ ui.next | escape }}', scoped)
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(topics["support"]["items"]), 6)
        self.assertEqual(topics["support"]["items"].count("sept25-batch31"), 1)
        labels = json.loads((ROOT / "_data/practice_ui.json").read_text(encoding="utf-8"))
        self.assertEqual(len({labels[locale]["compareCorrectResult"] for locale in guides.LOCALES}), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                target = (ROOT / f"app-to-pilot-paths-2026{suffix}.html").read_text(encoding="utf-8")
                self.assertEqual(Page(target).find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(target.count('id="pilot-unit-cost-example" tabindex="-1"'), 1)


    def test_controlled_change_compares_equivalent_observation_windows(self):
        guide = next(model for model in self.models if model["id"] == "reliability-sre")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                model = next(section for section in guide["locales"][locale]["sections"]
                             if section["id"] == "controlled-change")
                table = model["table"]
                self.assertIn("CH-07", table["caption"])
                self.assertEqual(len(table["rows"]), 3)
                self.assertRegex(table["rows"][0][1], r"\b200\b")
                self.assertRegex(table["rows"][0][1], r"\b15\b")
                self.assertRegex(table["rows"][1][1], r"\b20\b")
                self.assertRegex(table["rows"][1][1], r"\b2\b")
                retest = table["rows"][2]
                self.assertRegex(retest[0], r"\b15\b")
                for ratio in ("2/200", "0/20", "2/20"):
                    self.assertRegex(retest[1], rf"\b{ratio}\b")
                self.assertRegex(retest[1], r"\b1\s*%")
                self.assertRegex(retest[1], r"\b10\s*%")
                html = guides.render(guide, locale, self.models)
                self.assertEqual(html, (ROOT / guides.local_path(guide, locale)).read_text(encoding="utf-8"))
                page = Page(html)
                self.assertEqual([a for a in page.find("section") if a.get("id") == "controlled-change"],
                                 [{"class": "section", "id": "controlled-change", "tabindex": "-1",
                                   "aria-labelledby": "controlled-change-title"}])
                source = html.split('id="controlled-change"', 1)[1].split("</section>", 1)[0]
                self.assertIn(guides.comparison_table(table), source)
                self.assertEqual(len(Page(source).find("article")), 4)
                self.assertIn('href="#controlled-change"', html)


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

    def test_sre_rollout_card_opens_the_local_fictional_example_and_preserves_original_links(self):
        guide = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else f'index-{lang.lower()}.html'
                expected = guides.ORIGIN + f'/deployment-guardian-ai/{suffix}#rollout-example'
                home = '/zion-app-network/' if locale == 'en' else f'/zion-app-network/home-{locale}.html'
                section = guides.render(guide, locale, self.models).split('id="controlled-change"', 1)[1].split('</section>', 1)[0]
                card = section.split('<h3>Deployment Guardian AI</h3>', 1)[1].split('</article>', 1)[0]
                actions = Page(card).find('a')
                self.assertEqual([(a['href'], a.get('hreflang')) for a in actions], [
                    (expected, lang),
                    (home + '#operations-reliability-2026', lang),
                    ('https://github.com/Zion-support/deployment-guardian-ai', None),
                ])
                self.assertNotIn('class="language-note"', card)
                self.assertEqual(section.count('<article class="card"'), 4)
                self.assertIn('CH-07', section)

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

    def test_sre_controlled_change_returns_to_local_storage_execution_evidence(self):
        sre = next(g for g in self.models if g['id'] == 'reliability-sre')
        storage = next(g for g in self.models if g['id'] == 'storage-maintenance')
        infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                html = guides.render(sre, locale, self.models)
                self.assertEqual(html, (ROOT / guides.local_path(sre, locale)).read_text(encoding='utf-8'))
                section = html.split('id="controlled-change"', 1)[1].split('</section>', 1)[0]
                card = section.rsplit('<article class="card"', 1)[1].split('</article>', 1)[0]
                self.assertEqual(Page(card).find('a'), [
                    {'href': guides.ORIGIN + guides.route(infrastructure, locale) + '#reliability', 'hreflang': lang},
                    {'href': guides.route(storage, locale) + '#execution-evidence', 'hreflang': lang},
                ])
                self.assertEqual(len(Page(section).find('a')), 9)
                storage_html = guides.render(storage, locale, self.models)
                self.assertEqual(storage_html.count('id="execution-evidence"'), 1)
                evidence = storage_html.split('id="execution-evidence"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(evidence).find('a')[-1],
                                 {'href': guides.route(sre, locale) + '#controlled-change', 'hreflang': lang})
                self.assertEqual(Page(storage_html).find('html')[0]['lang'], lang)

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
                lang = guides.UI[locale]['lang']
                return_href = guides.route(property_guide, locale) + '#property-resources'
                if locale == 'pt':
                    self.assertTrue(return_href.endswith('network-batch96-showcase-pt.html#property-resources'))
                for rendered in (guides.render(service_request, locale, self.models),
                                 (ROOT / guides.local_path(service_request, locale)).read_text(encoding='utf-8')):
                    intake = rendered.split('id="define-request"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(intake).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(intake.count('FAC-09'), 1)
                    self.assertEqual(len(Page(intake).find('article')), 6)
                property_page = Page((ROOT / guides.local_path(property_guide, locale)).read_text(encoding='utf-8'))
                self.assertEqual(property_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in property_page.find('section')
                                  if s.get('id') == 'property-resources'], ['-1'])


    def test_property_maintenance_opens_the_local_rack_access_example(self):
        model = next(g for g in self.models if g['id'] == 'real-estate')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                route = f'field-visit-handoff-2026{suffix}.html'
                href = f'/zion-app-network/{route}#rack-access-evidence'
                sec = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'property-resources')
                card = sec['resources'][7]
                labels.add(card['relatedLink']['label'])
                self.assertEqual(len(sec['resources']), 11)
                rendered = guides.render(model, locale, self.models)
                block = rendered.split('id="property-resources"', 1)[1].split('</section>', 1)[0]
                links = Page(block).find('a')
                index = next(i for i, a in enumerate(links) if a['href'] == card['href'])
                self.assertTrue(card['href'].endswith('#define-request'))
                self.assertEqual(links[index + 1], {'href': href, 'hreflang': lang})
                self.assertEqual(links[index + 2]['href'], sec['resources'][8]['href'])
                self.assertEqual([a['href'] for a in Page(rendered).find('a')].count(href), 1)
                self.assertIn(guides.esc(card['description']), block)
                self.assertIn(guides.esc(card['relatedLink']['label']), block)

                target = Page((ROOT / route).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                region = [a for a in target.find('section') if a.get('id') == 'rack-access-evidence']
                self.assertEqual([(a.get('tabindex'), a.get('aria-labelledby')) for a in region],
                                 [('-1', 'rack-access-evidence-title')])
                self.assertEqual(sum(a.get('id') == 'rack-access-evidence-title'
                                     for a in target.find('h2')), 1)
        self.assertEqual(len(labels), len(suffixes))

    def test_property_valuation_links_to_the_comparable_indoor_area_case(self):
        model = next(g for g in self.models if g["id"] == "real-estate")
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
        case = layout.split("{% elsif pair[0] == 'property' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", case)
        data = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["property"]
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = (ROOT / guides.local_path(model, locale)).read_text(encoding="utf-8")
                block = source.split('id="property-resources"', 1)[1].split("</section>", 1)[0]
                href = f"/zion-app-network/cases-{locale}.html#property"
                self.assertEqual([a for a in Page(block).find("a") if a["href"] == href],
                                 [{"href": href, "hreflang": guides.UI[locale]["lang"]}])
                self.assertEqual([a["href"] for a in Page(source).find("a")].count(href), 1)
                self.assertLess(block.index("Property Valuation AI"), block.index(href))
                self.assertLess(block.index(href), block.index("Lease Abstraction AI"))
                entry = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", entry)
                for measure in ("90", "15", "75"):
                    self.assertRegex(data["result"][locale], rf"\b{measure}\b")
                self.assertEqual(len(data["steps"]), 3)


    def test_field_service_intake_opens_the_local_late_part_window_example(self):
        model = next(g for g in self.models if g["id"] == "field-service")
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
        case = layout.split("{% elsif pair[0] == 'window' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", case)
        self.assertIn('class="late-part-field-intake"', case)
        self.assertIn('app/network-field-service-showcase{{ field_intake_suffix }}.html#service-intake" hreflang="{{ ui.lang }}"', case)
        self.assertIn("assign field_intake_suffix = '-pt-br'", case)
        self.assertIn("{{ story.intakeReturnLabel[c] | escape }}", case)
        data = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["window"]
        self.assertEqual(set(data["intakeReturnLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(data["intakeReturnLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = (ROOT / guides.local_path(model, locale)).read_text(encoding="utf-8")
                targets = [a for a in Page(source).find("section") if a.get("id") == "service-intake"]
                self.assertEqual(len(targets), 1)
                self.assertEqual(targets[0].get("tabindex"), "-1")
                intake = source.split('id="service-intake"', 1)[1].split("</section>", 1)[0]
                decisions = source.split('id="field-resources"', 1)[1].split("</section>", 1)[0]
                href = f"/zion-app-network/cases-{locale}.html#window"
                self.assertEqual([a for a in Page(intake).find("a") if a["href"] == href],
                                 [{"href": href, "hreflang": guides.UI[locale]["lang"]}])
                self.assertEqual([a["href"] for a in Page(source).find("a")].count(href), 1)
                self.assertEqual(len(Page(decisions).find("article")), 6)
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                resource = f"/zion-app-network/{equipment}#equipment-availability-example"
                self.assertEqual([a for a in Page(intake).find("a") if a["href"] == resource],
                                 [{"href": resource, "hreflang": guides.UI[locale]["lang"]}])
                self.assertEqual([a["href"] for a in Page(source).find("a")].count(resource), 1)
                target = Page((ROOT / equipment).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a.get("tabindex") for a in target.find("section")
                                  if a.get("id") == "equipment-availability-example"], ["-1"])
                entry = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", entry)
                for minutes in ("45", "15"):
                    self.assertRegex(data["result"][locale], rf"\b{minutes}\b")
                self.assertEqual(len(data["steps"]), 3)


    def test_field_technician_selection_opens_the_local_qualified_shift_example(self):
        model = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                route = f'app-network-batch78-oct04{suffix}.html'
                href = f'/zion-app-network/{route}#shift-qualification-example'
                sec = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'field-resources')
                card = sec['resources'][1]
                labels.add(card['relatedLink']['label'])
                self.assertEqual(len(sec['resources']), 6)
                self.assertEqual(card['relatedLink']['href'], href)
                rendered = guides.render(model, locale, self.models)
                block = rendered.split('id="field-resources"', 1)[1].split('</section>', 1)[0]
                links = Page(block).find('a')
                self.assertEqual(len(links), 8)
                self.assertEqual(links[1]['href'], card['href'])
                self.assertEqual(links[2], {'href': href, 'hreflang': lang})
                self.assertEqual(links[3]['href'], sec['resources'][2]['href'])
                self.assertEqual([a['href'] for a in Page(rendered).find('a')].count(href), 1)
                self.assertIn(guides.esc(card['description']), block)
                self.assertIn(guides.esc(card['relatedLink']['label']), block)

                target = Page((ROOT / route).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                anchors = [a for a in target.find('article') if a.get('id') == 'shift-qualification-example']
                self.assertEqual([(a.get('tabindex'), a.get('aria-labelledby')) for a in anchors],
                                 [('-1', 'shift-qualification-example-title')])
                self.assertEqual(sum(a.get('id') == 'shift-qualification-example-title'
                                     for a in target.find('h3')), 1)
                people = next(g for g in self.models if g['id'] == 'people-energy')
                return_href = guides.route(model, locale) + '#field-resources'
                for text in (guides.render(people, locale, self.models),
                             (ROOT / route).read_text(encoding='utf-8')):
                    planning = text.split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(planning).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(planning.count('QUAL-07'), 1)
                    self.assertEqual(len(Page(planning).find('article')), 7)
                    self.assertEqual(planning.count('WL-06'), 1)
                field_page = Page((ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8'))
                self.assertEqual(field_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in field_page.find('section')
                                  if s.get('id') == 'field-resources'], ['-1'])
        self.assertEqual(len(labels), len(suffixes))

    def test_field_onsite_testing_links_to_the_local_scanner_incident_handoff(self):
        model = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'field-service-completion-pack-2026{suffix}.html'
                href = f'/zion-app-network/{filename}#scanner-incident-handoff'
                primary = 'https://ziontechgroup.com/onsite-support-copilot/' + (locale + '/' if locale != 'en' else '')
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="field-resources"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len(Page(section).find('article')), 6)
                    cards = [part for part in section.split('</article>') if primary in part]
                    self.assertEqual(len(cards), 1)
                    links = Page(cards[0]).find('a')
                    self.assertEqual([(a['href'], a.get('hreflang')) for a in links],
                                     [(primary, lang), (href, lang)])
                    self.assertEqual(section.count(href), 1)
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                anchors = [s for s in target.find('section') if s.get('id') == 'scanner-incident-handoff']
                self.assertEqual(len(anchors), 1)
                self.assertEqual(anchors[0].get('tabindex'), '-1')
                source = (ROOT / filename).read_text(encoding='utf-8')
                example = source.split('id="scanner-incident-handoff"', 1)[1].split('</section>', 1)[0]
                evidence = f'app-network-batch57-sept27{suffix}.html'
                self.assertEqual(Page(example).find('a'), [
                    {'data-scanner-incident-evidence': None, 'href': evidence + '#incident-evidence',
                     'hreflang': lang},
                    {'href': guides.route(model, locale) + '#field-resources', 'hreflang': lang,
                     'data-scanner-field-resources-return': None},
                ])
                self.assertEqual([a.get('tabindex') for a in Page(html).find('section')
                                  if a.get('id') == 'field-resources'], ['-1'])
                evidence_page = Page((ROOT / evidence).read_text(encoding='utf-8'))
                self.assertEqual(evidence_page.find('html')[0]['lang'], lang)
                self.assertEqual([a.get('tabindex') for a in evidence_page.find('section')
                                  if a.get('id') == 'incident-evidence'], ['-1'])
                evidence_source = (ROOT / evidence).read_text(encoding='utf-8')
                incident = evidence_source.split('id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(incident).find('a') if a.get('href') == href],
                                 [{'href': href, 'hreflang': lang}])

    def test_fictional_pos_dual_barcode_quantity_example_keeps_evidence_separate(self):
        locales = {"en": "", "pt-BR": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        for lang, suffix in locales.items():
            with self.subTest(locale=lang):
                name = f"field-service-completion-pack-2026{suffix}.html"
                source = (ROOT / name).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                self.assertEqual([tag for tag in page.find("section") if tag.get("id") == "pos-dual-barcode-test"], [
                    {"class": "card", "id": "pos-dual-barcode-test", "tabindex": "-1",
                     "aria-labelledby": "pos-dual-barcode-test-title"},
                ])
                scanner = source.split('id="scanner-incident-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(len(Page(scanner).find("a")), 2)
                adjacent = source.split('id="scanner-incident-handoff"', 1)[1].split("</section>", 1)[1]
                forward = adjacent.split('<section class="card" id="pos-dual-barcode-test"', 1)[0]
                self.assertEqual(Page(forward).find("a"), [
                    {"data-pos-dual-barcode-forward": None, "href": "#pos-dual-barcode-test", "hreflang": lang},
                ])
                example = source.split('id="pos-dual-barcode-test"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(Page(example).find("li"), [
                    {"data-expected-quantity-delta": str(value)} for value in (1, 1, 1, 2)
                ])
                self.assertEqual(re.findall(r"<strong>\+([12])</strong>", example), ["1", "1", "1", "2"])
                self.assertEqual(sum("data-pos-test-evidence" in tag for tag in Page(example).find("p")), 1)
                self.assertEqual(sum("data-pos-test-boundary" in tag for tag in Page(example).find("p")), 1)
                self.assertIn("GTIN", example)
                self.assertIn("2027", example)
                self.assertIn("WMS", example)
                self.assertEqual(Page(example).find("a"), [
                    {"href": "https://ref.gs1.org/guidelines/2d-in-retail/1.2.0/", "hreflang": "en"},
                    {"href": "#scanner-incident-handoff", "hreflang": lang},
                    {"href": "#report", "hreflang": lang},
                ])
                self.assertEqual(len([tag for tag in page.find("section") if tag.get("id") == "report"]), 1)
                self.assertIn("#pos-dual-barcode-test:focus{outline:3px solid #fef08a;", source)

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
                return_link, *links = Page(section).find('a')
                self.assertEqual(len(links), 5)
                suffix = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}[locale]
                name = f'field-documentation-readiness{suffix}.html'
                lang = guides.UI[locale]['lang']
                self.assertEqual(return_link, {'href': verify['returnLink']['href'], 'hreflang': lang,
                                               'data-guide-section-return': None})
                self.assertEqual(links[4], {'href': f'/zion-app-network/{name}#pedido-titulo', 'hreflang': lang})
                target = Page((ROOT / name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in target.find('h2')].count('pedido-titulo'), 1)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_asset_return_unreadable_label_does_not_establish_identity(self):
        guide = next(g for g in self.models if g['id'] == 'asset-return-verification')
        notes = {
            'en': "In a separate fictional return, the label is unreadable. Record the observed serial as unavailable, not the expected number from the return order. A matching model or packaging label does not establish device identity. Keep the device out of available stock until the authorized reviewer verifies device-specific evidence through the approved procedure and records the stock release.",
            'pt': "Em outra devolução fictícia, a etiqueta está ilegível. Registre o número de série observado como indisponível, sem copiar o número esperado da ordem de devolução. Um modelo correspondente ou a etiqueta da embalagem não comprovam a identidade do equipamento. Mantenha o equipamento fora do estoque disponível até que o responsável autorizado verifique a evidência específica do equipamento pelo procedimento aprovado e registre a liberação para o estoque.",
            'es': "En otra devolución ficticia, la etiqueta es ilegible. Registra el número de serie observado como no disponible, sin copiar el número previsto de la orden de devolución. Un modelo coincidente o la etiqueta del embalaje no prueban la identidad del equipo. Mantén el equipo fuera del inventario disponible hasta que la persona autorizada verifique la evidencia específica del equipo mediante el procedimiento aprobado y registre su liberación para el inventario.",
            'fr': "Dans un autre retour fictif, l’étiquette est illisible. Indiquez que le numéro de série observé est indisponible, sans recopier le numéro attendu de l’ordre de retour. Un modèle identique ou une étiquette d’emballage ne prouve pas l’identité de l’appareil. Maintenez l’appareil hors du stock disponible jusqu’à ce que la personne habilitée vérifie les éléments probants propres à l’appareil selon la procédure approuvée et consigne sa remise en stock.",
            'de': "Bei einer anderen fiktiven Rückgabe ist das Etikett unleserlich. Erfassen Sie die beobachtete Seriennummer als nicht verfügbar, statt die erwartete Nummer aus dem Rückgabeauftrag zu übernehmen. Ein übereinstimmendes Modell oder ein Verpackungsetikett belegt nicht die Geräteidentität. Halten Sie das Gerät vom verfügbaren Bestand getrennt, bis die befugte Person den gerätespezifischen Nachweis gemäß dem genehmigten Verfahren geprüft und die Bestandsfreigabe dokumentiert hat.",
        }
        self.assertEqual(set(notes), set(guides.LOCALES))
        for locale, note in notes.items():
            with self.subTest(locale=locale):
                verify = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'verify-return')
                self.assertTrue(verify['intro'].endswith(' ' + note))
                rendered = guides.render(guide, locale, self.models)
                published = (ROOT / guides.local_path(guide, locale)).read_text(encoding='utf-8')
                self.assertEqual(rendered, published)
                section = published.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(section.count(guides.esc(note)), 1)
                self.assertIn(f'<p class="section-intro">{guides.esc(verify["intro"])}</p><table', section)
                self.assertEqual(len(verify['table']['rows']), 3)
                self.assertEqual(Page(section).find('th'), [{'scope': 'col'}] * 2 + [{'scope': 'row'}] * 3)
                self.assertEqual(len(Page(section).find('a')), 6)


    def test_asset_return_links_to_the_local_completion_template_and_signed_correction(self):
        model = next(g for g in self.models if g['id'] == 'asset-return-verification')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                target = f'field-service-completion-pack-2026{suffix}.html'
                report = f'/zion-app-network/{target}#report'
                anchor = 'signed-report-correction'
                correction = f'/zion-app-network/{target}#{anchor}'
                lang = guides.UI[locale]['lang']
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len(Page(section).find('article')), 4)
                    hrefs = [a['href'] for a in Page(section).find('a')]
                    self.assertEqual(hrefs.count(report), 1)
                    self.assertEqual(hrefs.count(correction), 1)
                    self.assertRegex(hrefs[hrefs.index(correction) + 1], r'field-documentation-readiness.*#pedido-titulo$')
                    card = next(part for part in section.split('</article>') if report in part)
                    self.assertEqual(Page(card).find('a'), [
                        {'href': report, 'hreflang': lang},
                        {'href': correction, 'hreflang': lang},
                    ])
                destination = Page((ROOT / target).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([a.get('tabindex') for _, a in destination.tags if a.get('id') == anchor], ['-1'])
                self.assertEqual([a.get('tabindex') for _, a in destination.tags if a.get('id') == 'report'], ['-1'])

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
        current = ROOT / 'assets/preserve-planning-paths-v2.js'
        legacy = ROOT / 'assets/preserve-planning-paths.js'
        self.assertEqual(current.read_bytes(), legacy.read_bytes())
        self.assertIn('#logistics-shift-handoff', current.read_text(encoding='utf-8'))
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
                self.assertEqual([(a.get('tabindex'), a.get('aria-labelledby')) for a in Page(entry).find('section')
                                  if a.get('id') == 'planning-paths'], [('-1', 'planning-paths-title')])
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
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                worked_href = f'/zion-app-network/app-network-operations-reliability-2026{suffix}.html#operations-worked-examples'
                self.assertEqual([(a['href'], a['hreflang']) for a in Page(planning).find('a')],
                                 [(guides.route(g, locale) + '#' + anchor, lang)
                                  for g, anchor in zip(destinations, anchors)]
                                 + [(worked_href, lang)])
                for guide, anchor in zip(destinations, anchors):
                    page = Page((ROOT / guides.local_path(guide, locale)).read_text())
                    self.assertEqual(page.find('html')[0]['lang'], lang)
                    self.assertEqual([s['id'] for s in page.find('section') if s.get('id') == anchor],
                                     [anchor])

    def test_industry_operations_links_to_local_maintenance_comparison_examples(self):
        model = next(g for g in self.models if g['id'] == 'industry-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                route = f'app-network-operations-reliability-2026{suffix}.html'
                href = f'/zion-app-network/{route}#operations-worked-examples'
                sec = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'planning-paths')
                card = sec['resources'][2]
                labels.add(card['relatedLink']['label'])
                self.assertEqual(len(sec['resources']), 3)
                rendered = guides.render(model, locale, self.models)
                block = rendered.split('id="planning-paths"', 1)[1].split('</section>', 1)[0]
                links = Page(block).find('a')
                self.assertEqual(links[-2]['href'], card['href'])
                self.assertEqual(links[-1], {'href': href, 'hreflang': lang})
                self.assertEqual([a['href'] for a in Page(rendered).find('a')].count(href), 1)
                self.assertIn(guides.esc(card['description']), block)
                self.assertIn(guides.esc(card['relatedLink']['label']), block)

                target = (ROOT / route).read_text(encoding='utf-8')
                nodes = Page(target)
                self.assertEqual(nodes.find('html')[0]['lang'], lang)
                anchors = [a for a in nodes.find('section') if a.get('id') == 'operations-worked-examples']
                self.assertEqual([(a.get('tabindex'), a.get('aria-labelledby')) for a in anchors],
                                 [('-1', 'operations-worked-examples-title')])
                self.assertEqual(sum(a.get('id') == 'operations-worked-examples-title'
                                     for a in nodes.find('h2')), 1)
                examples = target.split('id="operations-worked-examples"', 1)[1].split('</section>', 1)[0]
                maintenance = f'/zion-app-network/brief/{locale}/predictive-maintenance-ai.html#task-example'
                self.assertEqual(Page(examples).find('a')[0],
                                 {'href': maintenance, 'hreflang': lang})
        self.assertEqual(len(labels), len(suffixes))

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

    def test_field_industry_reference_opens_the_published_local_collection(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        slug = 'guide-industry-suites-showcase'
        archive = '/zion-app-network/app/network-industry-suites-showcase.html'
        collection = next(r for r in json.loads((ROOT / '_data/collection_index.json').read_text())
                          if r['id'] == slug)
        self.assertEqual('/zion-app-network/' + collection['file'], archive)
        self.assertEqual(Page((ROOT / collection['file']).read_text()).find('html')[0]['lang'], 'en')
        reader_layout = (ROOT / '_layouts/collection_reader.html').read_text()
        self.assertIn('id="projects" tabindex="-1"', reader_layout)
        self.assertIn('{{ row.file }}" hreflang="en"', reader_layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                path = f'read/{locale}/{slug}.html'
                href = '/zion-app-network/' + path + '#projects'
                html = guides.render(field, locale, self.models)
                section = html.split('id="network-references"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(section).find('a') if a['href'] == href]
                self.assertEqual(links, [{'href': href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertNotIn(archive, section)
                label = next(r['linkLabel'] for s in field['locales'][locale]['sections']
                             for r in s['resources'] if r['href'] == href)
                self.assertIn(f'>{guides.esc(label)}</a>', section)
                metadata = (ROOT / path).read_text()
                self.assertIn(f'\nlocale: {locale}\n', metadata)
                self.assertIn(f'\nentry_key: {slug}\n', metadata)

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
                self.assertEqual(len(links), 9)
                self.assertEqual(len(Page(section).find('article')), 6)
                suffix = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}[locale]
                serial_example = '/zion-app-network/field-visit-handoff-2026' + suffix + '.html#replacement-serial-mismatch'
                self.assertEqual([a['href'] for a in links], [
                    guides.ORIGIN + '/zion-app-network/app-network-operations-evidence-checklist-2026' + suffix + '.html',
                    guides.ORIGIN + '/zion-app-network/field-visit-handoff-2026' + suffix + '.html#checklist-title',
                    serial_example,
                    guides.ORIGIN + '/zion-app-network/field-service-completion-pack-2026' + suffix + '.html#report',
                    '/zion-app-network/field-service-completion-pack-2026' + suffix + '.html#representative-test',
                    guides.ORIGIN + '/zion-app-network/field-documentation-readiness' + suffix + '.html#report-handoff-example',
                    '/zion-app-network/field-documentation-readiness' + suffix + '.html#photo-restriction',
                    guides.ORIGIN + '/zion-app-network/field-service-completion-pack-2026' + suffix + '.html#departure-example-title',
                    '/zion-app-network/catalog-navigation' + ('' if locale == 'en' else suffix) + '.html#field-ticket-' + locale,
                ])

                handoff_path = 'field-visit-handoff-2026' + suffix + '.html'
                handoff = Page((ROOT / handoff_path).read_text())
                self.assertEqual([h['id'] for h in handoff.find('h2') if h.get('id') == 'checklist-title'],
                                 ['checklist-title'])
                self.assertEqual(handoff.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(links[1]['hreflang'], guides.UI[locale]['lang'])
                self.assertEqual(links[2], {'href': serial_example, 'hreflang': guides.UI[locale]['lang']})
                examples = [a for _, a in handoff.tags if a.get('id') == 'replacement-serial-mismatch']
                self.assertEqual(len(examples), 1)
                self.assertEqual(examples[0]['tabindex'], '-1')

    def test_field_intake_links_directly_to_localized_scope_and_quote_preparation(self):
        field = next(g for g in self.models if g['id'] == 'field-service')
        request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(field, locale, self.models)
                section = html.split('id="service-intake"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                href = guides.ORIGIN + guides.route(request, locale)
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                equipment = f'/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example'
                evidence_file = f'field-documentation-readiness{suffix}.html'
                evidence = f'/zion-app-network/{evidence_file}#pedido-titulo'
                quote_file = f'field-quote-readiness-2026{suffix}.html'
                anchor = 'quote-deadline-conflict-title'
                deadline = f'/zion-app-network/{quote_file}#{anchor}'
                self.assertEqual([(a['href'], a['hreflang']) for a in links], [
                    (href + '#define-request', guides.UI[locale]['lang']),
                    (href + '#prepare-quote', guides.UI[locale]['lang']),
                    (deadline, guides.UI[locale]['lang']),
                    (f'/zion-app-network/cases-{locale}.html#window', guides.UI[locale]['lang']),
                    (equipment, guides.UI[locale]['lang']),
                    (evidence, guides.UI[locale]['lang']),
                    (f'/zion-app-network/form-builder-planning-guide{suffix}.html#request-to-completion',
                     guides.UI[locale]['lang']),
                    (f'/zion-app-network/app-network-ai-customer-support-2026{"" if locale == "en" else "-" + locale}.html#holiday-substitute-example',
                     guides.UI[locale]['lang']),
                ])
                evidence_headings = Page((ROOT / evidence_file).read_text()).find('h2')
                self.assertEqual([h.get('id') for h in evidence_headings if h.get('id') == 'pedido-titulo'],
                                 ['pedido-titulo'])
                self.assertNotIn('aria-label', links[1])  # The link's visible label explains the destination.
                second = section.split('</article>', 2)[1]
                self.assertEqual(Page(second).find('a'), links[1:3])
                self.assertNotIn('aria-label', links[2])
                quote = Page((ROOT / quote_file).read_text(encoding='utf-8'))
                self.assertEqual(quote.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([h for h in quote.find('h2') if h.get('id') == anchor],
                                 [{'id': anchor, 'tabindex': '-1'}])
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
                expected = [resource[key] for resource in documents['resources'][:2]
                            for key in ('href', 'source')]
                case_href = f'/zion-app-network/cases-{locale}.html#review'
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                filename = f'field-quote-readiness-2026{suffix}.html'
                quote_href = f'/zion-app-network/{filename}#quote-deadline-conflict-title'
                form_href = f'/zion-app-network/form-builder-planning-guide{suffix}.html#starting-point'
                self.assertEqual([a['href'] for a in page.find('a')],
                                 expected[:1] + [form_href] + expected[1:] + [case_href, quote_href])
                self.assertEqual(page.find('a')[1], {'href': form_href, 'hreflang': guides.UI[locale]['lang']})
                self.assertEqual(page.find('a')[-2:], [
                    {'href': case_href, 'hreflang': guides.UI[locale]['lang']},
                    {'href': quote_href, 'hreflang': guides.UI[locale]['lang']},
                ])
                quote = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertIn({'id': 'quote-deadline-conflict-title', 'tabindex': '-1'}, quote.find('h2'))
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
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else f'index-{lang.lower()}.html'
                app_href = f'https://ziontechgroup.com/it-staffing-calculator/{suffix}#staffing-example'
                expected_source = 'https://github.com/Zion-support/it-staffing-calculator'
                links = Page(rendered).find('a')
                destinations = [a['href'] for a in links]
                staff_links = [a for a in links if '/it-staffing-calculator/' in a['href']]
                self.assertEqual([(a['href'], a['hreflang']) for a in staff_links], [(app_href, lang)])
                start = destinations.index(app_href)
                self.assertEqual(destinations[start:start + 3], [app_href, expected_source, return_href])
                self.assertEqual(rendered.count('<article class="card"'), 10)
                card = next(part for part in rendered.split('</article>') if f'href="{app_href}"' in part)
                self.assertNotIn('class="language-note"', card)
                for phrase in {
                    'en': ('fixed fictional', 'does not calculate'),
                    'pt': ('estimativa fictícia', 'não calcula'),
                    'es': ('estimación ficticia', 'no calcula'),
                    'fr': ('estimation fictive', 'ne calcule pas'),
                    'de': ('fiktiven Personalschätzung', 'berechnet nicht'),
                }[locale]:
                    self.assertIn(phrase, card)
                model_cost = 'https://ziontechgroup.com/ai-model-cost-calculator/' + (
                    '' if locale == 'en' else '?lang=' + ('pt-br' if locale == 'pt' else locale))
                self.assertLess(rendered.index(return_href), rendered.index(f'href="{model_cost}"'))
                self.assertEqual(guides.render(people, locale, self.models).count('id="people-planning"'), 1)

    def test_calculator_planning_opens_the_native_model_cost_calculator(self):
        model = next(g for g in self.models if g['id'] == 'calculator-planning')
        root = 'https://ziontechgroup.com/ai-model-cost-calculator/'
        queries = {'en': '', 'pt': '?lang=pt-br', 'es': '?lang=es', 'fr': '?lang=fr', 'de': '?lang=de'}
        titles = {'en': 'AI model costs', 'pt': 'Custos de modelos de IA',
                  'es': 'Costes de modelos de IA', 'fr': 'Coûts des modèles d’IA',
                  'de': 'Kosten von KI-Modellen'}
        source_href = 'https://github.com/Zion-support/ai-model-cost-calculator'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = root + queries[locale]
                lang = guides.UI[locale]['lang']
                rendered = guides.render(model, locale, self.models)
                self.assertEqual(rendered, (ROOT / guides.local_path(model, locale)).read_text())
                section = rendered.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                cards = [c for c in section.split('</article>') if f'<h3>{titles[locale]}</h3>' in c]
                self.assertEqual(len(cards), 1)
                links = Page(cards[0]).find('a')
                self.assertEqual([(a['href'], a.get('hreflang')) for a in links],
                                 [(href, lang), (source_href, None)])
                self.assertNotIn('class="language-note"', cards[0])
                model_links = [a for a in Page(section).find('a') if a['href'].startswith(root)]
                self.assertEqual([(a['href'], a['hreflang']) for a in model_links], [(href, lang)])
                self.assertEqual(len(Page(section).find('article')), 10)
                if locale != 'en':
                    self.assertNotIn(f'href="{root}"', section)

    def test_people_planning_links_to_the_local_shift_qualification_example(self):
        people = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(people, locale, self.models)
                section = html.split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(section.count('id="shift-qualification-example"'), 1)
                row = section.split('id="shift-qualification-example"', 1)[1].split('</article>', 1)[0]
                suffix = '' if locale == 'en' else '-' + locale
                filename = f'app-network-batch55-sept27{suffix}.html'
                lang = guides.UI[locale]['lang']
                href = f'/zion-app-network/{filename}#v0'
                sre = next(g for g in self.models if g['id'] == 'reliability-sre')
                return_href = guides.route(sre, locale) + '#on-call-planning'
                self.assertEqual(Page(row).find('a'), [
                    {'href': href, 'hreflang': lang},
                    {'href': return_href, 'hreflang': lang},
                ])
                self.assertEqual(section.count(return_href), 1)
                sre_page = Page(guides.render(sre, locale, self.models))
                self.assertEqual([a.get('tabindex') for a in sre_page.find('section')
                                  if a.get('id') == 'on-call-planning'], ['-1'])
                self.assertEqual([a.get('tabindex') for a in Page(
                    (ROOT / guides.local_path(sre, locale)).read_text(encoding="utf-8")).find('section')
                                  if a.get('id') == 'on-call-planning'], ['-1'])
                self.assertIn(f'<html lang="{lang}">', (ROOT / filename).read_text())
                self.assertIn('id="v0"', (ROOT / filename).read_text())
                self.assertEqual(section.count(href), 1)
                for value in ('4', '3', '1'):
                    self.assertIn(value, row.split('<p>', 1)[1].split('</p>', 1)[0])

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
        sector = json.loads((ROOT / '_data/sectors.json').read_text())['energy']
        peer = sector['linkedExample']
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
                self.assertEqual('/zion-app-network/' + peer['paths'][locale],
                                 guides.route(guide, locale) + '#energy-water')
                back = '/zion-app-network/' + sector['paths'][locale] + '#' + peer['anchor']
                self.assertEqual(
                    [a for a in Page(live_section).find('a') if 'data-guide-section-return' in a],
                    [{'href': back, 'hreflang': guides.UI[locale]['lang'], 'data-guide-section-return': None}],
                )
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

    def test_rfq_quantity_conflict_has_native_source_review_round_trip(self):
        forms = next(g for g in self.models if g['id'] == 'form-builder-planning')
        legal = next(g for g in self.models if g['id'] == 'legal-ops')
        for locale, suffix in (('en', ''), ('pt', '-pt-br'), ('es', '-es'), ('fr', '-fr'), ('de', '-de')):
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                for model, anchor, card_index, target, destination in (
                    (forms, 'starting-point', 2, legal, 'documents'),
                    (legal, 'documents', 0, forms, 'starting-point'),
                ):
                    section = model['locales'][locale]['sections'][0]
                    self.assertEqual(section['id'], anchor)
                    card = section['resources'][card_index]
                    href = '/zion-app-network/' + guides.local_path(target, locale) + '#' + destination
                    self.assertEqual(card['relatedLink']['href'], href)
                    self.assertIn('RFQ-04', card['description'])
                    self.assertRegex(card['description'], r'\b2\b.*\b1\b')
                    for html in (guides.render(model, locale, self.models),
                                 (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                        panel = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                        links = Page(panel).find('a')
                        self.assertEqual([a for a in links if a['href'] == href],
                                         [{'href': href, 'hreflang': lang}])
                        self.assertIn('RFQ-04', panel)
                        self.assertIn('tabindex="-1"', panel.split('>', 1)[0])
                        self.assertFalse(Page(panel).find('form') + Page(panel).find('input'))
                    actual_target = Page((ROOT / guides.local_path(target, locale)).read_text(encoding='utf-8'))
                    self.assertEqual(actual_target.find('html')[0]['lang'], lang)
                    self.assertEqual(len([a for _, a in actual_target.tags if a.get('id') == destination]), 1)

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
                self.assertEqual(len(actions), 4)
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                self.assertEqual(actions[-1], {'href': f'/zion-app-network/app-network-batch80-oct05{suffix}.html#documents',
                                                  'hreflang': guides.UI[locale]['lang']})

    def test_restore_access_review_records_exception_in_same_language(self):
        model = next(g for g in self.models if g["id"] == "infrastructure")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                lang = guides.UI[locale]["lang"]
                filename = f"field-service-completion-pack-2026{suffix}.html"
                href = f"/zion-app-network/{filename}#report"
                section = next(s for s in model["locales"][locale]["sections"] if s["id"] == "reliability")
                example = [resource for resource in section["resources"] if resource["href"] == href]
                self.assertEqual(len(example), 1)
                self.assertIn("RT-14", example[0]["description"])
                self.assertIn("200/200", example[0]["description"])
                html = guides.render(model, locale, self.models)
                reliability = html.split('id="reliability"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(reliability).find("a") if a["href"] == href],
                                 [{"href": href, "hreflang": lang}])
                report = Page((ROOT / filename).read_text(encoding="utf-8"))
                self.assertEqual(report.find("html")[0]["lang"], lang)
                self.assertEqual([s.get("tabindex") for s in report.find("section")
                                  if s.get("id") == "report"], ["-1"])

    def test_support_deadline_evidence_has_an_exact_local_return(self):
        model = next(g for g in self.models if g["id"] == "reliability-sre")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-" + locale
                tutorial = f"app-network-ai-customer-support-2026{suffix}.html"
                source = (ROOT / tutorial).read_text(encoding="utf-8")
                heading = '<h2 id="support-deadlines" tabindex="-1">'
                self.assertEqual(source.count(heading), 1)
                exercise = Page(source.split(heading, 1)[1].split("</article>", 1)[0])
                incident_href = guides.route(model, locale) + "#incident-evidence"
                monitor = "/agent-sla-monitor/" + ("" if locale == "en" else locale + "/")
                self.assertEqual(exercise.find("a"), [
                    {"href": monitor},
                    {"href": incident_href, "hreflang": lang, "data-support-incident-evidence": None},
                ])
                site = guides.render(model, locale, self.models)
                incident = Page(site.split('id="incident-evidence"', 1)[1].split("</section>", 1)[0])
                return_href = f"/zion-app-network/{tutorial}#support-deadlines"
                self.assertEqual([link for link in incident.find("a") if link["href"] == return_href],
                                 [{"href": return_href, "hreflang": lang}])

    def test_calculator_recovery_targets_link_to_local_restore_evidence(self):
        planning = next(g for g in self.models if g['id'] == 'calculator-planning')
        infrastructure = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = 'https://ziontechgroup.com' + guides.route(infrastructure, locale) + '#reliability'
                html = guides.render(planning, locale, self.models)
                section = html.split('id="planning-tools"', 1)[1].split('</section>', 1)[0]
                actions = Page(section).find('a')
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else f'index-{lang.lower()}.html'
                planner = f'https://ziontechgroup.com/rto-rpo-planner/{suffix}#planner-title'
                source = 'https://github.com/Zion-support/rto-rpo-planner'
                recovery_links = [a for a in actions if '/rto-rpo-planner/' in a['href']]
                self.assertEqual([(a['href'], a['hreflang']) for a in recovery_links], [(planner, lang)])
                self.assertEqual([a['hreflang'] for a in actions if a['href'] == href], [lang])
                paths = [a['href'] for a in actions]
                start = paths.index(planner)
                self.assertEqual(paths[start:start + 3], [planner, source, href])
                target = guides.render(infrastructure, locale, self.models)
                self.assertIn('RT-04', target.split('id="reliability"', 1)[1].split('</section>', 1)[0])

    def test_field_report_example_returns_to_local_field_workflow(self):
        model = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                field_name = f'field-documentation-readiness{suffix}.html'
                source = (ROOT / field_name).read_text()
                target = guides.render(model, locale, self.models)
                before = source.split('id="report-handoff-example"', 1)[1].split('</section>', 1)[0]
                self.assertIn('tabindex="-1"', before.split('>', 1)[0])
                self.assertIn('EX01', before)
                self.assertIn('R-02', before)
                self.assertEqual(Page(before).find('a'), [
                    {'href': f'app-network-operations-evidence-checklist-2026{suffix}.html#acceptance-pending-example',
                     'hreflang': lang},
                    {'class': 'report-handoff-workflow',
                     'href': f'/zion-app-network/app/network-field-service-showcase{suffix}.html#service-workflow',
                     'hreflang': lang},
                ])
                self.assertEqual(Page(source).find('html')[0]['lang'], lang)
                self.assertEqual(Page(target).find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in Page(target).find('section')
                                  if s.get('id') == 'service-workflow'], ['-1'])
                work = target.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                forward = guides.ORIGIN + '/zion-app-network/' + field_name + '#report-handoff-example'
                self.assertEqual([a['hreflang'] for a in Page(work).find('a') if a['href'] == forward], [lang])

    def test_field_showcase_links_incomplete_evidence_to_the_local_example(self):
        model = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = 'field-documentation-readiness' + suffix + '.html'
                lang = guides.UI[locale]['lang']
                primary = 'https://ziontechgroup.com/zion-app-network/' + filename + '#report-handoff-example'
                alternative = f'/zion-app-network/{filename}#photo-restriction'
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    work = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                    cards = [part for part in work.split('</article>') if primary in part]
                    self.assertEqual(len(cards), 1)
                    self.assertEqual(Page(cards[0]).find('a'), [
                        {'href': primary, 'hreflang': lang},
                        {'href': alternative, 'hreflang': lang},
                    ])
                    self.assertEqual(work.count(alternative), 1)
                target = (ROOT / filename).read_text(encoding='utf-8')
                page = Page(target)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertIn('id="report-handoff-example"', target)
                focusable = [s for s in page.find('section') if s.get('id') == 'photo-restriction']
                self.assertEqual(len(focusable), 1)
                self.assertEqual(focusable[0].get('tabindex'), '-1')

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

    def test_start_here_discovery_card_offers_local_scope_example_alongside_form_link(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                form = ("" if locale == "pt" else "/" + locale) + "/discovery/#dq"
                name = f"app-to-pilot-paths-2026{suffix}.html"
                page = (ROOT / f"app-network-start-here-2026{suffix}.html").read_text(encoding="utf-8")
                flow = page.split('data-start-here-release=', 1)[1].split("</article>", 1)[0]
                self.assertEqual(Page(flow).find("a"), [
                    {"href": form},
                    {"href": "/zion-app-network/" + name + "#discovery-scope-example", "hreflang": lang},
                ])
                target = Page((ROOT / name).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual([a.get("tabindex") for a in target.find("section")
                                  if a.get("id") == "discovery-scope-example"], ["-1"])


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
                self.assertRegex(index, r'(?m)^guide_collections: .+$')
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
                route = f'{guides.ORIGIN}/{locale}/discovery/'
                discovery_links = [a['href'] for a in links
                                   if urlsplit(a['href']).path.endswith('/discovery/')]
                self.assertEqual(discovery_links, [route] * (4 if locale == 'pt' else 3))
                first_cta = next(i for i, a in enumerate(links)
                                 if a['href'] == route and a.get('class') in ('btn green', 'button'))
                self.assertEqual(links[first_cta + 1], actions[0])
                self.assertIn(filename, [a['href'] for a in links])
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([(tag, attrs.get('tabindex')) for tag, attrs in target.tags
                                  if attrs.get('id') == 'discovery-scope-example'], [('section', '-1')])

    def test_start_here_pilot_readiness_opens_the_local_cost_comparison(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                name = f'app-to-pilot-paths-2026{suffix}.html'
                route = '/zion-app-network/' + name
                href = route + '#pilot-unit-cost-example'
                source = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text(encoding='utf-8')
                page = Page(source)
                self.assertEqual(page.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in page.find('h2') if h.get('id') == 'pilot-readiness-step'],
                                 [{'id': 'pilot-readiness-step', 'tabindex': '-1'}])
                card = Page(source.split('id="pilot-readiness-step"', 1)[1].split('</article>', 1)[0])
                self.assertEqual(card.find('a'), [
                    {'href': f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html'},
                    {'href': route + '#pilot-readiness-gap', 'hreflang': lang},
                    {'href': href, 'hreflang': lang, 'data-start-here-pilot-unit-cost': None},
                ])
                self.assertEqual([a['href'] for a in page.find('a')].count(href), 1)
                target = Page((ROOT / name).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([(tag, attrs.get('tabindex')) for tag, attrs in target.tags
                                  if attrs.get('id') == 'pilot-unit-cost-example'], [('div', '-1')])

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

    def test_visit_window_answer_opens_the_local_pending_test_report(self):
        spec = importlib.util.spec_from_file_location('operations_cases', ROOT / 'scripts/render_operations_cases.py')
        operations = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(operations)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                visit_file = operations.path(operations.VISIT, locale).removeprefix(operations.BASE)
                incident_file = operations.path(operations.INCIDENT, locale).removeprefix(operations.BASE)
                visit = (ROOT / visit_file).read_text(encoding='utf-8')
                incident = (ROOT / incident_file).read_text(encoding='utf-8')
                self.assertEqual(visit, operations.render(operations.VISIT, locale))
                self.assertNotIn('data-visit-report-handoff', operations.render(operations.INCIDENT, locale))
                self.assertNotIn('data-visit-report-handoff', incident)
                self.assertEqual(incident, operations.render(operations.INCIDENT, locale))
                self.assertNotIn('data-visit-representative-test', incident)
                self.assertNotIn('data-visit-representative-test', operations.render(operations.INCIDENT, locale))
                self.assertEqual(visit.count('data-visit-report-handoff'), 1)
                answer = visit.split('<details class="answer">', 1)[1].split('</details>', 1)[0]
                self.assertIn(operations.COPY[locale]['visitReportPending'], answer)
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                report_file = f'field-service-completion-pack-2026{suffix}.html'
                self.assertEqual(Page(answer).find('a'), [{
                    'href': f'/zion-app-network/{report_file}#report', 'hreflang': lang,
                    'data-visit-report-handoff': None}, {
                    'href': f'/zion-app-network/{report_file}#representative-test', 'hreflang': lang,
                    'data-visit-representative-test': None}])
                self.assertEqual(visit.count('data-visit-representative-test'), 1)
                self.assertIn(operations.escape(operations.COPY[locale]['visitRepresentativePending']), answer)
                self.assertIn(operations.escape(operations.COPY[locale]['visitRepresentativeLink']), answer)
                report = Page((ROOT / report_file).read_text(encoding='utf-8'))
                self.assertEqual(report.find('html')[0]['lang'], lang)
                sections = [attrs for attrs in report.find('section') if attrs.get('id') == 'report']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0].get('tabindex'), '-1')
                self.assertEqual([a for a in report.find('section') if a.get('id') == 'representative-test'],
                                 [{'class': 'card', 'id': 'representative-test', 'tabindex': '-1',
                                   'aria-labelledby': 'representative-test-title'}])

    def test_equipment_warranty_cost_example_uses_written_responsibility_and_local_scope(self):
        locales = [('en', '', 'in writing'), ('pt-BR', '-pt-br', 'confirmação por escrito'),
                   ('es', '-es', 'confirmación por escrito'), ('fr', '-fr', 'confirmation écrite'),
                   ('de', '-de', 'schriftlich bestätigen')]
        for lang, suffix, written in locales:
            with self.subTest(lang=lang):
                source = (ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8')
                wrapper = ('<section class="panel" id="warranty-repair-cost-example" tabindex="-1" '
                           'aria-labelledby="warranty-repair-cost-title">')
                self.assertEqual(source.count(wrapper), 1)
                self.assertIn('</section>' + wrapper, source)
                panel = source.split(wrapper, 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(panel).find('h2'), [{'id': 'warranty-repair-cost-title'}])
                responsibility = re.findall(r'<p>(.*?)</p>', panel)[1]
                self.assertIn(written, responsibility)
                destination = f'{guides.ORIGIN}/ai-procurement-copilot/'
                if suffix:
                    destination += f'index{suffix}.html'
                quote = f'field-quote-readiness-2026{suffix}.html'
                self.assertEqual(Page(panel).find('a'), [
                    {'href': destination + '#scope-example', 'hreflang': lang,
                     'data-warranty-cost-example': None},
                    {'href': quote + '#quote-cost-evidence-example', 'hreflang': lang,
                     'data-warranty-provisional-quote': None},
                    {'href': f'/zion-app-network/storage-maintenance-briefing-2026{suffix}.html#maintenance-brief',
                     'hreflang': lang, 'data-warranty-maintenance-return': None},
                    {'href': f'/zion-app-network/{quote}#quote-landed-cost-example', 'hreflang': lang,
                     'data-warranty-landed-cost': None},
                ])
                storage_name = f'storage-maintenance-briefing-2026{suffix}.html'
                storage_source = (ROOT / storage_name).read_text(encoding='utf-8')
                storage_page = Page(storage_source)
                self.assertEqual(storage_page.find('html')[0]['lang'], lang)
                self.assertEqual([section.get('tabindex') for section in storage_page.find('section')
                                  if section.get('id') == 'maintenance-brief'], ['-1'])
                brief = storage_source.split('id="maintenance-brief"', 1)[1].split('</section>', 1)[0]
                warranty_href = f'/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#warranty-repair-cost-example'
                self.assertEqual([link for link in Page(brief).find('a') if link.get('href') == warranty_href],
                                 [{'href': warranty_href, 'hreflang': lang}])
                quote_page = Page((ROOT / quote).read_text(encoding='utf-8'))
                self.assertEqual(quote_page.find('html')[0]['lang'], lang)
                self.assertEqual([section.get('tabindex') for section in quote_page.find('section')
                                  if section.get('id') == 'quote-cost-evidence-example'], ['-1'])
                self.assertEqual([article.get('tabindex') for article in quote_page.find('article')
                                  if article.get('id') == 'quote-landed-cost-example'], ['-1'])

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

    def test_form_planning_tests_complete_incomplete_identical_and_changed_requests(self):
        model = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = model['locales'][locale]['sections'][0]
                self.assertEqual(source['id'], 'starting-point')
                table = source['table']
                self.assertEqual([r[0].split(' · ')[0] for r in table['rows']], ['R-01', 'R-02', 'R-01', 'R-01'])
                self.assertEqual(len({r[2] for r in table['rows']}), 4)
                html = guides.render(model, locale, self.models)
                section = html.split('id="starting-point"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(table), section)
                self.assertRegex(table['rows'][3][0], r'\b1\b.*\b2\b')
                self.assertIn('tabindex="-1"', section.split('>', 1)[0])
                page = Page(section)
                self.assertEqual(page.find('th'), [{'scope': 'col'}] * 3 + [{'scope': 'row'}] * 4)
                self.assertEqual(page.find('input') + page.find('form'), [])
                self.assertEqual(len(page.find('a')), 4)
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                self.assertEqual(page.find('a')[-1], {'href': f'/zion-app-network/app-network-batch80-oct05{suffix}.html#documents',
                                                  'hreflang': guides.UI[locale]['lang']})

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
                scanner_href = f'/zion-app-network/{filename}#scanner-incident-handoff'
                self.assertEqual([a for a in links if a['href'].split('#')[0].endswith(filename)],
                                 [{'href': href, 'hreflang': lang}, {'href': scanner_href, 'hreflang': lang}])
                self.assertIn('network-industry-planning', links[-1]['href'])
                destination = Page((ROOT / filename).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == anchor],
                                 [{'id': anchor, 'tabindex': '-1'}])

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
        self.assertEqual([slug for slug, topic in topics.items() if 'guide' in topic], ['operations', 'ai', 'audit', 'costs', 'services'])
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

    def test_audit_practice_opens_local_document_source_review(self):
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        topic = topics["audit"]
        self.assertEqual(len(topic["items"]), 6)
        self.assertEqual(set(topic["guide"]), set(guides.LOCALES))
        self.assertEqual(len({link["label"] for link in topic["guide"].values()}), len(guides.LOCALES))
        guide = next(guide for guide in self.models if guide["id"] == "legal-ops")
        for locale, link in topic["guide"].items():
            with self.subTest(locale=locale):
                path = guides.local_path(guide, locale)
                self.assertEqual(link["path"], path + "#documents")
                html = (ROOT / path).read_text(encoding="utf-8")
                self.assertEqual(html, guides.render(guide, locale, self.models))
                page = Page(html)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a for a in page.find("section") if a.get("id") == "documents"],
                                 [{"class": "section", "id": "documents", "tabindex": "-1",
                                   "aria-labelledby": "documents-title"}])
                source = html.split('id="documents"', 1)[1].split("</section>", 1)[0]
                self.assertIn("D-02", source)
                self.assertEqual(len(Page(source).find("table")), 1)
                self.assertIn(f"locale: {locale}\ntopic: audit\n", (ROOT / f"practice/audit-{locale}.html").read_text())


    def test_ai_practice_opens_local_readiness_scorecard(self):
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(topics["ai"]["items"]), 6)
        links = topics["ai"]["guide"]
        self.assertEqual(set(links), set(guides.LOCALES))
        self.assertEqual(len({link["label"] for link in links.values() if link["label"].strip()}), len(guides.LOCALES))
        for locale, link in links.items():
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                file = f"app-selection-evidence-scorecard-2026{suffix}.html"
                self.assertEqual(link["path"], file + "#main")
                html = (ROOT / file).read_text(encoding="utf-8")
                page = Page(html)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(html.count('<main class="wrap" id="main" tabindex="-1">'), 1)
                self.assertEqual(html.count('id="scorecard-form"'), 1)
                self.assertIn(f"locale: {locale}\ntopic: ai\n", (ROOT / f"practice/ai-{locale}.html").read_text())


    def test_services_practice_opens_local_fictional_form_acceptance_cases(self):
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        topic = topics["services"]
        self.assertEqual(len(topic["items"]), 6)
        links = topic["guide"]
        self.assertEqual(set(links), set(guides.LOCALES))
        self.assertEqual(len({link["label"] for link in links.values() if link["label"].strip()}), len(guides.LOCALES))
        for locale, link in links.items():
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                path = f"form-builder-planning-guide{suffix}.html"
                self.assertEqual(link["path"], path + "#starting-point")
                self.assertIn({"en":"four","pt":"quatro","es":"cuatro","fr":"quatre","de":"vier"}[locale], link["label"].lower())
                html = (ROOT / path).read_text(encoding="utf-8")
                self.assertEqual(Page(html).find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(html.count('id="starting-point"'), 1)
                scenario = html.split('id="starting-point"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(scenario.count('scope="row"'), 4)
                self.assertEqual(scenario.count("R-01"), 3)
                self.assertEqual(scenario.count("R-02"), 1)
                self.assertFalse(Page(html).find("form"))
                self.assertIn(f"locale: {locale}\ntopic: services\n",
                              (ROOT / f"practice/services-{locale}.html").read_text(encoding="utf-8"))


    def test_data_practice_explains_how_duplicate_ids_mask_a_missing_row(self):
        items = json.loads((ROOT / "_data/collection_index.json").read_text(encoding="utf-8"))
        migration = next(item for item in items if item["id"] == "batch48-sept26")
        cases = json.loads((ROOT / "_data/practice_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(cases[migration["id"]]["topic"], "data")
        self.assertIs(cases[migration["id"]]["correct"], False)
        labels = {
            "en": ("fictional", "R-03 is missing", "R-02 is duplicated"),
            "pt": ("fictícia", "falta R-03", "R-02 aparece duas vezes"),
            "es": ("ficticia", "falta R-03", "R-02 está duplicado"),
            "fr": ("fictif", "R-03 manque", "R-02 est en double"),
            "de": ("fiktiven", "R-03 fehlt", "R-02 ist doppelt"),
        }
        for locale, phrases in labels.items():
            with self.subTest(locale=locale):
                content = migration["practice"][locale]
                self.assertIn("500", content["question"])
                answer = content["answer"]
                ids = re.findall(r"R-0[123]", answer)
                self.assertEqual(ids[:6], ["R-01", "R-02", "R-03", "R-01", "R-02", "R-02"])
                for phrase in phrases:
                    self.assertIn(phrase, answer)


    def test_costs_practice_opens_local_returns_simulator(self):
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        topic = topics["costs"]
        self.assertEqual(len(topic["items"]), 6)
        self.assertIn("batch73-oct03", topic["items"])
        links = topic["guide"]
        self.assertEqual(set(links), set(guides.LOCALES))
        self.assertEqual(len({link["label"] for link in links.values() if link["label"].strip()}), len(guides.LOCALES))
        for locale, link in links.items():
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-" + locale
                file = f"app-network-batch73-oct03{suffix}.html"
                self.assertEqual(link["path"], file + "#returns")
                html = (ROOT / file).read_text(encoding="utf-8")
                page = Page(html)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(html.count('id="returns" tabindex="-1"'), 1)
                self.assertEqual(html.count('data-calculator="returns"'), 1)
                self.assertEqual(html.count('data-calculator="stock"'), 1)
                self.assertIn(f"locale: {locale}\ntopic: costs\n", (ROOT / f"practice/costs-{locale}.html").read_text())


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
        self.assertIn('id="service-planning-title" tabindex="-1"', layout)
        service_catalogs = {
            'en': ('/en/services/', 'en'),
            'pt': ('/services/', 'pt-BR'),
            'es': ('/es/services/', 'es'),
            'fr': ('/fr/services/', 'fr'),
            'de': ('/en/services/', 'en'),
        }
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
                service_url, service_lang = service_catalogs[locale]
                links = [a for a in Page(actions).find('a') if a['href'].endswith('/services/')]
                if locale == 'de':
                    self.assertEqual(links, [])
                    primary = 'app/network-field-service-showcase-de.html'
                    local_links = [a for a in Page(actions).find('a') if a['href'].startswith(primary)]
                    self.assertEqual(local_links, [
                        {'href': primary + '#service-intake', 'hreflang': 'de', 'class': 'button alt'}
                    ])
                    target = Page((ROOT / primary).read_text())
                    self.assertEqual(target.find('html')[0]['lang'], 'de')
                    self.assertEqual([a.get('tabindex') for a in target.find('section')
                                      if a.get('id') == 'service-intake'], ['-1'])
                    footer = html.split('<footer class="notice">', 1)[1].split('</footer>', 1)[0]
                    self.assertIn('Zion-Leistungsübersicht (auf Englisch)', footer)
                    self.assertEqual([a for a in Page(footer).find('a') if a['href'].endswith('/services/')],
                                     [{'href': service_url, 'hreflang': service_lang}])
                else:
                    self.assertEqual(links, [{'href': service_url, 'hreflang': service_lang, 'class': 'button alt'}])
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
                    {'href': f'/zion-app-network/app/network-field-service-showcase{suffix}.html#service-intake',
                     'hreflang': lang, 'data-equipment-intake-return': None},
                ])
                intake_name = f'app/network-field-service-showcase{suffix}.html'
                intake_source = (ROOT / intake_name).read_text(encoding='utf-8')
                intake_page = Page(intake_source)
                self.assertEqual(intake_page.find('html')[0]['lang'], lang)
                self.assertEqual([section.get('tabindex') for section in intake_page.find('section')
                                  if section.get('id') == 'service-intake'], ['-1'])
                intake = intake_source.split('id="service-intake"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(intake).find('a') if a.get('href', '').endswith('#equipment-availability-example')],
                                 [{'href': f'/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example',
                                   'hreflang': lang}])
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
                self.assertEqual([s for s in target.find('section') if s.get('id') == 'rental-kit'],
                                 [{'class': 'section', 'id': 'rental-kit', 'tabindex': '-1',
                                   'aria-labelledby': 'rental-kit-title'}])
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
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == href], [
                    {'href': href, 'hreflang': lang},
                    {'href': href, 'hreflang': lang, 'data-warranty-provisional-quote': None},
                ])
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

    def test_on_call_guide_exposes_the_local_peak_coverage_example(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        destination = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = (ROOT / guides.local_path(model, locale)).read_text(encoding="utf-8")
                section = source.split('id="on-call-planning"', 1)[1].split("</section>", 1)[0]
                href = guides.ORIGIN + guides.route(destination, locale) + "#people-planning"
                lang = guides.UI[locale]["lang"]
                qualification = guides.route(destination, locale) + "#shift-qualification-example"
                self.assertEqual([a["href"] for a in Page(section).find("a")], [
                    "https://ziontechgroup.com/oncall-optimizer-ai/",
                    "https://github.com/Zion-support/oncall-optimizer-ai",
                    href,
                    qualification,
                ])
                self.assertEqual([a for a in Page(section).find("a") if a["href"] == href],
                                 [{"href": href, "hreflang": lang}])
                self.assertEqual([a for a in Page(section).find("a") if a["href"] == qualification],
                                 [{"href": qualification, "hreflang": lang}])
                self.assertEqual(len(Page(section).find("article")), 2)
                target = Page((ROOT / guides.local_path(destination, locale)).read_text(encoding="utf-8"))
                self.assertEqual([a.get("tabindex") for a in target.find("article")
                                  if a.get("id") == "shift-qualification-example"], ["-1"])
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual([s.get("tabindex") for s in target.find("section")
                                  if s.get("id") == "people-planning"], ["-1"])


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
                self.assertEqual([p for p in Page(target).find('p') if p.get('id') == 'scorecard-pilot-example'],
                                 [{'class': 'muted', 'id': 'scorecard-pilot-example', 'tabindex': '-1'}])
                self.assertIn('#criterion-1-baseline-example:focus,#scorecard-pilot-example:focus,a:focus-visible', target)
                self.assertLess(target.index('id="scorecard-pilot-example"'), target.index('id="scorecard-form"'))

    def test_scorecard_returns_to_directory_resource_choices_in_the_same_language(self):
        layout = (ROOT / '_layouts/network_directory.html').read_text()
        self.assertEqual([h for h in Page(layout).find('h2') if h.get('id') == 'resource-paths-title'],
                         [{'id': 'resource-paths-title', 'tabindex': '-1'}])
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
                self.assertEqual([a for a in target.find('h2') if a.get('id') == 'pilot-privacy-title'],
                                 [{'id': 'pilot-privacy-title', 'tabindex': '-1'}])
                labels = [a for a in Page(source).find('label') if a.get('for') == 'criterion-2']
                controls = [a for a in Page(source).find('select') if a.get('id') == 'criterion-2']
                self.assertEqual(labels, [{'for': 'criterion-2'}])
                self.assertEqual(controls, [{'required': None, 'id': 'criterion-2', 'name': 'criterion-2'}])

    def test_app_to_pilot_has_a_localized_keyboard_section_index(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        names = {'en': 'On this page', 'pt': 'Nesta página', 'es': 'En esta página',
                 'fr': 'Sur cette page', 'de': 'Auf dieser Seite'}
        targets = ('discovery-scope-example', 'pilot-acceptance-example',
                   'pilot-unit-cost-example', 'pilot-absolute-stop', 'pilot-readiness-gap',
                   'pilot-case-mix', 'pilot-privacy-title')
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
                self.assertEqual([n.get('tabindex') for n in landmark], ['-1'])
                index = html.split('id="pilot-contents"', 1)[1].split('</nav>', 1)[0]
                self.assertEqual(Page(index).find('a'), [{'href': '#' + target} for target in targets])
                unit = html.split('id="pilot-unit-cost-example"', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a for a in Page(unit).find('a') if a.get('href') == '#pilot-contents'],
                                 [{'href': '#pilot-contents'}])
                self.assertLess(html.index('id="pilot-contents"'), html.index('id="' + targets[0] + '"'))
                for target in targets:
                    self.assertEqual([a.get('tabindex') for _, a in page.tags if a.get('id') == target], ['-1'])

    def test_perfect_pilot_accuracy_does_not_override_the_transfer_stop_rule(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                html = (ROOT / f"app-to-pilot-paths-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(html)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([item for item in page.find("section") if item.get("id") == "pilot-absolute-stop"],
                                 [{"class": "card", "id": "pilot-absolute-stop", "tabindex": "-1",
                                   "aria-labelledby": "pilot-absolute-stop-title"}])
                sample = html.split('id="pilot-absolute-stop"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(len(re.findall(r"\b20\b", sample)), 2)
                self.assertRegex(sample, r"\b1\b")
                self.assertEqual(Page(sample).find("a"), [{"href": "#pilot-privacy-title"}])
                self.assertEqual([a.get("tabindex") for a in page.find("h2") if a.get("id") == "pilot-privacy-title"], ["-1"])
                self.assertLess(html.index('id="pilot-absolute-stop"'), html.index('id="pilot-readiness-gap"'))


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
                calculator_prefix = "" if lang == "en" else f"/{lang[:2]}"
                cost_href = f"{calculator_prefix}/roi-calc/"
                target = f"app-to-pilot-paths-2026{suffix}.html"
                href = f"/zion-app-network/{target}#pilot-acceptance-example"
                baseline = f"/zion-app-network/{target}#pilot-case-mix"
                code = lang[:2]
                self.assertIn({"id": code, "lang": lang, "tabindex": "-1",
                               "aria-labelledby": f"pilot-planner-{code}-title"}, Page(html).find("section"))
                self.assertEqual(Page(block[1]).find("h2"), [{"id": f"pilot-planner-{code}-title"}])
                links = Page(block[1]).find("a")
                self.assertEqual([link.get("href") for link in links], [
                    f"{discovery_prefix}/automation-pilot-planner/",
                    f"{discovery_prefix}/discovery/#dq",
                    f"/apps/field-service-evidence-guide{evidence_suffix}.html",
                    baseline,
                    href,
                    cost_href,
                ])
                self.assertEqual([link.get("hreflang") for link in links[-3:]], [lang, lang, lang])
                self.assertEqual([link for link in links if "data-planner-pilot-baseline" in link],
                                 [{"href": baseline, "hreflang": lang, "data-planner-pilot-baseline": None}])
                self.assertEqual([link.get("href") for link in Page(html).find("a")].count(cost_href), 1)
                destination = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(destination.find("html")[0].get("lang"), lang)
                self.assertEqual(
                    [(tag, attrs.get("tabindex")) for tag, attrs in destination.tags
                     if attrs.get("id") == "pilot-acceptance-example"],
                    [("section", "-1")],
                )
                self.assertEqual(
                    [(tag, attrs.get("tabindex")) for tag, attrs in destination.tags
                     if attrs.get("id") == "pilot-case-mix"],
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
                    {'href': f'/zion-app-network/app-network-start-here-2026{suffix}.html#pilot-readiness-step',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html#criterion-0',
                     'hreflang': guides.UI[locale]['lang'], 'class': 'pilot-scope-scorecard-return'},
                ])
                scorecard = Page((ROOT / f'app-selection-evidence-scorecard-2026{suffix}.html').read_text())
                self.assertEqual(scorecard.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([select.get('name') for select in scorecard.find('select')
                                  if select.get('id') == 'criterion-0'], ['criterion-0'])
                self.assertEqual(card.find('form') + card.find('input'), [])
                destination = (ROOT / f'app-network-start-here-2026{suffix}.html').read_text(encoding='utf-8')
                start = Page(destination)
                self.assertEqual(start.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([main for main in start.find('main') if main.get('id') == 'main'],
                                 [{'class': 'wrap', 'id': 'main', 'tabindex': '-1'}])
                heading = 'id="pilot-readiness-step" tabindex="-1"'
                self.assertEqual(destination.count(heading), 1)
                readiness = destination.split(heading, 1)[1].split('</article>', 1)[0]
                self.assertEqual([a['href'] for a in Page(readiness).find('a')
                                  if 'app-selection-evidence-scorecard-2026' in a['href']],
                                 [f'/zion-app-network/app-selection-evidence-scorecard-2026{suffix}.html'])
                first = destination.split('data-start-here-release=', 1)[1].split('</article>', 1)[0]
                original = f'/zion-app-network/app-to-pilot-paths-2026{suffix}.html#discovery-scope-example'
                self.assertEqual([a['href'] for a in Page(first).find('a')].count(original), 1)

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

    def test_pilot_stop_example_returns_to_local_energy_and_education_decision(self):
        for locale, suffix, lang in (('en', '', 'en'), ('pt', '-pt-br', 'pt-BR'),
                                     ('es', '-es', 'es'), ('fr', '-fr', 'fr'), ('de', '-de', 'de')):
            with self.subTest(locale=locale):
                decision_name = f'app/network-green-energy-education-showcase{suffix}.html'
                pilot_name = f'app-to-pilot-paths-2026{suffix}.html'
                decision = (ROOT / decision_name).read_text(encoding='utf-8')
                pilot = (ROOT / pilot_name).read_text(encoding='utf-8')
                back = f'/zion-app-network/{decision_name}#pilot-decision'
                outgoing = f'/zion-app-network/{pilot_name}#pilot-acceptance-example'
                self.assertEqual([s for s in Page(decision).find('section') if s.get('id') == 'pilot-decision'],
                                 [{'class': 'section', 'id': 'pilot-decision', 'tabindex': '-1',
                                   'aria-labelledby': 'pilot-decision-title'}])
                decision_links = Page(decision.split('id="pilot-decision"', 1)[1].split('</section>', 1)[0]).find('a')
                unit_cost = f'/zion-app-network/{pilot_name}#pilot-unit-cost-example'
                q4_suffix = '-pt' if locale == 'pt' else suffix
                education_return = f'/zion-app-network/app/network-q4-2026-showcase{q4_suffix}.html#education'
                self.assertEqual([(a['href'], a['hreflang']) for a in decision_links],
                                 [(outgoing, lang), (unit_cost, lang), (education_return, lang)])
                self.assertEqual(len([s for s in Page(pilot).find('div')
                                      if s.get('id') == 'pilot-unit-cost-example' and s.get('tabindex') == '-1']), 1)
                pilot_links = Page(pilot.split('id="pilot-acceptance-example"', 1)[1].split('</section>', 1)[0]).find('a')
                self.assertEqual([a for a in pilot_links if a['href'] == back], [{'href': back, 'hreflang': lang}])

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
                support_suffix = '-pt' if locale == 'pt' else suffix
                support_name = f'app-network-ai-customer-support-2026{support_suffix}.html'
                diagnostic_name = f'app-network-operations-diagnostic-2026{support_suffix}.html'
                diagnostic_link = {'href': diagnostic_name + '#diagnostic-rework-example',
                                   'hreflang': lang, 'data-pilot-rework-example': None}
                self.assertEqual(Page(example).find('a'), [
                    {'href': scorecard, 'hreflang': lang},
                    {'href': f'/zion-app-network/cases-{locale}.html#models', 'hreflang': lang},
                    {'href': f'/zion-app-network/app/network-green-energy-education-showcase{suffix}.html#pilot-decision', 'hreflang': lang},
                    {'href': support_name + '#steps', 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                    diagnostic_link,
                    {'href': '#pilot-contents'},
                ])
                cost_example = source.split('id="pilot-unit-cost-example"', 1)[1].split('</div>', 1)[0]
                self.assertEqual(Page(cost_example).find('a'), [
                    {'href': support_name + '#steps', 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                    diagnostic_link,
                    {'href': '#pilot-contents'},
                ])
                support = (ROOT / support_name).read_text(encoding='utf-8')
                self.assertEqual(Page(support).find('html')[0]['lang'], lang)
                steps = 'id="steps" tabindex="-1"'
                self.assertEqual(support.count(steps), 1)
                support_steps = support.split(steps, 1)[1].split('</section>', 1)[0]
                back_link = {'href': source_name + '#pilot-acceptance-example', 'hreflang': lang}
                self.assertEqual(Page(support_steps).find('a').count(back_link), 1)
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == href], [
                    {'href': href, 'hreflang': lang},
                    {'href': href, 'hreflang': lang, 'data-pilot-case-mix-planning-return': None},
                ])
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([attrs.get('tabindex') for attrs in target.find('section')
                                  if attrs.get('id') == 'more-planning'], ['-1'])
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
                    {'href': f'app-selection-evidence-scorecard-2026{suffix}.html#criterion-2',
                     'hreflang': guides.UI[locale]['lang'], 'data-pilot-data-criterion': None},
                    {'href': f'/zion-app-network/form-builder-planning-guide{suffix}.html#practice',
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
                before = Page(page.split('<div class="card"><h2 id="before-work" tabindex="-1">', 1)[1]
                              .split('</div>', 1)[0])
                self.assertEqual(len(before.find('li')), 4)
                self.assertEqual(before.find('h3'), [{"id": "late-po-window-example", "tabindex": "-1"}])
                support_suffix = '-pt' if locale == 'pt' else suffix
                support_file = f'app-network-ai-customer-support-2026{support_suffix}.html'
                self.assertEqual(before.find('a'), [
                    {'href': f'{checklist}#checklist-title', 'hreflang': lang},
                    {'href': f'/zion-app-network/directory-{locale}.html#service-planning-title', 'hreflang': lang},
                    {'href': f'{checklist}#rack-access-evidence', 'hreflang': lang, 'data-before-work-rack-return': None},
                    {'href': f'{checklist}#sample-handoff', 'hreflang': lang, 'data-late-po-window': None},
                    {'href': f'/zion-app-network/datacenter-service-request-guide-2026{suffix}.html#po-site-mismatch-example',
                     'hreflang': lang, 'data-po-site-mismatch-return': None},
                    {'href': f'{support_file}#support-handoff-worked-example', 'hreflang': lang,
                     'data-late-po-support-return': None},
                ])
                request = Page((ROOT / f'datacenter-service-request-guide-2026{suffix}.html').read_text())
                self.assertEqual(request.find('html')[0]['lang'], lang)
                self.assertEqual([a.get('tabindex') for a in request.find('article')
                                  if a.get('id') == 'po-site-mismatch-example'], ['-1'])
                handoff = Page((ROOT / checklist).read_text())
                self.assertEqual(handoff.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in handoff.find('h2')].count('checklist-title'), 1)
                self.assertEqual([h.get('tabindex') for h in handoff.find('h2')
                                  if h.get('id') == 'sample-handoff'], ['-1'])
                self.assertEqual(len([el for el in handoff.find('input') if el.get('type') == 'checkbox']), 12)

    def test_during_work_timestamp_criterion_opens_the_local_reconciliation_example(self):
        locales = {
            'en': ('', 'During work'),
            'pt': ('-pt-br', 'Durante'),
            'es': ('-es', 'Durante'),
            'fr': ('-fr', 'Pendant'),
            'de': ('-de', 'Währenddessen'),
        }
        for locale, (suffix, heading) in locales.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                source = (ROOT / f'app-network-operations-evidence-checklist-2026{suffix}.html').read_text()
                heading_tag = f'<h2 id="during-work" tabindex="-1">{heading}</h2>'
                self.assertEqual(source.count(heading_tag), 1)
                self.assertEqual([h for h in Page(source).find('h2') if h.get('id') == 'during-work'],
                                 [{'id': 'during-work', 'tabindex': '-1'}])
                rule = source.split(heading_tag + '<ul><li>', 1)[1].split('</li>', 1)[0]
                block = source.split(heading_tag, 1)[1].split('</div>', 1)[0]
                name = f'field-documentation-readiness{suffix}.html'
                href = name + '#timestamp-reconciliation-example'
                expected = {'href': href, 'hreflang': lang, 'data-during-work-timestamp': None}
                self.assertEqual(Page(rule).find('a'), [expected])
                self.assertEqual(Page(block).find('a'), [expected])
                self.assertEqual(len(Page(block).find('li')), 4)
                self.assertEqual([a for a in Page(source).find('a') if a.get('href') == href],
                                 [expected])
                target = Page((ROOT / name).read_text())
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([a for a in target.find('section')
                                  if a.get('id') == 'timestamp-reconciliation-example'],
                                 [{'class': 'card', 'id': 'timestamp-reconciliation-example',
                                   'tabindex': '-1', 'aria-labelledby': 'timestamp-reconciliation-title'}])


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
                    {'href': f'field-service-completion-pack-2026{suffix}.html#representative-test', 'hreflang': lang},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#departure-example-title', 'hreflang': lang},
                    {'href': f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 'hreflang': lang},
                    {'href': 'app-network-customer-success-suite-2026' + ('-pt' if lang == 'pt-BR' else suffix)
                             + '.html#customer-case-acceptance-title',
                     'hreflang': lang, 'data-customer-acceptance-return': None},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': lang},
                    {'href': f'{related}#pedido-titulo', 'hreflang': lang},
                    {'href': f'{related}#report-handoff-example', 'hreflang': lang,
                     'data-field-documentation-return': None},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#rollback-example', 'hreflang': lang,
                     'data-acceptance-rollback-example': None},
                    {'href': f'field-service-completion-pack-2026{suffix}.html' +
                             ('#tempos-do-incidente' if locale == 'pt' else '#incident-timing'),
                     'hreflang': lang, 'data-acceptance-incident-timing': None},
                    {'href': f'/zion-app-network/datacenter-service-request-guide-2026{suffix}.html#review-handoff',
                     'hreflang': lang},
                ])
                self.assertIn(related, [a.get('href') for a in Page(page).find('a')])
                destination = Page((ROOT / related).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == 'pedido-titulo'],
                                 [{'id': 'pedido-titulo', 'tabindex': '-1'}])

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
                self.assertEqual([attrs.get('tabindex') for _, attrs in anchors], ['-1'])
                backlink = source.name + '#acceptance-pending-example'
                full_target = (ROOT / destination).read_text(encoding='utf-8')
                card_marker = '<article class="card" aria-labelledby="departure-example-title">'
                before_card, rest = full_target.split(card_marker, 1)
                card, after_card = rest.split('</article>', 1)
                self.assertEqual(Page(card).find('a'), [
                    {'href': backlink, 'hreflang': lang, 'data-departure-acceptance-evidence': None},
                ])
                self.assertIn(backlink, [a['href'] for a in Page(before_card + after_card).find('a')])

    def test_rescheduled_installation_keeps_rack_return_then_local_completion_report(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                source = guides.render(request, locale, self.models)
                exercise = source.split('id="rescheduled-installation"', 1)[1].split('</section>', 1)[0]
                section = Page(exercise)
                report = f'field-service-completion-pack-2026{suffix}.html'
                self.assertEqual(section.find('a'), [
                    {'href': f'/zion-app-network/field-visit-handoff-2026{suffix}.html#rack-readiness-title',
                     'hreflang': lang, 'data-guide-section-return': None},
                    {'href': f'/zion-app-network/{report}#report', 'hreflang': lang,
                     'data-guide-section-follow-up': None},
                ])
                self.assertFalse(section.find('form'))
                destination = Page((ROOT / report).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([a.get('tabindex') for a in destination.find('section')
                                  if a.get('id') == 'report'], ['-1'])

    def test_datacenter_locale_switch_preserves_only_supported_focus_targets(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                rendered = Page(guides.render(request, locale, self.models))
                self.assertEqual([a.get('data-field-guide-fragment') for a in rendered.find('nav')
                                  if 'data-field-guide-fragment' in a], ['review-handoff'])
                self.assertIn({'defer': None,
                               'src': '/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=service-request-po-site'},
                              rendered.find('script'))
                sections = [a for a in rendered.find('section') if a.get('id') in
                            {'define-request', 'prepare-quote', 'rescheduled-installation', 'review-handoff'}]
                self.assertEqual([a.get('id') for a in sections],
                                 ['define-request', 'prepare-quote', 'rescheduled-installation', 'review-handoff'])
                self.assertTrue(all(a.get('tabindex') == '-1' for a in sections))
                self.assertEqual([a.get('tabindex') for a in rendered.find('article')
                                  if a.get('id') == 'po-site-mismatch-example'], ['-1'])


    def test_field_documentation_reconciles_one_test_across_two_local_dates(self):
        from datetime import datetime

        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                source = (ROOT / f'field-documentation-readiness{suffix}.html').read_text(encoding='utf-8')
                wrapper = ('<section class="card" id="timestamp-reconciliation-example" tabindex="-1" '
                           'aria-labelledby="timestamp-reconciliation-title">')
                self.assertEqual(source.count(wrapper), 1)
                example = source.split(wrapper, 1)[1].split('</section>', 1)[0]
                self.assertIn('DEMO-T17', example)
                panel = Page(example)
                self.assertEqual(panel.find('h2'), [{'id': 'timestamp-reconciliation-title'}])
                times = [x['datetime'] for x in panel.find('time')]
                self.assertEqual(times, ['2026-05-12T23:40:00-03:00', '2026-05-13T02:40:00Z'])
                self.assertEqual(datetime.fromisoformat(times[0]), datetime.fromisoformat(times[1].replace('Z', '+00:00')))
                self.assertEqual(panel.find('form'), [])
                destination = f'field-service-completion-pack-2026{suffix}.html'
                incident = f'app-network-batch57-sept27{suffix}.html'
                self.assertEqual(panel.find('a'), [
                    {'href': destination + '#report', 'hreflang': lang, 'data-timestamp-completion-report': None},
                    {'href': incident + '#incident-evidence', 'hreflang': lang,
                     'class': 'timestamp-incident-evidence-return'},
                    {'href': f'app-network-operations-evidence-checklist-2026{suffix}.html#during-work',
                     'hreflang': lang, 'data-timestamp-checklist-return': None},
                ])
                checklist_name = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                checklist = Page((ROOT / checklist_name).read_text(encoding='utf-8'))
                self.assertEqual(checklist.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in checklist.find('h2') if h.get('id') == 'during-work'],
                                 [{'id': 'during-work', 'tabindex': '-1'}])
                incident_page = Page((ROOT / incident).read_text(encoding='utf-8'))
                self.assertEqual(incident_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in incident_page.find('section')
                                  if s.get('id') == 'incident-evidence'], ['-1'])
                report_text = (ROOT / destination).read_text(encoding='utf-8')
                report = Page(report_text)
                self.assertEqual(report.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in report.find('section') if s.get('id') == 'report'], ['-1'])
                block = report_text.split('id="report"', 1)[1].split('</section>', 1)[0]
                links = Page(block).find('a')
                returns = [a for a in links if 'data-report-timestamp-return' in a]
                self.assertEqual(returns, [{'href': f'field-documentation-readiness{suffix}.html#timestamp-reconciliation-example',
                                            'hreflang': lang, 'data-report-timestamp-return': None}])
                index = links.index(returns[0])
                self.assertEqual(links[index + 1].get('class'), 'report-photo-restriction')
                self.assertIn('data-shared-time-example', links[index + 2])

    def test_site_photo_restriction_round_trips_to_the_local_completion_report(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else f"-{locale}"
                source = f"field-documentation-readiness{suffix}.html"
                target = f"field-service-completion-pack-2026{suffix}.html"
                guide = (ROOT / source).read_text(encoding="utf-8")
                report = (ROOT / target).read_text(encoding="utf-8")
                storage = f"storage-maintenance-briefing-2026{suffix}.html"
                storage_page = (ROOT / storage).read_text(encoding="utf-8")
                for page, ident in ((guide, "photo-restriction"), (report, "report"),
                                    (storage_page, "execution-evidence")):
                    parsed = Page(page)
                    self.assertEqual(parsed.find("html")[0]["lang"], lang)
                    self.assertEqual([a.get("tabindex") for a in parsed.find("section")
                                      if a.get("id") == ident], ["-1"])
                block = guide.split('id="photo-restriction"', 1)[1].split("</section>", 1)[0]
                self.assertIn("P-04", block)
                self.assertEqual(Page(block).find("a"), [
                    {"class": "photo-restriction-report", "href": target + "#report", "hreflang": lang},
                    {"class": "photo-restriction-storage", "href": storage + "#execution-evidence",
                     "hreflang": lang},
                    {"class": "photo-restriction-workflow",
                     "href": f"/zion-app-network/app/network-field-service-showcase{suffix}.html#service-workflow",
                     "hreflang": lang},
                ])
                workflow_source = (ROOT / f"app/network-field-service-showcase{suffix}.html").read_text(encoding="utf-8")
                workflow_page = Page(workflow_source)
                self.assertEqual(workflow_page.find("html")[0]["lang"], lang)
                self.assertEqual([a.get("tabindex") for a in workflow_page.find("section")
                                  if a.get("id") == "service-workflow"], ["-1"])
                workflow = workflow_source.split('id="service-workflow"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(workflow).find("a") if a.get("href", "").endswith("#photo-restriction")],
                                 [{"href": f"/zion-app-network/{source}#photo-restriction", "hreflang": lang}])
                report_block = report.split('id="report"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(report_block).find("a")
                                  if a.get("class") == "report-photo-restriction"],
                                 [{"class": "report-photo-restriction",
                                   "href": source + "#photo-restriction", "hreflang": lang}])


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
                report_name = f'field-service-completion-pack-2026{suffix}.html'
                self.assertEqual(Page(block).find('a'), [
                    {'class': 'signed-report-correction-example',
                     'href': report_name + '#signed-report-correction', 'hreflang': lang},
                    {'href': checklist + '#before-closure', 'hreflang': lang},
                    {'class': 'request-purchase-lot-example',
                     'href': f'equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-purchase-lot',
                     'hreflang': lang},
                    {'class': 'field-documentation-custody-return',
                     'href': f'/zion-app-network/asset-return-verification-guide{suffix}.html#split-custody',
                     'hreflang': lang},
                    {'class': 'field-documentation-directory-return',
                     'href': f'/zion-app-network/directory-{locale}.html#field-documentation-card',
                     'hreflang': lang},
                    {'class': 'field-documentation-partial-return',
                     'href': report_name + '#partial-verification', 'hreflang': lang},
                    {'class': 'field-documentation-serial-return',
                     'href': f'/zion-app-network/asset-return-verification-guide{suffix}.html#verify-return',
                     'hreflang': lang},
                    {'class': 'field-documentation-maintenance-return',
                     'href': f'/zion-app-network/storage-maintenance-briefing-2026{suffix}.html#maintenance-brief',
                     'hreflang': lang},
                ])
                storage = (ROOT / f'storage-maintenance-briefing-2026{suffix}.html').read_text(encoding='utf-8')
                target = Page(storage)
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('tabindex') for h in target.find('section')
                                  if h.get('id') == 'maintenance-brief'], ['-1'])
                brief = storage.split('id="maintenance-brief"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(brief).find('a') if a['href'].endswith('#pedido-titulo')],
                                 [{'href': f'/zion-app-network/{source.name}#pedido-titulo', 'hreflang': lang}])
                asset_source = (ROOT / f'asset-return-verification-guide{suffix}.html').read_text(encoding='utf-8')
                asset_page = Page(asset_source)
                self.assertEqual(asset_page.find('html')[0]['lang'], lang)
                self.assertEqual([section.get('tabindex') for section in asset_page.find('section')
                                  if section.get('id') == 'verify-return'], ['-1'])
                verify = asset_source.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                self.assertIn('TESTE-042', verify)
                self.assertIn('TESTE-024', verify)
                self.assertEqual([a for a in Page(verify).find('a') if a.get('href', '').endswith('#pedido-titulo')],
                                 [{'href': f'/zion-app-network/{source.name}#pedido-titulo', 'hreflang': lang}])
                report = (ROOT / report_name).read_text()
                correction = Page(report.split('aria-labelledby="signed-report-correction"', 1)[1]
                                  .split('</section>', 1)[0])
                self.assertEqual(Page(report).find('html')[0]['lang'], lang)
                self.assertEqual([heading for heading in correction.find('h2')
                                  if heading.get('id') == 'signed-report-correction'],
                                 [{'id': 'signed-report-correction', 'tabindex': '-1'}])
                self.assertEqual(correction.find('a'), [
                    {'class': 'report-correction-request',
                     'href': source.name + '#pedido-titulo', 'hreflang': lang},
                    {'class': 'report-correction-signature-review',
                     'href': f'app-network-batch80-oct05{suffix}.html#review-status', 'hreflang': lang},
                    {'class': 'report-correction-storage-evidence',
                     'href': f'storage-maintenance-briefing-2026{suffix}.html#execution-evidence', 'hreflang': lang},
                    {'class': 'report-correction-asset-return',
                     'href': f'/zion-app-network/asset-return-verification-guide{suffix}.html#verify-return', 'hreflang': lang},
                ])
                guide = Page((ROOT / f'asset-return-verification-guide{suffix}.html').read_text())
                self.assertEqual(guide.find('html')[0]['lang'], lang)
                self.assertEqual([section.get('tabindex') for section in guide.find('section')
                                  if section.get('id') == 'split-custody'], ['-1'])
                self.assertEqual([a for a in page.find('a') if a['href'] == checklist], [{'href': checklist}])
                destination = Page((ROOT / checklist).read_text())
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in destination.find('h2') if h.get('id') == 'before-closure'],
                                 [{'id': 'before-closure', 'tabindex': '-1'}])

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
                self.assertEqual([h for h in layout.find('h2') if h.get('id') == 'resource-paths-title'],
                                 [{'id': 'resource-paths-title', 'tabindex': '-1'}])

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
                coverage_suffix = '' if locale == 'en' else '-' + locale
                calculator = f'app-network-batch55-sept27{coverage_suffix}.html'
                self.assertEqual(section.find('a'), [{
                    'href': quote + '#quote-cost-evidence-example', 'hreflang': lang,
                }, {'href': calculator + '#calculator', 'hreflang': lang}])
                coverage = Page((ROOT / calculator).read_text(encoding='utf-8'))
                self.assertEqual(coverage.find('html')[0]['lang'], lang)
                self.assertEqual([attrs.get('tabindex') for tag, attrs in coverage.tags
                                  if tag == 'section' and attrs.get('id') == 'calculator'], ['-1'])
                route = f'/zion-app-network/field-visit-handoff-2026{suffix}.html#assisted-installation'
                self.assertEqual([a for a in coverage.find('a') if a.get('href') == route],
                                 [{'href': route, 'hreflang': lang}])
                self.assertIn({'id': 'assisted-installation', 'tabindex': '-1'}, Page(source).find('h2'))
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

    def test_handoff_replacement_serial_example_is_local_and_read_only(self):
        headings = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = {"en": "", "pt": "-pt-br"}.get(locale, f"-{locale}")
                html = (ROOT / f"field-visit-handoff-2026{suffix}.html").read_text(encoding="utf-8")
                marker = '<section class="card" id="replacement-serial-mismatch"'
                self.assertEqual(html.count(marker), 1)
                self.assertIn('</p></aside>\n' + marker, html)
                before, attached = html.split(marker)
                example, after = attached.split("</section>", 1)
                self.assertIn('<h2 id="replacement-serial-mismatch-title">', example)
                headings.add(example.split('<h2 id="replacement-serial-mismatch-title">')[1].split("</h2>")[0])
                self.assertIn('tabindex="-1" aria-labelledby="replacement-serial-mismatch-title"', example)
                self.assertTrue(after.startswith('\n<section class="card" id="rack-site-readiness"'))
                self.assertIn('aria-labelledby="stop-title"', before)
                panel = Page(example)
                self.assertEqual(panel.find("details"), [{}])
                self.assertEqual(panel.find("summary"), [{}])
                self.assertEqual(len(panel.find("li")), 3)
                for serial in ("DEMO-041", "DEMO-014"):
                    self.assertEqual(example.count(serial), 1)
                self.assertFalse(any(panel.find(tag) for tag in ("form", "input", "button", "script", "iframe")))
                name = f"field-documentation-readiness{suffix}.html"
                self.assertEqual(panel.find("a"), [{"href": name + "#pedido-titulo", "hreflang": lang}])
                documentation = Page((ROOT / name).read_text(encoding="utf-8"))
                self.assertEqual(documentation.find("html")[0]["lang"], lang)
                self.assertEqual([attrs.get("tabindex") for _, attrs in documentation.tags
                                  if attrs.get("id") == "pedido-titulo"], ["-1"])
        self.assertEqual(len(headings), len(guides.LOCALES))

    def test_rack_access_example_leads_to_the_local_before_work_evidence(self):
        for locale, suffix, lang in (('en', '', 'en'), ('pt', '-pt-br', 'pt-BR'), ('es', '-es', 'es'),
                                     ('fr', '-fr', 'fr'), ('de', '-de', 'de')):
            with self.subTest(locale=locale):
                source = (ROOT / f'field-visit-handoff-2026{suffix}.html').read_text(encoding='utf-8')
                region = source.split('<section class="card" id="rack-access-evidence"', 1)[1].split('</section>', 1)[0]
                self.assertIn('tabindex="-1" aria-labelledby="rack-access-evidence-title"', region)
                self.assertEqual(Page(region).find('h2'), [{'id': 'rack-access-evidence-title'}])
                dest = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                report = f'field-service-completion-pack-2026{suffix}.html'
                self.assertEqual(Page(region).find('a'), [
                    {'href': dest + '#before-work', 'hreflang': lang},
                    {'href': f'/zion-app-network/{report}#partial-verification', 'hreflang': lang,
                     'data-rack-partial-return': None},
                ])
                report_source = (ROOT / report).read_text(encoding='utf-8')
                report_page = Page(report_source)
                self.assertEqual(report_page.find('html')[0]['lang'], lang)
                self.assertEqual([section.get('tabindex') for section in report_page.find('section')
                                  if section.get('id') == 'partial-verification'], ['-1'])
                partial = report_source.split('id="partial-verification"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(partial).find('a') if 'data-partial-verification-access' in a],
                                 [{'href': f'field-visit-handoff-2026{suffix}.html#rack-access-evidence',
                                   'hreflang': lang, 'data-partial-verification-access': None}])
                guide_source = (ROOT / dest).read_text(encoding='utf-8')
                guide = Page(guide_source)
                self.assertEqual(guide.find('html')[0]['lang'], lang)
                self.assertIn({'id': 'before-work', 'tabindex': '-1'}, guide.find('h2'))
                before = guide_source.split('id="before-work"', 1)[1].split('id="late-po-window-example"', 1)[0]
                links = Page(before).find('a')
                reverse = f'field-visit-handoff-2026{suffix}.html#rack-access-evidence'
                self.assertEqual([a for a in links if a['href'] == reverse],
                                 [{'href': reverse, 'hreflang': lang, 'data-before-work-rack-return': None}])
                self.assertEqual(links[-1], {'href': reverse, 'hreflang': lang, 'data-before-work-rack-return': None})
                self.assertIn('/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=handoff-worked-examples',
                              [script.get('src') for script in Page(source).find('script')])

    def test_rack_readiness_example_keeps_four_local_evidence_and_owner_pairs(self):
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                filename = f'field-visit-handoff-2026{suffix}.html'
                text = (ROOT / filename).read_text()
                start = '<section class="card" id="rack-site-readiness" aria-labelledby="rack-readiness-title">'
                self.assertEqual(text.count(start), 1)
                section = Page(text.split(start, 1)[1].split('</section>', 1)[0])
                self.assertEqual(section.find('h2'), [{'id': 'rack-readiness-title', 'tabindex': '-1'}])
                self.assertEqual(len(section.find('dt')), 4)
                self.assertEqual(len(section.find('dd')), 4)
                self.assertTrue(all(not tags for tags in [section.find('input'), section.find('form')]))
                prefix = '' if locale == 'pt' else '/' + locale
                report_path = f'field-service-completion-pack-2026{suffix}.html'
                report = Page((ROOT / report_path).read_text())
                self.assertEqual(report.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertIn('report', [a.get('id') for a in report.find('section') + report.find('h2')])
                quote_path = f'datacenter-service-request-guide-2026{suffix}.html#prepare-quote'
                self.assertEqual([a['href'] for a in section.find('a')], [
                    quote_path,
                    f'{guides.ORIGIN}/zion-app-network/{report_path}#report',
                    f'{guides.ORIGIN}{prefix}/discovery/#dq',
                    f'datacenter-service-request-guide-2026{suffix}.html#rescheduled-installation',
                    f'{report_path}#departure-example-title',
                ])
                self.assertEqual([a['hreflang'] for a in section.find('a')],
                                 [guides.UI[locale]['lang']] * 5)
                self.assertEqual([a for a in section.find('a') if 'data-rack-departure-example' in a], [
                    {'href': f'{report_path}#departure-example-title', 'hreflang': guides.UI[locale]['lang'],
                     'data-rack-departure-example': None},
                ])
                self.assertEqual([h for h in report.find('h3') if h.get('id') == 'departure-example-title'],
                                 [{'id': 'departure-example-title', 'tabindex': '-1'}])
                self.assertEqual([a['href'] for a in section.find('a') if 'data-rack-quote-return' in a],
                                 [quote_path])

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

    def test_network_home_previews_a_local_discovery_scope_without_replacing_the_form(self):
        data = json.loads((ROOT / '_data/network-home.json').read_text())
        for language in data['languages']:
            code, lang = language['code'], language['lang']
            with self.subTest(locale=code):
                suffix = '' if code == 'en' else '-pt-br' if code == 'pt' else '-' + code
                name = f'app-to-pilot-paths-2026{suffix}.html'
                page = (ROOT / language['file']).read_text(encoding='utf-8')
                banner = page.split('class="section discovery-banner"', 1)[1].split('</section>', 1)[0]
                href = f'/zion-app-network/{name}#discovery-scope-example'
                self.assertEqual(Page(banner).find('a'), [
                    {'class': 'discovery-home-example', 'href': href, 'hreflang': lang},
                    {'class': 'button', 'href': data['routes'][code]['discovery'] + '#dq'},
                ])
                self.assertEqual(page.count('class="discovery-home-example"'), 1)
                target = Page((ROOT / name).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([x['tabindex'] for x in target.find('section')
                                  if x.get('id') == 'discovery-scope-example'], ['-1'])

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
                                  scorecard, route, f'/zion-app-network/{filename}#pilot-unit-cost-example'])
                home_links = [link['href'] for link in Page(home).find('a')]
                self.assertEqual(home_links.count(route), 1)
                self.assertEqual(home_links.count(f'/zion-app-network/{filename}#pilot-unit-cost-example'), 1)
                target = Page((ROOT / filename).read_text())
                self.assertEqual(target.find('html')[0]['lang'], language['lang'])
                sections = [section for section in target.find('section')
                            if section.get('id') == 'pilot-acceptance-example']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0].get('tabindex'), '-1')
                comparison = [a for a in target.find('div') if a.get('id') == 'pilot-unit-cost-example']
                self.assertEqual([a.get('tabindex') for a in comparison], ['-1'])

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

    def test_recent_clusters_keep_directory_and_home_links_in_the_readers_language(self):
        root = f'{guides.ORIGIN}/zion-app-network/'
        layout = (ROOT / '_layouts/network_directory.html').read_text(encoding='utf-8')
        self.assertIn('<html lang="{{ c.lang | escape }}">', layout)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                source = ROOT / f'app-network-q4-2026-recent-clusters{suffix}.html'
                page = Page(source.read_text(encoding='utf-8'))
                lang = guides.UI[locale]['lang']
                self.assertEqual(page.find('html')[0]['lang'], lang)
                directory, home = f'directory-{locale}.html', f'home-{locale}.html'
                links = [a for a in page.find('a') if a.get('href') in (root, root + directory, root + home)]
                if locale == 'en':
                    self.assertEqual([a['href'] for a in links], [root] * 3)
                else:
                    self.assertEqual([a['href'] for a in links], [root + directory, root + home, root + home])
                    self.assertEqual([a['hreflang'] for a in links], [lang] * 3)
                    directory_source = (ROOT / directory).read_text(encoding='utf-8')
                    self.assertTrue(directory_source.startswith(
                        f'---\nlayout: network_directory\nlocale: {locale}\nlang: {lang}\n'))
                    home_source = (ROOT / home).read_text(encoding='utf-8')
                    self.assertEqual(Page(home_source).find('html')[0]['lang'], lang)

    def test_recent_clusters_discovery_actions_open_the_correct_language(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                page = (ROOT / f'app-network-q4-2026-recent-clusters{suffix}.html').read_text(encoding='utf-8')
                nav = Page(page.split('<nav', 1)[1].split('</nav>', 1)[0])
                action = [a for a in Page(page).find('a')
                          if a.get('class') == 'button primary' and '/discovery/' in a.get('href', '')]
                header = [a for a in nav.find('a') if '/discovery/' in a.get('href', '')]
                self.assertEqual(len(header), 1)
                self.assertEqual(len(action), 1)
                if locale == 'pt':
                    # Keep the verified Portuguese overview until the institutional fragment is reliable.
                    self.assertEqual([a['href'] for a in header + action], [guides.ORIGIN + '/discovery/'] * 2)
                else:
                    url = f'{guides.ORIGIN}/{locale}/discovery/'
                    self.assertEqual([a['href'] for a in header + action], [url, url + '#dq'])
                    self.assertEqual([a['hreflang'] for a in header + action], [guides.UI[locale]['lang']] * 2)

    def test_agriculture_and_telecom_return_to_their_local_q4_sections(self):
        agriculture = json.loads((ROOT / '_data/agriculture111.json').read_text(encoding='utf-8'))
        routes = {item['key']: item for item in agriculture['locales']}
        template = (ROOT / '_includes/agriculture111.html').read_text(encoding='utf-8')
        self.assertEqual(template.count('<li><a href="{{ r.q4 }}" hreflang="{{ r.lang }}">{{ c.q4Label | escape }}</a></li>'), 1)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                index_suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                guide_suffix = '' if locale == 'en' else '-' + locale
                index_file = f'app-network-q4-2026-recent-clusters{index_suffix}.html'
                index = Page((ROOT / index_file).read_text(encoding='utf-8'))
                self.assertEqual(index.find('html')[0]['lang'], lang)
                for section in ('agriculture-heading', 'telecom-heading'):
                    self.assertEqual([h for h in index.find('h2') if h.get('id') == section],
                                     [{'id': section, 'tabindex': '-1'}])
                    self.assertEqual(len([s for s in index.find('section') if s.get('aria-labelledby') == section]), 1)
                self.assertEqual(routes[locale]['q4'], f'/zion-app-network/{index_file}#agriculture-heading')
                self.assertTrue(agriculture['pages'][locale]['q4Label'].strip())
                telecom = (ROOT / f'app-network-batch112-oct07{guide_suffix}.html').read_text(encoding='utf-8')
                footer = telecom.split('<footer>', 1)[1].split('</footer>', 1)[0]
                return_url = f'{index_file}#telecom-heading'
                links = [a for a in Page(footer).find('a') if 'recent-clusters' in a.get('href', '')]
                self.assertEqual(links, [{'href': return_url, 'hreflang': lang}])
                self.assertRegex(footer, r'href="' + re.escape(return_url) + r'" hreflang="[^"]+">[^<]+</a>')
                self.assertEqual(len(Page(footer).find('a')), 5)

    def test_agriculture_and_telecom_use_the_local_discovery_overviews(self):
        agriculture = json.loads((ROOT / '_data/agriculture111.json').read_text(encoding='utf-8'))
        routes = {item['key']: item for item in agriculture['locales']}
        template = (ROOT / '_includes/agriculture111.html').read_text(encoding='utf-8')
        self.assertEqual(template.count('<a href="{{ r.discovery }}">'), 1)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-' + locale
                target = f'/{locale}/discovery/'
                self.assertEqual(routes[locale]['discovery'], target)
                source = (ROOT / f'app-network-batch112-oct07{suffix}.html').read_text(encoding='utf-8')
                for area in ('header', 'main'):
                    contents = source.split(f'<{area}', 1)[1].split(f'</{area}>', 1)[0]
                    urls = [a['href'] for a in Page(contents).find('a')
                            if '/discovery/' in a.get('href', '')]
                    self.assertEqual(urls, [target])

    def test_agriculture_and_telecom_open_the_local_network_home(self):
        data = json.loads((ROOT / '_data/agriculture111.json').read_text(encoding='utf-8'))
        agriculture = {r['key']: r for r in data['locales']}
        template = (ROOT / '_includes/agriculture111.html').read_text(encoding='utf-8')
        self.assertEqual(template.count('<a href="{{ r.networkHome }}"{% if r.key != "en" %} hreflang="{{ r.lang }}"{% endif %}>{{ c.labels[3] | escape }}</a>'), 1)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else '-' + locale
                target = '/zion-app-network/' + ('' if locale == 'en' else f'home-{locale}.html')
                target_file = 'index.html' if locale == 'en' else f'home-{locale}.html'
                dest = Page((ROOT / target_file).read_text(encoding='utf-8'))
                self.assertEqual(dest.find('html')[0]['lang'], lang)
                self.assertEqual(agriculture[locale]['networkHome'], target)
                self.assertEqual(agriculture[locale]['lang'], lang)
                source = (ROOT / f'app-network-batch112-oct07{suffix}.html').read_text(encoding='utf-8')
                header = source.split('<header>', 1)[1].split('</header>', 1)[0]
                home_links = [a for a in Page(header).find('a')
                              if a.get('href') == '/zion-app-network/' or a.get('href', '').startswith('/zion-app-network/home-')]
                expected = {'href': target}
                if locale != 'en':
                    expected['hreflang'] = lang
                self.assertEqual(home_links, [expected])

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
                report_html = (ROOT / report_name).read_text()
                report = Page(report_html)
                checklist_html = (ROOT / checklist_name).read_text()
                checklist = Page(checklist_html)
                self.assertEqual(report.find('html')[0]['lang'], lang)
                self.assertEqual(checklist.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('id') for h in checklist.find('h2')].count('before-closure'), 1)
                links = [a for a in report.find('a') if checklist_name in a['href']]
                rollback_link = {'class': 'rollback-acceptance-evidence',
                                 'href': checklist_name + '#acceptance-pending-example', 'hreflang': lang}
                self.assertEqual(links, [
                    {'href': checklist_name + '#acceptance-pending-example', 'hreflang': lang,
                     'data-departure-acceptance-evidence': None},
                    {'href': checklist_name + '#acceptance-pending-example', 'hreflang': lang},
                    {'href': checklist_name + '#before-closure', 'hreflang': lang},
                    rollback_link,
                    {'href': checklist_name + '#before-closure', 'hreflang': lang},
                ])
                rollback = report_html.split('id="rollback-example"', 1)[1].split('</section>', 1)[0]
                handoff_name = f'field-visit-handoff-2026{suffix}.html'
                self.assertEqual(Page(rollback).find('a'), [
                    {'href': '#report'}, rollback_link,
                    {'href': handoff_name + '#scope-change-title', 'hreflang': lang,
                     'data-rollback-scope-change': None},
                    {'href': f'/zion-app-network/app-network-batch57-sept27{suffix}.html#controlled-change',
                     'hreflang': lang, 'data-rollback-review-evidence': None},
                ])
                controlled = Page((ROOT / f'app-network-batch57-sept27{suffix}.html').read_text())
                self.assertEqual(controlled.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('tabindex') for h in controlled.find('section')
                                  if h.get('id') == 'controlled-change'], ['-1'])
                handoff = Page((ROOT / handoff_name).read_text())
                self.assertEqual(handoff.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('tabindex') for h in handoff.find('h2')
                                  if h.get('id') == 'scope-change-title'], ['-1'])
                self.assertEqual([h for h in checklist.find('h3') if h.get('id') == 'acceptance-pending-example'],
                                 [{'id': 'acceptance-pending-example', 'tabindex': '-1'}])
                closure = checklist_html.split('id="before-closure"', 1)[1].split('</div>', 1)[0]
                self.assertEqual(Page(closure).find('a'), [
                    {'href': report_name + '#representative-test', 'hreflang': lang},
                    {'href': report_name + '#departure-example-title', 'hreflang': lang},
                    {'href': f'app-network-start-here-2026{suffix}.html#operational-evidence-step', 'hreflang': lang},
                    {'href': 'app-network-customer-success-suite-2026' + ('-pt' if lang == 'pt-BR' else suffix)
                             + '.html#customer-case-acceptance-title',
                     'hreflang': lang, 'data-customer-acceptance-return': None},
                    {'href': report_name + '#report', 'hreflang': lang},
                    {'href': f'field-documentation-readiness{suffix}.html#pedido-titulo', 'hreflang': lang},
                    {'href': f'field-documentation-readiness{suffix}.html#report-handoff-example', 'hreflang': lang,
                     'data-field-documentation-return': None},
                    {'href': report_name + '#rollback-example', 'hreflang': lang,
                     'data-acceptance-rollback-example': None},
                    {'href': report_name + ('#tempos-do-incidente' if locale == 'pt' else '#incident-timing'),
                     'hreflang': lang, 'data-acceptance-incident-timing': None},
                    {'href': f'/zion-app-network/datacenter-service-request-guide-2026{suffix}.html#review-handoff',
                     'hreflang': lang},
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
                expected_links = [r['href'] for r in definition['resources']]
                form = next(g for g in self.models if g['id'] == 'form-builder-planning')
                expected_links.insert(4, guides.route(form, locale) + '#request-to-completion')
                self.assertEqual([a['href'] for a in parsed.find('a')], expected_links)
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

    def test_completion_report_distinguishes_serial_kit_and_split_custody_returns(self):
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
                                  for path in ('verify-return', 'rental-kit', 'split-custody')])
                guide = Page((ROOT / filename).read_text())
                self.assertEqual(guide.find('html')[0]['lang'], tag)
                self.assertNotIn(prefix, section.split('</pre>', 1)[0])
                self.assertTrue({'verify-return', 'rental-kit', 'split-custody'}
                                <= {a.get('id') for _, a in guide.tags})
                self.assertEqual([s.get('tabindex') for s in guide.find('section')
                                  if s.get('id') == 'split-custody'], ['-1'])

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
                custody = [{
                    "href": f"/zion-app-network/asset-return-verification-guide{suffix}.html#split-custody",
                    "hreflang": lang,
                }]
                self.assertEqual(links[links.index(rental) + 1:links.index(destination[0])], custody)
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
                self.assertEqual([a for a in destination.find('a') if 'data-acceptance-incident-timing' in a],
                                 [{'href': f'field-service-completion-pack-2026{suffix}.html#{anchors[locale]}',
                                   'hreflang': lang, 'data-acceptance-incident-timing': None}])
                self.assertTrue(example.startswith(' tabindex="-1"'))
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
                self.assertEqual(references, [href, href, path + '#representative-test'])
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
                    self.assertEqual(scoped, [
                        {'href': href, 'hreflang': lang},
                        {'href': guides.route(form, locale) + '#request-to-completion', 'hreflang': lang},
                    ])
                    self.assertEqual([a for a in Page(html).find('a')
                                      if 'form-builder-planning-guide' in a['href']], scoped)
                target_source = (ROOT / guides.local_path(form, locale)).read_text(encoding='utf-8')
                target = Page(target_source)
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([s['id'] for s in target.find('section') if s.get('id') == 'practice'],
                                 ['practice'])
                self.assertEqual([s.get('tabindex') for s in target.find('section')
                                  if s.get('id') == 'request-to-completion'], ['-1'])
                original = target_source.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                request_href = guides.route(intake, locale) + '#define-request'
                self.assertEqual([a for a in Page(original).find('a') if a.get('href') == request_href],
                                 [{'href': request_href, 'hreflang': lang}])

    def test_form_builder_routes_incomplete_requests_to_local_datacenter_intake(self):
        form = next(g for g in self.models if g['id'] == 'form-builder-planning')
        intake = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                form_html = guides.render(form, locale, self.models)
                handoff = form_html.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                links = Page(handoff).find('a')
                self.assertEqual(len(links), 8)
                self.assertTrue(links[0]['href'].endswith('/ai-form-builder/'))
                target = guides.route(intake, locale) + '#define-request'
                self.assertEqual(links[1], {'href': target, 'hreflang': guides.UI[locale]['lang']})
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                handoff_file = f'field-visit-handoff-2026{suffix}.html'
                self.assertEqual(links[2], {'href': f'/zion-app-network/{handoff_file}#scope-change-message',
                                             'hreflang': guides.UI[locale]['lang']})
                destination = Page((ROOT / handoff_file).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([h.get('tabindex') for h in destination.find('h3')
                                  if h.get('id') == 'scope-change-message'], ['-1'])
                self.assertTrue(links[3]['href'].endswith('#report'))
                home = '/zion-app-network/' + ('' if locale == 'en' else f'home-{locale}.html')
                self.assertEqual(links[4], {'href': home + '#form-builder-planning',
                                             'hreflang': guides.UI[locale]['lang']})
                field = next(g for g in self.models if g['id'] == 'field-service')
                self.assertEqual(links[5], {'href': guides.route(field, locale) + '#service-intake',
                                             'hreflang': guides.UI[locale]['lang']})
                example = f'/zion-app-network/field-visit-handoff-2026{suffix}.html#rented-equipment-site-change'
                self.assertEqual(links[6], {'href': example, 'hreflang': guides.UI[locale]['lang']})
                storage = next(g for g in self.models if g['id'] == 'storage-maintenance')
                storage_href = guides.route(storage, locale) + '#client-review'
                lang = guides.UI[locale]['lang']
                self.assertEqual(links[7], {'href': storage_href, 'hreflang': lang})
                self.assertEqual([a for a in links if a['href'] == storage_href], [links[7]])
                self.assertEqual(handoff.count('ST-08'), 1)
                storage_html = (ROOT / guides.local_path(storage, locale)).read_text(encoding='utf-8')
                storage_page = Page(storage_html)
                self.assertEqual(storage_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in storage_page.find('section')
                                  if s.get('id') == 'client-review'], ['-1'])
                review = storage_html.split('id="client-review"', 1)[1].split('</section>', 1)[0]
                self.assertIn({'href': guides.route(form, locale) + '#request-to-completion',
                               'hreflang': lang}, Page(review).find('a'))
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

    def test_confirmed_quote_comparison_round_trips_to_the_local_scope_change(self):
        hub = (ROOT / "supplier-coverage.html").read_text(encoding="utf-8")
        for code in guides.LOCALES:
            with self.subTest(locale=code):
                lang = guides.UI[code]["lang"]
                suffix = {"en": "", "pt": "-pt-br"}.get(code, f"-{code}")
                handoff = f"field-visit-handoff-2026{suffix}.html"
                section = (ROOT / handoff).read_text(encoding="utf-8").split('id="scope-change-message"', 1)[1]
                links = Page(section.split("</section>", 1)[0]).find("a")
                self.assertEqual([a["href"] for a in links[:2]], [
                    f"field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example",
                    f"field-service-completion-pack-2026{suffix}.html#report",
                ])
                review = f"datacenter-service-request-guide-2026{suffix}.html"
                self.assertEqual(links[2:], [{
                    "href": f"/zion-app-network/supplier-coverage.html#confirmed-quote-{code}",
                    "hreflang": lang, "data-confirmed-quote-example": None,
                }, {
                    "href": f"/zion-app-network/{review}#review-handoff",
                    "hreflang": lang, "data-scope-change-review-return": None,
                }, {
                    "href": f"/zion-app-network/form-builder-planning-guide{suffix}.html#request-to-completion",
                    "hreflang": lang, "data-scope-change-request-return": None,
                }])
                target = (ROOT / review).read_text(encoding="utf-8")
                self.assertEqual(Page(target).find("html")[0]["lang"], lang)
                self.assertEqual([a.get("tabindex") for a in Page(target).find("section")
                                  if a.get("id") == "review-handoff"], ["-1"])
                review_block = target.split('id="review-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(review_block).find("a")
                                  if "data-guide-section-follow-up" in a], [{
                    "href": f"/zion-app-network/{handoff}#scope-change-title",
                    "hreflang": lang, "data-guide-section-follow-up": None,
                }])
                self.assertIn("V2", review_block)
                self.assertIn("V3", review_block)
                article = hub.split(f'<section id="{code}"', 1)[1].split("</section>", 1)[0]
                example = article.split(f'id="confirmed-quote-{code}"', 1)[1]
                self.assertIn('tabindex="-1"', example.split(">", 1)[0])
                self.assertIn("650 (500 + 150)", example)
                self.assertIn("620 × " + ("1.40" if code == "en" else "1,40") + " = 868", example)
                quote = f"field-quote-readiness-2026{suffix}.html"
                self.assertEqual(Page(example).find("a"), [{
                    "href": f"/zion-app-network/{handoff}#scope-change-message",
                    "hreflang": lang, "data-confirmed-quote-return": None,
                }, {
                    "href": f"/zion-app-network/{quote}#quote-landed-cost-example",
                    "hreflang": lang, "data-landed-cost-return": None,
                }, {
                    "href": f"/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-offer-comparison",
                    "hreflang": lang,
                }])
                quote_html = (ROOT / quote).read_text(encoding="utf-8")
                self.assertEqual(Page(quote_html).find("html")[0]["lang"], lang)
                landed = quote_html.split('id="quote-landed-cost-example"', 1)[1].split("</article>", 1)[0]
                self.assertIn('tabindex="-1"', landed.split(">", 1)[0])
                self.assertEqual(Page(landed).find("a"), [{
                    "href": f"/zion-app-network/supplier-coverage.html#confirmed-quote-{code}",
                    "hreflang": lang,
                }])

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
                focus_targets = {a.get('id'): (tag, a.get('tabindex')) for tag, a in Page(target).tags
                                 if a.get('id') in {'scope-change-example', 'scope-change-title', 'scope-change-message'}}
                self.assertEqual(focus_targets, {
                    'scope-change-example': ('section', '-1'),
                    'scope-change-title': ('h2', '-1'),
                    'scope-change-message': ('h3', '-1'),
                })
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

    def test_quote_readiness_shows_how_to_handle_conflicting_deadlines(self):
        copy = {
            'en': ('Tuesday', 'Wednesday', 'time zone', 'internal target'),
            'pt': ('terça-feira', 'quarta-feira', 'fuso horário', 'meta interna'),
            'es': ('martes', 'miércoles', 'zona horaria', 'meta interna'),
            'fr': ('mardi', 'mercredi', 'fuseau horaire', 'objectif interne'),
            'de': ('Dienstag', 'Mittwoch', 'Zeitzone', 'internes Ziel'),
        }
        for locale, (earlier, later, timezone, internal_target) in copy.items():
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                page = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text(encoding='utf-8')
                self.assertEqual(Page(page).find('html')[0]['lang'], guides.UI[locale]['lang'])
                target = '<section class="card" aria-labelledby="quote-deadline-conflict-title">'
                self.assertEqual(page.count(target), 1)
                self.assertLess(page.index('id="quote-volume-estimate-title"'), page.index(target))
                self.assertLess(page.index(target), page.index('id="calculate"'))
                text = page.split(target, 1)[1].split('</section>', 1)[0]
                example = Page(text)
                self.assertEqual(example.find('h2'), [{'id': 'quote-deadline-conflict-title', 'tabindex': '-1'}])
                self.assertEqual(len(example.find('p')), 4)
                self.assertEqual(example.find('a'), [{
                    'href': f'app-network-batch80-oct05{suffix}.html#documents',
                    'hreflang': guides.UI[locale]['lang'],
                }, {
                    'href': f'/zion-app-network/app/network-field-service-showcase{suffix}.html#service-intake',
                    'hreflang': guides.UI[locale]['lang'], 'data-deadline-intake-return': None,
                }])
                self.assertEqual(example.find('input') + example.find('button'), [])
                for phrase in (earlier, later, timezone, internal_target):
                    self.assertIn(phrase, text)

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

    def test_quote_landed_cost_example_counts_confirmed_extra_costs_once(self):
        cases = {
            "en": ("", "1.40", "1,295", "separate and itemized"),
            "pt": ("-pt-br", "1,40", "1.295", "Discrimine separadamente"),
            "es": ("-es", "1,40", "1.295", "Desglose por separado"),
            "fr": ("-fr", "1,40", "1 295", "Détaillez séparément"),
            "de": ("-de", "1,40", "1.295", "separat aus"),
        }
        overview = (ROOT / 'supplier-coverage.html').read_text(encoding='utf-8')
        for locale, (suffix, multiplier, floor, local_tax) in cases.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                quote = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text(encoding='utf-8')
                self.assertEqual(Page(quote).find('html')[0]['lang'], lang)
                section = quote.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                articles = Page(section).find('article')
                self.assertEqual(articles[-1], {'id': 'quote-landed-cost-example', 'tabindex': '-1',
                                                'aria-labelledby': 'quote-landed-cost-title'})
                last = section.split('id="quote-landed-cost-example"', 1)[1].split('</article>', 1)[0]
                self.assertEqual(Page(last).find('h3'), [{'id': 'quote-landed-cost-title'}])
                self.assertEqual(len(Page(last).find('p')), 4)
                self.assertFalse(Page(last).find('input') or Page(last).find('button') or Page(last).find('form'))
                self.assertIn('800 + 100 + 25 = 925', last)
                self.assertIn(f'925 × {multiplier} = {floor}', last)
                self.assertIn(local_tax, last)
                self.assertEqual(sum((800, 100, 25)), 925)
                self.assertEqual(925 * 140 // 100, int(''.join(c for c in floor if c.isdecimal())))
                fragment = f'confirmed-quote-{locale}'
                self.assertEqual(Page(last).find('a'), [
                    {'href': '/zion-app-network/supplier-coverage.html#' + fragment, 'hreflang': lang},
                ])
                native = overview.split(f'<section id="{locale}" lang="{lang}"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a.get('tabindex') for a in Page(native).find('div') if a.get('id') == fragment],
                                 ['-1'])

    def test_quote_cost_example_returns_to_matching_datacenter_preparation(self):
        request = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                worksheet = (ROOT / f'field-quote-readiness-2026{suffix}.html').read_text()
                example = worksheet.split('id="quote-cost-evidence-example"', 1)[1].split('</section>', 1)[0]
                target = guides.route(request, locale) + '#prepare-quote'
                revised_quote = guides.local_path(request, locale) + '#review-handoff'
                planner_file = 'index.html' if locale == 'en' else f'home-{locale}.html'
                planner_path = '' if locale == 'en' else planner_file
                itinerary = f'/zion-app-network/{planner_path}#visit-window'
                self.assertEqual(Page(example).find('a'), [
                    {'href': target, 'hreflang': guides.UI[locale]['lang']},
                    {'href': f'field-visit-handoff-2026{suffix}.html#assisted-installation',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-availability-example',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'/zion-app-network/catalog-navigation{suffix}.html#service-cost-planner-card',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': itinerary, 'hreflang': guides.UI[locale]['lang']},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report',
                     'hreflang': guides.UI[locale]['lang']},
                    {'data-revised-quote-evidence': None, 'href': revised_quote,
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'/zion-app-network/supplier-coverage.html#confirmed-quote-{locale}',
                     'hreflang': guides.UI[locale]['lang']},
                    {'href': f'equipment-lifecycle-decision-guide-2026{suffix}.html#warranty-repair-cost-example',
                     'hreflang': guides.UI[locale]['lang'], 'data-quote-warranty-return': None},
                    {'href': f'/zion-app-network/supplier-coverage.html#{locale}',
                     'hreflang': guides.UI[locale]['lang'], 'data-quote-coverage-return': None},
                ])
                self.assertEqual(worksheet.count('data-quote-warranty-return'), 1)
                planner = Page((ROOT / planner_file).read_text(encoding='utf-8'))
                self.assertEqual(planner.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([tag for tag, attrs in planner.tags if attrs.get('id') == 'visit-window'],
                                 ['section'])
                lifecycle = Page((ROOT / f'equipment-lifecycle-decision-guide-2026{suffix}.html').read_text(encoding='utf-8'))
                self.assertEqual(lifecycle.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(sum(s.get('id') == 'equipment-availability-example' for s in lifecycle.find('section')), 1)
                self.assertEqual([s.get('tabindex') for s in lifecycle.find('section')
                                  if s.get('id') == 'warranty-repair-cost-example'], ['-1'])
                destination = (ROOT / guides.local_path(request, locale)).read_text()
                self.assertIn('id="prepare-quote"', destination)
                destination_page = Page(destination)
                self.assertEqual(destination_page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual([tag for tag, attrs in destination_page.tags
                                  if attrs.get('id') == 'review-handoff'], ['section'])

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
                coverage_suffix = '' if locale == 'en' else '-' + locale
                coverage = f'app-network-batch55-sept27{coverage_suffix}.html#calculator'
                self.assertEqual(Page(example).find('a'), [
                    {'href': return_href, 'hreflang': lang},
                    {'href': coverage, 'hreflang': lang},
                ])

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
                self.assertEqual(len(links), 3)
                self.assertEqual(links[0], {'href': expected, 'hreflang': guides.UI[locale]['lang']})
                suffix = '' if locale == 'en' else '-' + locale
                filename = f'app-network-ai-data-analytics-2026{suffix}.html'
                lang = guides.UI[locale]['lang']
                self.assertEqual(links[1], {'href': '/zion-app-network/' + filename + '#metric-coverage', 'hreflang': lang})
                self.assertTrue(links[2]['href'].endswith('CATALOG-MINING.md'))
                self.assertEqual(links[2]['hreflang'], 'en')
                analytics = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(analytics.find('html')[0]['lang'], lang)
                self.assertEqual([h.get('tabindex') for h in analytics.find('h4') if h.get('id') == 'metric-coverage'], ['-1'])
                self.assertEqual([a for a in analytics.find('a') if 'data-sample-coverage-guide' in a],
                                 [{'href': guides.route(mining, locale) + '#sample-coverage',
                                   'hreflang': lang, 'data-sample-coverage-guide': None}])
                catalog_html = guides.render(catalog, locale, self.models)
                section = catalog_html.split(f'id="{section_id}"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.route(mining, locale) + '#sample-coverage',
                              [a['href'] for a in Page(section).find('a')])

    def test_legacy_catalog_resource_anchors_link_to_the_current_locale_section(self):
        base = "https://ziontechgroup.com/zion-app-network/"
        source = (ROOT / "CATALOG-NAVIGATION.md").read_text(encoding="utf-8")
        for locale, suffix, lang in (("en", "", "en"), ("pt", "-pt-br", "pt-BR"), ("es", "-es", "es"),
                                     ("fr", "-fr", "fr"), ("de", "-de", "de")):
            with self.subTest(locale=locale):
                fragment = f"resource-path-{locale}"
                name = f"catalog-navigation{suffix}.html"
                expected = {"id": fragment, "lang": lang, "hreflang": lang, "href": base + name + "#" + fragment}
                self.assertEqual([a for a in Page(source).find("a") if a.get("id") == fragment], [expected])
                target = Page((ROOT / name).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertIn({"rel": "canonical", "href": base + name}, target.find("link"))
                self.assertTrue(any(s.get("id") == fragment and s.get("tabindex") == "-1"
                                    for s in target.find("section")))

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
                self.assertTrue(section.startswith(' tabindex="-1"'))
                lang = guides.UI[locale]['lang']
                wrapper = f'<div lang="{lang}" markdown="block">'
                directory_anchor = f'<a id="{locale}"></a>'
                self.assertEqual(example.count(directory_anchor), 1)
                start, body = example.split(directory_anchor, 1)
                self.assertTrue(start.endswith(wrapper + '\n\n'))
                self.assertIn('\n##', body.split('</div>', 1)[0])
                workflow_prefix = f'<h3 id="workflow-{locale}" tabindex="-1">'
                self.assertEqual(example.count(workflow_prefix), 1)
                start, body = example.split(workflow_prefix, 1)
                self.assertTrue(start.endswith(wrapper + '\n\n'))
                inside = body.split('</div>', 1)[0]
                self.assertNotIn('<a id=', inside)
                self.assertEqual(len(re.findall(r'^\d+\. \*\*', inside, re.M)), 4)
                self.assertEqual(Page(inside).find('a'), [
                    {'href': guides.route(catalog, locale) + '#' + section_id, 'hreflang': lang},
                ])
                self.assertEqual(example.count(wrapper), 2)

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
                lang = guides.UI[locale]['lang']
                return_href = guides.route(catalog, locale) + f'#field-ticket-{locale}'
                for rendered in (target, (ROOT / guides.local_path(returns, locale)).read_text(encoding='utf-8')):
                    kit = rendered.split('id="rental-kit"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(kit).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(kit.count('RK-12'), 1)
                    self.assertEqual(len(Page(kit).find('article')), 4)
                catalog_page = Page((ROOT / guides.local_path(catalog, locale)).read_text(encoding='utf-8'))
                self.assertEqual(catalog_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in catalog_page.find('section')
                                  if s.get('id') == f'field-ticket-{locale}'], ['-1'])


    def test_catalog_and_equipment_guide_open_the_native_fictional_offer_comparison(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        gates = {
            'en': 'Do not purchase or dispatch without written client acceptance, the matching formal purchase order and separate operational release.',
            'pt': 'Não compre nem mobilize sem aceite escrito do cliente, pedido de compra formal correspondente e liberação operacional separada.',
            'es': 'No compres ni movilices a nadie sin la aceptación escrita del cliente, la orden de compra formal correspondiente y una autorización operativa independiente.',
            'fr': 'N’achetez rien et ne mobilisez personne sans l’accord écrit du client, le bon de commande correspondant et l’autorisation opérationnelle distincte.',
            'de': 'Bestellen Sie nichts und entsenden Sie niemanden ohne schriftliche Kundenfreigabe, die passende formelle Bestellung und gesonderte operative Freigabe.',
        }
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                equipment = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                destination = f'/zion-app-network/{equipment}#equipment-offer-comparison'
                catalog_href = guides.route(catalog, locale) + f'#operational-planning-{locale}'
                rendered = guides.render(catalog, locale, self.models)
                self.assertEqual(rendered, (ROOT / guides.local_path(catalog, locale)).read_text())
                section = rendered.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                self.assertEqual([a for a in Page(section).find('a') if a['href'] == destination],
                                 [{'href': destination, 'hreflang': lang}])
                self.assertEqual(rendered.count(f'href="{destination}"'), 1)
                self.assertEqual([s.get('tabindex') for s in Page(rendered).find('section')
                                  if s.get('id') == f'operational-planning-{locale}'], ['-1'])
                source = (ROOT / equipment).read_text(encoding='utf-8')
                self.assertEqual(Page(source).find('html')[0]['lang'], lang)
                self.assertEqual([s for s in Page(source).find('section') if s.get('id') == 'equipment-offer-comparison'],
                                 [{'class': 'panel', 'id': 'equipment-offer-comparison', 'tabindex': '-1',
                                   'aria-labelledby': 'equipment-offer-comparison-title'}])
                panel = source.split('id="equipment-offer-comparison"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(panel.count('PUR-09'), 1)
                self.assertEqual(panel.count('DEMO-USB-C-01'), 2)
                self.assertEqual(panel.count('DEMO-USB-C-02'), 1)
                self.assertIn(gates[locale], panel)
                forward_labels = {
                    'en': 'Compare confirmed costs for the same service scope (separate fictional example)',
                    'pt': 'Compare custos confirmados para o mesmo escopo de serviço (exemplo fictício separado)',
                    'es': 'Compare los costes confirmados para el mismo alcance del servicio (ejemplo ficticio aparte)',
                    'fr': 'Comparez les coûts confirmés pour un même périmètre de prestation (exemple fictif distinct)',
                    'de': 'Bestätigte Kosten bei gleichem Leistungsumfang vergleichen (separates fiktives Beispiel)',
                }
                back_labels = {
                    'en': 'Check whether equipment offers are comparable (separate fictional example)',
                    'pt': 'Verifique se as ofertas de equipamentos são comparáveis (exemplo fictício separado)',
                    'es': 'Compruebe si las ofertas de equipos son comparables (ejemplo ficticio aparte)',
                    'fr': 'Vérifiez si les offres de matériel sont comparables (exemple fictif distinct)',
                    'de': 'Prüfen, ob Geräteangebote vergleichbar sind (separates fiktives Beispiel)',
                }
                supplier_href = f'/zion-app-network/supplier-coverage.html#confirmed-quote-{locale}'
                self.assertIn(f'<a href="{supplier_href}" hreflang="{lang}">{forward_labels[locale]}</a>', panel)
                self.assertEqual(Page(panel).find('a'), [
                    {'href': catalog_href, 'hreflang': lang},
                    {'href': supplier_href, 'hreflang': lang},
                ])
                self.assertEqual(source.count(f'href="{supplier_href}"'), 1)
                supplier = (ROOT / "supplier-coverage.html").read_text(encoding='utf-8')
                native = supplier.split(f'<section id="{locale}" lang="{lang}"', 1)[1].split('</section>', 1)[0]
                supplier_panel = native.split(f'id="confirmed-quote-{locale}"', 1)[1].split('</div>', 1)[0]
                self.assertIn('tabindex="-1"', supplier_panel.split('>', 1)[0])
                self.assertEqual(len(Page(supplier_panel).find('p')), 3)
                self.assertEqual([a for a in Page(supplier_panel).find('a') if a['href'] == destination],
                                 [{'href': destination, 'hreflang': lang}])
                self.assertEqual(supplier.count(f'href="{destination}"'), 1)
                self.assertIn(f'<a href="{destination}" hreflang="{lang}">{back_labels[locale]}</a>', supplier_panel)
                self.assertEqual(Page(supplier_panel).find('form') + Page(supplier_panel).find('script')
                                 + Page(supplier_panel).find('input'), [])
                self.assertEqual(Page(panel).find('form') + Page(panel).find('script'), [])
                self.assertEqual(len(Page(panel).find('p')), 5)
                self.assertIn('preserve-field-guide-fragments-v2.js?v=equipment-cases-3', source)


    def test_q4_governance_vendor_card_opens_the_native_qualification_example(self):
        q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
        labels = {
            'en': 'Fictional supplier qualification example',
            'pt': 'Exemplo fictício de qualificação de fornecedores',
            'es': 'Ejemplo ficticio de cualificación de proveedores',
            'fr': 'Exemple fictif de qualification de fournisseurs',
            'de': 'Fiktives Beispiel zur Lieferantenqualifizierung',
        }
        routes = {
            'en': '/vendor-onboarding-copilot/#onboarding-example',
            'pt': '/vendor-onboarding-copilot/index-pt-br.html#onboarding-example',
            'es': '/vendor-onboarding-copilot/index-es.html#onboarding-example',
            'fr': '/vendor-onboarding-copilot/index-fr.html#onboarding-example',
            'de': '/vendor-onboarding-copilot/index-de.html#onboarding-example',
        }
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                href = guides.ORIGIN + routes[locale]
                source = guides.render(q4, locale, self.models)
                self.assertEqual(source, (ROOT / guides.local_path(q4, locale)).read_text())
                section = source.split('id="governance"', 1)[1].split('</section>', 1)[0]
                cards = section.split('</article>')
                card = [c for c in cards if '<h3>Vendor Onboarding Copilot</h3>' in c]
                self.assertEqual(len(card), 1)
                self.assertEqual(Page(card[0]).find('a'), [{'href': href, 'hreflang': lang}])
                self.assertIn(f'>{guides.esc(labels[locale])}</a>', card[0])
                self.assertNotIn('class="language-note"', card[0])
                self.assertEqual(source.count(f'href="{href}"'), 1)
                self.assertNotIn('href="https://ziontechgroup.com/vendor-onboarding-copilot/"', section)
                self.assertEqual(len(Page(section).find('article')), 9)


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
                lang = guides.UI[locale]['lang']
                return_href = guides.route(catalog, locale) + f'#operational-planning-{locale}'
                for rendered in (target, (ROOT / guides.local_path(q4, locale)).read_text(encoding='utf-8')):
                    governance = rendered.split('id="governance"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(governance).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(governance.count('SUP-08'), 1)
                    self.assertEqual(len(Page(governance).find('article')), 9)
                catalog_page = Page((ROOT / guides.local_path(catalog, locale)).read_text(encoding='utf-8'))
                self.assertEqual(catalog_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in catalog_page.find('section')
                                  if s.get('id') == f'operational-planning-{locale}'], ['-1'])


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
                self.assertEqual([a['hreflang'] for a in Page(paths).find('a')], [guides.UI[locale]['lang']] * 4)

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
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                scanner_link = {'href': f'/zion-app-network/field-service-completion-pack-2026{suffix}.html#scanner-incident-handoff',
                                'hreflang': lang}
                self.assertEqual([a for a in evidence_links if a['href'] == scanner_link['href']], [scanner_link])
                self.assertEqual(evidence_links.index(scanner_link), evidence_links.index(timing_links[0]) + 1)
                self.assertEqual(evidence_links.index(return_link), evidence_links.index(scanner_link) + 1)
                self.assertEqual([x.get('id') for x in Page(html).find('section')].count(
                    f'operational-planning-{locale}'), 1)

    def test_operational_planning_opens_local_monthly_cost_comparison(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        planning = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                href = guides.ORIGIN + guides.route(planning, locale) + '#more-planning'
                catalog_html = guides.render(catalog, locale, self.models)
                key = f'operational-planning-{locale}'
                section = catalog_html.split(f'id="{key}"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                direct = [a for a in links if a['href'] == href]
                lang = guides.UI[locale]['lang']
                self.assertEqual([a['hreflang'] for a in direct], [lang])
                self.assertEqual([s.get('tabindex') for s in Page(catalog_html).find('section') if s.get('id') == key],
                                 ['-1'])
                manual = [a for a in links if a['href'].endswith('/roi-calc/')]
                self.assertEqual(len(manual), 1)
                self.assertLess(links.index(manual[0]), links.index(direct[0]))
                costs = next(s for s in planning['locales'][locale]['sections'] if s['id'] == 'more-planning')
                target = guides.render(planning, locale, self.models).split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.comparison_table(costs['table']), target)
                self.assertEqual([a for a in Page(target).find('a') if 'data-guide-section-return' in a],
                                 [{'href': guides.route(catalog, locale) + '#' + key,
                                   'hreflang': lang, 'data-guide-section-return': None}])

    def test_catalog_service_cost_planner_links_to_the_local_cost_evidence_example(self):
        catalog = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(catalog, locale, self.models)
                section = html.split(f'id="operational-planning-{locale}"', 1)[1].split('</section>', 1)[0]
                planner = 'https://ziontechgroup.com/quote-builder-ai/' + (locale + '/' if locale != 'en' else '')
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                guide = f'field-quote-readiness-2026{suffix}.html'
                target = f'/zion-app-network/{guide}#quote-cost-evidence-example'
                source = 'https://github.com/Zion-support/quote-builder-ai'
                lang = guides.UI[locale]['lang']
                card = next(card for card in section.split('<article ') if f'href="{planner}"' in card)
                anchored_card = Page('<article ' + card.split('</article>', 1)[0] + '</article>')
                self.assertEqual(anchored_card.find('article'), [{
                    'class': 'card', 'id': 'service-cost-planner-card', 'tabindex': '-1',
                    'aria-labelledby': 'service-cost-planner-card-title',
                }])
                self.assertEqual(anchored_card.find('h3'), [{'id': 'service-cost-planner-card-title'}])
                actions = anchored_card.find('a')
                self.assertEqual([a['href'] for a in actions], [planner, target, source])
                self.assertEqual([a['hreflang'] for a in actions[:2]], [lang, lang])
                self.assertEqual(section.count(f'href="{target}"'), 1)
                destination = (ROOT / guide).read_text()
                self.assertIn(f'<html lang="{lang}">', destination)
                self.assertIn('id="quote-cost-evidence-example" tabindex="-1"', destination)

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
                lang = guides.UI[locale]['lang']
                return_href = guides.route(catalog, locale) + f'#operational-planning-{locale}'
                for rendered in (guides.render(people, locale, self.models),
                                 (ROOT / guides.local_path(people, locale)).read_text(encoding='utf-8')):
                    planning = rendered.split('id="people-planning"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(planning).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(planning.count('WL-06'), 1)
                    self.assertEqual(len(Page(planning).find('article')), 7)
                catalog_page = Page((ROOT / guides.local_path(catalog, locale)).read_text(encoding='utf-8'))
                self.assertEqual(catalog_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in catalog_page.find('section')
                                  if s.get('id') == f'operational-planning-{locale}'], ['-1'])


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
                resources = source.split('id="property-resources"', 1)[1].split('</section>', 1)[0]
                links = [a for a in Page(resources).find('a') if 'network-q4-2026-showcase' in a['href']]
                self.assertEqual([a for a in Page(references).find('a')
                                  if 'network-q4-2026-showcase' in a['href']], [])
                expected = guides.ORIGIN + guides.route(q4, locale) + '#property'
                self.assertEqual(links, [{'href': expected, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual(len(Page(references).find('a')), 4)
                q4_html = guides.render(q4, locale, self.models)
                property_section = q4_html.split('id="property"', 1)[1].split('</section>', 1)[0]
                self.assertTrue(property_section.startswith(' tabindex="-1"'))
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

    def test_voice_transcript_card_opens_the_local_bilingual_review(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
        case = layout.split("{% elsif pair[0] == 'voice' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", case)
        self.assertIn('app-network-ai-voice-omnichannel-2026{{ voice_suffix }}.html#transcript-review" hreflang="{{ ui.lang }}"', case)
        self.assertIn("{{ story.handoffNext[c] | escape }}", case)
        self.assertIn('data-voice-case-handoff href="{{ base }}app-network-ai-customer-support-2026{{ voice_suffix }}.html#support-handoff-worked-example" hreflang="{{ ui.lang }}">{{ story.handoffNextLabel[c] | escape }}', case)
        self.assertEqual(case.count('data-voice-case-handoff'), 1)
        self.assertIn("unless c == 'en'", case)
        for locale in ("pt", "es", "fr", "de"):
            self.assertIn(f"when '{locale}'", case)
        voice = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["voice"]
        for field in ("handoffNext", "handoffNextLabel"):
            self.assertEqual(set(voice[field]), set(guides.LOCALES))
            self.assertEqual(len({line.strip() for line in voice[field].values() if line.strip()}), len(guides.LOCALES))
        words = {
            "en": ("fifteen", "fifty"),
            "pt": ("quinze", "cinquenta"),
            "es": ("quince", "cincuenta"),
            "fr": ("quinze", "cinquante"),
            "de": ("fünfzehn", "fünfzig"),
        }
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else f"-{locale}"
                html = (ROOT / f"app-network-ai-voice-omnichannel-2026{suffix}.html").read_text(encoding="utf-8")
                snippet = html.split('<div class="card"><h3 id="transcript-review" tabindex="-1">🗣️', 1)[1].split("</div>", 1)[0]
                href = f"/zion-app-network/cases-{locale}.html#voice"
                lang = guides.UI[locale]["lang"]
                support = f"app-network-ai-customer-support-2026{suffix}.html"
                support_checklist = f"{support}#support-handoff"
                support_example = f"{support}#support-handoff-worked-example"
                links = Page(snippet).find("a")
                self.assertEqual([a["href"] for a in links], [href, support_checklist, support_example])
                page_links = Page(html).find("a")
                self.assertNotIn("https://ziontechgroup.com/ai-voice-omnichannel/", [a["href"] for a in page_links])
                self.assertNotIn("https://github.com/Zion-support/zion-ai-voice-omnichannel", [a["href"] for a in page_links])
                self.assertEqual([a for a in page_links if a.get("class") == "transcript-demo-entry"],
                                 [{"class": "transcript-demo-entry", "href": "#transcript-review"}])
                self.assertEqual(links, [
                    {"href": href, "hreflang": lang},
                    {"class": "support-handoff-return", "href": support_checklist, "hreflang": lang},
                    {"class": "support-handoff-example-link", "href": support_example, "hreflang": lang},
                ])
                support_page = Page((ROOT / support).read_text(encoding="utf-8"))
                self.assertEqual(support_page.find("html")[0]["lang"], lang)
                self.assertEqual([h for h in support_page.find("h3") if h.get("id") == "support-handoff-worked-example"],
                                 [{"id": "support-handoff-worked-example", "tabindex": "-1"}])
                self.assertEqual(Page(html).find("html")[0]["lang"], lang)
                self.assertEqual([a["href"] for a in Page(html).find("a")].count(href), 1)
                self.assertEqual([h for h in Page(html).find("h3") if h.get("id") == "transcript-review"],
                                 [{"id": "transcript-review", "tabindex": "-1"}])
                self.assertEqual(html.count('<div class="card">'), 6)
                target = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", target)
                for quantity in words[locale]:
                    self.assertIn(quantity, voice["result"][locale].lower())
                self.assertEqual(len(voice["steps"]), 3)


    def test_voice_appointment_conflict_keeps_one_pending_case_with_local_handoff(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else f"-{locale}"
                lang = guides.UI[locale]["lang"]
                filename = f"app-network-ai-voice-omnichannel-2026{suffix}.html"
                support = f"app-network-ai-customer-support-2026{suffix}.html"
                source = (ROOT / filename).read_text(encoding="utf-8")
                doc = Page(source)
                self.assertEqual(doc.find("html")[0]["lang"], lang)
                self.assertEqual([(tag, attrs.get("tabindex")) for tag, attrs in doc.tags
                                  if attrs.get("id") == "voice-appointments"], [("h3", "-1")])
                self.assertEqual([(tag, attrs.get("tabindex"), attrs.get("aria-labelledby"))
                                  for tag, attrs in doc.tags if attrs.get("id") == "voice-appointment-conflict"],
                                 [("section", "-1", "voice-appointment-conflict-title")])
                entry = Page(source.split('id="voice-appointments"', 1)[1].split("</div>", 1)[0])
                self.assertEqual(entry.find("a"), [{
                    "href": "#voice-appointment-conflict", "hreflang": lang,
                    "data-voice-appointment-example": None,
                }])
                sample = source.split('id="voice-appointment-conflict"', 1)[1].split("</section>", 1)[0]
                case = Page(sample)
                self.assertEqual(case.find("h2"), [{"id": "voice-appointment-conflict-title"}])
                self.assertEqual(sample.count("VO-17"), 1)
                self.assertEqual(case.find("time"), [{"datetime": "14:00"}, {"datetime": "16:00"}])
                service_suffix = "-pt-br" if locale == "pt" else suffix
                service = f"datacenter-service-request-guide-2026{service_suffix}.html"
                self.assertEqual(case.find("a"), [
                    {"href": "#voice-appointments", "hreflang": lang, "data-voice-appointment-back": None},
                    {"href": support + "#support-handoff", "hreflang": lang,
                     "data-voice-appointment-handoff": None},
                    {"href": service + "#review-handoff", "hreflang": lang,
                     "data-voice-appointment-field-handoff": None},
                ])
                field_conditions = {
                    "en": "If this appointment requires an on-site service, a confirmed time is not authorization to dispatch; require written acceptance of the scope, a matching purchase order and Zion’s separate operational release.",
                    "pt-BR": "Se esse agendamento envolver atendimento presencial, um horário confirmado não autoriza a mobilização; exija o aceite escrito do escopo, a ordem de compra correspondente e a liberação operacional separada da Zion.",
                    "es": "Si la cita requiere un servicio presencial, un horario confirmado no autoriza el desplazamiento; exija la aceptación escrita del alcance, la orden de compra correspondiente y la autorización operativa aparte de Zion.",
                    "fr": "Si ce rendez-vous nécessite une intervention sur site, un créneau confirmé ne vaut pas autorisation de déplacement ; exigez l’accord écrit sur le périmètre, le bon de commande correspondant et l’autorisation opérationnelle distincte de Zion.",
                    "de": "Wenn der Termin einen Vor-Ort-Service erfordert, ist eine bestätigte Uhrzeit keine Einsatzfreigabe; verlangen Sie die schriftliche Bestätigung des Leistungsumfangs, die passende Bestellung und die separate operative Freigabe von Zion.",
                }
                field_labels = {
                    "en": "Review the on-site service handoff requirements",
                    "pt-BR": "Confira os requisitos de repasse do atendimento presencial",
                    "es": "Revise los requisitos de traspaso del servicio presencial",
                    "fr": "Consulter les conditions de transmission de l’intervention sur site",
                    "de": "Voraussetzungen für die Übergabe des Vor-Ort-Service prüfen",
                }
                self.assertIn(f'<p>{field_conditions[lang]} <a href="{service}#review-handoff" '
                              f'hreflang="{lang}" data-voice-appointment-field-handoff>{field_labels[lang]}</a>.</p>',
                              sample)
                self.assertEqual(case.find("form") + case.find("input") + case.find("button"), [])
                service_page = Page((ROOT / service).read_text(encoding="utf-8"))
                self.assertEqual(service_page.find("html")[0]["lang"], lang)
                self.assertEqual([attrs for attrs in service_page.find("section")
                                  if attrs.get("id") == "review-handoff"],
                                 [{"class": "section", "id": "review-handoff", "tabindex": "-1",
                                   "aria-labelledby": "review-handoff-title"}])
                self.assertIn("assets/preserve-field-guide-fragments-v2.js?v=voice-appointment-conflict", source)
                support_page = Page((ROOT / support).read_text(encoding="utf-8"))
                self.assertEqual(support_page.find("html")[0]["lang"], lang)
                self.assertEqual([h.get("tabindex") for h in support_page.find("h2")
                                  if h.get("id") == "support-handoff"], ["-1"])

    def test_support_handoff_links_to_the_local_appointment_conflict(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else f"-{locale}"
                lang = guides.UI[locale]["lang"]
                source = (ROOT / f"app-network-ai-customer-support-2026{suffix}.html").read_text(encoding="utf-8")
                target = f"app-network-ai-voice-omnichannel-2026{suffix}.html#voice-appointment-conflict"
                self.assertEqual(Page(source).find("html"), [{"lang": lang}])
                self.assertEqual([a for a in Page(source).find("a") if "data-support-appointment-example" in a],
                                 [{"data-support-appointment-example": None, "href": target, "hreflang": lang}])
                section = source.split('id="support-handoff"', 1)[1].split("</section>", 1)[0]
                links = Page(section).find("a")
                transcript = next(i for i, link in enumerate(links) if link.get("class") == "voice-handoff-example")
                self.assertEqual(links[transcript]["href"],
                                 f"app-network-ai-voice-omnichannel-2026{suffix}.html#transcript-review")
                self.assertEqual(links[transcript + 1]["href"], target)

    def test_ticket_support_browser_targets_have_local_names_and_native_focus(self):
        published = (ROOT / 'ticket-support.html').read_text(encoding='utf-8')
        page = Page(published)
        self.assertEqual(page.find('main'), [{'id': 'main', 'tabindex': '-1'}])
        labels = {'en': 'Support tools', 'pt': 'Ferramentas de suporte',
                  'es': 'Herramientas de asistencia', 'fr': 'Outils d’assistance',
                  'de': 'Supportwerkzeuge'}
        for code, label in labels.items():
            with self.subTest(locale=code):
                lang = guides.UI[code]['lang']
                heading = f'ticket-review-{code}-title'
                targets = [x for x in page.find('section') if x.get('id') == code]
                self.assertEqual(targets, [{'lang': lang, 'id': code, 'tabindex': '-1',
                                           'aria-labelledby': heading}])
                inside = Page(published.split(f'id="{code}"', 1)[1].split('</section>', 1)[0])
                self.assertEqual(inside.find('h2'), [{'id': heading}])
                self.assertEqual(inside.find('nav'), [{'aria-label': label}])
                suffix = '' if code == 'en' else '-' + code
                filename = f'app-network-ai-customer-support-2026{suffix}.html'
                catalog_suffix = "-pt-br" if code == "pt" else suffix
                catalog_path = f"/zion-app-network/catalog-navigation{catalog_suffix}.html#resource-path-{code}"
                self.assertEqual([a for a in inside.find("a") if "catalog-navigation" in a["href"]],
                                 [{"href": catalog_path, "hreflang": lang}])
                guide_page = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(guide_page.find('html')[0]['lang'], lang)
                self.assertEqual([a for a in inside.find('a') if a['href'].endswith(filename)],
                                 [{'href': f'/zion-app-network/{filename}'}])
                self.assertEqual([a for a in guide_page.find('a') if a['href'].endswith(f'ticket-support.html#{code}')],
                                 [{'href': f'/zion-app-network/ticket-support.html#{code}'}])
                anchor = "support-handoff-worked-example"
                self.assertEqual([a for a in inside.find("a") if a["href"].endswith("#" + anchor)], [
                    {"href": f"/zion-app-network/{filename}#{anchor}", "hreflang": lang},
                ])
                self.assertEqual([h for h in guide_page.find("h3") if h.get("id") == anchor],
                                 [{"id": anchor, "tabindex": "-1"}])
                holiday = "holiday-substitute-example"
                links = inside.find("a")
                expected = {"href": f"/zion-app-network/{filename}#{holiday}", "hreflang": lang}
                self.assertEqual([a for a in links if a.get("href", "").endswith("#" + holiday)],
                                 [expected])
                worked = {"href": f"/zion-app-network/{filename}#{anchor}", "hreflang": lang}
                self.assertEqual(links[links.index(worked) + 1], expected)
                self.assertEqual([h for h in guide_page.find("h3") if h.get("id") == holiday],
                                 [{"id": holiday, "tabindex": "-1"}])

    def test_network_home_opens_the_local_worked_support_handoff(self):
        anchor = "support-handoff-worked-example"
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                home = "index.html" if locale == "en" else f"home-{locale}.html"
                suffix = "" if locale == "en" else f"-{locale}"
                handoff_suffix = "-pt-br" if locale == "pt" else suffix
                html = (ROOT / home).read_text(encoding="utf-8")
                card = html.split('id="field-visit-handoff-2026"', 1)[1].split("</article>", 1)[0]
                support = f"app-network-ai-customer-support-2026{suffix}.html"
                language = guides.UI[locale]["lang"]
                self.assertEqual(Page(card).find("a"), [
                    {"href": f"/zion-app-network/field-visit-handoff-2026{handoff_suffix}.html#scope-change-example"},
                    {"class": "support-handoff-home-example",
                     "href": f"/zion-app-network/{support}#{anchor}", "hreflang": language},
                ])
                self.assertEqual(html.count('class="support-handoff-home-example"'), 1)
                target = Page((ROOT / support).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], language)
                self.assertEqual([h for h in target.find("h3") if h.get("id") == anchor],
                                 [{"id": anchor, "tabindex": "-1"}])

    def test_network_home_points_to_the_same_language_load_test_example(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                home = "index.html" if locale == "en" else f"home-{locale}.html"
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else f"-{locale}"
                lang = guides.UI[locale]["lang"]
                target = f"field-service-completion-pack-2026{suffix}.html"
                html = (ROOT / home).read_text(encoding="utf-8")
                card = html.split('id="field-service-completion-pack"', 1)[1].split("</article>", 1)[0]
                self.assertEqual(Page(card).find("a"), [
                    {"href": f"/zion-app-network/{target}#report"},
                    {"class": "representative-test-home-example",
                     "href": f"/zion-app-network/{target}#representative-test", "hreflang": lang},
                ])
                self.assertEqual(html.count('class="representative-test-home-example"'), 1)
                goal = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(goal.find("html")[0]["lang"], lang)
                self.assertEqual([section for section in goal.find("section")
                                  if section.get("id") == "representative-test"],
                                 [{"class": "card", "id": "representative-test", "tabindex": "-1",
                                   "aria-labelledby": "representative-test-title"}])

    def test_network_home_opens_the_local_supplier_stock_reply(self):
        anchor = "equipment-purchase-lot"
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                home = "index.html" if locale == "en" else f"home-{locale}.html"
                suffix = {"en": "", "pt": "-pt-br"}.get(locale, f"-{locale}")
                lang = guides.UI[locale]["lang"]
                html = (ROOT / home).read_text(encoding="utf-8")
                card = html.split('id="field-quote-readiness-2026"', 1)[1].split("</article>", 1)[0]
                target = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                self.assertEqual(Page(card).find("a"), [
                    {"href": f"/zion-app-network/field-quote-readiness-2026{suffix}.html"},
                    {"class": "supplier-stock-home-example",
                     "href": f"/zion-app-network/{target}#{anchor}", "hreflang": lang},
                    {"class": "supplier-cost-home-example",
                     "href": f"/zion-app-network/supplier-coverage.html#{locale}", "hreflang": lang},
                ])
                self.assertEqual(html.count('class="supplier-stock-home-example"'), 1)
                target_page = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(target_page.find("html")[0]["lang"], lang)
                self.assertEqual([section for section in target_page.find("section") if section.get("id") == anchor],
                                 [{"class": "panel", "id": anchor, "tabindex": "-1",
                                   "aria-labelledby": f"{anchor}-title"}])
                links = [a for a in target_page.find("a") if a.get("class") == "purchase-lot-field-request"]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0]["hreflang"], lang)
                name, frag = links[0]["href"].split("#", 1)
                self.assertEqual(name, f"field-documentation-readiness{suffix}.html")
                field_page = Page((ROOT / name).read_text(encoding="utf-8"))
                self.assertEqual(field_page.find("html")[0]["lang"], lang)
                self.assertTrue(any(h.get("id") == frag for h in field_page.find("h2") + field_page.find("h3")))

    def test_holiday_substitute_stays_pending_and_opens_local_intake(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                support_suffix = "" if locale == "en" else f"-{locale}"
                field_suffix = "-pt-br" if locale == "pt" else support_suffix
                source = ROOT / f"app-network-ai-customer-support-2026{support_suffix}.html"
                target = f"app/network-field-service-showcase{field_suffix}.html"
                lang = guides.UI[locale]["lang"]
                page = Page(source.read_text(encoding="utf-8"))
                self.assertEqual([h for h in page.find("h3") if h.get("id") == "holiday-substitute-example"],
                                 [{"id": "holiday-substitute-example", "tabindex": "-1"}])
                self.assertEqual([a for a in page.find("a") if "data-holiday-substitute-intake" in a],
                                 [{"data-holiday-substitute-intake": None, "href": target + "#service-intake",
                                   "hreflang": lang}])
                intake_source = (ROOT / target).read_text(encoding="utf-8")
                intake = Page(intake_source)
                self.assertEqual(intake.find("html")[0]["lang"], lang)
                self.assertTrue(any(s.get("id") == "service-intake" and s.get("tabindex") == "-1"
                                    for s in intake.find("section")))
                block = intake_source.split('id="service-intake"', 1)[1].split("</section>", 1)[0]
                reverse = f"/zion-app-network/app-network-ai-customer-support-2026{support_suffix}.html#holiday-substitute-example"
                links = Page(block).find("a")
                self.assertEqual([a for a in links if a["href"] == reverse],
                                 [{"href": reverse, "hreflang": lang}])
                self.assertEqual(links[-1], {"href": reverse, "hreflang": lang})
                card = block.split('<article class="card">')[-1]
                self.assertEqual(Page(card).find("a"), [links[-1]])
                self.assertEqual(Page(card).find("form") + Page(card).find("input") + Page(card).find("button"), [])

    def test_support_and_field_receipt_examples_link_back_to_each_other(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else f"-{locale}"
                field_suffix = "-pt-br" if locale == "pt" else suffix
                source = ROOT / f"app-network-ai-customer-support-2026{suffix}.html"
                destination = ROOT / f"field-visit-handoff-2026{field_suffix}.html"
                html = source.read_text(encoding="utf-8")
                example = html.split('<div aria-labelledby="support-handoff-worked-example">', 1)[1]
                example = example.split("</div>", 1)[0]
                lang = guides.UI[locale]["lang"]
                href = f"{destination.name}#sample-handoff"
                equipment = f"equipment-lifecycle-decision-guide-2026{field_suffix}.html"
                anchored_switches = []
                for alternate in ("en", "pt", "es", "fr", "de"):
                    if alternate == locale:
                        continue
                    tag = guides.UI[alternate]["lang"]
                    choice = "" if alternate == "en" else f"-{alternate}"
                    anchored_switches.append({
                        "href": f"app-network-ai-customer-support-2026{choice}.html#support-handoff-worked-example",
                        "lang": tag, "hreflang": tag,
                    })
                self.assertEqual(Page(example).find("a"), anchored_switches + [
                    {"class": "support-purchase-lot-example",
                     "href": f"{equipment}#equipment-purchase-lot", "hreflang": lang},
                    {"class": "support-field-receipt-example", "href": href, "hreflang": lang},
                    {"class": "support-late-po-window-example",
                     "href": f"app-network-operations-evidence-checklist-2026{field_suffix}.html#late-po-window-example",
                     "hreflang": lang},
                ])
                self.assertEqual(
                    [a.get("href") for a in Page(html).find("a")].count(href), 1
                )
                schedule = Page((ROOT / f"app-network-operations-evidence-checklist-2026{field_suffix}.html")
                                .read_text(encoding="utf-8"))
                self.assertEqual(schedule.find("html")[0]["lang"], lang)
                self.assertEqual([h for h in schedule.find("h3") if h.get("id") == "late-po-window-example"],
                                 [{"id": "late-po-window-example", "tabindex": "-1"}])
                self.assertEqual([a for a in schedule.find("a") if 'data-late-po-support-return' in a],
                                 [{"href": f"{source.name}#support-handoff-worked-example",
                                   "hreflang": lang, "data-late-po-support-return": None}])
                field_html = destination.read_text(encoding="utf-8")
                field = Page(field_html)
                self.assertEqual(field.find("html")[0]["lang"], lang)
                field_example = field_html.split('<aside class="card" aria-labelledby="sample-handoff">', 1)[1]
                field_example = field_example.split("</aside>", 1)[0]
                reverse_href = f"{source.name}#support-handoff-worked-example"
                self.assertEqual([a for a in Page(field_example).find("a") if a.get("href") == reverse_href], [
                    {"class": "field-support-handoff-example", "href": reverse_href, "hreflang": lang},
                ])
                self.assertEqual([a.get("href") for a in field.find("a")].count(reverse_href), 1)
                support = Page(html)
                self.assertEqual(support.find("html")[0]["lang"], lang)
                self.assertEqual(
                    [h for h in support.find("h3") if h.get("id") == "support-handoff-worked-example"],
                    [{"id": "support-handoff-worked-example", "tabindex": "-1"}],
                )
                self.assertEqual(
                    [h for h in field.find("h2") if h.get("id") == "sample-handoff"],
                    [{"id": "sample-handoff", "tabindex": "-1"}],
                )

    def test_support_purchase_lot_example_stays_local_and_returns_to_support(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else f"-{locale}"
                equipment_suffix = "-pt-br" if locale == "pt" else suffix
                source = f"app-network-ai-customer-support-2026{suffix}.html"
                target = f"equipment-lifecycle-decision-guide-2026{equipment_suffix}.html"
                support_html = (ROOT / source).read_text(encoding="utf-8")
                support = Page(support_html)
                self.assertEqual(support.find("html")[0]["lang"], lang)
                self.assertEqual(support_html.count(f"{target}#equipment-purchase-lot"), 1)
                self.assertIn(
                    {"id": "support-handoff-worked-example", "tabindex": "-1"}, support.find("h3")
                )
                equipment_html = (ROOT / target).read_text(encoding="utf-8")
                equipment_page = Page(equipment_html)
                self.assertEqual(equipment_page.find("html")[0]["lang"], lang)
                wrapper = '<section class="panel" id="equipment-purchase-lot" '
                self.assertEqual(equipment_html.count(wrapper), 1)
                lot = equipment_html.split(wrapper, 1)[1].split("</section>", 1)[0]
                self.assertIn('tabindex="-1"', lot.split(">", 1)[0])
                return_href = f"{source}#support-handoff-worked-example"
                self.assertEqual(equipment_html.count(return_href), 1)
                self.assertEqual(Page(lot).find("a"), [
                    {"href": f"/{locale}/warranty-lens/#task-example", "hreflang": lang},
                    {"class": "purchase-lot-support-example", "href": return_href, "hreflang": lang},
                    {"class": "purchase-lot-field-request",
                     "href": f"field-documentation-readiness{equipment_suffix}.html#pedido-titulo",
                     "hreflang": lang},
                    {"class": "purchase-lot-shared-queue", "href": f"/zion-app-network/cases-{locale}.html#agents",
                     "hreflang": lang},
                    {"href": f"storage-maintenance-briefing-2026{equipment_suffix}.html#spare-readiness",
                     "hreflang": lang, "data-purchase-lot-spare-readiness": None},
                ])
                spare = Page((ROOT / f"storage-maintenance-briefing-2026{equipment_suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(spare.find("html")[0]["lang"], lang)
                self.assertEqual([s.get("tabindex") for s in spare.find("section")
                                  if s.get("id") == "spare-readiness"], ["-1"])

    def test_q4_edge_deployment_opens_the_local_station_latency_case(self):
        q4 = next(g for g in self.models if g["id"] == "q4-showcase")
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
        station = layout.split("{% elsif pair[0] == 'station' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", station)
        data = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["station"]
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = (ROOT / guides.local_path(q4, locale)).read_text(encoding="utf-8")
                block = source.split('id="platform"', 1)[1].split("</section>", 1)[0]
                href = f"/zion-app-network/cases-{locale}.html#station"
                self.assertEqual([a for a in Page(block).find("a") if a["href"] == href],
                                 [{"href": href, "hreflang": guides.UI[locale]["lang"]}])
                self.assertEqual([a["href"] for a in Page(source).find("a")].count(href), 1)
                self.assertLess(block.index("AI Edge Deployer"), block.index(href))
                self.assertLess(block.index(href), block.index("Zion DevOps Automation"))
                case = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", case)
                self.assertIn("60", data["result"][locale])
                self.assertIn("75", data["result"][locale])
                self.assertEqual(len(data["steps"]), 3)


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
                lang = guides.UI[locale]['lang']
                return_href = guides.route(q4, locale) + '#education'
                if locale == 'pt':
                    self.assertTrue(return_href.endswith('network-q4-2026-showcase-pt.html#education'))
                for rendered in (target, (ROOT / guides.local_path(education, locale)).read_text(encoding='utf-8')):
                    decision = rendered.split('id="pilot-decision"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(decision).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(decision.count('EDU-12'), 1)
                    self.assertEqual(len(Page(decision).find('article')), 2)
                q4_page = Page((ROOT / guides.local_path(q4, locale)).read_text(encoding='utf-8'))
                self.assertEqual(q4_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in q4_page.find('section')
                                  if s.get('id') == 'education'], ['-1'])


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
                self.assertEqual([h for h in target.find('h2') if h.get('id') == anchor],
                                 [{'id': anchor, 'tabindex': '-1'}])
                source = (ROOT / filename).read_text()
                example = source.split(f'<section aria-labelledby="{anchor}">', 1)[1].split('</section>', 1)[0]
                href = f'catalog-navigation{suffix}.html#field-ticket-{locale}'
                self.assertEqual([a for a in Page(example).find('a') if a['href'] == href],
                                 [{'href': href, 'hreflang': guides.UI[locale]['lang']}])
                self.assertIn('https://ziontechgroup.com/pt/#instalacao-unidade-fita',
                              [a['href'] for a in Page(example).find('a')])
                lang = guides.UI[locale]['lang']
                preparation = f'datacenter-service-request-guide-2026{suffix}.html'
                example_links = Page(example).find('a')
                return_guide = f'asset-return-verification-guide{suffix}.html'
                return_href = f'/zion-app-network/{return_guide}#split-custody'
                self.assertEqual([a['href'] for a in example_links], [
                    preparation + '#prepare-quote',
                    'https://ziontechgroup.com/pt/#instalacao-unidade-fita', href, return_href,
                    '#shared-ticket-time',
                ])
                self.assertEqual(example_links[3], {
                    'href': return_href, 'hreflang': lang, 'data-independent-return-evidence': None,
                })
                self.assertEqual(example_links[4], {
                    'href': '#shared-ticket-time', 'hreflang': lang, 'data-two-ticket-shared-time': None,
                })
                shared = source.split('id="shared-ticket-time"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(len(Page(shared).find('ol')), 1)
                self.assertEqual(Page(shared).find('a'), [
                    {'href': '/field-workforce-analytics/' + ('' if locale == 'en' else locale + '/'),
                     'hreflang': lang, 'data-shared-time-tool': None},
                    {'href': '#report', 'data-shared-time-report': None},
                    {'href': '#' + anchor, 'hreflang': lang, 'data-shared-time-two-tickets': None},
                    {'href': f'/zion-app-network/field-visit-handoff-2026{suffix}.html#assisted-installation',
                     'hreflang': lang, 'data-shared-time-second-technician': None},
                ])
                assisted = Page((ROOT / f'field-visit-handoff-2026{suffix}.html').read_text())
                self.assertEqual(assisted.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in assisted.find('h2') if h.get('id') == 'assisted-installation'],
                                 [{'id': 'assisted-installation', 'tabindex': '-1'}])
                self.assertEqual([attrs.get('tabindex') for attrs in target.find('section')
                                  if attrs.get('id') == 'shared-ticket-time'], ['-1'])
                return_target = Page((ROOT / return_guide).read_text(encoding='utf-8'))
                self.assertEqual(return_target.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in return_target.find('section')
                                  if s.get('id') == 'split-custody'], ['-1'])
                self.assertEqual(example_links[0], {'href': preparation + '#prepare-quote',
                                                    'hreflang': lang, 'data-follow-up-visit': None})
                guide = Page((ROOT / preparation).read_text())
                self.assertEqual(guide.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in guide.find('section') if s.get('id') == 'prepare-quote'],
                                 ['-1'])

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

    def test_service_request_links_directly_to_local_conflicting_quote_deadlines(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = {'en': '', 'pt': '-pt-br'}.get(locale, '-' + locale)
                target = f'field-quote-readiness-2026{suffix}.html'
                locale_lang = guides.UI[locale]['lang']
                anchor = 'quote-deadline-conflict-title'
                primary = f'https://ziontechgroup.com/zion-app-network/{target}'
                shortcut = f'/zion-app-network/{target}#{anchor}'
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len(Page(section).find('article')), 7)
                    card = next(part for part in section.split('</article>') if primary + '"' in part)
                    links = Page(card).find('a')
                    self.assertEqual([a['href'] for a in links], [primary, shortcut])
                    self.assertEqual([a['hreflang'] for a in links], [locale_lang, locale_lang])
                    self.assertEqual(section.count(shortcut), 1)
                destination = Page((ROOT / target).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], locale_lang)
                self.assertEqual([a.get('tabindex') for _, a in destination.tags if a.get('id') == anchor], ['-1'])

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

    def test_supplier_evidence_links_to_the_local_unconfirmed_cost_example(self):
        html = (ROOT / "supplier-evidence.html").read_text(encoding="utf-8")
        suffixes = {"en": "", "pt": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        anchor = "quote-cost-evidence-example"
        for code, suffix in suffixes.items():
            with self.subTest(locale=code):
                lang = guides.UI[code]["lang"]
                block = html.split(f'<section id="{code}" lang="{lang}" tabindex="-1" aria-labelledby="supplier-{code}-title">', 1)[1].split("</section>", 1)[0]
                self.assertEqual(Page(block).find("h2"), [{"id": f"supplier-{code}-title"}])
                filename = f"field-quote-readiness-2026{suffix}.html"
                href = f"/zion-app-network/{filename}#{anchor}"
                self.assertEqual(len(Page(block).find("a")), 5)
                self.assertEqual([a["href"] for a in Page(block).find("a") if "/discovery/" in a["href"]],
                                 [f"https://ziontechgroup.com/{code}/discovery/"])
                self.assertEqual(Page(block).find("a")[2]["href"], f"https://ziontechgroup.com/{code}/discovery/")
                self.assertEqual([a for a in Page(block).find("a") if a["href"].endswith("#" + anchor)],
                                 [{"href": href, "hreflang": lang}])
                target = Page((ROOT / filename).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual([a.get("tabindex") for a in target.find("section") if a.get("id") == anchor], ["-1"])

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

    def test_datacenter_separates_acknowledgement_and_report_clocks(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        disclaimers = {
            'en': 'Neither deadline implies resolution or client acceptance.',
            'pt': 'Nenhum prazo implica resolução ou aceite do cliente.',
            'es': 'Ningún plazo implica resolución ni aceptación del cliente.',
            'fr': 'Aucun de ces délais ne vaut résolution ni acceptation du client.',
            'de': 'Keine der Fristen bedeutet, dass das Problem behoben ist oder der Kunde die Leistung abgenommen hat.',
        }
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'prepare-quote')
                report = f'field-service-completion-pack-2026{suffix}.html'
                href = guides.ORIGIN + '/zion-app-network/' + report + '#report'
                example = section['resources'][-1]
                self.assertIn(disclaimers[locale], example['description'])
                for clock in ('09:00', '11:00', '16:00', '24'):
                    self.assertIn(clock, example['description'])
                self.assertEqual(example['description'].count('16:00'), 2)
                block = guides.render(model, locale, self.models).split('id="prepare-quote"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.esc(example['name']), block)
                self.assertIn(guides.esc(example['description']), block)
                links = Page(block).find('a')
                self.assertEqual(len(links), 9)
                quote = f'/zion-app-network/field-quote-readiness-2026{suffix}.html'
                self.assertEqual(links[1]['href'], guides.ORIGIN + quote)
                self.assertEqual(links[2], {'href': quote + '#quote-deadline-conflict-title', 'hreflang': lang})
                self.assertEqual([a for a in links if a['href'] == href], [links[-1]])
                self.assertEqual(links[-1], {'href': href, 'hreflang': lang})
                target = Page((ROOT / report).read_text(encoding="utf-8"))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([a.get('tabindex') for a in target.find('section') if a.get('id') == 'report'], ['-1'])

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
                return_link, *links = Page(section).find('a')
                self.assertIn('data-guide-section-return', return_link)
                self.assertEqual(len(links), 7)
                self.assertIn('roi-calculator/', links[0]['href'])
                self.assertTrue(links[1]['href'].endswith('/plans/'))
                self.assertEqual(links[2], {'href': href, 'hreflang': guides.UI[locale]['lang']})
                model = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                labels.add(model['resources'][2]['linkLabel'])
                finops = guides.ORIGIN + prefix + 'apps/finops-pilot-guide.html'
                self.assertEqual(links[3], {'href': finops, 'hreflang': guides.UI[locale]['lang']})
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                unit_cost = f'{guides.ORIGIN}/zion-app-network/app-to-pilot-paths-2026{suffix}.html#pilot-unit-cost-example'
                self.assertEqual(links[5], {'href': unit_cost, 'hreflang': guides.UI[locale]['lang']})
                resource = model['resources'][3]
                self.assertEqual(resource['language'], locale)
                self.assertIn(resource['linkLabel'], section)
                self.assertIn(guides.comparison_table(model['table']), section)
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_finops_credit_example_preserves_recurring_cost_and_local_scenario(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        suffixes = {'en': '', 'pt': '.pt-br', 'es': '.es', 'fr': '.fr', 'de': '.de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                name = f'finops-pilot-path{suffix}.html'
                target = f'{guides.ORIGIN}/zion-app-network/{name}'
                section = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                card = section['resources'][-1]
                amount = {'en': '1,000', 'fr': '1 000'}.get(locale, '1.000')
                self.assertEqual(card['description'].count(amount), 2)
                self.assertIn('200', card['description'])
                self.assertIn('800', card['description'])
                block = guides.render(guide, locale, self.models).split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                self.assertIn(guides.esc(card['name']), block)
                self.assertIn(guides.esc(card['description']), block)
                links = Page(block).find('a')
                self.assertEqual(len(links), 8)
                self.assertEqual(links[-1], {'href': target, 'hreflang': lang})
                self.assertEqual([link for link in links if link['href'] == target], [links[-1]])
                destination = Page((ROOT / name).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                self.assertIn({'rel': 'canonical', 'href': target}, destination.find('link'))

    def test_finops_pilot_opens_the_local_example_of_incomparable_samples(self):
        guide = next(g for g in self.models if g['id'] == 'calculator-planning')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                name = f'app-to-pilot-paths-2026{suffix}.html'
                path = '/zion-app-network/' + name
                href = path + '#pilot-case-mix'
                prefix = '/' if locale == 'en' else f'/{locale}/'
                cards = next(s for s in guide['locales'][locale]['sections'] if s['id'] == 'more-planning')
                card = cards['resources'][3]
                labels.add(card['relatedLink']['label'])
                self.assertEqual(card['relatedLink']['href'], href)
                self.assertEqual(len(cards['resources']), 6)
                html = guides.render(guide, locale, self.models).split('id="more-planning"', 1)[1].split('</section>', 1)[0]
                links = Page(html).find('a')
                finops = guides.ORIGIN + prefix + 'apps/finops-pilot-guide.html'
                self.assertEqual(links[4], {'href': finops, 'hreflang': lang})
                self.assertEqual(links[5], {'href': href, 'hreflang': lang})
                self.assertIn('#pilot-unit-cost-example', links[6]['href'])
                self.assertEqual([link for link in links if link['href'] == href], [links[5]])
                self.assertIn(guides.esc(card['description']), html)
                self.assertIn(guides.esc(card['relatedLink']['label']), html)
                target_text = (ROOT / name).read_text(encoding='utf-8')
                target = Page(target_text)
                self.assertEqual(target.find('html')[0]['lang'], lang)
                anchors = [attrs for attrs in target.find('section') if attrs.get('id') == 'pilot-case-mix']
                self.assertEqual([(x.get('tabindex'), x.get('aria-labelledby')) for x in anchors],
                                 [('-1', 'pilot-case-mix-title')])
                self.assertEqual(sum(a.get('id') == 'pilot-case-mix-title' for a in target.find('h2')), 1)
                sample = target_text.split('id="pilot-case-mix"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(sample).find('a'), [
                    {'href': f'app-selection-evidence-scorecard-2026{suffix}.html#criterion-1-baseline-example',
                     'hreflang': lang, 'data-pilot-baseline-scorecard': None},
                    {'href': '#pilot-contents'},
                    {'href': guides.local_path(guide, locale) + '#more-planning',
                     'hreflang': lang, 'data-pilot-case-mix-planning-return': None},
                ])
                self.assertEqual([a.get('tabindex') for a in Page(guides.render(guide, locale, self.models)).find('section')
                                  if a.get('id') == 'more-planning'], ['-1'])
        self.assertEqual(len(labels), len(suffixes))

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
                self.assertEqual(all_discovery, [expected, questionnaire, questionnaire, questionnaire, expected, expected])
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
                self.assertEqual(len(links), 11)
                self.assertEqual(len(Page(section).find('article')), 10)
                self.assertIn('operations-evidence-checklist', links[2]['href'])
                self.assertEqual(links[3], {'href': guides.route(field, locale) + '#service-workflow',
                                            'hreflang': guides.UI[locale]['lang']})
                self.assertIn('field-documentation-readiness', links[4]['href'])
                workflow = guides.render(field, locale, self.models).split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                self.assertTrue(workflow.startswith(' tabindex="-1" aria-labelledby="service-workflow-title">'))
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
                    overview = f'/{locale}/discovery/'
                    if model['id'] == 'q4-showcase':
                        # Preserve the four existing overview links and the explicit
                        # SecOps Labs questionnaire, whose PT-BR canonical is /discovery/.
                        questionnaire = '/discovery/' if locale == 'pt' else overview
                        self.assertEqual(routes, [overview, questionnaire, overview, overview, overview])
                    else:
                        self.assertEqual(routes, [overview] * 4)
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

    def test_legal_signature_tracker_links_to_the_local_signed_field_report_correction(self):
        model = next(g for g in self.models if g['id'] == 'legal-ops')
        primary = 'https://ziontechgroup.com/esignature-flow-tracker/'
        source = 'https://github.com/Zion-support/esignature-flow-tracker'
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                destination = f'field-service-completion-pack-2026{suffix}.html'
                href = f'/zion-app-network/{destination}#signed-report-correction'
                language = guides.UI[locale]['lang']
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="review-status"', 1)[1].split('</section>', 1)[0]
                    card = next(part for part in section.split('</article>') if primary in part)
                    links = Page(card).find('a')
                    self.assertEqual([a['href'] for a in links], [primary, href, source])
                    self.assertEqual([a.get('hreflang') for a in links], ['en', language, None])
                    self.assertEqual(section.count(href), 1)
                status = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'review-status')
                resource = next(r for r in status['resources'] if r['href'] == primary)
                labels.add(resource['relatedLink']['label'])
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], language)
                self.assertEqual([a.get('tabindex') for a in target.find('h2')
                                  if a.get('id') == 'signed-report-correction'], ['-1'])
                report = (ROOT / destination).read_text(encoding='utf-8')
                block = report.split('aria-labelledby="signed-report-correction"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(block).find('a'), [
                    {'class': 'report-correction-request',
                     'href': f'field-documentation-readiness{suffix}.html#pedido-titulo', 'hreflang': language},
                    {'class': 'report-correction-signature-review',
                     'href': f'app-network-batch80-oct05{suffix}.html#review-status', 'hreflang': language},
                    {'class': 'report-correction-storage-evidence',
                     'href': f'storage-maintenance-briefing-2026{suffix}.html#execution-evidence', 'hreflang': language},
                    {'class': 'report-correction-asset-return',
                     'href': f'/zion-app-network/asset-return-verification-guide{suffix}.html#verify-return', 'hreflang': language},
                ])
                self.assertEqual([a.get('tabindex') for a in Page(html).find('section')
                                  if a.get('id') == 'review-status'], ['-1'])
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_form_builder_intake_links_to_the_local_rental_site_change_example(self):
        model = next(g for g in self.models if g['id'] == 'form-builder-planning')
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                destination = f'field-visit-handoff-2026{suffix}.html'
                href = f'/zion-app-network/{destination}#rented-equipment-site-change'
                primary = f'/zion-app-network/app/network-field-service-showcase{suffix}.html#service-intake'
                language = guides.UI[locale]['lang']
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="request-to-completion"', 1)[1].split('</section>', 1)[0]
                    card = next(part for part in section.split('</article>') if primary in part)
                    links = Page(card).find('a')
                    self.assertEqual([a['href'] for a in links], [primary, href])
                    self.assertEqual([a.get('hreflang') for a in links], [language, language])
                    self.assertEqual(html.count(href), 1)
                field = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'request-to-completion')
                resource = next(r for r in field['resources'] if r['href'] == primary)
                labels.add(resource['relatedLink']['label'])
                target_source = (ROOT / destination).read_text(encoding='utf-8')
                target = Page(target_source)
                self.assertEqual(target.find('html')[0]['lang'], language)
                self.assertEqual([a.get('tabindex') for a in target.find('section')
                                  if a.get('id') == 'rented-equipment-site-change'], ['-1'])
                example = target_source.split('id="rented-equipment-site-change"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(example).find('a'), [
                    {'href': '#main'},
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': language},
                    {'href': f'asset-return-verification-guide{suffix}.html#split-custody', 'hreflang': language},
                    {'href': f'/zion-app-network/form-builder-planning-guide{suffix}.html#request-to-completion',
                     'hreflang': language, 'data-rented-site-request-return': None},
                ])
                self.assertEqual([a.get('tabindex') for a in Page(html).find('section')
                                  if a.get('id') == 'request-to-completion'], ['-1'])
        self.assertEqual(len(labels), len(guides.LOCALES))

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

    def test_govtech_document_example_keeps_receipt_separate_from_approval(self):
        model = next(g for g in self.models if g["id"] == "govtech")
        captions = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = next(s for s in model["locales"][locale]["sections"] if s["id"] == "services")
                table = source["table"]
                captions.add(table["caption"])
                self.assertEqual([r[0] for r in table["rows"]], ["GV-01", "GV-02"])
                self.assertTrue(all(len(r) == 3 and all(v.strip() for v in r) for r in table["rows"]))
                html = guides.render(model, locale, self.models)
                section = html.split('id="services"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(len(Page(section).find("table")), 1)
                self.assertIn(guides.comparison_table(table), section)
                self.assertEqual(len(re.findall(r'<th scope="row">', section)), 2)
                self.assertIn("#starting-point", section)
                self.assertFalse(Page(section).find("form"))
        self.assertEqual(len(captions), len(guides.LOCALES))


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

    def test_govtech_feedback_opens_local_privacy_checklist(self):
        model = next(g for g in self.models if g['id'] == 'govtech')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                href = f'/zion-app-network/{filename}#pilot-privacy-title'
                section = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'services')
                card = section['resources'][4]
                labels.add(card['relatedLink']['label'])
                self.assertEqual(len(section['resources']), 5)
                rendered = guides.render(model, locale, self.models)
                block = rendered.split('id="services"', 1)[1].split('</section>', 1)[0]
                links = Page(block).find('a')
                self.assertEqual(links[-3]['href'], 'https://ziontechgroup.com/civic-sentiment-analyzer/')
                self.assertEqual(links[-2], {'href': href, 'hreflang': lang})
                self.assertEqual(links[-1]['href'], 'https://github.com/Zion-support/civic-sentiment-analyzer')
                self.assertEqual([a['href'] for a in Page(rendered).find('a')].count(href), 1)
                self.assertIn(guides.esc(card['description']), block)
                self.assertIn(guides.esc(card['relatedLink']['label']), block)
                self.assertIn(guides.comparison_table(section['table']), block)
                self.assertFalse(Page(block).find('form'))

                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([a for a in target.find('h2') if a.get('id') == 'pilot-privacy-title'],
                                 [{'id': 'pilot-privacy-title', 'tabindex': '-1'}])
        self.assertEqual(len(labels), len(suffixes))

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
                lang = guides.UI[locale]['lang']
                return_href = guides.route(q4, locale) + '#energy'
                if locale == 'pt':
                    self.assertTrue(return_href.endswith('network-q4-2026-showcase-pt.html#energy'))
                for rendered in (dest, (ROOT / guides.local_path(meter, locale)).read_text(encoding='utf-8')):
                    energy = rendered.split('id="energy-water"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual([a for a in Page(energy).find('a') if a['href'] == return_href],
                                     [{'href': return_href, 'hreflang': lang}])
                    self.assertEqual(energy.count('EN-08'), 1)
                    self.assertEqual(len(Page(energy).find('article')), 9)
                q4_page = Page((ROOT / guides.local_path(q4, locale)).read_text(encoding='utf-8'))
                self.assertEqual(q4_page.find('html')[0]['lang'], lang)
                self.assertEqual([s.get('tabindex') for s in q4_page.find('section')
                                  if s.get('id') == 'energy'], ['-1'])


    def test_missing_meter_reading_has_a_focusable_local_round_trip(self):
        for suffix, lang in (('', 'en'), ('-pt-br', 'pt-BR'), ('-es', 'es'),
                             ('-fr', 'fr'), ('-de', 'de')):
            with self.subTest(lang=lang):
                baseline = f'app-network-batch78-oct04{suffix}.html'
                missing = f'app/network-green-energy-education-showcase{suffix}.html'
                for filename, section_id, link_index, expected_count, href in (
                    (baseline, 'energy-water', 12, 15, f'/zion-app-network/{missing}#energy'),
                    (missing, 'energy', 1, 6,
                     f'https://ziontechgroup.com/zion-app-network/{baseline}#energy-water'),
                ):
                    html = (ROOT / filename).read_text(encoding='utf-8')
                    sections = [attr for attr in Page(html).find('section') if attr.get('id') == section_id]
                    self.assertEqual(sections, [{
                        'class': 'section', 'id': section_id, 'tabindex': '-1',
                        'aria-labelledby': section_id + '-title',
                    }])
                    section = html.split(f'id="{section_id}"', 1)[1].split('</section>', 1)[0]
                    links = Page(section).find('a')
                    self.assertEqual(len(links), expected_count)
                    self.assertEqual(links[link_index], {'href': href, 'hreflang': lang})
                    self.assertEqual(sum(link.get('href') == href for link in links), 1)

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

    def test_education_dashboard_links_to_local_indicator_coverage(self):
        model = next(g for g in self.models if g['id'] == 'green-education')
        primary = 'https://ziontechgroup.com/learning-outcome-dashboard/'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-' + locale
                target = f'app-network-ai-data-analytics-2026{suffix}.html'
                coverage = f'/zion-app-network/{target}#metric-coverage'
                lang = guides.UI[locale]['lang']
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="education"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len(Page(section).find('article')), 6)
                    self.assertEqual(len(Page(section).find('table')), 1)
                    card = next(part for part in section.split('</article>') if primary in part)
                    links = Page(card).find('a')
                    self.assertEqual([link['href'] for link in links], [primary, coverage])
                    self.assertEqual(links[1]['hreflang'], lang)
                    self.assertEqual(section.count(coverage), 1)
                target_text = (ROOT / target).read_text(encoding='utf-8')
                target_page = Page(target_text)
                self.assertEqual(target_page.find('html')[0]['lang'], lang)
                self.assertEqual([attrs.get('tabindex') for _, attrs in target_page.tags
                                  if attrs.get('id') == 'metric-coverage'], ['-1'])
                metric = target_text.split('id="metric-coverage"', 1)[1].split('</div>', 1)[0]
                mining_suffix = '-pt-br' if locale == 'pt' else suffix
                self.assertEqual(Page(metric).find('a'), [
                    {'href': f'/zion-app-network/mining-sample-planning-guide{mining_suffix}.html#sample-coverage',
                     'hreflang': lang, 'data-sample-coverage-guide': None},
                    {'href': f'/zion-app-network/cases-{locale}.html#restore',
                     'hreflang': lang, 'data-analytics-recovery-case': None},
                    {'href': guides.route(model, locale) + '#education',
                     'hreflang': lang, 'data-analytics-education-coverage': None},
                ])
                self.assertEqual([s.get('tabindex') for s in Page(html).find('section')
                                  if s.get('id') == 'education'], ['-1'])

    def test_tutoring_reference_links_to_local_pilot_case_mix_example(self):
        model = next(guide for guide in self.models if guide['id'] == 'green-education')
        primary = 'https://ziontechgroup.com/tutoring-session-analyzer/'
        labels = set()
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                dest = f'app-to-pilot-paths-2026{suffix}.html'
                href = f'/zion-app-network/{dest}#pilot-case-mix'
                lang = guides.UI[locale]['lang']
                education = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'education')
                card = next(r for r in education['resources'] if r['href'] == primary)
                labels.add(card['relatedLink']['label'])
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="education"', 1)[1].split('</section>', 1)[0]
                    resource = next(part for part in section.split('</article>') if primary in part)
                    links = Page(resource).find('a')
                    self.assertEqual([a['href'] for a in links], [primary, href])
                    self.assertEqual([a['hreflang'] for a in links], ['en', lang])
                    self.assertEqual(section.count(href), 1)
                target = Page((ROOT / dest).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([attrs.get('tabindex') for attrs in target.find('section')
                                  if attrs.get('id') == 'pilot-case-mix'], ['-1'])
        self.assertEqual(len(labels), len(guides.LOCALES))

    def test_green_education_exposes_the_localized_pilot_stop_example(self):
        guide = next(g for g in self.models if g['id'] == 'green-education')
        for locale in ('en', 'pt', 'es', 'fr', 'de'):
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
                href = '/zion-app-network/app-to-pilot-paths-2026' + suffix + '.html#pilot-acceptance-example'
                sections = guide['locales'][locale]['sections']
                self.assertEqual([section['id'] for section in sections], ['energy', 'education', 'pilot-decision'])
                q4 = next(g for g in self.models if g['id'] == 'q4-showcase')
                education_return = guides.route(q4, locale) + '#education'
                self.assertEqual([r['href'] for r in sections[-1]['resources']], [href, education_return])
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

    def test_people_energy_sources_open_the_network_home_in_the_readers_language(self):
        model = next(g for g in self.models if g['id'] == 'people-energy')
        root = guides.ORIGIN + '/zion-app-network/'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                expected = root if locale == 'en' else root + f'home-{locale}.html'
                html = guides.render(model, locale, self.models)
                section = html.split('id="source-history"', 1)[1].split('</section>', 1)[0]
                links = Page(section).find('a')
                self.assertEqual([(a['href'], a['hreflang']) for a in links], [
                    (expected, lang), ('https://github.com/Zion-support/zion-app-network', 'en'),
                ])
                home_card, repo_card, _ = section.split('</article>')
                self.assertNotIn('class="language-note"', home_card)
                self.assertEqual('class="language-note"' in repo_card, locale != 'en')
                legacy = [a for a in Page(html).find('a')
                          if a.get('href') in [item['href'] for item in model['legacyLinks']]]
                self.assertEqual([a.get('hreflang') for a in legacy], ['en', 'en'])
                dest = 'index.html' if locale == 'en' else f'home-{locale}.html'
                self.assertEqual(Page((ROOT / dest).read_text(encoding='utf-8')).find('html')[0]['lang'], lang)

    def test_reliability_sources_return_to_the_network_home_in_the_readers_language(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        root = guides.ORIGIN + '/zion-app-network/'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                html = guides.render(model, locale, self.models)
                section = html.split('id="source-history"', 1)[1].split('</section>', 1)[0]
                expected = root if locale == 'en' else root + f'home-{locale}.html'
                references = Page(section).find('a')
                home_links = [a for a in references if a.get('href') in (root, expected)]
                self.assertEqual(len(home_links), 1)
                self.assertEqual((home_links[0]['href'], home_links[0]['hreflang']), (expected, lang))
                card = next(card for card in section.split('</article>') if f'href="{expected}"' in card)
                self.assertNotIn('class="language-note"', card)
                self.assertEqual(
                    [a['hreflang'] for a in references
                     if a.get('href', '').endswith(('APPS_INDEX.md', 'SPOTLIGHT-2026-09-27-BATCH57.md'))],
                    ['en', 'en'])
                dest = 'index.html' if locale == 'en' else f'home-{locale}.html'
                self.assertEqual(Page((ROOT / dest).read_text(encoding='utf-8')).find('html')[0]['lang'], lang)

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
                if locale != 'en' and model['id'] == 'calculator-planning':
                    # This original calculator intentionally uses query-controlled native language.
                    path = guides.ORIGIN + '/ai-model-cost-calculator/'
                    expected.remove(path)
                    expected.add(path + '?lang=' + ('pt-br' if locale == 'pt' else locale))
                if model['id'] == 'q4-showcase':
                    # The original vendor resource opens its verified localized qualification example.
                    path = guides.ORIGIN + '/vendor-onboarding-copilot/'
                    expected.remove(path)
                    lang = guides.UI[locale]['lang'].lower()
                    suffix = '' if locale == 'en' else f'index-{lang}.html'
                    expected.add(path + suffix + '#onboarding-example')
                if model['id'] == 'reliability-sre':
                    # The same app resource opens the published example in the visitor's language.
                    path = guides.ORIGIN + '/deployment-guardian-ai/'
                    expected.remove(path)
                    lang = guides.UI[locale]['lang'].lower()
                    suffix = '' if locale == 'en' else f'index-{lang}.html'
                    expected.add(path + suffix + '#rollout-example')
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
                    # The sector reference opens its localized collection reader,
                    # which retains the original English showcase as an archive.
                    expected.remove(guides.ORIGIN + '/zion-app-network/app/network-industry-suites-showcase.html')
                    expected.add('/zion-app-network/read/' + locale + '/guide-industry-suites-showcase.html#projects')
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
                    self.assertEqual(scripts, [{'defer': None, 'src': '/zion-app-network/assets/preserve-planning-paths-v2.js'}])
                elif model['id'] == 'asset-return-verification':
                    self.assertEqual(scripts, [{'defer': None, 'src': '/zion-app-network/assets/preserve-return-guide-v2.js'}])
                elif model['id'] == 'catalog-navigation':
                    self.assertEqual(scripts, [
                        {'defer': None, 'src': '/zion-app-network/assets/preserve-catalog-resource-path.js?v=translated-collections'},
                    ])
                    self.assertEqual(sum('data-preserve-catalog-resource-path' in n for n in p.find('nav')), 1)
                    self.assertEqual({a['id'] for a in p.find('section') if a.get('tabindex') == '-1'}, {
                        f'start-here-{locale}', f'resource-path-{locale}', f'field-ticket-{locale}',
                        f'operational-planning-{locale}', f'translated-collections-{locale}',
                    })
                elif model['id'] in {'mining-planning', 'storage-maintenance', 'reliability-sre', 'service-request', 'field-service', 'legal-ops', 'form-builder-planning', 'people-energy', 'calculator-planning', 'real-estate', 'q4-showcase', 'green-education', 'govtech'}:
                    fragment, version = {
                        'green-education': ('education', 'green-education-energy-anchor'),
                        'govtech': ('services', 'govtech-review-sections'),
                        'calculator-planning': ('planning-tools', 'calculator-planning-sections'),
                        'mining-planning': ('sample-coverage', 'mining-sample-coverage'),
                        'storage-maintenance': ('client-review', 'storage-execution-evidence'),
                        'people-energy': ('people-planning', 'people-energy-baseline'),
                        'real-estate': ('property-resources', 'property-resources'),
                        'q4-showcase': ('property', 'q4-showcase-sections'),
                        'reliability-sre': ('controlled-change', 'incident-evidence'),
                        'service-request': ('review-handoff', 'service-request-po-site'),
                        'field-service': ('service-intake', 'field-service-workflow'),
                        'legal-ops': ('documents', 'legal-review-sections'),
                        'form-builder-planning': ('request-to-completion', 'form-builder-starting-point'),
                    }[model['id']]
                    self.assertEqual(scripts, [
                        {'defer': None, 'src': '/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=' + version}
                    ])
                    self.assertEqual([n['data-field-guide-fragment'] for n in p.find('nav')
                                      if 'data-field-guide-fragment' in n], [fragment])
                    self.assertIn(fragment, ids)
                    if model['id'] == 'field-service':
                        self.assertEqual({a['id'] for a in p.find('section') if a.get('tabindex') == '-1'},
                                         {'service-intake', 'service-workflow', 'field-resources'})
                    if model['id'] == 'q4-showcase':
                        sections = {'property', 'education', 'energy', 'space', 'platform', 'governance'}
                        self.assertEqual({a['id'] for a in p.find('section') if a.get('tabindex') == '-1'}, sections)
                    if model['id'] == 'legal-ops':
                        self.assertEqual([a.get('tabindex') for a in p.find('section')
                                          if a.get('id') in {'documents', 'review-status'}], ['-1', '-1'])
                    if model['id'] == 'govtech':
                        self.assertEqual({a['id'] for a in p.find('section') if a.get('tabindex') == '-1'},
                                         {'services', 'operations'})
                    if model['id'] == 'green-education':
                        self.assertEqual({a['id'] for a in p.find('section') if a.get('tabindex') == '-1'},
                                         {'education', 'pilot-decision', 'energy'})
                    if model['id'] == 'calculator-planning':
                        self.assertEqual([a.get('tabindex') for a in p.find('section')
                                          if a.get('id') in {'planning-tools', 'more-planning'}], ['-1', '-1'])
                else:
                    self.assertEqual(scripts, [])
                return_nav = [nav for nav in p.find('nav') if 'data-preserve-return-guide' in nav]
                if model['id'] == 'asset-return-verification':
                    self.assertEqual(len(return_nav), 1)
                    self.assertEqual(return_nav[0].get('class'), 'wrap languages')
                    self.assertTrue({'rental-kit', 'verify-return', 'split-custody'} <= set(ids))
                else:
                    self.assertEqual(return_nav, [])

    def test_split_custody_requires_independent_receipts_before_order_closure(self):
        model = next(g for g in self.models if g["id"] == "asset-return-verification")
        self.assertIn("'#split-custody'", (ROOT / "assets/preserve-return-guide-v2.js").read_text())
        self.assertTrue((ROOT / "assets/preserve-return-guide.js").is_file())
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                sections = model["locales"][locale]["sections"]
                self.assertEqual([s["id"] for s in sections],
                                 ["verify-return", "rental-kit", "split-custody"])
                table = sections[-1]["table"]
                self.assertEqual(len(table["columns"]), 3)
                self.assertEqual(len(table["rows"]), 4)
                self.assertIn("RA-01", table["rows"][0][1])
                self.assertNotIn("RA-01", table["rows"][1][1])
                html = guides.render(model, locale, self.models)
                page = Page(html)
                self.assertEqual([s.get("tabindex") for s in page.find("section")
                                  if s.get("id") == "split-custody"], ["-1"])
                self.assertEqual(sum(a["href"] == "#split-custody" for a in page.find("a")), 1)
                block = html.split('id="split-custody"', 1)[1].split("</section>", 1)[0]
                self.assertIn(guides.comparison_table(table), block)
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                report_path = f"field-service-completion-pack-2026{suffix}.html"
                rma_file = f"index{suffix}.html" if suffix else ""
                language = guides.UI[locale]["lang"]
                self.assertEqual(Page(block).find("a"), [
                    {"href": guides.route(model, locale) + "#verify-return", "hreflang": language},
                    {"href": f"/zion-app-network/field-documentation-readiness{suffix}.html#pedido-titulo", "hreflang": language},
                    {"href": f"/zion-app-network/{report_path}#report", "hreflang": language},
                    {"href": f"/zion-app-network/datacenter-service-request-guide-2026{suffix}.html#review-handoff",
                     "hreflang": language},
                    {"href": f"/zion-app-network/equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-destination-example",
                     "hreflang": language},
                    {"href": f"/zion-ai-rma-tracker/{rma_file}#rma-example", "hreflang": language},
                    {"href": f"/zion-app-network/{report_path}#"+("dois-chamados" if locale == "pt" else "two-tickets"),
                     "hreflang": language},
                    {"href": f"/zion-app-network/app/network-industry-planning{suffix}.html#logistics-shift-handoff",
                     "hreflang": language},
                    {"href": f"/zion-app-network/field-visit-handoff-2026{suffix}.html#rented-equipment-site-change",
                     "hreflang": language},
                    {"href": f"/zion-app-network/app-network-batch73-oct03{('-pt' if locale == 'pt' else suffix)}.html#returns",
                     "hreflang": language},
                ])
                logistics = next(g for g in self.models if g["id"] == "industry-planning")
                handoff = guides.render(logistics, locale, self.models).split('id="logistics-shift-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertTrue(handoff.startswith(' tabindex="-1"'))
                self.assertEqual([a for a in Page(handoff).find("a") if a["href"].endswith("#split-custody")],
                                 [{"href": guides.route(model, locale) + "#split-custody", "hreflang": language}])
                move = next(g for g in self.models if g["id"] == "service-request")
                move_block = guides.render(move, locale, self.models).split('id="review-handoff"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(move_block).find("a") if a["href"].endswith("#split-custody")],
                                 [{"href": guides.route(model, locale) + "#split-custody", "hreflang": language}])
                report = Page((ROOT / report_path).read_text(encoding="utf-8"))
                self.assertEqual(report.find("html")[0]["lang"], language)
                self.assertEqual([s.get("tabindex") for s in report.find("section")
                                  if s.get("id") == "report"], ["-1"])
                tickets = "dois-chamados" if locale == "pt" else "two-tickets"
                self.assertEqual([h.get("tabindex") for h in report.find("h2") if h.get("id") == tickets], ["-1"])
                example = (ROOT / report_path).read_text(encoding="utf-8").split(f'<section aria-labelledby="{tickets}">', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(example).find("a") if "data-independent-return-evidence" in a],
                                 [{"href": guides.route(model, locale) + "#split-custody", "hreflang": language,
                                   "data-independent-return-evidence": None}])
                self.assertFalse(Page(block).find("form") or Page(block).find("input"))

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

    def test_form_rehearsal_links_to_the_local_pilot_privacy_checklist(self):
        guide = next(g for g in self.models if g['id'] == 'form-builder-planning')
        for locale, suffix in (('en', ''), ('pt', '-pt-br'), ('es', '-es'), ('fr', '-fr'), ('de', '-de')):
            with self.subTest(locale=locale):
                filename = f'app-to-pilot-paths-2026{suffix}.html'
                lang = guides.UI[locale]['lang']
                published = (ROOT / guides.local_path(guide, locale)).read_text(encoding='utf-8')
                rehearsal = published.split('id="practice"', 1)[1].split('</section>', 1)[0]
                self.assertIn('tabindex="-1"', rehearsal.split('>', 1)[0])
                self.assertEqual(Page(rehearsal).find('a'),
                                 [{'href': '/zion-app-network/' + filename + '#pilot-privacy-title', 'hreflang': lang}])
                target = Page((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([h for h in target.find('h2') if h.get('id') == 'pilot-privacy-title'],
                                 [{'id': 'pilot-privacy-title', 'tabindex': '-1'}])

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
                self.assertEqual(identifiers, ['R-01', 'R-02', 'R-01', 'R-01'])
                rendered = guides.render(model, locale, self.models)
                published = (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')
                for html in (rendered, published):
                    practice = html.split('id="practice"', 1)[1].split('</section>', 1)[0]
                    steps, example = practice.split('<div class="example">', 1)
                    self.assertEqual(re.findall(r'R-0[12]', steps), identifiers)
                    self.assertIn(proof, example)
                    self.assertIn('R-02', example)
                    self.assertGreaterEqual(example.count('R-01'), 2)

    def test_field_service_report_card_links_to_local_representative_test(self):
        model = next(g for g in self.models if g['id'] == 'field-service')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                target = f'field-service-completion-pack-2026{suffix}.html'
                primary = f'https://ziontechgroup.com/zion-app-network/{target}#report'
                anchor = 'representative-test'
                evidence = f'/zion-app-network/{target}#{anchor}'
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    workflow = html.split('id="service-workflow"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len(Page(workflow).find('article')), 6)
                    card = next(part for part in workflow.split('</article>') if primary in part)
                    self.assertEqual(Page(card).find('a'), [
                        {'href': primary, 'hreflang': lang},
                        {'href': evidence, 'hreflang': lang},
                    ])
                    self.assertEqual(workflow.count(evidence), 1)
                    self.assertEqual(len(Page(workflow).find('table')), 1)
                destination = Page((ROOT / target).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                targets = [a for _, a in destination.tags if a.get('id') == anchor]
                self.assertEqual(len(targets), 1)
                self.assertEqual(targets[0].get('tabindex'), '-1')

    def test_reliability_incident_evidence_links_to_the_local_timestamp_example(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                old_anchor = 'tempos-do-incidente' if locale == 'pt' else 'incident-timing'
                old = f'https://ziontechgroup.com/zion-app-network/field-service-completion-pack-2026{suffix}.html#{old_anchor}'
                target = f'field-documentation-readiness{suffix}.html'
                anchor = 'timestamp-reconciliation-example'
                new = f'/zion-app-network/{target}#{anchor}'
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="incident-evidence"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(len(Page(section).find('article')), 6)
                    links = Page(section).find('a')
                    self.assertEqual([a for a in links if a['href'] == old], [{'href': old, 'hreflang': lang}])
                    card = next(part for part in section.split('</article>') if '#support-deadlines' in part)
                    actions = Page(card).find('a')
                    self.assertEqual(len(actions), 4)
                    self.assertTrue(actions[0]['href'].endswith(f'#operational-planning-{locale}'))
                    self.assertTrue(actions[2]['href'].endswith('#support-deadlines'))
                    self.assertEqual(actions[3], {'href': new, 'hreflang': lang})
                    self.assertEqual(section.count(new), 1)
                destination = Page((ROOT / target).read_text(encoding='utf-8'))
                self.assertEqual(destination.find('html')[0]['lang'], lang)
                targets = [a for _, a in destination.tags if a.get('id') == anchor]
                self.assertEqual(len(targets), 1)
                self.assertEqual(targets[0].get('tabindex'), '-1')

    def test_storage_execution_evidence_links_to_the_local_signed_report_example(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                destination = f'field-service-completion-pack-2026{suffix}.html'
                report = f'/zion-app-network/{destination}'
                change = f'/zion-app-network/app-network-batch57-sept27{suffix}.html#controlled-change'
                no_photo = f'field-documentation-readiness{suffix}.html'
                no_photo_href = f'/zion-app-network/{no_photo}#photo-restriction'
                for html in (guides.render(model, locale, self.models),
                             (ROOT / guides.local_path(model, locale)).read_text(encoding='utf-8')):
                    section = html.split('id="execution-evidence"', 1)[1].split('</section>', 1)[0]
                    page = Page(section)
                    self.assertEqual(len(page.find('article')), 2)
                    self.assertEqual([x.get('tabindex') for x in Page(html).find('section')
                                      if x.get('id') == 'execution-evidence'], ['-1'])
                    self.assertEqual([(a['href'], a['hreflang']) for a in page.find('a')],
                                     [(report + '#report', lang),
                                      (report + '#signed-report-correction', lang),
                                      (no_photo_href, lang), (change, lang)])
                photo_page = Page((ROOT / no_photo).read_text(encoding='utf-8'))
                self.assertEqual(photo_page.find('html')[0]['lang'], lang)
                self.assertEqual([x.get('tabindex') for x in photo_page.find('section')
                                  if x.get('id') == 'photo-restriction'], ['-1'])
                target = Page((ROOT / destination).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                self.assertEqual([a for _, a in target.tags if a.get('id') == 'signed-report-correction'],
                                 [{'id': 'signed-report-correction', 'tabindex': '-1'}])

    def test_storage_service_request_opens_the_local_warranty_cost_example(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        suffixes = {'en': '', 'pt': '-pt-br', 'es': '-es', 'fr': '-fr', 'de': '-de'}
        labels = set()
        for locale, suffix in suffixes.items():
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                route = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                href = f'/zion-app-network/{route}#warranty-repair-cost-example'
                sec = next(s for s in model['locales'][locale]['sections'] if s['id'] == 'maintenance-brief')
                card = sec['resources'][0]
                labels.add(card['relatedLink']['label'])
                request = f'/zion-app-network/datacenter-service-request-guide-2026{suffix}.html#define-request'
                discovery = guides.ORIGIN + ('/discovery/' if locale == 'pt' else f'/{locale}/discovery/') + '#dq'
                self.assertEqual(len(sec['resources']), 2)
                evidence = f'/zion-app-network/field-documentation-readiness{suffix}.html#pedido-titulo'
                discovery_card = sec['resources'][1]
                self.assertEqual(discovery_card['href'], discovery)
                self.assertEqual(discovery_card['relatedLink']['href'], evidence)
                rendered = guides.render(model, locale, self.models)
                block = rendered.split('id="maintenance-brief"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(block).find('a'), [{'href': url, 'hreflang': lang}
                                                         for url in (request, href, discovery, evidence)])
                self.assertIn(guides.esc(discovery_card['description']), block)
                self.assertIn(guides.esc(discovery_card['relatedLink']['label']), block)
                documentation = Page((ROOT / f'field-documentation-readiness{suffix}.html').read_text(encoding='utf-8'))
                self.assertEqual(documentation.find('html')[0]['lang'], lang)
                self.assertEqual([(h.get('id'), h.get('tabindex')) for h in documentation.find('h2')
                                  if h.get('id') == 'pedido-titulo'], [('pedido-titulo', '-1')])
                self.assertIn(guides.comparison_table(sec['table']), block)
                self.assertEqual([a['href'] for a in Page(rendered).find('a')].count(href), 1)
                self.assertIn(guides.esc(card['description']), block)
                self.assertIn(guides.esc(card['relatedLink']['label']), block)

                target = Page((ROOT / route).read_text(encoding='utf-8'))
                self.assertEqual(target.find('html')[0]['lang'], lang)
                panels = [a for a in target.find('section') if a.get('id') == 'warranty-repair-cost-example']
                self.assertEqual([(a.get('tabindex'), a.get('aria-labelledby')) for a in panels],
                                 [('-1', 'warranty-repair-cost-title')])
                self.assertEqual(sum(a.get('id') == 'warranty-repair-cost-title'
                                     for a in target.find('h2')), 1)
        self.assertEqual(len(labels), len(suffixes))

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
                    if model['id'] == 'service-request':
                        # Existing intake, GDC, Azure Arc, IBM HPCS, WorkMail, MaaS360 and APSS readiness cards.
                        expected = ['en', 'en', 'en', 'en', 'en', 'en', 'en']
                    elif model['id'] == 'catalog-navigation':
                        # Existing intake, KMS and EPM readiness cards.
                        expected = ['en', 'en', 'en']
                    else:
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
                cases_href = f'/zion-app-network/cases-{locale}.html#capacity'
                self.assertEqual([a for a in Page(source).find('a') if a['href'] == cases_href],
                                 [{'href': cases_href, 'hreflang': lang}])
                self.assertEqual(len(Page(source).find('article')), 9)
                self.assertEqual(len(Page(source).find('table')), 1)
                case_layout = (ROOT / '_layouts/work_cases.html').read_text(encoding='utf-8')
                self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', case_layout)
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
                delay_suffix = '' if locale == 'en' else '-' + locale
                delay_file = f'app-network-batch67-sept27{delay_suffix}.html'
                delay = delay_file + '#calculator'
                support = f'app-network-ai-customer-support-2026{delay_suffix}.html#support-handoff-worked-example'
                hold_file = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                self.assertEqual(Page(sample).find('a'), [
                    {'href': delay, 'hreflang': lang},
                    {'href': request, 'hreflang': lang},
                    {'class': 'field-support-handoff-example', 'href': support, 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                    {'data-expired-hold-example': None, 'href': hold_file + '#late-po-window-example',
                     'hreflang': lang},
                ])
                delay_page = Page((ROOT / delay_file).read_text(encoding='utf-8'))
                self.assertEqual(delay_page.find('html')[0]['lang'], lang)
                self.assertEqual([a['id'] for a in delay_page.find('section')
                                  if a.get('id') == 'calculator'], ['calculator'])
                hold = Page((ROOT / hold_file).read_text(encoding='utf-8'))
                self.assertEqual(hold.find('html')[0]['lang'], lang)
                self.assertEqual([tag for tag, attrs in hold.tags
                                  if attrs.get('id') == 'late-po-window-example'], ['h3'])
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
                before, new_example = source.split('id="replacement-serial-mismatch"', 1)
                new_panel, after = new_example.split("</section>", 1)
                self.assertEqual([a["href"] for a in Page(before + after).find("a")].count(href), 1)
                self.assertEqual(Page(new_panel).find("a"), [{"href": href, "hreflang": lang}])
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
                return_guide = f'asset-return-verification-guide{suffix}.html'
                self.assertEqual(Page(section).find('a'), [
                    {'href': f'field-service-completion-pack-2026{suffix}.html#report', 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                    {'href': return_guide + '#verify-return', 'hreflang': lang},
                    {'href': return_guide + '#split-custody', 'hreflang': lang},
                ])
                verification = (ROOT / return_guide).read_text(encoding='utf-8')
                self.assertEqual(Page(verification).find('html')[0]['lang'], lang)
                self.assertEqual(sum(s.get('id') == 'verify-return' for s in Page(verification).find('section')), 1)
                self.assertEqual(sum(s.get('id') == 'split-custody' for s in Page(verification).find('section')), 1)
                verification_example = verification.split('id="verify-return"', 1)[1].split('</section>', 1)[0]
                self.assertIn({'href': '/zion-app-network/' + source_name + '#equipment-destination-example',
                               'hreflang': lang}, Page(verification_example).find('a'))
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
                report_file = f'field-service-completion-pack-2026{suffix}.html'
                report_href = report_file + '#report'
                self.assertEqual(links[-3:], [
                    {'href': f'app-network-batch77-oct04{suffix}.html#reliability', 'hreflang': lang},
                    {'href': href, 'hreflang': lang},
                    {'href': report_href, 'hreflang': lang, 'data-certificate-renewal-report': None},
                ])
                self.assertEqual(hub.count('id="certificate-renewal-evidence"'), 1)
                self.assertEqual([a for a in Page(card).find('p') if a.get('id') == 'certificate-renewal-evidence'],
                                 [{'id': 'certificate-renewal-evidence', 'tabindex': '-1'}])
                case = card.split('<p id="certificate-renewal-evidence" tabindex="-1">', 1)[1].split('</p>', 1)[0]
                translations = {
                    "en": ("Fictional certificate renewal:",
                             "The issuer confirms renewal, but installation and the agreed service check remain pending. Record issuance, observed validity after authorized installation and the service-check result separately; keep customer sign-off pending until separately confirmed. If purchase or an on-site visit is required, obtain written customer acceptance of the scope, the matching purchase order and Zion’s separate operational release before proceeding.",
                             "Record the evidence and open items in the completion report"),
                    "pt-BR": ("Renovação fictícia de certificado:",
                             "O emissor confirma a renovação, mas a instalação e a verificação de serviço acordada seguem pendentes. Registre separadamente a emissão, a validade observada após a instalação autorizada e o resultado da verificação; mantenha o aceite final do cliente pendente até sua confirmação separada. Se for necessária compra ou visita presencial, obtenha o aceite escrito do escopo pelo cliente, a ordem de compra correspondente e a liberação operacional separada da Zion antes de prosseguir.",
                             "Registre as evidências e pendências no relatório de conclusão"),
                    "es": ("Renovación ficticia de un certificado:",
                             "El emisor confirma la renovación, pero la instalación y la comprobación del servicio acordada siguen pendientes. Registre por separado la emisión, la validez observada tras la instalación autorizada y el resultado de la comprobación; mantenga pendiente la aceptación final del cliente hasta su confirmación por separado. Si hace falta una compra o visita presencial, obtenga la aceptación escrita del alcance por el cliente, la orden de compra correspondiente y la autorización operativa independiente de Zion antes de proceder.",
                             "Registre las evidencias y los puntos pendientes en el informe de cierre"),
                    "fr": ("Renouvellement fictif d’un certificat :",
                             "L’émetteur confirme le renouvellement, mais l’installation et le contrôle du service convenu restent en attente. Consignez séparément l’émission, la validité constatée après l’installation autorisée et le résultat du contrôle ; laissez la validation finale du client en attente jusqu’à sa confirmation distincte. Si un achat ou une intervention sur site est nécessaire, obtenez l’accord écrit du client sur le périmètre, le bon de commande correspondant et l’autorisation opérationnelle distincte de Zion avant de poursuivre.",
                             "Consigner les preuves et les points en attente dans le compte rendu"),
                    "de": ("Fiktive Zertifikatserneuerung:",
                             "Der Aussteller bestätigt die Erneuerung, doch die Installation und die vereinbarte Serviceprüfung stehen noch aus. Dokumentieren Sie Ausstellung, festgestellte Gültigkeit nach genehmigter Installation und Ergebnis der Serviceprüfung getrennt; lassen Sie die abschließende Kundenabnahme bis zu ihrer gesonderten Bestätigung offen. Sind ein Kauf oder ein Vor-Ort-Einsatz erforderlich, holen Sie zuvor die schriftliche Kundenzusage zum Leistungsumfang, die passende Bestellung und die separate operative Freigabe von Zion ein.",
                             "Nachweise und offene Punkte im Abschlussbericht dokumentieren"),
                }
                title, description, label = translations[lang]
                self.assertEqual(case, f'<strong>{title}</strong> {description} <a href="{report_href}" '
                                       f'hreflang="{lang}" data-certificate-renewal-report>{label}</a>.')
                self.assertEqual(Page(case).find('form') + Page(case).find('input'), [])
                report = Page((ROOT / report_file).read_text(encoding='utf-8'))
                self.assertEqual(report.find('html')[0]['lang'], lang)
                self.assertEqual([s for s in report.find('section') if s.get('id') == 'report'],
                                 [{'id': 'report', 'tabindex': '-1', 'aria-labelledby': 'report-title'}])


    def test_devops_catalog_locale_sections_keep_focus_and_local_home_links(self):
        source = (ROOT / "CATALOG-DEVOPS-REVIEW.md").read_text(encoding="utf-8")
        for code in ("en", "pt", "es", "fr", "de"):
            with self.subTest(locale=code):
                lang = guides.UI[code]["lang"]
                markers = [a for a in Page(source).find("div") if a.get("id") == code]
                self.assertEqual(markers, [
                    {"id": code, "lang": lang, "tabindex": "-1", "markdown": "block"}
                ])
                self.assertEqual([a for a in Page(source).find("a") if a.get("href") == "#" + code],
                                 [{"href": "#" + code, "lang": lang}])
                section = source.split(f'<div id="{code}"', 1)[1].split("</div>", 1)[0]
                self.assertIn(f"](https://ziontechgroup.com/{code}/)", section)
                self.assertNotIn("](https://ziontechgroup.com/)", section)

                prefix = "" if code == "en" else code + "/"
                destinations = [f"https://ziontechgroup.com/{prefix}{slug}/" for slug in (
                    "sql-query-explainer", "technician-scheduler-ai", "zion-agent-observability")]
                labels = {
                    "en": ["Open the SQL explainer","Open the scheduling guide","Open the observability scorecard"],
                    "pt": ["Abrir o explicador de SQL","Abrir o guia de agenda","Abrir o checklist de observabilidade"],
                    "es": ["Abrir el explicador de SQL","Abrir la guía de planificación de visitas","Abrir la lista de observabilidad"],
                    "fr": ["Ouvrir l’explicateur de requêtes SQL","Ouvrir le guide de planification des visites","Ouvrir la grille d’observabilité"],
                    "de": ["SQL-Erklärtool öffnen","Leitfaden zur Terminplanung öffnen","Checkliste für Beobachtbarkeit öffnen"],
                }[code]
                table_links = re.findall(r"\| \[([^\]]+)\]\((https://[^)]+)\) \|", section)
                self.assertEqual(table_links, list(zip(labels, destinations)))
                self.assertEqual(len({label for label, _ in table_links}), 3)


    def test_data_analytics_showcase_navigation_labels_match_locale(self):
        expected = {
            'en': ("Data analytics and BI planning guide", "🤖 Plan data analytics and BI",
                   "❓ Questions and indicators", "📋 Planning alerts and follow-up",
                   "This guide does not connect to data sources, run queries, send alerts, or create tickets.",
                   "Part of the Zion AI App Network"),
            'pt': ("Guia de planejamento de análise de dados e BI", "🤖 Planeje a análise de dados e o BI",
                   "❓ Perguntas e indicadores", "📋 Planejamento de alertas e próximos passos",
                   "Este guia não se conecta a fontes de dados, não executa consultas, não envia alertas e não cria chamados.",
                   "Parte da rede de aplicativos de IA da Zion"),
            'es': ("Guía de planificación de analítica de datos y BI", "🤖 Planifique la analítica de datos y BI",
                   "❓ Preguntas e indicadores", "📋 Planificación de alertas y seguimiento",
                   "Esta guía no se conecta a fuentes de datos, no ejecuta consultas, no envía alertas ni crea incidencias.",
                   "Parte de la red de aplicaciones de IA de Zion"),
            'fr': ("Guide de planification de l’analyse de données et de la BI", "🤖 Planifier l’analyse de données et la BI",
                   "❓ Questions et indicateurs", "📋 Planification des alertes et du suivi",
                   "Ce guide ne se connecte pas à des sources de données, n’exécute aucune requête, n’envoie pas d’alertes et ne crée pas de tickets.",
                   "Fait partie du réseau d’applications d’IA de Zion"),
            'de': ("Leitfaden zur Planung von Datenanalyse und BI", "🤖 Datenanalyse und BI planen",
                   "❓ Fragen und Kennzahlen", "📋 Warnmeldungen und Folgeschritte planen",
                   "Dieser Leitfaden verbindet keine Datenquellen, führt keine Abfragen aus, versendet keine Warnmeldungen und legt keine Tickets an.",
                   "Teil des KI-App-Netzwerks von Zion"),
        }
        app = 'https://ziontechgroup.com/ai-data-analytics/'
        repo = 'https://github.com/Zion-support/zion-ai-data-analytics'
        for locale, (title, heading, first, second, scope, footer) in expected.items():
            with self.subTest(locale=locale):
                suffix = '' if locale == 'en' else '-' + locale
                source = (ROOT / f'app-network-ai-data-analytics-2026{suffix}.html').read_text()
                self.assertEqual(Page(source).find('html')[0]['lang'], guides.UI[locale]['lang'])
                self.assertEqual(source.count(f'<h2>{first}</h2>'), 1)
                self.assertEqual(source.count(f'<h2>{second}</h2>'), 1)
                self.assertIn(f'<title>{title} | Zion Tech Group</title>', source)
                self.assertIn(f'<meta property="og:title" content="{title} | Zion Tech Group" />', source)
                self.assertEqual(source.count(f'<h1>{heading}</h1>'), 1)
                self.assertEqual(source.count(f'<p data-analytics-scope>{scope}</p>'), 1)
                self.assertEqual(source.count('<div class="card"><h3>'), 6)
                self.assertEqual(Page(source).find('form') + Page(source).find('input'), [])
                links = Page(source).find("a")
                self.assertNotIn(app, [a["href"] for a in links])
                self.assertNotIn(repo, [a["href"] for a in links])
                self.assertEqual([a for a in links if "data-analytics-example" in a],
                                 [{"href": "#metric-coverage", "data-analytics-example": None}])
                home = "/zion-app-network/" + ("" if locale == "en" else f"home-{locale}.html")
                self.assertEqual([a for a in links if a.get("class") == "cta alt"],
                                 [{"class": "cta alt", "href": home, "hreflang": guides.UI[locale]["lang"]}])
                self.assertIn(f' · {footer}</footer>', source)


    def test_looker_continuity_addendum_is_localized_and_keeps_discovery(self):
        expected = {
            "en": ("Looker BI continuity check", "must update manually", "/en/discovery/#dq"),
            "pt": ("Verificação de continuidade do BI no Looker", "precisam atualizar manualmente", "/discovery/#dq"),
            "es": ("Verificación de continuidad de BI en Looker", "deben actualizarlo manualmente", "/es/discovery/#dq"),
            "fr": ("Vérification de la continuité BI avec Looker", "mise à jour manuelle", "/fr/discovery/#dq"),
            "de": ("BI-Kontinuitätsprüfung für Looker", "müssen manuell aktualisieren", "/de/discovery/#dq"),
        }
        source_url = "https://docs.cloud.google.com/looker/docs/release-notes"
        for locale, (heading, manual, discovery_url) in expected.items():
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-" + locale
                source = (ROOT / f"app-network-ai-data-analytics-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                section_start = '<section class="card" aria-labelledby="looker-continuity-title">'
                self.assertEqual(source.count(section_start), 1)
                section = source.split(section_start, 1)[1].split("</section>", 1)[0]
                self.assertIn(f'<h2 id="looker-continuity-title">{heading}</h2>', section)
                self.assertIn(manual, section)
                for term in ("26.24", "26.18 ESR", "API/SDK", "LDAP/SSO", "LookML"):
                    self.assertIn(term, section)
                self.assertEqual(Page(section).find("a"), [{"href": source_url, "hreflang": "en"}])
                self.assertEqual(Page(section).find("form") + Page(section).find("input") +
                                 Page(section).find("script"), [])
                self.assertEqual(source.count('data-analytics-scope'), 1)
                self.assertEqual(source.count('<div class="card"><h3>'), 6)
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta green"],
                                 [{"class": "cta green", "href": discovery_url,
                                   "hreflang": guides.UI[locale]["lang"]}])


    def test_spark_image_readiness_is_localized_and_keeps_discovery(self):
        expected = {
            "en": ("Spark cluster image readiness", "en", "/en/discovery/#dq"),
            "pt": ("Prontidão das imagens de cluster Spark", "pt-BR", "/discovery/#dq"),
            "es": ("Preparación de imágenes de clúster Spark", "es", "/es/discovery/#dq"),
            "fr": ("Préparer les images de cluster Spark", "fr", "/fr/discovery/#dq"),
            "de": ("Spark-Cluster-Images vorbereiten", "de", "/de/discovery/#dq"),
        }
        source_url = "https://docs.cloud.google.com/managed-spark/docs/release-notes"
        for locale, (heading, lang, discovery_url) in expected.items():
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-" + locale
                source = (ROOT / f"app-network-ai-data-analytics-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                section_start = '<section class="card" aria-labelledby="spark-image-readiness-title">'
                self.assertEqual(source.count(section_start), 1)
                section = source.split(section_start, 1)[1].split("</section>", 1)[0]
                self.assertEqual(source.count('id="spark-image-readiness-title"'), 1)
                self.assertIn(f'<h2 id="spark-image-readiness-title">{heading}</h2>', section)
                for term in ("Dataproc", "Compute Engine", "Serverless", "3.0.9", "4.0.4", "2.3.43",
                             "2.3.39", "Docker-on-YARN", "host/none", "ZooKeeper AdminServer",
                             "127.0.0.1", "snapshot/restore", "google-cloud-spark-connect 2.4.2",
                             "Conda/Pixi nodejs 22.x", "CVE-2026-143945", "Node.js 26", "npm 11"):
                    self.assertIn(term, section)
                self.assertEqual(Page(section).find("a"), [{"href": source_url, "hreflang": "en"}])
                self.assertFalse(any(Page(section).find(tag) for tag in
                                     ("form", "input", "button", "script", "iframe")))
                self.assertEqual(source.count('id="looker-continuity-title"'), 1)
                self.assertEqual(source.count('<div class="card"><h3>'), 6)
                self.assertEqual([a for a in page.find("a") if a.get("class") == "cta green"],
                                 [{"class": "cta green", "href": discovery_url, "hreflang": lang}])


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


    def test_practice_collection_links_use_existing_localized_destinations(self):
        layout = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        read_branch = 'href="{{ base }}read/{{ locale }}/{{ key }}.html"'
        guide_branch = 'href="{{ base }}{{ row.guide }}{{ calculator_suffix }}.html"'
        localized_link = ' hreflang="{{ common.lang }}" data-practice-collection>{{ calculator_fields.ui.read | escape }}</a>'
        self.assertIn('{% elsif site.data.reading_notes[key] %}\n<a ' + read_branch + localized_link, layout)
        self.assertIn('{% elsif row.guide %}\n<a ' + guide_branch + localized_link, layout)
        self.assertIn('href="{{ base }}collections-{{ locale }}.html#{{ key }}"', layout)
        self.assertIn('{{ calculator_suffix }}.html#calculator', layout)
        rows = json.loads((ROOT / "_data/collection_index.json").read_text(encoding="utf-8"))
        notes = json.loads((ROOT / "_data/reading_notes.json").read_text(encoding="utf-8"))
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        keys = [key for bucket in topics.values() for key in bucket["items"]]
        self.assertCountEqual(keys, [row["id"] for row in rows])
        self.assertEqual(len(keys), 60)
        for row in rows:
            key = row["id"]
            for locale in ("en", "pt", "es", "fr", "de"):
                with self.subTest(key=key, locale=locale):
                    suffix = "" if locale == "en" else "-" + locale
                    if row.get("calculator"):
                        continue
                    if key in notes:
                        dest = ROOT / f"read/{locale}/{key}.html"
                        text = dest.read_text(encoding="utf-8")
                        self.assertTrue(notes[key][locale])
                        self.assertIn(f"locale: {locale}\n", text)
                        self.assertIn(f"entry_key: {key}\n", text)
                    else:
                        dest = ROOT / f'{row["guide"]}{suffix}.html'
                        text = dest.read_text(encoding="utf-8")
                        self.assertEqual(Page(text).find("html")[0]["lang"], guides.UI[locale]["lang"])


    def test_supplier_delivery_reader_links_to_local_delay_without_replacing_calculator(self):
        key = "batch67-sept27"
        notes = json.loads((ROOT / "_data/reading_notes.json").read_text(encoding="utf-8"))[key]
        rows = json.loads((ROOT / "_data/collection_index.json").read_text(encoding="utf-8"))
        row = next(item for item in rows if item["id"] == key)
        self.assertEqual(row["calculator"], "delay")
        self.assertEqual(len(row["projects"]), 8)
        self.assertEqual(row["next"], "batch73-oct03")
        self.assertEqual(next(item["id"] for item in rows if item["next"] == key), "sept25-revops")
        layout = (ROOT / "_layouts/collection_reader.html").read_text(encoding="utf-8")
        marker = "{% if row.id == 'batch67-sept27' %}"
        self.assertEqual(layout.count(marker), 1)
        block = layout.split(marker, 1)[1].split("{% endcapture %}", 1)[1].split("{% endif %}", 1)[0]
        self.assertIn('app-network-batch67-sept27{{ delay_suffix }}.html#v0" hreflang="{{ ui.lang }}"', block)
        self.assertIn("{{ labels.ui.button | escape }} · {{ labels.delay.label | escape }}", block)
        self.assertIn('practice/{{ problem.topic }}-{{ code }}.html#{{ row.id }}', layout)
        practice = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        marker = "{% if key == 'batch67-sept27' and site.data.reading_notes[key] %}"
        self.assertEqual(practice.count(marker), 1)
        read_back = 'read/{{ locale }}/{{ key }}.html#example" hreflang="{{ common.lang }}" data-practice-collection'
        self.assertIn(read_back, practice.split(marker, 1)[1].split("{% endif %}", 1)[0])
        old_calculator = practice.index('{{ calculator_suffix }}.html#calculator" hreflang="{{ common.lang }}"')
        self.assertLess(old_calculator, practice.index(marker))
        self.assertLess(practice.index(read_back), practice.index('{{ ui.back | escape }}', practice.index(marker)))
        self.assertIn('<section class="exercise" id="example" tabindex="-1"', layout)
        self.assertEqual(set(notes), set(guides.LOCALES))
        self.assertEqual(len(set(notes.values())), 5)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = (ROOT / f"read/{locale}/{key}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: collection_reader\nlocale: {locale}\nentry_key: {key}\n", source)
                suffix = "" if locale == "en" else "-" + locale
                calc = Page((ROOT / f"app-network-{key}{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(calc.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([tag for tag, attrs in calc.tags if attrs.get("id") == "v0"], ["input"])


    def test_collection_reader_contents_links_have_unique_focusable_targets(self):
        layout = (ROOT / "_layouts/collection_reader.html").read_text(encoding="utf-8")
        self.assertIn('class="guide-contents" aria-label="{{ ui.contents | escape }}"', layout)
        page = Page(layout)
        contents = layout.split('class="guide-contents"', 1)[1].split("</nav>", 1)[0]
        self.assertEqual([a["href"] for a in Page(contents).find("a")], ["#example", "#projects"])
        for name, label in (("example", "example"), ("projects", "resources")):
            with self.subTest(name=name):
                self.assertIn(f'>{{{{ ui.{label} | escape }}}}</a>', contents)
                targets = [attrs for _, attrs in page.tags if attrs.get("id") == name]
                self.assertEqual(len(targets), 1)
                self.assertEqual(targets[0]["tabindex"], "-1")
                self.assertEqual(targets[0]["aria-labelledby"], f"{name}-title")
                self.assertEqual(sum(a.get("id") == f"{name}-title" for a in page.find("h2")), 1)
        for locale in ("en", "pt", "es", "fr", "de"):
            self.assertTrue(all(guides.UI[locale][key] for key in ("contents", "example", "resources")))


    def test_evidence_criterion_links_directly_to_the_local_representative_test(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                checklist = (ROOT / f"app-network-operations-evidence-checklist-2026{suffix}.html").read_text(encoding="utf-8")
                name = f"field-service-completion-pack-2026{suffix}.html"
                rule = checklist.split('id="before-closure"', 1)[1].split("<ul><li>", 1)[1].split("</li>", 1)[0]
                self.assertEqual(Page(rule).find("a"), [{"href": name + "#representative-test", "hreflang": lang}])
                opened = Page((ROOT / name).read_text(encoding="utf-8"))
                self.assertEqual(opened.find("html")[0]["lang"], lang)
                self.assertEqual(sum(a.get("id") == "representative-test" and a.get("tabindex") == "-1"
                                     for a in opened.find("section")), 1)


    def test_completion_pack_distinguishes_idle_check_from_load_acceptance(self):
        locales = {
            "en": ("", "not run", "acceptance pending"),
            "pt": ("-pt-br", "não executado", "aceite pendente"),
            "es": ("-es", "no realizada", "aceptación pendiente"),
            "fr": ("-fr", "non effectué", "validation en attente"),
            "de": ("-de", "nicht durchgeführt", "Abnahme bleibt offen"),
        }
        for locale, (suffix, missing, pending) in locales.items():
            with self.subTest(locale=locale):
                text = (ROOT / f"field-service-completion-pack-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(text)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a for a in page.find("section") if a.get("id") == "representative-test"],
                                 [{"class": "card", "id": "representative-test", "tabindex": "-1", "aria-labelledby": "representative-test-title"}])
                self.assertEqual([n['data-field-guide-fragment'] for n in page.find('nav')
                                  if 'data-field-guide-fragment' in n], ['representative-test'])
                self.assertIn({'defer': None,
                               'src': '/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=completion-departure'},
                              page.find("script"))
                example = text.split('id="representative-test"', 1)[1].split("</section>", 1)[0]
                self.assertEqual(sum(a.get("id") == "representative-test-title" for a in Page(example).find("h2")), 1)
                self.assertEqual(len(Page(example).find("li")), 2)
                self.assertIn(missing, example)
                self.assertIn(pending, example)
                checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                self.assertEqual(Page(example).find("a"), [
                    {"href": checklist + "#before-closure", "hreflang": guides.UI[locale]["lang"]},
                    {"class": "storage-client-review",
                     "href": f"storage-maintenance-briefing-2026{suffix}.html#client-review",
                     "hreflang": guides.UI[locale]["lang"]},
                    {"class": "representative-test-report-case",
                     "href": f"/zion-app-network/cases-{locale}.html#reports",
                     "hreflang": guides.UI[locale]["lang"]},
                    {"class": "representative-test-s7-summary",
                     "href": f"/zion-app-network/brief/{locale}/ai-document-summarizer.html#task-example",
                     "hreflang": guides.UI[locale]["lang"]},
                    {"class": "representative-test-vision-example",
                     "href": f"/zion-app-network/brief/{locale}/quality-vision-inspector.html#task-example",
                     "hreflang": guides.UI[locale]["lang"]},
                ])
                target = Page((ROOT / checklist).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(sum(a.get("id") == "before-closure" for a in target.find("h2")), 1)
                self.assertEqual(sum(a.get("id") == "report" for a in page.find("section")), 1)


    def test_network_home_simulator_shortcuts_open_the_local_controls(self):
        module = importlib.util.spec_from_file_location("field_calculators", ROOT / "scripts/render_field_calculators.py")
        renderer = importlib.util.module_from_spec(module)
        module.loader.exec_module(renderer)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                home = 'index.html' if locale == 'en' else f'home-{locale}.html'
                source = (ROOT / home).read_text(encoding='utf-8')
                self.assertEqual([a for a in Page(source).find('article') if a.get('id') == 'field-calculators'],
                                 [{'class': 'visit-case', 'id': 'field-calculators', 'tabindex': '-1',
                                   'aria-labelledby': 'calculators-title'}])
                panel = source.split('id="field-calculators"', 1)[1].split('</article>', 1)[0]
                expected = [renderer.path(model, locale) + '#calculator' for model in ('delay', 'team', 'stock', 'line')]
                self.assertEqual([a['href'] for a in Page(panel).find('a')], expected)
                for href in expected:
                    dest = href.split('#', 1)[0].removeprefix(renderer.BASE)
                    dest_source = (ROOT / dest).read_text(encoding='utf-8')
                    page = Page(dest_source)
                    self.assertEqual(page.find('html')[0]['lang'], guides.UI[locale]['lang'])
                    self.assertEqual([s.get('tabindex') for s in page.find('section') if s.get('id') == 'calculator'], ['-1'])
                    back = renderer.BASE + ('' if locale == 'en' else home) + '#field-calculators'
                    self.assertEqual([a['href'] for a in page.find('a') if a['href'] == back], [back])
                    calculator = dest_source.split('id="calculator"', 1)[1].split('</section>', 1)[0]
                    self.assertTrue(Page(calculator).find('input'))
                    self.assertTrue(Page(calculator).find('output'))

    def test_delivery_delay_simulator_opens_the_local_site_handoff_example(self):
        module = importlib.util.spec_from_file_location("field_calculators", ROOT / "scripts/render_field_calculators.py")
        renderer = importlib.util.module_from_spec(module)
        module.loader.exec_module(renderer)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]['lang']
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                dest = f"field-visit-handoff-2026{suffix}.html"
                target = Page((ROOT / dest).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual(len([h for h in target.find("h2") if h.get("id") == "sample-handoff"]), 1)
                for model in ("delay", "team", "stock", "line"):
                    filename = renderer.path(model, locale).removeprefix(renderer.BASE)
                    page = (ROOT / filename).read_text(encoding="utf-8")
                    nav = page.split('<nav class="related">', 1)[1].split('</nav>', 1)[0]
                    links = Page(nav).find('a')
                    handoff = [a for a in links if a.get('href', '').endswith('#sample-handoff')]
                    if model == "delay":
                        expected = {"href": renderer.BASE + dest + "#sample-handoff", "hreflang": lang}
                        self.assertEqual(handoff, [expected])
                        self.assertEqual(links[0], expected)
                        self.assertEqual(len(links), 5)
                        self.assertGreater(page.index(nav), page.index('id="calculator"'))
                    else:
                        self.assertEqual(handoff, [])
                        self.assertEqual(len(links), 4)


    def test_stock_calculator_links_to_the_local_usable_spare_evidence(self):
        module = importlib.util.spec_from_file_location("field_calculators", ROOT / "scripts/render_field_calculators.py")
        renderer = importlib.util.module_from_spec(module)
        module.loader.exec_module(renderer)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                target = f"storage-maintenance-briefing-2026{suffix}.html"
                anchor = {"href": renderer.BASE + target + "#spare-readiness", "hreflang": lang}
                equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                request = {"href": renderer.BASE + equipment + "#equipment-purchase-lot",
                           "hreflang": lang, "data-stock-request-example": None}
                for model in ("delay", "team", "stock", "line"):
                    path = renderer.path(model, locale).removeprefix(renderer.BASE)
                    page = (ROOT / path).read_text(encoding="utf-8")
                    links = [a for a in Page(page).find("a") if a.get("href", "").endswith("#spare-readiness")]
                    self.assertEqual(links, [anchor] if model == "stock" else [])
                    request_links = [a for a in Page(page).find("a") if "data-stock-request-example" in a]
                    self.assertEqual(request_links, [request] if model == "stock" else [])
                    if model == "stock":
                        self.assertEqual(page.count(request["href"]), 1)
                        self.assertLess(page.index(anchor["href"]), page.index(request["href"]))
                        request_page = Page((ROOT / equipment).read_text(encoding="utf-8"))
                        self.assertEqual(request_page.find("html")[0]["lang"], lang)
                        self.assertEqual([s.get("tabindex") for s in request_page.find("section")
                                          if s.get("id") == "equipment-purchase-lot"], ["-1"])
                        self.assertGreater(page.index(anchor["href"]), page.index('id="calculator"'))
                        target_text = (ROOT / target).read_text(encoding="utf-8")
                        landing = Page(target_text)
                        self.assertEqual(landing.find("html")[0]["lang"], lang)
                        self.assertEqual([s["tabindex"] for s in landing.find("section")
                                          if s.get("id") == "spare-readiness"], ["-1"])
                        spare = target_text.split('id="spare-readiness"', 1)[1].split('</section>', 1)[0]
                        links = Page(spare).find("a")
                        self.assertEqual(len(links), 4)
                        self.assertEqual(links[0], {
                            "href": f"{renderer.BASE}datacenter-service-request-guide-2026{suffix}.html#define-request",
                            "hreflang": lang, "data-guide-section-return": None,
                        })
                        self.assertEqual(links[1], {
                            "href": renderer.path("stock", locale) + "#calculator",
                            "hreflang": lang, "data-guide-section-follow-up": None,
                        })
                        quote_file = f"field-quote-readiness-2026{suffix}.html"
                        part_anchor = "quote-part-identification-example"
                        self.assertEqual(links[2], {
                            "href": renderer.BASE + quote_file + "#" + part_anchor, "hreflang": lang,
                        })
                        self.assertEqual(links[3], {
                            "href": request["href"], "hreflang": lang,
                        })
                        self.assertEqual(target_text.count(request["href"]), 1)
                        quote_text = (ROOT / quote_file).read_text(encoding="utf-8")
                        quote = Page(quote_text)
                        self.assertEqual(quote.find("html")[0]["lang"], lang)
                        self.assertEqual([s.get("tabindex") for s in quote.find("section")
                                          if s.get("id") == part_anchor], ["-1"])
                        example = quote_text.split(f'id="{part_anchor}"', 1)[1].split("</section>", 1)[0]
                        self.assertEqual(Page(example).find("a"), [{
                            "data-part-identification-next": None,
                            "href": target + "#spare-readiness", "hreflang": lang,
                        }, {
                            "data-part-identification-power": None,
                            "href": renderer.BASE + f"power-service-readiness{suffix}.html#nameplate-evidence",
                            "hreflang": lang,
                        }])
                    if model in ("stock", "delay", "team", "line"):
                        self.assertEqual(page, renderer.render(model, locale))
                        self.assertIn('id="calculator" tabindex="-1"', page)
                    else:
                        self.assertNotIn('id="calculator" tabindex="-1"', page)


    def test_rental_return_simulator_distinguishes_counting_from_reuse(self):
        module = importlib.util.spec_from_file_location("field_calculators", ROOT / "scripts/render_field_calculators.py")
        renderer = importlib.util.module_from_spec(module)
        module.loader.exec_module(renderer)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                source = renderer.path("stock", locale).removeprefix(renderer.BASE)
                page = (ROOT / source).read_text(encoding="utf-8")
                section = renderer.return_check(locale)
                self.assertEqual(page.count(section), 1)
                parsed = Page(section)
                self.assertEqual(parsed.find("section"), [{"class": "workbench", "id": "returns", "tabindex": "-1",
                                                          "aria-labelledby": "returns-title"}])
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                dest = f"asset-return-verification-guide{suffix}.html"
                lang = guides.UI[locale]["lang"]
                expected = [{"href": f"/zion-app-network/{dest}#{anchor}", "hreflang": lang}
                            for anchor in ("rental-kit", "verify-return", "split-custody")]
                self.assertEqual(parsed.find("a"), expected)
                self.assertIn(renderer.escape(renderer.RETURNS[locale]["reuseNote"]), section)
                example = section.split('<p id="return-serial-example">', 1)[1].split("</p>", 1)[0]
                self.assertEqual(Page(example).find("a"), expected[1:2])
                receipt = section.split('<p id="return-receipt-evidence">', 1)[1].split("</p>", 1)[0]
                self.assertIn(renderer.escape(renderer.RETURNS[locale]["receiptNote"]), receipt)
                self.assertEqual(Page(receipt).find("a"), expected[2:])
                self.assertEqual([a["id"] for a in parsed.find("p") if a.get("id") == "return-receipt-evidence"],
                                 ["return-receipt-evidence"])
                return_path = f"/zion-app-network/{source}#returns"
                custody = (ROOT / dest).read_text(encoding="utf-8").split('id="split-custody"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(custody).find("a") if a["href"] == return_path],
                                 [{"href": return_path, "hreflang": lang}])
                self.assertEqual(Page(custody).find("a")[-1], {"href": return_path, "hreflang": lang})

                self.assertEqual([a["value"] for a in parsed.find("input")], ["10", "8", "2"])
                target = Page((ROOT / dest).read_text(encoding="utf-8"))
                self.assertEqual(target.find("html")[0]["lang"], lang)
                self.assertEqual(sum(a.get("id") == "rental-kit" for a in target.find("section")), 1)
                self.assertEqual([a.get("tabindex") for a in target.find("section")
                                  if a.get("id") == "verify-return"], ["-1"])


    def test_line_availability_simulator_opens_local_incident_evidence(self):
        spec = importlib.util.spec_from_file_location("field_calculators", ROOT / "scripts/render_field_calculators.py")
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                path = renderer.path("line", locale).removeprefix(renderer.BASE)
                page = (ROOT / path).read_text(encoding="utf-8")
                example_marker = '<div class="sample" id="line-worked-example" tabindex="-1" role="group"'
                self.assertEqual(page.count(example_marker), 1)
                sample = page.split(example_marker, 1)[1].split("</div>", 1)[0]
                expected = renderer.line_evidence(locale)
                self.assertIn(expected, renderer.render("line", locale))
                self.assertNotIn(expected, renderer.render("delay", locale))
                self.assertEqual(sample.count(expected), 1)
                self.assertIn("50", expected)
                self.assertIn("SLA", expected)
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                target = f"app-network-batch57-sept27{suffix}.html"
                return_href = f"{renderer.BASE}cases-{locale}.html#line"
                self.assertEqual(Page(sample).find("a"), [
                    {"href": renderer.BASE + target + "#incident-evidence", "hreflang": lang},
                    {"href": return_href, "hreflang": lang},
                ])
                case_return = renderer.line_case_return(locale)
                self.assertEqual(sample.count(case_return), 1)
                self.assertNotIn(case_return, renderer.render("team", locale))
                self.assertTrue((ROOT / f"cases-{locale}.html").is_file())
                evidence = Page((ROOT / target).read_text(encoding="utf-8"))
                self.assertEqual(evidence.find("html")[0]["lang"], lang)
                self.assertEqual(sum(a.get("id") == "incident-evidence" for a in evidence.find("section")), 1)
                self.assertEqual([a["value"] for a in Page(page).find("input") if a.get("id") in ("v0", "v1")],
                                 ["500", "450"])


    def test_production_stop_case_opens_read_only_local_availability_example(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        block = layout.split("{% elsif pair[0] == 'line' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", block)
        self.assertIn("{{ story.lineAvailabilityLabel[c] | escape }}", block)
        self.assertIn('app-network-batch59-sept27{{ availability_suffix }}.html#line-worked-example" hreflang="{{ ui.lang }}"', block)
        data = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["line"]
        self.assertEqual(len(data["steps"]), 3)
        self.assertEqual(len(set(data["lineAvailabilityLabel"].values())), len(guides.LOCALES))
        self.assertEqual(set(data["lineAvailabilityLabel"]), set(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertEqual(re.findall(r"\b\d+\b", data["result"][locale]), ["60", "20", "20"])
                suffix = "" if locale == "en" else "-" + locale
                html = (ROOT / f"app-network-batch59-sept27{suffix}.html").read_text(encoding="utf-8")
                targets = [a for a in Page(html).find("div") if a.get("id") == "line-worked-example"]
                self.assertEqual(targets, [{"class": "sample", "id": "line-worked-example",
                                            "tabindex": "-1", "role": "group",
                                            "aria-label": guides.UI[locale]["example"]}])
                section = html.split('id="line-worked-example"', 1)[1].split("</div>", 1)[0]
                self.assertFalse(Page(section).find("input"))
                self.assertFalse(Page(section).find("form"))

    def test_pilot_worked_cost_example_keeps_quality_threshold_independent(self):
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                page = (ROOT / f"app-to-pilot-paths-2026{suffix}.html").read_text(encoding="utf-8")
                sample = page.split('id="pilot-acceptance-example"', 1)[1].split("</section>", 1)[0]
                part = re.search(r'<div id="pilot-unit-cost-example"[^>]*>.*?</div>', sample)
                self.assertIsNotNone(part)
                block = part[0]
                self.assertEqual(Page(block).find("div"), [{"id": "pilot-unit-cost-example", "tabindex": "-1",
                                                            "role": "group", "aria-labelledby": "pilot-unit-cost-title"}])
                self.assertEqual(Page(block).find("h3"), [{"id": "pilot-unit-cost-title"}])
                for number in ("20", "18", "17", "16"):
                    self.assertRegex(block, rf"\b{number}\b")
                decimal = "." if locale == "en" else ","
                self.assertIn(f"{18 / 18:.2f}".replace(".", decimal), block)
                self.assertIn(f"{17 / 16:.2f}".replace(".", decimal), block)
                distinct_suffix = "-pt" if locale == "pt" else suffix
                diagnostic_name = f"app-network-operations-diagnostic-2026{distinct_suffix}.html"
                diagnostic_route = diagnostic_name + "#diagnostic-rework-example"
                lang = guides.UI[locale]["lang"]
                self.assertEqual([a for a in Page(block).find("a") if "data-pilot-rework-example" in a],
                                 [{"href": diagnostic_route, "hreflang": lang, "data-pilot-rework-example": None}])
                self.assertIn({"href": f"app-network-batch40-sept25{suffix}.html#more-planning", "hreflang": lang},
                              Page(block).find("a"))
                diagnostic = Page((ROOT / diagnostic_name).read_text(encoding="utf-8"))
                self.assertEqual(diagnostic.find("html")[0]["lang"], lang)
                self.assertEqual([s.get("tabindex") for s in diagnostic.find("section")
                                  if s.get("id") == "diagnostic-rework-example"], ["-1"])
                back = f"/zion-app-network/app-to-pilot-paths-2026{suffix}.html#pilot-unit-cost-example"
                self.assertIn({"href": back, "hreflang": lang, "data-diagnostic-rework-pilot": None},
                              diagnostic.find("a"))


    def test_more_planning_opens_exact_local_cost_per_result_example(self):
        planner = next(g for g in self.models if g["id"] == "calculator-planning")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                lang = guides.UI[locale]["lang"]
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                filename = f"app-to-pilot-paths-2026{suffix}.html"
                route = f"{guides.ORIGIN}/zion-app-network/{filename}#pilot-unit-cost-example"
                source = guides.render(planner, locale, self.models)
                checked_in = (ROOT / guides.local_path(planner, locale)).read_text(encoding="utf-8")
                self.assertEqual(checked_in, source)
                more = source.split('id="more-planning"', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a for a in Page(more).find("a") if a["href"].endswith("#pilot-unit-cost-example")],
                                 [{"href": route, "hreflang": lang}])
                example = Page((ROOT / filename).read_text(encoding="utf-8"))
                self.assertEqual(example.find("html")[0]["lang"], lang)
                self.assertEqual([a.get("tabindex") for a in example.find("div") if a.get("id") == "pilot-unit-cost-example"], ["-1"])


    def test_project_finder_links_to_the_same_language_translated_collections(self):
        layout = (ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8")
        link = '<a class="case-index" href="{{ base }}catalog-navigation{{ guide_suffix }}.html#{{ guide_section_id }}" hreflang="{{ ui.lang }}">{{ guide_section.title | escape }} →</a>'
        self.assertEqual(layout.count(link), 1)
        self.assertIn("site.data.guide-catalog-navigation.locales[code].sections | where: 'id', guide_section_id", layout)
        self.assertIn('href="{{ base }}cases-{{ code }}.html"', layout)
        directory = next(g for g in self.models if g["id"] == "catalog-navigation")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                tag = guides.UI[locale]["lang"]
                section = f"translated-collections-{locale}"
                model = next(s for s in directory["locales"][locale]["sections"] if s["id"] == section)
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                destination = (ROOT / f"catalog-navigation{suffix}.html").read_text(encoding="utf-8")
                self.assertEqual(Page(destination).find("html")[0]["lang"], tag)
                self.assertEqual(sum(a.get("id") == section for a in Page(destination).find("section")), 1)
                self.assertIn(f'<h2 id="{section}-title">{guides.esc(model["title"])}</h2>', destination)


    def test_inventory_quality_case_shows_example_and_local_serial_verification(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        block = layout.split("{% elsif pair[0] == 'quality' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", block)
        self.assertIn('asset-return-verification-guide{{ return_suffix }}.html#verify-return" hreflang="{{ ui.lang }}"', block)
        self.assertIn("{{ story.verifyReturnLabel[c] | escape }}", block)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        quality = cases["quality"]
        self.assertEqual(len(quality["steps"]), 3)
        self.assertEqual(set(quality["verifyReturnLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(quality["verifyReturnLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertIn("007", quality["result"][locale])
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                page = Page((ROOT / f"asset-return-verification-guide{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(sum(a.get("id") == "verify-return" for a in page.find("section")), 1)


    def test_team_training_case_opens_the_local_serial_number_report_field(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        block = layout.split("{% elsif pair[0] == 'training' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", block)
        self.assertIn("{{ story.serialReportLabel[c] | escape }}", block)
        self.assertIn('field-service-completion-pack-2026{{ report_suffix }}.html#report" hreflang="{{ ui.lang }}"', block)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        training = cases["training"]
        self.assertEqual(len(training["steps"]), 3)
        self.assertEqual(set(training["serialReportLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(training["serialReportLabel"].values())), len(guides.LOCALES))
        self.assertIn("Quatro de cinco", training["result"]["pt"])
        fields = {"en":["","Equipment model and serial number (if permitted):","Permitted site identifier:"],"pt":["-pt-br","Modelo e número de série do equipamento (se permitido):","Identificador permitido do local:"],"es":["-es","Modelo y número de serie del equipo (si está permitido):","Identificador permitido del sitio:"],"fr":["-fr","Modèle et numéro de série de l’équipement (si autorisé) :","Identifiant autorisé du site :"],"de":["-de","Gerätemodell und Seriennummer (falls zulässig):","Zulässige Standortkennung:"]}
        for locale, (suffix, label, previous) in fields.items():
            with self.subTest(locale=locale):
                html = (ROOT / f"field-service-completion-pack-2026{suffix}.html").read_text(encoding="utf-8")
                page = Page(html)
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([s.get("tabindex") for s in page.find("section")
                                  if s.get("id") == "report"], ["-1"])
                sample = html.split('<pre aria-labelledby="report-title">', 1)[1].split("</pre>", 1)[0]
                self.assertEqual(sample.splitlines().count(label), 1)
                self.assertIn(previous + "\n" + label + "\n", sample)
                section = html.split('id="report"', 1)[1].split("</section>", 1)[0]
                before, after = section.split("</pre>", 1)
                href = f"cases-{locale}.html#training"
                self.assertNotIn(href, before)
                self.assertEqual(Page(after).find("a")[0], {
                    "href": href, "hreflang": guides.UI[locale]["lang"],
                })
                self.assertEqual(sum(a.get("href") == href for a in page.find("a")), 1)
                self.assertTrue((ROOT / f"cases-{locale}.html").is_file())

    def test_urgent_visit_without_address_opens_local_approval_guide(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        block = layout.split("{% elsif pair[0] == 'dispatch' %}", 1)[1].split("\n{% elsif", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", block)
        self.assertIn("{{ story.visitApprovalLabel[c] | escape }}", block)
        self.assertIn('datacenter-service-request-guide-2026{{ request_suffix }}.html#review-handoff" hreflang="{{ ui.lang }}"', block)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        dispatch = cases["dispatch"]
        self.assertEqual(len(dispatch["steps"]), 3)
        self.assertEqual(set(dispatch["visitApprovalLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(dispatch["visitApprovalLabel"].values())), len(guides.LOCALES))
        self.assertIn("sem endereço", dispatch["result"]["pt"])
        self.assertIn("aprovação por escrito", dispatch["result"]["pt"])
        target = next(g for g in self.models if g["id"] == "service-request")
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertTrue(dispatch["result"][locale].strip())
                guide = Page((ROOT / guides.local_path(target, locale)).read_text(encoding="utf-8"))
                self.assertEqual(guide.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([s.get("tabindex") for s in guide.find("section")
                                  if s.get("id") == "review-handoff"], ["-1"])

    def test_recovery_drill_distinguishes_restart_from_complete_restoration(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertIn("{% elsif pair[0] == 'restore' %}", layout)
        self.assertIn('app-network-batch77-oct04{{ recovery_suffix }}.html#reliability" hreflang="{{ ui.lang }}"', layout)
        self.assertIn("{{ story.recoveryEvidenceLabel[c] | escape }}", layout)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        restore = cases["restore"]
        self.assertEqual(len(restore["steps"]), 3)
        self.assertEqual(set(restore["recoveryEvidenceLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(restore["recoveryEvidenceLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for number in ("20", "8", "500"):
                    self.assertRegex(restore["result"][locale], rf"\b{number}\b")
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                guide = Page((ROOT / f"app-network-batch77-oct04{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(guide.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([s.get("tabindex") for s in guide.find("section")
                                  if s.get("id") == "reliability"], ["-1"])
                source = (ROOT / f"app-network-batch77-oct04{suffix}.html").read_text(encoding="utf-8")
                section = source.split('id="reliability"', 1)[1].split("</section>", 1)[0]
                href = f"/zion-app-network/cases-{locale}.html#restore"
                self.assertEqual([a for a in Page(section).find("a") if a["href"] == href],
                                 [{"href": href, "hreflang": guides.UI[locale]["lang"]}])
                self.assertEqual(sum(a["href"] == href for a in guide.find("a")), 1)
                links = Page(section).find("a")
                index = [link["href"] for link in links].index(href)
                detail = f"brief/{locale}/ai-backup-recovery.html"
                self.assertEqual(links[index + 1], {
                    "href": "/zion-app-network/" + detail + "#task-example",
                    "hreflang": guides.UI[locale]["lang"],
                    "data-recovery-data-gap": None,
                })
                self.assertEqual(sum("data-recovery-data-gap" in a for a in links), 1)
                self.assertIn("project: ai-backup-recovery", (ROOT / detail).read_text(encoding="utf-8"))
                self.assertTrue((ROOT / f"cases-{locale}.html").is_file())
                self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)
                analytics_suffix = "" if locale == "en" else "-" + locale
                analytics = (ROOT / f"app-network-ai-data-analytics-2026{analytics_suffix}.html").read_text()
                coverage = analytics.split('id="metric-coverage"', 1)[1].split("</div>", 1)[0]
                coverage_links = Page(coverage).find("a")
                self.assertEqual(len(coverage_links), 3)
                self.assertIn("data-sample-coverage-guide", coverage_links[0])
                self.assertEqual(coverage_links[1], {
                    "href": href, "hreflang": guides.UI[locale]["lang"], "data-analytics-recovery-case": None,
                })
                education_suffix = "-pt-br" if locale == "pt" else analytics_suffix
                self.assertEqual(coverage_links[2], {
                    "href": f"/zion-app-network/app/network-green-energy-education-showcase{education_suffix}.html#education",
                    "hreflang": guides.UI[locale]["lang"], "data-analytics-education-coverage": None,
                })
                for number in ("492", "500", "8"):
                    self.assertRegex(coverage, rf"\b{number}\b")


    def test_shift_coverage_calculator_returns_to_local_two_site_case(self):
        spec = importlib.util.spec_from_file_location("field_calculators", ROOT / "scripts/render_field_calculators.py")
        renderer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(renderer)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                path = renderer.path("team", locale).removeprefix("/zion-app-network/")
                target = (ROOT / path).read_text(encoding="utf-8")
                self.assertEqual(target, renderer.render("team", locale))
                sample = target.split('<div class="sample">', 1)[1].split("</div>", 1)[0]
                self.assertEqual(Page(sample).find("a"),
                                 [{"href": f"/zion-app-network/cases-{locale}.html#crew",
                                   "hreflang": guides.UI[locale]["lang"]}])
                self.assertIn(renderer.team_coverage_context(locale), sample)
                self.assertEqual(len(Page(sample).find("p")), 2)
                self.assertEqual(Page(target).find("form"), [])
                layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
                self.assertIn('<section id="{{ pair[0] }}" class="card" tabindex="-1">', layout)


    def test_crew_case_opens_the_first_field_of_local_shift_calculator(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        card = layout.split("{% elsif pair[0] == 'crew' %}", 1)[1].split("{% endif %}\n<div", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", card)
        self.assertIn('{% unless c == \'en\' %}-{{ c }}{% endunless %}', card)
        self.assertIn('app-network-batch55-sept27{{ team_suffix }}.html#v0" hreflang="{{ ui.lang }}"', card)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 22)
        crew = cases["crew"]
        self.assertEqual(len(crew["steps"]), 3)
        self.assertEqual(set(crew["shiftCalculatorLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(crew["shiftCalculatorLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-" + locale
                source = (ROOT / f"app-network-batch55-sept27{suffix}.html").read_text(encoding="utf-8")
                html = Page(source)
                self.assertEqual(html.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual(html.find("form"), [])
                calculator = source.split('data-calculator="team">', 1)[1].split("</section>", 1)[0]
                self.assertEqual([a["id"] for a in Page(calculator).find("input")], ["v0", "v1", "v2"])


    def test_field_report_case_opens_the_local_pending_test_example(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        section = layout.split("{% elsif pair[0] == 'reports' %}", 1)[1].split("{% endif %}\n<div", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", section)
        self.assertIn('field-service-completion-pack-2026{{ completion_suffix }}.html#representative-test" hreflang="{{ ui.lang }}"', section)
        self.assertIn("{{ story.pendingTestLabel[c] | escape }}", section)
        return_href = 'href="/{{ c }}/#field-report-case" hreflang="{{ ui.lang }}"'
        self.assertEqual(layout.count(return_href), 1)
        self.assertEqual(section.count(return_href), 1)
        self.assertIn("{{ story.homepageReportLabel[c] | escape }}", section)
        self.assertIn("assign completion_suffix = '-pt-br'", section)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 22)
        reports = cases["reports"]
        self.assertEqual(len(reports["steps"]), 3)
        self.assertEqual(set(reports["pendingTestLabel"]), set(guides.LOCALES))
        labels = reports["homepageReportLabel"]
        self.assertEqual(set(labels), set(guides.LOCALES))
        self.assertEqual(len(set(labels.values())), len(guides.LOCALES))
        self.assertTrue(all(label.strip() for label in labels.values()))
        self.assertEqual(len(set(reports["pendingTestLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertIn("S7", reports["result"][locale])
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                html = Page((ROOT / f"field-service-completion-pack-2026{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(html.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a.get("tabindex") for a in html.find("section")
                                  if a.get("id") == "representative-test"], ["-1"])


    def test_travel_expenses_case_opens_local_quote_cost_evidence(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        section = layout.split("{% elsif pair[0] == 'expenses' %}", 1)[1].split("{% endif %}\n<div", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", section)
        self.assertIn('field-quote-readiness-2026{{ quote_suffix }}.html#quote-cost-evidence-example" hreflang="{{ ui.lang }}"', section)
        self.assertIn("{{ story.quoteEvidenceLabel[c] | escape }}", section)
        self.assertIn("assign quote_suffix = '-pt-br'", section)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 22)
        case = cases["expenses"]
        self.assertEqual(len(case["steps"]), 3)
        self.assertEqual(set(case["quoteEvidenceLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(case["quoteEvidenceLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for number in ("600", "720", "10", "12", "60"):
                    self.assertRegex(case["result"][locale], rf"\b{number}\b")
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                path = ROOT / f"field-quote-readiness-2026{suffix}.html"
                html = Page(path.read_text(encoding="utf-8"))
                self.assertEqual(html.find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a.get("tabindex") for a in html.find("section")
                                  if a.get("id") == "quote-cost-evidence-example"], ["-1"])


    def test_cloud_capacity_case_links_to_local_energy_baseline(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        section = layout.split("{% elsif pair[0] == 'capacity' %}", 1)[1].split("{% endif %}\n<div", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", section)
        self.assertIn('app-network-batch78-oct04{{ energy_suffix }}.html#energy-water" hreflang="{{ ui.lang }}"', section)
        self.assertIn("{{ story.energyBaselineLabel[c] | escape }}", section)
        self.assertIn("assign energy_suffix = '-pt-br'", section)
        cases = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), 22)
        case = cases["capacity"]
        self.assertEqual(len(case["steps"]), 3)
        self.assertEqual(set(case["energyBaselineLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(case["energyBaselineLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for sample in ("40 kWh", "36 kWh", "200", "150"):
                    self.assertIn(sample, case["result"][locale])
                for rate in ("0.20", "0.24"):
                    self.assertIn(rate if locale == "en" else rate.replace(".", ","), case["result"][locale])
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                html = (ROOT / f"app-network-batch78-oct04{suffix}.html").read_text(encoding="utf-8")
                self.assertEqual(Page(html).find("html")[0]["lang"], guides.UI[locale]["lang"])
                self.assertEqual([a for a in Page(html).find("section") if a.get("id") == "energy-water"],
                                 [{"class": "section", "id": "energy-water", "tabindex": "-1",
                                   "aria-labelledby": "energy-water-title"}])
                guide = next(g for g in self.models if g["id"] == "people-energy")
                self.assertEqual(html, guides.render(guide, locale, self.models))


    def test_model_comparison_case_links_to_local_pilot_stop_example(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        section = layout.split("{% elsif pair[0] == 'models' %}", 1)[1].split("{% endif %}\n<div", 1)[0]
        self.assertIn("{{ story.result[c] | escape }}", section)
        self.assertIn('app-to-pilot-paths-2026{{ pilot_suffix }}.html#pilot-acceptance-example" hreflang="{{ ui.lang }}"', section)
        self.assertIn("{{ story.pilotAcceptanceLabel[c] | escape }}", section)
        self.assertIn("assign pilot_suffix = '-pt-br'", section)
        models = json.loads((ROOT / "_data/work_cases.json").read_text(encoding="utf-8"))["models"]
        self.assertEqual(len(models["steps"]), 3)
        self.assertEqual(set(models["pilotAcceptanceLabel"]), set(guides.LOCALES))
        self.assertEqual(len(set(models["pilotAcceptanceLabel"].values())), len(guides.LOCALES))
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                for number in ("91", "94", "100"):
                    self.assertRegex(models["result"][locale], rf"\b{number}\b")
                suffix = "" if locale == "en" else "-pt-br" if locale == "pt" else "-" + locale
                page = Page((ROOT / f"app-to-pilot-paths-2026{suffix}.html").read_text(encoding="utf-8"))
                self.assertEqual(page.find("html")[0]["lang"], guides.UI[locale]["lang"])
                targets = [attrs for attrs in page.find("section") if attrs.get("id") == "pilot-acceptance-example"]
                self.assertEqual(len(targets), 1)
                self.assertEqual(targets[0].get("tabindex"), "-1")
                source = (ROOT / f"app-to-pilot-paths-2026{suffix}.html").read_text(encoding="utf-8")
                example = source.split('id="pilot-acceptance-example"', 1)[1].split("</section>", 1)[0]
                link = {"href": f"/zion-app-network/cases-{locale}.html#models", "hreflang": guides.UI[locale]["lang"]}
                self.assertEqual([a for a in Page(example).find("a") if a["href"].endswith("#models")], [link])
                self.assertEqual(Page(source).find("a").count(link), 1)
                case_entry = (ROOT / f"cases-{locale}.html").read_text(encoding="utf-8")
                self.assertIn(f"layout: work_cases\nlocale: {locale}\n", case_entry)


    def test_collection_index_opens_focusable_local_practice_topics(self):
        index = (ROOT / "_layouts/collection_index.html").read_text(encoding="utf-8")
        contents = index.split('<nav class="actions"', 1)[1].split("</nav>", 1)[0]
        self.assertIn('href="/zion-app-network/practice/field-{{ page.locale }}.html#topics" hreflang="{{ page.lang }}">{{ quiz.heading | escape }}</a>', contents)
        self.assertIn("projects-{{ page.locale }}.html", contents)
        self.assertIn("{{ page.catalog }}#catalog-find", contents)
        workbook = (ROOT / "_layouts/practice.html").read_text(encoding="utf-8")
        self.assertEqual([a for a in Page(workbook).find("nav") if a.get("id") == "topics"],
                         [{"id": "topics", "tabindex": "-1", "aria-label": "{{ ui.choose | escape }}"}])
        self.assertIn('href="{{ base }}collections-{{ locale }}.html"', workbook)
        labels = json.loads((ROOT / "_data/practice_ui.json").read_text(encoding="utf-8"))
        topics = json.loads((ROOT / "_data/practice_topics.json").read_text(encoding="utf-8"))
        self.assertEqual(len(topics), 10)
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                self.assertTrue(labels[locale]["heading"])
                for slug in topics:
                    route = (ROOT / f"practice/{slug}-{locale}.html").read_text(encoding="utf-8")
                    self.assertIn(f"locale: {locale}\n", route)
                    self.assertIn(f"topic: {slug}\n", route)

    def test_implementation_vault_manual_guide_preserves_evidence_and_local_routes(self):
        spec = importlib.util.spec_from_file_location("vault", ROOT / "gen_vault.py")
        vault = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vault)
        base = "https://ziontechgroup.com/zion-app-network/"
        locales = (("en", "en"), ("pt", "pt-BR"), ("es", "es"), ("fr", "fr"), ("de", "de"))
        for code, lang in locales:
            with self.subTest(locale=lang):
                name = vault.filename(code)
                source = (ROOT / name).read_text(encoding="utf-8")
                self.assertEqual(source, vault.assemble(code))
                page = Page(source)
                self.assertEqual(page.find("html")[0]["lang"], lang)
                self.assertEqual([a["href"] for a in page.find("link") if a["rel"] == "canonical"], [base + name])
                self.assertEqual([a["content"] for a in page.find("meta") if a.get("property") == "og:url"], [base + name])
                nav = Page(source.split('<nav class="langbar"', 1)[1].split("</nav>", 1)[0])
                active = [a for a in nav.find("a") if a.get("aria-current") == "page"]
                self.assertEqual(active, [{"class": "active", "aria-current": "page", "href": base + name,
                                           "lang": lang, "hreflang": lang}])
                cards = re.findall(r'<div class="card">(.*?)</div>', source, re.S)
                self.assertEqual(len(cards), 6)
                for card in cards:
                    self.assertEqual(Page(card).find("a"), [])
                    self.assertIn('<span class="app-availability">', card)
                self.assertEqual(source.count('<span class="app-availability">'), 6)
                gate = {
                    "en": "written confirmation, a matching PO and Zion operational release",
                    "pt": "confirmação por escrito, PO correspondente e liberação operacional da Zion",
                    "es": "confirmación escrita, una orden de compra correspondiente y autorización operativa de Zion",
                    "fr": "confirmation écrite, un bon de commande correspondant et le feu vert opérationnel de Zion",
                    "de": "schriftliche Bestätigung, eine passende Bestellung und die betriebliche Freigabe durch Zion",
                }[code]
                self.assertIn(gate, source)
                self.assertNotIn("https://ziontechgroup.com/implementation-vault/", source)
                self.assertNotIn("https://github.com/Zion-support/zion-implementation-vault", source)
                self.assertNotIn(base + "app/app-network-implementation-vault", source)
                actions = Page(source.split('<div class="disc">', 1)[1].split("</div>", 1)[0]).find("a")
                discovery = "https://ziontechgroup.com/" + ("" if code == "pt" else code + "/") + "discovery/"
                home = base + ("" if code == "en" else f"home-{code}.html")
                self.assertEqual(actions, [{"class": "cta green", "href": discovery, "hreflang": lang},
                                           {"class": "cta alt", "href": home, "hreflang": lang}])
                self.assertIn('hreflang="en">' + vault.BODY[code]["notes"] + "</a>", source)
                self.assertIn('hreflang="en">' + vault.BODY[code]["rollup"] + "</a>", source)
                self.assertEqual(source.count(f'href="https://ziontechgroup.com/{code}/" hreflang="{lang}"'), 2)
        for doc in ("SPOTLIGHT-implementation-vault-2026.md", "APPS_INDEX-BATCH121-VAULT.md",
                    "app-network-implementation-vault-2026.md", "INTERLINKS-implementation-vault-2026.md"):
            with self.subTest(doc=doc):
                text = (ROOT / doc).read_text(encoding="utf-8")
                self.assertNotIn("https://ziontechgroup.com/implementation-vault/", text)
                self.assertNotIn("https://github.com/Zion-support/zion-implementation-vault", text)
                self.assertNotIn(base + "app/app-network-implementation-vault", text)
                self.assertIn("not verified", text)
                self.assertIn("matching PO", text)
                self.assertIn("Zion operational release", text)


    def test_ocvs_upgrade_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        source = 'https://docs.oracle.com/en-us/iaas/Content/VMware/Concepts/upgrade.htm'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="ocvs-upgrade-readiness"'), 1)
                self.assertEqual(html.count('href="#ocvs-upgrade-readiness"'), 1)
                section = html.split('id="ocvs-upgrade-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('OCVS', 'ESXi', 'OCI', source):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_oci_opensearch_continuity_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="oci-opensearch-continuity"'), 1)
                self.assertEqual(html.count('href="#oci-opensearch-continuity"'), 1)
                section = html.split('id="oci-opensearch-continuity"', 1)[1].split('</section>', 1)[0]
                for term in ('1.2.4', '2027', '30', 'RAG', '3.2.0',
                             'supportedversions.htm', 'inlineupgradingacluster.htm'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_firestore_request_tag_preview_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'calculator-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="firestore-request-tag-preview"'), 1)
                self.assertEqual(html.count('href="#firestore-request-tag-preview"'), 1)
                section = html.split('id="firestore-request-tag-preview"', 1)[1].split('</section>', 1)[0]
                for term in ('MongoDB', 'Preview', '2026', '50', '510', 'comment',
                             'pass-request-tags', 'release-notes'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_secops_labs_continuity_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="secops-labs-continuity"'), 1)
                self.assertEqual(html.count('href="#secops-labs-continuity"'), 1)
                section = html.split('id="secops-labs-continuity"', 1)[1].split('</section>', 1)[0]
                for term in ('SecOps Labs', '2026', '2027', '11',
                             'chronicle/docs/deprecations', 'secops/google-secops-labs'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_rds_blue_green_kms_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="rds-blue-green-kms-readiness"'), 1)
                self.assertEqual(html.count('href="#rds-blue-green-kms-readiness"'), 1)
                section = html.split('id="rds-blue-green-kms-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('2026', 'KMS', 'Aurora Global Database', 'TargetResourceConfigurations', 'PITR',
                             'amazon-rds-blue-green-encryption-changes', 'blue-green-deployments-considerations'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_workspaces_personal_iam_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="workspaces-personal-iam-readiness"'), 1)
                self.assertEqual(html.count('href="#workspaces-personal-iam-readiness"'), 1)
                section = html.split('id="workspaces-personal-iam-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('WorkSpaces Personal', 'IAM', 'aws:SourceAccount', '2026',
                             'workspaces-iam-roles-personal', 'manage-iam-roles'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_knowledge_catalog_connector_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'industry-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="knowledge-catalog-connector-readiness"'), 1)
                self.assertEqual(html.count('href="#knowledge-catalog-connector-readiness"'), 1)
                section = html.split('id="knowledge-catalog-connector-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('kc-connector', 'FULL', '20', 'ACL', 'acryl-datahub', 'managed-connectivity-overview',
                             'Amazon DynamoDB', 'Amazon Redshift', 'Azure Data Factory', 'Elasticsearch',
                             'Fivetran', 'Informatica Cloud (IDMC)', 'Neo4j', 'Teradata', 'Vertica'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_ec2_allowed_amis_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="ec2-allowed-amis-readiness"'), 1)
                self.assertEqual(html.count('href="#ec2-allowed-amis-readiness"'), 1)
                section = html.split('id="ec2-allowed-amis-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('Allowed AMIs', '2026', 'AWS Marketplace', 'AWS Backup',
                             'ami-organization-path', 'ec2-allowed-amis'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_netapp_unified_maintenance_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="netapp-unified-maintenance-readiness"'), 1)
                self.assertEqual(html.count('href="#netapp-unified-maintenance-readiness"'), 1)
                section = html.split('id="netapp-unified-maintenance-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('NetApp Volumes', 'Unified Maintenance', '2026', '31', 'Cloud Hub',
                             'Cloud Logging', 'Personalized Service Health', 'maintenance-events', 'release-notes'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_veeam_data_cloud_salesforce_retention_readiness_uses_local_discovery(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        prior = ('maintenance-brief', 'spare-readiness', 'execution-evidence',
                 'client-review', 'netapp-unified-maintenance-readiness',
                 'ontap-tools-106-readiness', 'oracle-autonomous-backup-retention-readiness',
                 'ibm-vpc-file-storage-nfs-readiness', 'dell-vplex-vs2-continuity-readiness')
        anchor = 'veeam-data-cloud-salesforce-retention-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')],
                                 ['#' + item for item in (*prior, anchor, 'practice')])
                for existing in (*prior, anchor):
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Veeam Data Cloud for Salesforce', 'KB4980', '2027-01-14',
                             'Veeam Backup &amp; Replication', 'Sandbox', 'Developer', 'Trial',
                             'VCSP', '200', 'https://www.veeam.com/kb4980'):
                    self.assertIn(term, section)
                for term in {'en': ('3-month', '1 month', '6-month', 'permanently removed'),
                             'pt': ('3 meses', '1 mês', '6 meses', 'removidas permanentemente'),
                             'es': ('3 meses', '1 mes', '6 meses', 'forma permanente'),
                             'fr': ('3 mois', '1 mois', '6 mois', 'définitivement supprimées'),
                             'de': ('3 Monate', '1 Monat', '6 Monate', 'dauerhaft entfernt')}[locale]:
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_dell_vplex_vs2_continuity_readiness_uses_local_discovery(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        expected_toc = ['#maintenance-brief', '#spare-readiness', '#execution-evidence',
                        '#client-review', '#netapp-unified-maintenance-readiness',
                        '#ontap-tools-106-readiness', '#oracle-autonomous-backup-retention-readiness', '#ibm-vpc-file-storage-nfs-readiness', '#dell-vplex-vs2-continuity-readiness', '#veeam-data-cloud-salesforce-retention-readiness', '#practice']
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="dell-vplex-vs2-continuity-readiness"'), 1)
                self.assertEqual(html.count('href="#dell-vplex-vs2-continuity-readiness"'), 1)
                self.assertEqual(html.count('id="netapp-unified-maintenance-readiness"'), 1)
                self.assertIn('id="dell-vplex-vs2-continuity-readiness" tabindex="-1"', html)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], expected_toc)
                section = html.split('id="dell-vplex-vs2-continuity-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('VPLEX VS2', 'GeoSynchrony 6.2 SP1', '2011-06-13', '2024-01-29', '2027-01-31', 'VS6', 'Local', 'Metro', 'vplex-vs2/overview', 'vplex-geosynchrony/overview'):
                    self.assertIn(term, section)
                self.assertIn({'en':'independent backup','pt':'backup independente','es':'backup independiente','fr':'sauvegarde indépendante','de':'unabhängiges Backup'}[locale], section)
                self.assertFalse(any(Page(section).find(tag) for tag in
                                     ('form', 'input', 'button', 'script', 'iframe')))
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_ibm_vpc_file_storage_nfs_readiness_uses_local_discovery(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        expected_toc = ['#maintenance-brief', '#spare-readiness', '#execution-evidence',
                        '#client-review', '#netapp-unified-maintenance-readiness',
                        '#ontap-tools-106-readiness', '#oracle-autonomous-backup-retention-readiness', '#ibm-vpc-file-storage-nfs-readiness', '#dell-vplex-vs2-continuity-readiness', '#veeam-data-cloud-salesforce-retention-readiness', '#practice']
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="ibm-vpc-file-storage-nfs-readiness"'), 1)
                self.assertEqual(html.count('href="#ibm-vpc-file-storage-nfs-readiness"'), 1)
                self.assertEqual(html.count('id="netapp-unified-maintenance-readiness"'), 1)
                self.assertIn('id="ibm-vpc-file-storage-nfs-readiness" tabindex="-1"', html)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], expected_toc)
                section = html.split('id="ibm-vpc-file-storage-nfs-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-05-06', 'general purpose', '5-iops', '10-iops', 'custom', 'dp2', 'rfs', 'vpc', 'security-group', 'IOPS', 'NFS v4.1+', 'IAM', 'TCP 2049', 'snapshots' if locale != 'de' else 'Snapshots', 'vpc-file-storage-profiles', 'vpc-file-storage-vpc-faqs', 'vpc-fs-migrate-access-mode'):
                    self.assertIn(term, section)
                self.assertIn({'en':'independent backup','pt':'backup independente','es':'backup independiente','fr':'sauvegarde indépendante','de':'unabhängiges Backup'}[locale], section)
                self.assertFalse(any(Page(section).find(tag) for tag in
                                     ('form', 'input', 'button', 'script', 'iframe')))
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_oracle_autonomous_backup_retention_readiness_uses_local_discovery(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        expected_toc = ['#maintenance-brief', '#spare-readiness', '#execution-evidence',
                        '#client-review', '#netapp-unified-maintenance-readiness',
                        '#ontap-tools-106-readiness', '#oracle-autonomous-backup-retention-readiness', '#ibm-vpc-file-storage-nfs-readiness', '#dell-vplex-vs2-continuity-readiness', '#veeam-data-cloud-salesforce-retention-readiness', '#practice']
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="oracle-autonomous-backup-retention-readiness"'), 1)
                self.assertEqual(html.count('href="#oracle-autonomous-backup-retention-readiness"'), 1)
                self.assertEqual(html.count('id="netapp-unified-maintenance-readiness"'), 1)
                self.assertIn('id="oracle-autonomous-backup-retention-readiness" tabindex="-1"', html)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], expected_toc)
                section = html.split('id="oracle-autonomous-backup-retention-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-11-24', 'Autonomous Database Serverless', 'ECPU', 'OCPU', '72', '1–60', '4', 'Developers', 'Undelete', 'Backup-Based Disaster Recovery', 'Autonomous Data Guard', 'Backup Retention Lock', '2026-11-retain-backup.htm', 'backup-intro.html', 'autonomous-undelete.html'):
                    self.assertIn(term, section)
                self.assertIn('metadata' if locale == 'en' else 'Backup Retention Lock', section)
                self.assertFalse(any(Page(section).find(tag) for tag in
                                     ('form', 'input', 'button', 'script', 'iframe')))
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_ontap_tools_106_readiness_uses_distinct_local_discovery(self):
        model = next(g for g in self.models if g['id'] == 'storage-maintenance')
        expected_toc = ['#maintenance-brief', '#spare-readiness', '#execution-evidence',
                        '#client-review', '#netapp-unified-maintenance-readiness',
                        '#ontap-tools-106-readiness', '#oracle-autonomous-backup-retention-readiness', '#ibm-vpc-file-storage-nfs-readiness', '#dell-vplex-vs2-continuity-readiness', '#veeam-data-cloud-salesforce-retention-readiness', '#practice']
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="ontap-tools-106-readiness"'), 1)
                self.assertEqual(html.count('href="#ontap-tools-106-readiness"'), 1)
                self.assertEqual(html.count('id="netapp-unified-maintenance-readiness"'), 1)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], expected_toc)
                section = html.split('id="ontap-tools-106-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('ONTAP tools', '10.6', 'Interoperability Matrix Tool (IMT)',
                             'ESXi', 'vCenter', '9.12D1', '9.13D2', '9.13P2', 'NFS/VMFS',
                             'vVols', 'NVMe/FC', 'NVMe-oF', 'HA', 'SRA',
                             'VMware Live Site Recovery', 'VASA Provider/SRA', 'RBAC',
                             'faq-ontap-tools.html', 'migrate-to-latest-ontaptools.html',
                             'prerequisites.html'):
                    self.assertIn(term, section)
                self.assertIn('rollback', section.lower())
                self.assertFalse(any(Page(section).find(tag) for tag in
                                     ('form', 'input', 'button', 'script', 'iframe')))
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_gemini_request_id_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="gemini-request-id-readiness"'), 1)
                self.assertEqual(html.count('href="#gemini-request-id-readiness"'), 1)
                section = html.split('id="gemini-request-id-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('Gemini', 'generateContent', 'streamGenerateContent', 'v1/v1beta1',
                             'x-goog-request-id', 'responseId', 'BigQuery', 'request_id', 'UTC',
                             'Interactions', 'Gemini Live', 'api-errors'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_gke_node_patch_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="gke-node-patch-readiness"'), 1)
                self.assertEqual(html.count('href="#gke-node-patch-readiness"'), 1)
                section = html.split('id="gke-node-patch-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('GCP-2026-102', 'CVE-2026-145930', '2026', 'COS', 'Ubuntu',
                             'Autopilot', 'GKE Sandbox', 'Windows Server', 'TLS',
                             '1.32.13-gke.3586000', '1.33.13-gke.2870000',
                             '1.34.13-gke.1521000', '1.35.12-gke.1152000',
                             '1.36.8-gke.1202000', '1.37.4-gke.1236000',
                             'PodDisruptionBudget', 'security-bulletins'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_amazon_q_browser_extension_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'people-energy')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="amazon-q-browser-extension-readiness"'), 1)
                self.assertEqual(html.count('href="#amazon-q-browser-extension-readiness"'), 1)
                section = html.split('id="amazon-q-browser-extension-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-240-AWS', 'CVE-2026-156608', '1.0.2003.0', 'Amazon Q Business',
                             'Chrome', 'Firefox', 'URL',
                             'https://aws.amazon.com/security/security-bulletins/2026-240-aws/'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_azure_arc_agent_certificate_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="azure-arc-agent-certificate-readiness"'), 1)
                self.assertEqual(html.count('href="#azure-arc-agent-certificate-readiness"'), 1)
                section = html.split('id="azure-arc-agent-certificate-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('Azure Arc', 'Connected Machine', '1.71', '2026', '2027',
                             'TPM', 'TLS 1.2', 'Windows 11', 'Windows Server 2022',
                             'OpenSSL', '3.5.10', 'RFC 5280', 'PKI', 'agent-release-notes'):
                    self.assertIn(term, section)
                self.assertIn('heartbeat', section.lower())
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_opensearch_dls_patch_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="opensearch-dls-patch-readiness"'), 1)
                self.assertEqual(html.count('href="#opensearch-dls-patch-readiness"'), 1)
                section = html.split('id="opensearch-dls-patch-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-241-AWS', 'CVE-2026-156607', 'Document-Level Security', 'DLS',
                             'OpenSearch Security Plugin', 'Amazon OpenSearch Service', '1.0.0.0',
                             '2.19.8.0', '3.0.0.0', '3.10.0.0', 'R20260720-P1',
                             'https://aws.amazon.com/security/security-bulletins/2026-241-aws/'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_secops_ingestion_continuity_links_discovery_and_existing_labs_guide(self):
        model = next(g for g in self.models if g['id'] == 'industry-planning')
        labs = next(g for g in self.models if g['id'] == 'q4-showcase')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="secops-ingestion-continuity"'), 1)
                self.assertEqual(html.count('href="#secops-ingestion-continuity"'), 1)
                section = html.split('id="secops-ingestion-continuity"', 1)[1].split('</section>', 1)[0]
                for term in ('SecOps', 'Labs', 'Forwarder', '2026', '2027', 'Bindplane OpenTelemetry',
                             'GOOGLE_CLOUD_STORAGE', 'AMAZON_S3', 'AMAZON_SQS', 'AZURE_BLOBSTORE',
                             'Storage Transfer Service', 'STS', 'https://docs.cloud.google.com/chronicle/docs/deprecations'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                lang = guides.UI[locale]['lang']
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': lang},
                                  {'href': guides.route(labs, locale) + '#secops-labs-continuity', 'hreflang': lang}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)
                self.assertEqual(guides.render(labs, locale, self.models).count('id="secops-labs-continuity"'), 1)


    def test_oracle_epm_automation_ai_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'catalog-navigation')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="oracle-epm-automation-ai-readiness"'), 1)
                self.assertEqual(html.count('href="#oracle-epm-automation-ai-readiness"'), 1)
                section = html.split('id="oracle-epm-automation-ai-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('Cloud EPM', 'EPM Automate', 'EPM Agent', '26.08', '26.09', '26.10',
                             '26.12', '27.01', '2027', 'JDK 17', 'JDK 21', 'Linux/UNIX',
                             '.epw', '26dec-edmcs-wn-t80627.htm', '26nov-edmcs-wn-t79821.htm'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_dynamics_nav_business_central_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'industry-planning')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="dynamics-nav-business-central-readiness"'), 1)
                self.assertEqual(html.count('href="#dynamics-nav-business-central-readiness"'), 1)
                section = html.split('id="dynamics-nav-business-central-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('Dynamics NAV 2017', 'Business Central', '2027', '06:59:59', 'Pacific Time',
                             'v10', 'v14', 'v25', 'v29', 'C/AL', 'AL', 'CU', 'end-of-support-2027',
                             'dynamics-nav-2017?branch=live', 'upgrade-paths', 'upgrade-v14-v15-compatibility'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_red_hat_satellite_620_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness')
        anchor = 'red-hat-satellite-620-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-09-02', 'Q1 2027', 'Satellite 6.20', 'RHEL 10', 'PQC', '6.19', '6.21', 'Puppet/OpenVox', 'OpenSCAP', 'Git', 'leapp', 'Capsule', 'offline' if locale != 'de' else 'Offline', '7150806', 'whats_new-ref_features_unavailable_in_project_projectversion'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_azure_front_door_classic_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness')
        anchor = 'azure-front-door-classic-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-03-31', '2028-03-31', 'Azure Front Door (classic)', 'Standard/Premium', 'HTTPS', 'Key Vault', 'BYOC', 'WAF', 'X-Azure-FDID', 'DNS/CNAME', 'classic-retirement-faq', 'tier-migration', 'migration-faq'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_rhosp_director_operator_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness')
        anchor = 'rhosp-director-operator-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-04-30', '2027-09-22', 'OSPdO', '16.2', '17.1', 'ELS 3', 'ELS 2', 'RHOSO', 'RHOSP', 'Red Hat Services', 'Technical Account Manager', 'Heat/Ansible/Git', 'rhosp-director-operator', 'updates/openstack/platform'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_session_smart_router_62_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness')
        anchor = 'session-smart-router-62-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-09-06', '2027-03-06', '2026-06-30', 'Session Smart Router (SSR) 6.2 LTS', 'TAC', '7.x', 'Conductor', '6.3.4', '6.3.5–6.3.7', 'IPsec Client', 'HA Sync Redundancy', '7.1.3', 'Configuration Integrity (CI)', 'about_releases', 'intro_upgrade_considerations', 'intro_rollback'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_suse_edge_32_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness')
        anchor = 'suse-edge-32-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('SUSE Edge 3.2', '2025-07-20', '2027-01-20', '2027-01-21', '2026-11-21', '3.3.0', 'z-stream', 'Upgrade Controller', 'air-gapped', 'K3s/RKE2', 'Rancher', 'Longhorn', 'NeuVector', 'Metal3', 'suse-edge/3.2', 'support-matrix', 'suse-edge/3.3'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_model_armor_v4_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness')
        anchor = 'model-armor-v4-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Google Model Armor v4', '2027-01-15', 'southamerica-east1', 'asia-northeast3', 'Stable', 'Legacy', 'Retired', 'Latest', '90', 'Gemini', 'MCP', 'Sensitive Data Protection', 'SDP', 'set-filter-version', 'configure-floor-settings'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_prisma_access_colo_connect_100g_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness', 'model-armor-v4-readiness')
        anchor = 'prisma-access-colo-connect-100g-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Prisma Access Colo Connect 100G', '2026-12-15', '2027-01-13', 'PAN-PRISMA-ACCESS-COLO-CONNECT-100G', 'PAN-PRISMA-ACCESS-COLO-CONNECT-10G', 'EOS', 'EOL', 'HA', 'end-of-life-announcements/end-of-sale'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_cisco_x2_optics_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness', 'model-armor-v4-readiness', 'prisma-access-colo-connect-100g-readiness')
        anchor = 'cisco-x2-optics-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('EOL13807', 'EOL14481', 'X2-10GB-SR', 'X2-10GB-SR=', 'X2-10GB-LR=', 'X2-10GB-LR++=', 'CVR-X2-SFP10G=', '2022-03-01', '2023-03-01', '2026-05-30', '2022-02-16', '2023-02-16', '2026-05-14', '2027-02-28', 'SFP+', 'tmgmatrix.cisco.com', 'optsel.cisco.com'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_cisco_industrial_ios_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness', 'model-armor-v4-readiness', 'prisma-access-colo-connect-100g-readiness', 'cisco-x2-optics-continuity-readiness')
        anchor = 'cisco-industrial-ios-15-2-7e-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('EOL13797','EOL15271','EOL15754','15.2(7)E','15.2(8)E','2024-03-30','2027-03-31','2027-07-31','2029-07-30','2031-07-31','IE4010','CGS2520','ios-release-15-2-7e-industrial'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_ibm_rational_clearcase_clearquest_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness', 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness', 'model-armor-v4-readiness', 'prisma-access-colo-connect-100g-readiness', 'cisco-x2-optics-continuity-readiness', 'cisco-industrial-ios-15-2-7e-continuity-readiness', 'azure-ai-gateway-resource-migration-readiness', 'red-hat-rhel6-els-long-life-readiness')
        anchor = 'ibm-rational-clearcase-clearquest-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-01-29','2030-01-29','AD25-1334','5724-G34','5724-G38','10.0.x','10.0.1','Linux x86_64','rational-clearcase-change-management-solution91x','ibm-rational-clearquest-and-clearquest-multisite91x','new-features-and-other-changes-rational-clearcase-version-1001x'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_red_hat_rhel6_els_long_life_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness', 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness', 'model-armor-v4-readiness', 'prisma-access-colo-connect-100g-readiness', 'cisco-x2-optics-continuity-readiness', 'cisco-industrial-ios-15-2-7e-continuity-readiness', 'azure-ai-gateway-resource-migration-readiness')
        anchor = 'red-hat-rhel6-els-long-life-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-01-01','2027-12-31','RHEL 6.10','IBM z Systems','Standard/Premium','rhel-els-long-life','kb/4997301'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_azure_ai_gateway_resource_migration_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness', 'ibm-cos-flex-to-csi-readiness', 'red-hat-satellite-620-readiness', 'azure-front-door-classic-readiness', 'rhosp-director-operator-continuity-readiness', 'session-smart-router-62-continuity-readiness', 'suse-edge-32-continuity-readiness', 'model-armor-v4-readiness', 'prisma-access-colo-connect-100g-readiness', 'cisco-x2-optics-continuity-readiness', 'cisco-industrial-ios-15-2-7e-continuity-readiness')
        anchor = 'azure-ai-gateway-resource-migration-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-01-15','AIGateway','Microsoft.ApiManagement/service','Microsoft.ApiManagement/aigateways','properties.frontend.defaultHostname','Authorization: Bearer','api-key','MCP','2026-11-01','ai-gateway-resource'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                suffix = {'en': '', 'pt': '-pt-br'}.get(locale, '-' + locale)
                destination_file = 'app-network-batch57-sept27' + suffix + '.html'
                destination = '/zion-app-network/' + destination_file + '#apigee-llm-gateway-readiness'
                lang = guides.UI[locale]['lang']
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': lang},
                                  {'href': destination, 'hreflang': lang}])
                target_html = (ROOT / destination_file).read_text()
                self.assertEqual(target_html.count('id="apigee-llm-gateway-readiness" tabindex="-1"'), 1)
                target_section = target_html.split('id="apigee-llm-gateway-readiness"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(target_section).find('a'),
                                 [{'href': target, 'hreflang': lang},
                                  {'href': guides.route(model, locale) + '#' + anchor, 'hreflang': lang}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_ibm_cos_flex_to_csi_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness', 'azure-blueprints-retirement-readiness')
        anchor = 'ibm-cos-flex-to-csi-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-01-20', '2026-12-29', '1.34', 'FlexVolume', 'VPC Gen 2', 'Classic', 'Ubuntu', 'RHEL', 'IBM Object CSI', 'RBAC', 'cos-flex-to-csi', 'PVC', 'PV', 'Secret', 'ibm.io/auto-delete-bucket: true', 'Bound', '--check-version=false', 'containers-storage-cos-flex-to-csi', 'containers-containers-relnotes'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_azure_blueprints_retirement_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        prior = ('space', 'reliability', 'ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness',
                 'gke-node-patch-readiness', 'scc-sensitive-data-discovery-readiness')
        anchor = 'azure-blueprints-retirement-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-12-31', '2027-01-31', 'Preview', 'PUT', 'API', 'CLI', 'PowerShell',
                             'deny assignments', 'RBAC', 'Azure Deployment Stacks', 'template specs',
                             'Git', 'ARM/Bicep', 'management group',
                             'learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement',
                             'learn.microsoft.com/en-us/azure/governance/blueprints/blueprint-retirement-faq'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_scc_sensitive_data_discovery_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'infrastructure')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="scc-sensitive-data-discovery-readiness"'), 1)
                self.assertEqual(html.count('href="#scc-sensitive-data-discovery-readiness"'), 1)
                section = html.split('id="scc-sensitive-data-discovery-readiness"', 1)[1].split('</section>', 1)[0]
                for term in ('2026', 'Security Command Center Premium', 'Sensitive Data Protection',
                             'Cloud SQL', 'Amazon S3', 'Azure Blob Storage', 'Enterprise', 'PII',
                             'activate-sensitive-data-discovery', 'security-command-center/docs/release-notes'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for anchor in ('ocvs-upgrade-readiness', 'ec2-allowed-amis-readiness', 'gke-node-patch-readiness'):
                    self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_amazon_workmail_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        prior = ('define-request', 'prepare-quote', 'rescheduled-installation', 'review-handoff', 'gdc-air-gapped-readiness', 'azure-arc-agent-certificate-readiness', 'ibm-hpcs-private-pki-readiness')
        anchor = 'amazon-workmail-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-04-30', '2027-03-31', 'WorkMail', 'MIME', 'ZIP', 'S3', 'IAM', 'KMS', '10', '24', 'DNS MX/SPF/DKIM/DMARC', 'SSO/MFA', 'workmail-end-of-support.html', 'mail-export.html'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_ibm_maas360_support_channel_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        prior = ('define-request', 'prepare-quote', 'rescheduled-installation', 'review-handoff', 'gdc-air-gapped-readiness', 'azure-arc-agent-certificate-readiness', 'ibm-hpcs-private-pki-readiness', 'amazon-workmail-continuity-readiness')
        anchor = 'ibm-maas360-support-channel-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-11-15','2027-01-01','MaaS360','MSP','IBMid','SLA','ibm-maas360-upcoming-changes-support-channels','6445463'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_azure_apss_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        prior = ('define-request', 'prepare-quote', 'rescheduled-installation', 'review-handoff', 'gdc-air-gapped-readiness', 'azure-arc-agent-certificate-readiness', 'ibm-hpcs-private-pki-readiness', 'amazon-workmail-continuity-readiness', 'ibm-maas360-support-channel-readiness')
        anchor = 'azure-apss-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-01-04','2027-02-01','2027-06-30','2027-07-01','MS-AZR-159P','MCA-E','APSS','2026-november','customers/shared-services'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_ibm_hpcs_private_pki_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'service-request')
        prior = ('define-request', 'prepare-quote', 'rescheduled-installation', 'review-handoff', 'gdc-air-gapped-readiness', 'azure-arc-agent-certificate-readiness')
        anchor = 'ibm-hpcs-private-pki-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2026-08-06', '2026-10-30', '2027-03-30', 'HPCS', 'Private Certificate', 'PKI', 'Secrets Manager', 'API', 'Hyper Protect Crypto Services', 'CRL', 'secrets-manager-root-certificate-authorities'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_ibm_cloud_elasticsearch_gen1_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness')
        anchor = 'ibm-cloud-elasticsearch-gen1-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-02-11', 'Gen1', 'Gen2', 'v9.1', 'v8.19', 'Enterprise', 'Platinum', 'Terraform', '1.79.2', 'GREEN', '2 GB', '85%', 'READ-ONLY', 'cloud-databases-versioning-policy', 'databases-for-elasticsearch-upgrading', 'cloud-databases-gen2-versioning-policy'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_splunk_uba_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness')
        anchor = 'splunk-uba-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('2027-01-31', 'Splunk User Behavior Analytics', 'UEBA', 'ES Essentials', 'Premier', 'SOAR', 'splunk-uba-end-of-sale-faq.pdf', 'user-and-entity-behavior-analytics.html'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_cloud_sql_mysql_80_extended_support_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness')
        anchor = 'cloud-sql-mysql-80-extended-support-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Cloud SQL MySQL 8.0', '2027-01-01', '2029-07-01', 'vCPU', 'HA', 'CUDs', 'CLI/API', 'Terraform', '8.4', '8.0.18', 'read pool', 'switchover', 'db-versions', 'sql/pricing', 'upgrade-major-db-version-inplace', 'about-blue-green-deployments'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_azure_cli_contract_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness')
        anchor = 'azure-cli-contract-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Azure CLI 2.100.0', '--mi-system-assigned false', '--allow-updates false', 'true', 'retaineddata', '2026-10-01', 'Azure Storage', 'taskcompletion', '2024-09-30', 'redisenterprise create', '--public-network-access', '--access-keys-auth Disabled', 'Enabled', 'upcoming-breaking-changes'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_gateway_guides_keep_separate_platform_acceptance_contracts(self):
        notes = {
            'en': 'Use the separate guide only to compare acceptance-test questions; do not reuse configurations or assume the services are equivalent.',
            'pt': 'Use o guia separado somente para comparar perguntas dos testes de aceite; não reutilize configurações nem presuma equivalência entre os serviços.',
            'es': 'Use la guía separada solo para comparar preguntas de las pruebas de aceptación; no reutilice configuraciones ni suponga que los servicios son equivalentes.',
            'fr': 'Utilisez le guide distinct uniquement pour comparer les questions des tests d’acceptation ; ne réutilisez pas les configurations et ne supposez pas que les services sont équivalents.',
            'de': 'Nutzen Sie den separaten Leitfaden nur zum Vergleich der Fragen für Abnahmetests; übernehmen Sie keine Konfigurationen und gehen Sie nicht davon aus, dass die Dienste gleichwertig sind.',
        }
        for guide_id, anchor in (('infrastructure', 'azure-ai-gateway-resource-migration-readiness'),
                                 ('reliability-sre', 'apigee-llm-gateway-readiness')):
            model = next(g for g in self.models if g['id'] == guide_id)
            for locale, note in notes.items():
                with self.subTest(guide=guide_id, locale=locale):
                    html = guides.render(model, locale, self.models)
                    section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                    self.assertEqual(section.count(note), 1)
                    self.assertEqual(section.count('<article class="card"'), 1)

    def test_apigee_llm_gateway_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness')
        anchor = 'apigee-llm-gateway-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Apigee X', '1-18-0-apigee-11', 'defaultFormat', 'ProxyOperationMode', 'VerifyAPIKey', 'PromptTokenLimit', 'LLMTokenQuota', 'LLM', 'OpenAI', 'Gemini', 'Anthropic', 'llm-proxies-overview', 'insights-dashboard'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                suffix = {'en': '', 'pt': '-pt-br'}.get(locale, '-' + locale)
                destination_file = 'app-network-batch77-oct04' + suffix + '.html'
                destination = '/zion-app-network/' + destination_file + '#azure-ai-gateway-resource-migration-readiness'
                lang = guides.UI[locale]['lang']
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': lang},
                                  {'href': destination, 'hreflang': lang}])
                target_html = (ROOT / destination_file).read_text()
                self.assertEqual(target_html.count('id="azure-ai-gateway-resource-migration-readiness" tabindex="-1"'), 1)
                target_section = target_html.split('id="azure-ai-gateway-resource-migration-readiness"', 1)[1].split('</section>', 1)[0]
                self.assertEqual(Page(target_section).find('a'),
                                 [{'href': target, 'hreflang': lang},
                                  {'href': guides.route(model, locale) + '#' + anchor, 'hreflang': lang}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_databricks_january_2027_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness', 'apigee-llm-gateway-readiness')
        anchor = 'databricks-january-2027-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Azure Databricks', '2027-01-05', '2027-01-15', '2027-01-31', 'UNIFIED_TRACING', 'PAT', 'JSONL', 'content', 'ai_classify', 'ai_extract', 'ai_parse_document', 'array_contains', 'map_contains_key', 'ANSI', 'NULL', 'whats-coming', 'unified-trace-table'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                if locale == 'es':
                    self.assertIn('>Iniciar Discovery gratuito en línea</a>', section)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_dynatrace_ai_observability_evaluations_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness', 'apigee-llm-gateway-readiness', 'databricks-january-2027-readiness', 'snowflake-data-quality-privilege-readiness', 'aws-data-exchange-daas-continuity-readiness', 'apple-developer-id-g2-continuity-readiness', 'dynatrace-account-api-continuity-readiness')
        anchor = 'dynatrace-ai-observability-evaluations-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], ['#' + item for item in (*prior, anchor, 'practice')])
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('OpenLLMetry', 'Traceloop SDK', '2027-01-31', '2027-01-01', 'dt-evals', 'Evaluations', 'OpenInference', 'OpenTelemetry', 'OneAgent', 'Arize AX', 'gen_ai.*', 'end-of-life-announcements', 'evaluate-with-arize-ax'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                if locale == 'es':
                    self.assertIn('>Iniciar Discovery gratuito en línea</a>', section)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_dynatrace_account_api_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness', 'apigee-llm-gateway-readiness', 'databricks-january-2027-readiness', 'snowflake-data-quality-privilege-readiness', 'aws-data-exchange-daas-continuity-readiness', 'apple-developer-id-g2-continuity-readiness')
        anchor = 'dynatrace-account-api-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], ['#' + item for item in (*prior, anchor, 'dynatrace-ai-observability-evaluations-readiness', 'practice')])
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Dynatrace SaaS 1.341', '2026-06-15', '2027-01-11', '/sub/v2', '/sub/v3', 'POST /v1/accounts/AccountUuid/notifications', 'GET /v2/accounts/{accountUuid}/notifications', 'policies/validation', 'policyUuid', 'IAM', 'permissions', 'sprint-341'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                if locale == 'es':
                    self.assertIn('>Iniciar Discovery gratuito en línea</a>', section)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_apple_developer_id_g2_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness', 'apigee-llm-gateway-readiness', 'databricks-january-2027-readiness', 'snowflake-data-quality-privilege-readiness', 'aws-data-exchange-daas-continuity-readiness')
        anchor = 'apple-developer-id-g2-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], ['#' + item for item in (*prior, anchor, 'dynatrace-account-api-continuity-readiness', 'dynatrace-ai-observability-evaluations-readiness', 'practice')])
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Developer ID Application', 'Developer ID Installer', '2027-02-01', 'G2 Sub-CA', 'Xcode 11.4.1', '2031', '.pkg', 'w4atic4c', 'replace-developer-id-certificates'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                if locale == 'es':
                    self.assertIn('>Iniciar Discovery gratuito en línea</a>', section)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_aws_data_exchange_daas_continuity_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness', 'apigee-llm-gateway-readiness', 'databricks-january-2027-readiness', 'snowflake-data-quality-privilege-readiness')
        anchor = 'aws-data-exchange-daas-continuity-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                toc = html.split('<div class="guide-contents">', 1)[1].split('</div>', 1)[0]
                self.assertEqual([a['href'] for a in Page(toc).find('a')], ['#' + item for item in (*prior, anchor, 'apple-developer-id-g2-continuity-readiness', 'dynatrace-account-api-continuity-readiness', 'dynatrace-ai-observability-evaluations-readiness', 'practice')])
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('AWS Data Exchange', '2026-12-15', '2027-01-15', '2028-02-28', 'DaaS', 'Amazon S3', 'Amazon Redshift', 'aws dataexchange', 'data-exchange-end-of-support.html'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                if locale == 'es':
                    self.assertIn('>Iniciar Discovery gratuito en línea</a>', section)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_snowflake_data_quality_privilege_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity', 'azure-pipelines-hosted-image-readiness', 'ibm-cloud-elasticsearch-gen1-readiness', 'splunk-uba-continuity-readiness', 'cloud-sql-mysql-80-extended-support-readiness', 'azure-cli-contract-readiness', 'apigee-llm-gateway-readiness', 'databricks-january-2027-readiness')
        anchor = 'snowflake-data-quality-privilege-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('Snowflake', 'BCR-2471', 'BCR-2472', '2026-12-09', '10.44', 'SNOWFLAKE.PUBLIC', 'EXECUTE DATA METRIC FUNCTION', 'DATA_METRIC_SCHEDULE', 'USAGE', 'OWNERSHIP', 'SELECT', 'EXECUTE AS ROLE', 'DISABLE_EXECUTE_DATA_METRIC_FUNCTION_GRANT_TO_PUBLIC', 'MANAGE DATA QUALITY', 'GRANT ALL', 'CREATE DATABASE', 'bcr-2471', 'bcr-2472'):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                if locale == 'es':
                    self.assertIn('>Iniciar Discovery gratuito en línea</a>', section)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_azure_pipelines_hosted_image_readiness_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        dates = {
            'en': ('17 September 2026', '23 and 30 March', '6 and 13 April 2027', '17 April 2027'),
            'pt': ('17 de setembro de 2026', '23 e 30 de março', '6 e 13 de abril de 2027', '17 de abril de 2027'),
            'es': ('17 de septiembre de 2026', '23 y 30 de marzo', '6 y 13 de abril de 2027', '17 de abril de 2027'),
            'fr': ('17 septembre 2026', '23 et 30 mars', '6 et 13 avril 2027', '17 avril 2027'),
            'de': ('17. September 2026', '23. und 30. März', '6. und 13. April 2027', '17. April 2027'),
        }
        prior = ('incident-evidence', 'controlled-change', 'on-call-planning', 'source-history',
                 'oci-opensearch-continuity', 'opensearch-dls-patch-readiness',
                 'gemini-request-id-readiness', 'lakewatch-explorations-continuity')
        anchor = 'azure-pipelines-hosted-image-readiness'
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual(html.count('href="#' + anchor + '"'), 1)
                self.assertIn('id="' + anchor + '" tabindex="-1" aria-labelledby="' + anchor + '-title"', html)
                section = html.split('id="' + anchor + '"', 1)[1].split('</section>', 1)[0]
                for term in ('ubuntu-22.04', 'ubuntu-latest', 'ubuntu-24.04', 'ubuntu-26.04',
                             'Azure DevOps Services', 'Managed DevOps Pools', '14:00 UTC', '00:00 UTC',
                             'vmImage', 'Agent Specification',
                             'learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted-deprecation-schedule?view=azure-devops',
                             *dates[locale]):
                    self.assertIn(term, section)
                for tag in ('form', 'input', 'button', 'iframe', 'script'):
                    self.assertNotIn('<' + tag, section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for existing in prior:
                    self.assertEqual(html.count('id="' + existing + '"'), 1)
                    self.assertEqual(html.count('href="#' + existing + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)

    def test_lakewatch_explorations_continuity_uses_local_free_discovery(self):
        model = next(g for g in self.models if g['id'] == 'reliability-sre')
        for locale in guides.LOCALES:
            with self.subTest(locale=locale):
                html = guides.render(model, locale, self.models)
                self.assertEqual(html.count('id="lakewatch-explorations-continuity"'), 1)
                self.assertEqual(html.count('href="#lakewatch-explorations-continuity"'), 1)
                section = html.split('id="lakewatch-explorations-continuity"', 1)[1].split('</section>', 1)[0]
                for term in ('2026', '2027', 'Lakewatch Explorations', 'Beta', 'SQL', 'Unity Catalog',
                             'Dynamic', 'Jira', 'ServiceNow', 'Tines', 'webhook', 'serverless',
                             'release-notes/product/2026/december', 'lakewatch/explorations/',
                             'lakewatch/alerts/alert-destinations/'):
                    self.assertIn(term, section)
                self.assertNotIn('<form', section)
                prefix = '' if locale == 'pt' else '/' + locale
                target = guides.ORIGIN + prefix + '/discovery/#dq'
                self.assertEqual(Page(section).find('a'),
                                 [{'href': target, 'hreflang': guides.UI[locale]['lang']}])
                for anchor in ('oci-opensearch-continuity', 'opensearch-dls-patch-readiness', 'gemini-request-id-readiness'):
                    self.assertEqual(html.count('id="' + anchor + '"'), 1)
                self.assertEqual((ROOT / guides.local_path(model, locale)).read_text(), html)


    def test_ibm_support_case_api_continuity_has_local_links_and_no_live_submission(self):
        anchor = "ibm-support-api-continuity"
        notice = "https://cloud.ibm.com/docs/overview?topic=overview-whatsnew"
        api = "https://cloud.ibm.com/docs/apis/support-center/case-management-v2"
        for locale, lang in (("en", "en"), ("pt", "pt-BR"), ("es", "es"), ("fr", "fr"), ("de", "de")):
            with self.subTest(locale=locale):
                suffix = "" if locale == "en" else "-" + locale
                filename = f"app-network-ai-customer-support-2026{suffix}.html"
                source = (ROOT / filename).read_text(encoding="utf-8")
                page = Page(source)
                self.assertEqual(page.find("html"), [{"lang": lang}])
                self.assertIn({"rel": "canonical", "href": f"https://ziontechgroup.com/zion-app-network/{filename}"},
                              page.find("link"))
                self.assertEqual(source.count(f'id="{anchor}"'), 1)
                wrapper = f'<section aria-labelledby="{anchor}">'
                self.assertEqual(source.count(wrapper), 1)
                block = source.split(wrapper, 1)[1].split("</section>", 1)[0]
                section = Page(block)
                self.assertEqual(section.find("h2"), [{"id": anchor, "tabindex": "-1"}])
                for term in ("IBM", "2026", "2027", "V1", "V2", "IAM"):
                    self.assertIn(term, block)
                self.assertEqual(section.find("a"), [
                    {"href": notice, "hreflang": "en"},
                    {"href": api, "hreflang": "en"},
                    {"href": f"/{locale}/discovery/", "hreflang": lang},
                ])
                self.assertEqual(sum(link.get("href", "").endswith("#pilot-acceptance-example")
                                     for link in page.find("a")), 1)
                self.assertEqual(sum(link.get("href", "").endswith("/discovery/#dq")
                                     for link in page.find("a")), 1)
                self.assertEqual(section.find("form") + section.find("input") + section.find("button")
                                 + section.find("script"), [])


if __name__=='__main__':
    unittest.main()
