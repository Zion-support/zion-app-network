import unittest
from pathlib import Path
from html.parser import HTMLParser
import yaml
from liquid import Environment

ROOT = Path(__file__).resolve().parents[1]
DISCOVERY_ROUTES = {
    'en': '/en/discovery/',
    'pt': '/discovery/',
    'es': '/es/discovery/',
    'fr': '/fr/discovery/',
    'de': '/de/discovery/',
}
class Document(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.tags=[]; self.feed(text)
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag,dict(attrs)))
    def attrs(self, tag):
        return [a for t,a in self.tags if t==tag]

class DirectoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout=(ROOT/'_layouts/network_directory.html').read_text()
        cls.template=Environment().from_string(cls.layout)
        cls.pages={loc:yaml.safe_load((ROOT/f'directory-{loc}.html').read_text().split('---',2)[1]) for loc in ['en','pt','es','fr','de']}
    def render(self,page): return self.template.render(page=page)
    def test_all_locales_render_without_liquid_tokens(self):
        for loc,page in self.pages.items():
            with self.subTest(locale=loc):
                html=self.render(page);self.assertNotIn('{{',html);self.assertNotIn('{%',html)
    def test_one_main_and_h1_per_locale(self):
        for page in self.pages.values():
            d=Document(self.render(page)); self.assertEqual(len(d.attrs('main')),1);self.assertEqual(len(d.attrs('h1')),1)
    def test_language_links_and_current_marker(self):
        for page in self.pages.values():
            html = self.render(page)
            language_bar = html.split('<nav class="langbar"', 1)[1].split('</nav>', 1)[0]
            links = Document(language_bar).attrs('a')
            self.assertEqual(len(links), 5)
            self.assertEqual({a['lang'] for a in links},{'en','pt-BR','es','fr','de'})
            self.assertTrue(all(a['lang']==a['hreflang'] for a in links))
            current=[a for a in links if a.get('aria-current')=='page'];self.assertEqual(len(current),1);self.assertEqual(current[0]['lang'],page['lang'])
    def test_directory_section_switches_match_local_focusable_headings_without_scripts(self):
        languages = {'en': 'en', 'pt': 'pt-BR', 'es': 'es', 'fr': 'fr', 'de': 'de'}
        targets = ('resource-paths-title', 'service-planning-title', 'field-documentation-card')
        for locale, page in self.pages.items():
            with self.subTest(locale=locale):
                html = self.render(page)
                doc = Document(html)
                self.assertEqual(doc.attrs('script'), [])
                ids = {h.get('id'): h.get('tabindex') for h in doc.attrs('h2') + doc.attrs('h3')}
                groups = [d for d in doc.attrs('details') if d.get('class') == 'section-languages']
                self.assertEqual([g['data-directory-section'] for g in groups], list(targets))
                for fragment in targets:
                    self.assertEqual(ids[fragment], '-1')
                    group = html.split(f'data-directory-section="{fragment}">', 1)[1].split('</details>', 1)[0]
                    self.assertEqual(Document(group).attrs('a'), [
                        {'lang': tag, 'hreflang': tag, 'href': f'/zion-app-network/directory-{code}.html#{fragment}'}
                        for code, tag in languages.items() if code != locale
                    ])

    def test_canonical_and_alternates_preserved(self):
        for page in self.pages.values():
            links=Document(self.render(page)).attrs('link')
            self.assertEqual([a['href'] for a in links if a.get('rel')=='canonical'],['https://ziontechgroup.com/zion-app-network/directory-'+page['locale']+'.html'])
            self.assertEqual(len([a for a in links if a.get('rel')=='alternate']),6)
    def test_every_nav_has_a_localized_label(self):
        for page in self.pages.values():
            navs=Document(self.render(page)).attrs('nav');self.assertEqual(len(navs),4)
            self.assertTrue(all(a.get('aria-label') for a in navs))
    def test_four_existing_cards_and_five_service_cards(self):
        for page in self.pages.values():
            self.assertEqual(len(Document(self.render(page)).attrs('article')),9)
    def test_scoped_service_content_and_distinct_translations(self):
        self.assertEqual(len({p['services']['heading'] for p in self.pages.values()}),5)
        for page in self.pages.values():
            self.assertEqual(len(page['services']['cards']),5);self.assertTrue(page['services']['note'])
    def test_field_documentation_card_opens_the_same_language_guide(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = 'field-documentation-readiness' + suffix + '.html'
                href = '/zion-app-network/' + name
                cards = page['services']['cards']
                self.assertEqual(cards[2][3], '/zion-app-network/app-network-operations-evidence-checklist-2026' + suffix + '.html#before-work')
                self.assertEqual(cards[3][3], href)
                self.assertTrue(cards[4][3].endswith('#report'))
                html = self.render(page)
                card = Document(html)
                titles = [h for h in card.attrs('h3') if h.get('id') == 'field-documentation-card']
                self.assertEqual(len(titles), 1)
                self.assertEqual(titles[0]['tabindex'], '-1')
                links = [a for a in card.attrs('a') if a.get('class') == 'field-documentation-card-link']
                self.assertEqual(len(links), 1)
                self.assertEqual((links[0]['href'], links[0]['hreflang']), (href + '#pedido-titulo', page['lang']))
                guide = Document((ROOT / name).read_text())
                self.assertEqual(guide.attrs('html')[0]['lang'], page['lang'])
                title = next(h for h in guide.attrs('h2') if h.get('id') == 'pedido-titulo')
                self.assertEqual(title['tabindex'], '-1')
                back = [a for a in guide.attrs('a') if a.get('class') == 'field-documentation-directory-return']
                self.assertEqual(len(back), 1)
                self.assertEqual((back[0]['href'], back[0]['hreflang']),
                                 (f'/zion-app-network/directory-{loc}.html#field-documentation-card', page['lang']))
        for index in (0, 1, 2):
            self.assertEqual(len({p['services']['cards'][3][index] for p in self.pages.values()}), 5)

    def test_field_documentation_card_has_a_local_timestamp_example_after_the_original_guide(self):
        label_by_locale = {"en":"See the example: one test, two dates","pt":"Veja o exemplo: um teste, duas datas","es":"Ver el ejemplo: una prueba, dos fechas","fr":"Voir l’exemple : un test, deux dates","de":"Zum Beispiel: ein Test, zwei Datumsangaben"}
        for locale, page in self.pages.items():
            with self.subTest(locale=locale):
                published = self.render(page)
                card = published.split('<article class="card" aria-labelledby="field-documentation-card">', 1)[1].split('</article>', 1)[0]
                suffix = '' if locale == 'en' else '-' + ('pt-br' if locale == 'pt' else locale)
                filename = f'field-documentation-readiness{suffix}.html'
                destination = '/zion-app-network/' + filename
                guide_class = 'field-documentation-card-link'
                example_class = 'field-documentation-timestamp-link'
                actions = [a for a in Document(card).attrs('a') if a.get('class') in (guide_class, example_class)]
                self.assertEqual(actions, [
                    {'href': destination + '#pedido-titulo', 'class': guide_class, 'hreflang': page['lang']},
                    {'href': destination + '#timestamp-reconciliation-example', 'class': example_class, 'hreflang': page['lang']},
                ])
                self.assertEqual(page['services']['field_documentation_timestamp_label'], label_by_locale[locale])
                self.assertIn(label_by_locale[locale], card)
                self.assertEqual(len(page['services']['cards']), 5)
                example = Document((ROOT / filename).read_text(encoding='utf-8'))
                self.assertEqual(example.attrs('html')[0]['lang'], page['lang'])
                section = [a for a in example.attrs('section') if a.get('id') == 'timestamp-reconciliation-example']
                self.assertEqual(len(section), 1)
                self.assertEqual(section[0].get('tabindex'), '-1')

    def test_field_documentation_photo_restriction_follows_both_original_links(self):
        labels = {
            "en": "Fictional example: photography is not permitted",
            "pt": "Exemplo fictício: o local não permite fotografar",
            "es": "Ejemplo ficticio: no se permite fotografiar",
            "fr": "Exemple fictif : les photos sont interdites",
            "de": "Fiktives Beispiel: Fotografieren ist nicht erlaubt",
        }
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                html = self.render(page)
                card = html.split('<article class="card" aria-labelledby="field-documentation-card">', 1)[1].split('</article>', 1)[0]
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = f'field-documentation-readiness{suffix}.html'
                base = '/zion-app-network/' + name
                actions = [a for a in Document(card).attrs('a') if a.get('href', '').startswith(base)]
                self.assertEqual(actions, [
                    {'href': base + '#pedido-titulo', 'class': 'field-documentation-card-link',
                     'hreflang': page['lang']},
                    {'href': base + '#timestamp-reconciliation-example', 'class': 'field-documentation-timestamp-link',
                     'hreflang': page['lang']},
                    {'href': base + '#photo-restriction', 'class': 'field-documentation-photo-link',
                     'hreflang': page['lang']},
                ])
                self.assertEqual(page['services']['field_documentation_photo_restriction_label'], labels[loc])
                self.assertIn(f'>{labels[loc]}</a>', card)
                self.assertEqual(len([a for a in Document(html).attrs('a')
                                      if a.get('class') == 'field-documentation-photo-link']), 1)
                source = (ROOT / name).read_text(encoding='utf-8')
                destination = Document(source)
                self.assertEqual(destination.attrs('html')[0]['lang'], page['lang'])
                sections = [a for a in destination.attrs('section') if a.get('id') == 'photo-restriction']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0]['tabindex'], '-1')
                self.assertEqual(sections[0]['aria-labelledby'], 'photo-restriction-title')
                example = source.split('id="photo-restriction"', 1)[1].split('</section>', 1)[0]
                self.assertIn('P-04', example)
                self.assertFalse(any(Document(example).attrs(tag) for tag in
                                     ('form', 'input', 'select', 'textarea', 'button')))

    def test_reversible_experiment_opens_the_localized_planner(self):
        expected = {
            'en': '/en/automation-pilot-planner/',
            'pt': '/automation-pilot-planner/',
            'es': '/es/automation-pilot-planner/',
            'fr': '/fr/automation-pilot-planner/',
            'de': '/de/automation-pilot-planner/',
        }
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                route = expected[loc]
                self.assertEqual(page['routes'][1], route)
                links = Document(self.render(page)).attrs('a')
                self.assertEqual([a.get('href') for a in links].count(route), 1)
                if loc != 'pt':
                    self.assertNotIn('/automation-pilot-planner/' + loc + '/',
                                     [a.get('href') for a in links])

    def test_reversible_experiment_link_names_the_resource_format(self):
        labels = {
            'en': 'Plan a 30-day pilot',
            'pt': 'Planeje um piloto de 30 dias',
            'es': 'Planifica un piloto de 30 días',
            'fr': 'Préparez un pilote de 30 jours',
            'de': 'Pilotprojekt für 30 Tage planen',
        }
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                self.assertEqual(page['cards'][1][2], labels[loc])
                self.assertIn('">' + labels[loc] + '</a>', self.render(page))

    def test_visit_and_evidence_cards_render_distinct_local_checklists(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                handoff = '/zion-app-network/field-visit-handoff-2026' + suffix + '.html#checklist-title'
                evidence = '/zion-app-network/app-network-operations-evidence-checklist-2026' + suffix + '.html#before-work'
                self.assertEqual(page['routes'][3], handoff)
                self.assertEqual(page['services']['cards'][2][3], evidence)
                links = [a['href'] for a in Document(self.render(page)).attrs('a')]
                self.assertEqual(links.count(handoff), 1)
                self.assertEqual(links.count(evidence), 1)
                self.assertNotIn(evidence.split('#', 1)[0], links)
                guide = Document((ROOT / evidence.split('/')[-1].split('#', 1)[0]).read_text())
                self.assertEqual(guide.attrs('html')[0]['lang'], page['lang'])
                heading = [h for h in guide.attrs('h2') if h.get('id') == 'before-work']
                self.assertEqual(heading, [{'id': 'before-work', 'tabindex': '-1'}])
                back = f'/zion-app-network/directory-{loc}.html#service-planning-title'
                self.assertEqual([a for a in guide.attrs('a') if a.get('href') == back],
                                 [{'href': back, 'hreflang': page['lang']}])
    def test_field_preparation_card_opens_the_local_late_po_example_after_the_checklist(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = f'app-network-operations-evidence-checklist-2026{suffix}.html'
                base = '/zion-app-network/' + name
                rendered = self.render(page)
                card, = (part for part in rendered.split('</article>') if f'href="{base}#before-work"' in part)
                self.assertEqual(Document(card).attrs('a'), [
                    {'href': base + '#before-work'},
                    {'href': base + '#late-po-window-example', 'class': 'field-preparation-late-po-link',
                     'hreflang': page['lang']},
                ])
                self.assertEqual(len([a for a in Document(rendered).attrs('a')
                                      if a.get('class') == 'field-preparation-late-po-link']), 1)
                source = (ROOT / name).read_text(encoding='utf-8')
                guide = Document(source)
                self.assertEqual(guide.attrs('html')[0]['lang'], page['lang'])
                self.assertEqual([h for h in guide.attrs('h3') if h.get('id') == 'late-po-window-example'],
                                 [{'id': 'late-po-window-example', 'tabindex': '-1'}])
                copy = source.split('id="late-po-window-example" tabindex="-1">', 1)[1].split('</h3>', 1)[0]
                self.assertEqual(page['services']['late_po_window_example_label'], copy)
                self.assertIn(f'>{copy}</a>', card)
                segment = source.split('id="late-po-window-example"', 1)[1].split('</div>', 1)[0]
                self.assertFalse(any(Document(segment).attrs(tag) for tag in
                                     ('form', 'input', 'select', 'textarea', 'button', 'script', 'iframe')))
        self.assertEqual(len({p['services']['late_po_window_example_label'] for p in self.pages.values()}), 5)

    def test_field_closeout_links_have_same_language_and_report_section(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = 'field-service-completion-pack-2026' + suffix + '.html'
                href = '/zion-app-network/' + name + '#report'
                links = [a.get('href') for a in Document(self.render(page)).attrs('a')]
                self.assertEqual(links.count(href), 1)
                self.assertEqual(page['services']['cards'][-1][3], href)
                target = Document((ROOT / name).read_text())
                self.assertEqual(target.attrs('html')[0]['lang'], page['lang'])
                self.assertEqual(len([a for a in target.attrs('section') if a.get('id') == 'report']), 1)
        for index in (0, 1, 2):
            self.assertEqual(len({p['services']['cards'][-1][index] for p in self.pages.values()}), 5)

    def test_field_closeout_card_opens_the_local_rollback_example_after_the_report(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = f'field-service-completion-pack-2026{suffix}.html'
                base = '/zion-app-network/' + name
                html = self.render(page)
                cards = [part for part in html.split('</article>') if f'href="{base}#report"' in part]
                self.assertEqual(len(cards), 1)
                self.assertEqual(Document(cards[0]).attrs('a'), [
                    {'href': base + '#report'},
                    {'href': base + '#rollback-example', 'class': 'field-closeout-rollback-link',
                     'hreflang': page['lang']},
                    {'href': base + '#signed-report-correction', 'class': 'field-closeout-correction-link',
                     'hreflang': page['lang']},
                ])
                copy = page['services']['field_completion_rollback_label']
                self.assertIn(f'>{copy}</a>', cards[0])
                target = Document((ROOT / name).read_text(encoding='utf-8'))
                self.assertEqual(target.attrs('html')[0]['lang'], page['lang'])
                sections = [a for a in target.attrs('section') if a.get('id') == 'rollback-example']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0]['tabindex'], '-1')
        self.assertEqual(len({p['services']['field_completion_rollback_label']
                              for p in self.pages.values()}), 5)

    def test_field_closeout_preserves_signed_report_correction_example(self):
        labels = {
            'en': 'Fictional example: correcting a photo reference after sign-off',
            'pt': 'Exemplo fictício: corrigir a referência de uma foto após a assinatura',
            'es': 'Ejemplo ficticio: corregir la referencia de una foto tras la firma',
            'fr': 'Exemple fictif : corriger la référence d’une photo après signature',
            'de': 'Fiktives Beispiel: einen Fotoverweis nach der Unterschrift korrigieren',
        }
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = f'field-service-completion-pack-2026{suffix}.html'
                base = '/zion-app-network/' + name
                rendered = self.render(page)
                card, = (part for part in rendered.split('</article>') if f'href="{base}#report"' in part)
                self.assertEqual(page['services']['field_completion_signed_correction_label'], labels[loc])
                self.assertIn(f'>{labels[loc]}</a>', card)
                self.assertEqual(len([a for a in Document(rendered).attrs('a')
                                      if a.get('class') == 'field-closeout-correction-link']), 1)
                source = (ROOT / name).read_text(encoding='utf-8')
                target = Document(source)
                self.assertEqual(target.attrs('html')[0]['lang'], page['lang'])
                headings = [a for a in target.attrs('h2') if a.get('id') == 'signed-report-correction']
                self.assertEqual(len(headings), 1)
                self.assertEqual(headings[0]['tabindex'], '-1')
                segment = source.split('id="signed-report-correction"', 1)[1].split('</section>', 1)[0]
                self.assertIn('DEMO-41', segment)
                self.assertIn('F-08', segment)
                self.assertFalse(any(Document(segment).attrs(tag) for tag in
                                     ('form', 'input', 'select', 'textarea', 'button')))



    def test_lifecycle_card_opens_the_local_availability_example_after_the_original_guide(self):
        labels = {
            'en': 'Fictional example: cover a 10-day gap without assuming availability',
            'pt': 'Exemplo fictício: cubra 10 dias sem presumir disponibilidade',
            'es': 'Ejemplo ficticio: cubra 10 días sin dar por hecha la disponibilidad',
            'fr': 'Exemple fictif : couvrir 10 jours sans présumer de la disponibilité',
            'de': 'Fiktives Beispiel: 10 Tage überbrücken, ohne Verfügbarkeit anzunehmen',
        }
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = f'equipment-lifecycle-decision-guide-2026{suffix}.html'
                base = '/zion-app-network/' + name
                rendered = self.render(page)
                planning = rendered.split('<section aria-labelledby="service-planning-title">', 1)[1].split('</section>', 1)[0]
                cards = [part for part in planning.split('<article class="card"') if f'href="{base}"' in part]
                self.assertEqual(len(cards), 1)
                card = cards[0].split('</article>', 1)[0]
                self.assertEqual(page['services']['cards'][1][3], base)
                self.assertEqual(Document(card).attrs('a'), [
                    {'href': base},
                    {'href': base + '#equipment-availability-example',
                     'class': 'lifecycle-availability-example-link', 'hreflang': page['lang']},
                ])
                self.assertEqual(page['services']['lifecycle_availability_example_label'], labels[loc])
                self.assertIn(f'>{labels[loc]}</a>', card)
                self.assertEqual(len([a for a in Document(rendered).attrs('a')
                                      if a.get('class') == 'lifecycle-availability-example-link']), 1)
                source = (ROOT / name).read_text(encoding='utf-8')
                target = Document(source)
                self.assertEqual(target.attrs('html')[0]['lang'], page['lang'])
                sections = [a for a in target.attrs('section') if a.get('id') == 'equipment-availability-example']
                self.assertEqual(len(sections), 1)
                self.assertEqual(sections[0]['tabindex'], '-1')
                self.assertIn(f'directory-{loc}.html#service-planning-title', [a.get('href') for a in target.attrs('a')])

    def test_footer_hub_returns_to_the_current_local_app_network(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                html = self.render(page)
                footer = html.split('<footer>', 1)[1].split('</footer>', 1)[0]
                links = Document(footer).attrs('a')
                href = '/zion-app-network/' + ('' if loc == 'en' else f'home-{loc}.html')
                self.assertEqual(links[0]['href'], href)
                self.assertIn(page['nav'][7], footer.split('</a>', 1)[0])
                self.assertNotIn('/zion-app-network/#start-here-', footer)

    def test_footer_catalog_opens_the_current_localized_starting_section(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = f'catalog-navigation{suffix}.html'
                anchor = f'start-here-{loc}'
                footer = self.render(page).split('<footer>', 1)[1].split('</footer>', 1)[0]
                links = Document(footer).attrs('a')
                self.assertEqual(links[1]['href'], f'/zion-app-network/{name}#{anchor}')
                self.assertNotIn('CATALOG-NAVIGATION.html', footer)
                target = (ROOT / name).read_text(encoding='utf-8')
                self.assertEqual(Document(target).attrs('html')[0]['lang'], page['lang'])
                self.assertEqual([s.get('id') for s in Document(target).attrs('section')].count(anchor), 1)
                starting = target.split(f'id="{anchor}"', 1)[1].split('</section>', 1)[0]
                self.assertIn('#pilot-privacy-title', starting)
                self.assertIn('discovery-app-paths.html', starting)

    def test_footer_network_guide_uses_the_existing_localized_start_page(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                suffix = '' if loc == 'en' else '-' + ('pt-br' if loc == 'pt' else loc)
                name = 'app-network-start-here-2026' + suffix + '.html'
                href = '/zion-app-network/' + name
                hrefs = [a.get('href') for a in Document(self.render(page)).attrs('a')]
                self.assertEqual(hrefs.count(href), 2)  # header and footer
                self.assertNotIn(page['prefix'] + 'apps/network-start-here.html', hrefs)
                self.assertEqual(Document((ROOT / name).read_text()).attrs('html')[0]['lang'], page['lang'])

    def test_discovery_link_is_localized(self):
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                links = Document(self.render(page)).attrs('a')
                hrefs = [a.get('href') for a in links]
                discovery_links = [href for href in hrefs if href and href.endswith('/discovery/')]
                self.assertEqual(discovery_links, [DISCOVERY_ROUTES[loc]] * 3)
    def test_homepage_links_and_featured_section_use_the_selected_language(self):
        expected_home = {'en': '/en/', 'pt': '/pt/', 'es': '/es/', 'fr': '/fr/', 'de': '/de/'}
        for loc, page in self.pages.items():
            with self.subTest(locale=loc):
                links = Document(self.render(page)).attrs('a')
                hrefs = [a.get('href') for a in links]
                home = expected_home[loc]
                self.assertEqual(hrefs.count(home), 2)
                self.assertEqual(hrefs.count(home + '#app-paths-home'), 1)
                self.assertNotIn('/', hrefs)
                self.assertNotIn('/#app-paths-home', hrefs)

    def test_core_navigation_keeps_the_selected_language(self):
        for loc,page in self.pages.items():
            suffix='' if loc=='en' else '-'+('pt-br' if loc=='pt' else loc)
            catalog_routes = {
                'en': '/apps-network/', 'pt': '/pt/apps-network/',
                'es': '/es/apps-network/', 'fr': '/fr/apps-network/', 'de': '/de/apps-network/',
            }
            wanted={page['home'],catalog_routes[loc],DISCOVERY_ROUTES[loc],
                    '/zion-app-network/app-network-start-here-2026'+suffix+'.html',
                    '/zion-app-network/app-selection-evidence-scorecard-2026'+suffix+'.html',
                    '/zion-app-network/catalog-navigation'+suffix+'.html'}
            class Primary(HTMLParser):
                def __init__(self,text):
                    super().__init__();self.active=False;self.links=[];self.feed(text)
                def handle_starttag(self,tag,attrs):
                    a=dict(attrs)
                    if tag=='nav':self.active='primary' in a.get('class','').split()
                    if tag=='a' and self.active:self.links.append(a.get('href'))
                def handle_endtag(self,tag):
                    if tag=='nav':self.active=False
            with self.subTest(locale=loc):
                actual = Primary(self.render(page)).links
                self.assertEqual(set(actual), wanted)
                self.assertEqual(len(actual), len(wanted))
    def test_new_directory_copy_has_complete_locale_parity(self):
        fields={'label','start_label','apps_label','scorecard_label','collections_label','resources_heading',
                'resources_intro','intents','start_route','scorecard_route','collections_route'}
        for loc,page in self.pages.items():
            with self.subTest(locale=loc):
                self.assertEqual(set(page['entry']),fields)
                self.assertTrue(all(page['entry'][k] for k in fields))
                self.assertEqual(len(page['entry']['intents']),len(page['cards']))
                self.assertEqual(len(page['steps']),4)
        for field in ['label','start_label','apps_label','scorecard_label','collections_label','resources_heading','resources_intro']:
            for loc,page in self.pages.items():
                if loc!='en':self.assertNotEqual(page['entry'][field],self.pages['en']['entry'][field])
        for index in range(4):
            self.assertEqual(len({p['steps'][index] for p in self.pages.values()}),5)
    def test_new_navigation_copy_is_escaped(self):
        import copy
        page=copy.deepcopy(self.pages['en']);page['entry']['start_label']='<img src=x onerror=alert(1)>'
        html=self.render(page);self.assertIn('&lt;img',html);self.assertEqual(Document(html).attrs('img'),[])
    def test_no_forms_scripts_or_checkout_added(self):
        for page in self.pages.values():
            d=Document(self.render(page));self.assertEqual(d.attrs('form'),[]);self.assertEqual(d.attrs('script'),[])
            self.assertFalse(any('stripe' in a.get('href','').lower() for a in d.attrs('a')))
    def test_malicious_content_is_escaped(self):
        import copy
        page=copy.deepcopy(self.pages['en']);page['services']['heading']='<script>alert(1)</script>'
        html=self.render(page);self.assertIn('&lt;script&gt;',html);self.assertEqual(Document(html).attrs('script'),[])
    def test_missing_optional_services_does_not_add_empty_section(self):
        import copy
        page=copy.deepcopy(self.pages['en']);del page['services']
        html=self.render(page);self.assertNotIn('id="service-planning-title"',html);self.assertEqual(len(Document(html).attrs('main')),1)
class ProjectFinderSearchLabelsTests(unittest.TestCase):
    def test_warranty_lens_has_searchable_context_in_every_language(self):
        from json import loads
        def data(name):
            return loads((ROOT / f'_data/{name}.json').read_text())

        copy = data('finder_copy')
        labels = data('project_search_labels')
        self.assertEqual(set(labels), {'warranty-lens'})
        template = Environment().from_string((ROOT / '_layouts/project_finder.html').read_text())
        project_index = data('project_map')
        projects = {slug: project_index[slug] for slug in ('warranty-lens', 'depot-stock-balancer')}
        ui = data('guide-ui')
        site = {'data': {'guide-ui': ui, 'project_map': projects, 'finder_copy': copy,
                         'project_search_labels': labels, 'collection_index': [],
                         'project_briefs': {'ui': {}}, 'field_calculators': {}}}
        terms = {'en': 'warranty', 'pt': 'garantia', 'es': 'garantía',
                 'fr': 'garantie', 'de': 'garantie'}
        for code, term in terms.items():
            with self.subTest(locale=code):
                lang = ui[code]['lang']
                html = template.render(site=site, page={'locale': code, 'lang': lang})
                card = html.split('id="p-warranty-lens"', 1)[1].split('</article>', 1)[0]
                link = Document(card).attrs('a')[0]
                self.assertEqual((link['href'], link['hreflang']), (f'/{code}/warranty-lens/', lang))
                self.assertIn('>Warranty Lens</a>', card)
                text = labels['warranty-lens'][code]
                self.assertIn(term, text.casefold())
                searchable = f'<span class="original" lang="{lang}">{text}</span>'
                self.assertIn(searchable, card)
                self.assertEqual(html.count(searchable), 1)

class SharedQueueExampleTests(unittest.TestCase):
    def test_case_renders_one_localized_example_and_focusable_equipment_link(self):
        import json

        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        site = {"data": {
            name: json.loads((ROOT / "_data" / f"{name}.json").read_text(encoding="utf-8"))
            for name in ("guide-ui", "project_briefs", "work_cases", "finder_copy")
        }}
        story = site["data"]["work_cases"]["agents"]
        template = Environment().from_string(layout)
        locales = {"en": "", "pt": "-pt-br", "es": "-es", "fr": "-fr", "de": "-de"}
        for locale, suffix in locales.items():
            with self.subTest(locale=locale):
                lang = site["data"]["guide-ui"][locale]["lang"]
                html = template.render(page={"locale": locale}, site=site)
                case = html.split('<section id="agents"', 1)[1].split("</section>", 1)[0]
                self.assertIn("<p data-shared-queue-example>", case)
                self.assertIn(story["result"][locale], case)
                self.assertIn("12", case)
                self.assertIn("21", case)
                target = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                links = [a for a in Document(case).attrs("a") if "data-shared-queue-quote" in a]
                self.assertEqual(len(links), 1)
                self.assertEqual(links[0]["hreflang"], lang)
                self.assertEqual(links[0]["href"], "/zion-app-network/" + target + "#equipment-purchase-lot")
                self.assertIn(story["partialLotLabel"][locale], case)
                destination = (ROOT / target).read_text(encoding="utf-8")
                self.assertIn(f'<html lang="{lang}">', destination)
                self.assertIn('id="equipment-purchase-lot" tabindex="-1"', destination)
                lot = destination.split('id="equipment-purchase-lot"', 1)[1].split("</section>", 1)[0]
                back = [link for link in Document(lot).attrs("a")
                        if link.get("class") == "purchase-lot-shared-queue"]
                self.assertEqual(len(back), 1)
                self.assertEqual(back[0]["href"], f"/zion-app-network/cases-{locale}.html#agents")
                self.assertEqual(back[0]["hreflang"], lang)
                self.assertIn('<section id="agents" class="card" tabindex="-1">', html)


class StandaloneSupportAppLocaleTests(unittest.TestCase):
    def test_knowledge_gap_finder_uses_the_published_language_route(self):
        from test_project_finder import DATA, Links

        template = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        refs = [project for row in DATA["collection_index"] for project in row["projects"]
                if project.get("en", project.get("base"))["url"] == "/knowledge-gap-finder/"]
        self.assertEqual(len(refs), 2)
        self.assertEqual(refs[0], refs[1])
        for locale, ui in DATA["guide-ui"].items():
            with self.subTest(locale=locale):
                source = (ROOT / f"projects-{locale}.html").read_text()
                page = yaml.safe_load(source.split("---")[1])
                html = template.render(site={"data": DATA}, page=page)
                finder = Links(html)
                suffix = "" if locale == "en" else f"{locale}/"
                path = "/knowledge-gap-finder/" + suffix
                self.assertEqual(finder.projects["p-knowledge-gap-finder"], (path, ui["lang"]))
                self.assertEqual(refs[0][locale]["url"], path)


class VendorComparatorLocaleTests(unittest.TestCase):
    def test_vendor_comparator_uses_the_published_language_route(self):
        from test_project_finder import DATA, Links

        entries = [item for row in DATA["collection_index"] for item in row["projects"]
                   if (item.get("base") or item["en"])["url"] == "/ai-vendor-comparator/"]
        self.assertEqual(len(entries), 1)
        template = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        for locale, ui in DATA["guide-ui"].items():
            with self.subTest(locale=locale):
                front_matter = (ROOT / f"projects-{locale}.html").read_text().split("---")[1]
                html = template.render(site={"data": DATA}, page=yaml.safe_load(front_matter))
                finder = Links(html)
                route = "/ai-vendor-comparator/" + ("" if locale == "en" else f"{locale}/")
                self.assertEqual(finder.projects["p-ai-vendor-comparator"], (route, ui["lang"]))
                self.assertEqual(entries[0][locale]["url"], route)


class StandaloneSeoOptimizerLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_seo_optimizer(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": ("", "Basic on-page SEO checks (no ranking prediction)"),
            "pt": ("pt/", "Verificações básicas de SEO na página (sem prever posicionamento)"),
            "es": ("es/", "Comprobaciones básicas de SEO en la página (sin predecir posiciones)"),
            "fr": ("fr/", "Vérifications SEO de base sur la page (sans prédire le classement)"),
            "de": ("de/", "Einfache Onpage-SEO-Prüfung (keine Rankingprognose)"),
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Marketing and languages")
        for locale, (suffix, label) in cases.items():
            with self.subTest(locale=locale):
                route = "/seo-content-optimizer/" + suffix
                expected_lang = DATA["guide-ui"][locale]["lang"]
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual(Document(details).attrs("a")[-1]["href"], route)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                self.assertEqual(Links(page).projects["p-seo-content-optimizer"], (route, expected_lang))

class StandaloneAssetTrackerLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_asset_tracker(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": ("", "Fictional asset renewal example"),
            "pt": ("pt/", "Exemplo fictício de renovação de ativos"),
            "es": ("es/", "Ejemplo ficticio de renovación de activos"),
            "fr": ("fr/", "Exemple fictif de renouvellement des actifs"),
            "de": ("de/", "Fiktives Beispiel zur Erneuerung von IT-Assets"),
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Field services and suppliers")
        for locale, (suffix, label) in cases.items():
            with self.subTest(locale=locale):
                route = "/it-asset-lifecycle-tracker/" + suffix
                expected_lang = DATA["guide-ui"][locale]["lang"]
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 8)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                self.assertEqual(Links(page).projects["p-it-asset-lifecycle-tracker"], (route, expected_lang))

class StandaloneProposalReviewLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_proposal_review(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": ("", "Fictional proposal review checklist"),
            "pt": ("pt/", "Lista fictícia de revisão de propostas"),
            "es": ("es/", "Lista ficticia de revisión de propuestas"),
            "fr": ("fr/", "Liste de relecture d’une proposition fictive"),
            "de": ("de/", "Checkliste zur Prüfung eines fiktiven Angebots"),
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Service and sales")
        for locale, (suffix, label) in cases.items():
            with self.subTest(locale=locale):
                route = "/proposal-builder-ai/" + suffix
                expected_lang = DATA["guide-ui"][locale]["lang"]
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 7)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                self.assertEqual(Links(page).projects["p-proposal-builder-ai"], (route, expected_lang))

class StandaloneCloudBudgetReviewLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_cloud_budget_review(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": ("", "Fictional cloud budget review"),
            "pt": ("pt/", "Revisão fictícia de orçamento de nuvem"),
            "es": ("es/", "Revisión ficticia de un presupuesto de nube"),
            "fr": ("fr/", "Revue fictive d’un budget cloud"),
            "de": ("de/", "Fiktive Prüfung eines Cloud-Budgets"),
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Pilots, costs and reporting")
        for locale, (suffix, label) in cases.items():
            with self.subTest(locale=locale):
                route = "/cloud-budget-guard/" + suffix
                expected_lang = DATA["guide-ui"][locale]["lang"]
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 7)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                self.assertEqual(Links(page).projects["p-cloud-budget-guard"], (route, expected_lang))

class StandaloneDispatchPlanningGuideLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_dispatch_planning_guide(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": ("", "Original dispatch planning guide"),
            "pt": ("pt/", "Guia original de planejamento de visitas técnicas"),
            "es": ("es/", "Guía original para planificar visitas técnicas"),
            "fr": ("fr/", "Guide original de planification des interventions"),
            "de": ("de/", "Originalleitfaden zur Planung von Technikeinsätzen"),
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Field services and suppliers")
        for locale, (_, label) in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                route = "/smart-dispatch-optimizer/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 9)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                main_link = route if locale == "en" else f"/zion-app-network/field/{locale}/smart-dispatch-optimizer.html"
                self.assertEqual(Links(page).projects["p-smart-dispatch-optimizer"], (main_link, expected_lang))
                row = page.split('id="p-smart-dispatch-optimizer"', 1)[1].split("</article>", 1)[0]
                links = [a for a in Document(row).attrs("a") if a.get("class") == "standalone-guide"]
                expected = [] if locale == "en" else [{"class": "standalone-guide", "href": route, "hreflang": expected_lang}]
                self.assertEqual(links, expected)

class StandaloneTicketTriageLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_triage_example(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Original example: field ticket triage",
            "pt": "Exemplo original de triagem de chamados de campo",
            "es": "Ejemplo original de clasificación de incidencias de campo",
            "fr": "Exemple original de tri des tickets terrain",
            "de": "Originalbeispiel zur Sichtung von Außendienst-Tickets"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Service and sales")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/ticket-triage-ai/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#triage-example"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 8)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                main_link = original if locale == "en" else f"/zion-app-network/field/{locale}/ticket-triage-ai.html"
                self.assertEqual(Links(page).projects["p-ticket-triage-ai"], (main_link, expected_lang))
                row = page.split('id="p-ticket-triage-ai"', 1)[1].split("</article>", 1)[0]
                links = [a for a in Document(row).attrs("a") if a.get("class") == "standalone-guide"]
                expected = [] if locale == "en" else [{"class": "standalone-guide", "href": route, "hreflang": expected_lang}]
                self.assertEqual(links, expected)

class StandaloneRmaExampleLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_rma_example(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Fictional RMA case in the original guide",
            "pt": "Exemplo fictício de devolução (RMA) no guia original",
            "es": "Caso ficticio de devolución (RMA) en la guía original",
            "fr": "Cas fictif de retour (RMA) dans le guide d’origine",
            "de": "Fiktiver Rücksendefall (RMA) im Originalleitfaden"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Field services and suppliers")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/zion-ai-rma-tracker/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#rma-example"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 10)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                main_link = f"/{locale}/zion-ai-rma-tracker/"
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-zion-ai-rma-tracker"], (main_link, expected_lang))
                self.assertIn(main_link + "#task-example", parsed.examples)
                row = page.split('id="p-zion-ai-rma-tracker"', 1)[1].split("</article>", 1)[0]
                links = [a for a in Document(row).attrs("a") if a.get("class") == "standalone-guide"]
                expected = [{"class": "standalone-guide", "href": route, "hreflang": expected_lang}]
                self.assertEqual(links, expected)

class StandaloneSiteSurveyChecklistLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_site_survey_checklist(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Replacement-part visit checklist",
            "pt": "Checklist para visita de substituição de peça",
            "es": "Lista de control para una visita de sustitución de pieza",
            "fr": "Liste de contrôle pour une visite de remplacement de pièce",
            "de": "Checkliste für den Austausch eines Ersatzteils"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Field services and suppliers")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/zion-ai-site-survey-planner/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#visit-checklist"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 11)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                main_link = f"/{locale}/zion-ai-site-survey-planner/"
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-zion-ai-site-survey-planner"], (main_link, expected_lang))
                self.assertIn(main_link + "#task-example", parsed.examples)
                row = page.split('id="p-zion-ai-site-survey-planner"', 1)[1].split("</article>", 1)[0]
                links = [a for a in Document(row).attrs("a") if a.get("class") == "standalone-guide"]
                expected = [{"class": "standalone-guide", "href": route, "hreflang": expected_lang}]
                self.assertEqual(links, expected)

class StandaloneContractObligationLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_contract_obligation_review(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Fictional contract obligation review",
            "pt": "Revisão de obrigações contratuais fictícias",
            "es": "Revisión de obligaciones contractuales ficticias",
            "fr": "Revue d’obligations contractuelles fictives",
            "de": "Fiktive Prüfung von Vertragsverpflichtungen"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Governance and assurance")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/contract-obligation-tracker/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#obligation-example"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 6)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-contract-obligation-tracker"], (original, expected_lang))
                row = page.split('id="p-contract-obligation-tracker"', 1)[1].split("</article>", 1)[0]
                links = Document(row).attrs("a")
                self.assertFalse(any(link.get("class") == "standalone-guide" for link in links))


class StandaloneProcurementScopeExampleTests(unittest.TestCase):
    def test_finder_links_to_the_local_quote_scope_example_without_replacing_primary(self):
        from test_project_finder import DATA, Links

        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        labels = {
            "en": "Fictional example: compare quotes with the same scope",
            "pt": "Exemplo fictício: compare propostas com o mesmo escopo",
            "es": "Ejemplo ficticio: compara ofertas con el mismo alcance",
            "fr": "Exemple fictif : comparez des offres à périmètre identique",
            "de": "Fiktives Beispiel: Angebote mit demselben Leistungsumfang vergleichen",
        }
        slug = "p-ai-procurement-copilot"
        primary = "/ai-procurement-copilot/"
        for code, label in labels.items():
            with self.subTest(locale=code):
                lang = DATA["guide-ui"][code]["lang"]
                route = primary + ("" if code == "en" else f"index-{lang.lower()}.html") + "#scope-example"
                meta = yaml.safe_load((ROOT / f"projects-{code}.html").read_text().split("---")[1])
                html = finder.render(page=meta, site={"data": DATA})
                projects = Links(html).projects
                self.assertEqual(len(projects), len(DATA["project_map"]))
                self.assertEqual(projects[slug], (primary, "en"))
                section = html.split(f'id="{slug}"', 1)[1].split("</article>", 1)[0]
                links = Document(section).attrs("a")
                self.assertEqual([a for a in links if a.get("class") == "standalone-guide"], [
                    {"class": "standalone-guide", "href": route, "hreflang": lang},
                ])
                self.assertIn(f'>{label}</a>', section)
                self.assertFalse(any("sample" in a.get("class", "").split() for a in links))
                self.assertEqual(html.count(f'href="{route}"'), 1)


class StandaloneVendorQualificationExampleLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_vendor_qualification_example(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Fictional supplier qualification example",
            "pt": "Exemplo fictício de qualificação de fornecedores",
            "es": "Ejemplo ficticio de cualificación de proveedores",
            "fr": "Exemple fictif de qualification de fournisseurs",
            "de": "Fiktives Beispiel zur Lieferantenqualifizierung"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Field services and suppliers")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/vendor-onboarding-copilot/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#onboarding-example"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 12)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                main_link = "/vendor-onboarding-copilot/"
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-vendor-onboarding-copilot"], (main_link, "en"))
                row = page.split('id="p-vendor-onboarding-copilot"', 1)[1].split("</article>", 1)[0]
                links = [a for a in Document(row).attrs("a") if a.get("class") == "standalone-guide"]
                expected = [{"class": "standalone-guide", "href": route, "hreflang": expected_lang}]
                self.assertEqual(links, expected)

class StandaloneSlaWorkloadCalculatorLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_sla_workload_calculator(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Illustrative workload calculator",
            "pt": "Calculadora ilustrativa de carga de trabalho",
            "es": "Calculadora ilustrativa de carga de trabajo",
            "fr": "Calculateur illustratif de charge de travail",
            "de": "Beispielrechner für die Arbeitslast"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Service and sales")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/sla-risk-forecaster/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#workload-calculator"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 9)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                main_link = "/sla-risk-forecaster/" if locale == "en" else f"/zion-app-network/field/{locale}/sla-risk-forecaster.html"
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-sla-risk-forecaster"], (main_link, expected_lang))
                row = page.split('id="p-sla-risk-forecaster"', 1)[1].split("</article>", 1)[0]
                links = [a for a in Document(row).attrs("a") if a.get("class") == "standalone-guide"]
                expected = [{"class": "standalone-guide", "href": route, "hreflang": expected_lang}]
                self.assertEqual(links, expected)

class StandaloneLlmCostComparisonLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_llm_cost_comparison(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Illustrative 30-day model cost comparison",
            "pt": "Comparação ilustrativa de custos de modelos em 30 dias",
            "es": "Comparación ilustrativa de costes de modelos en 30 días",
            "fr": "Comparaison indicative des coûts des modèles sur 30 jours",
            "de": "Beispielhafter Modellkostenvergleich über 30 Tage"
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Pilots, costs and reporting")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/llm-cost-optimizer/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#cost-comparison"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 8)
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-llm-cost-optimizer"], (original, expected_lang))
                row = page.split('id="p-llm-cost-optimizer"', 1)[1].split("</article>", 1)[0]
                links = Document(row).attrs("a")
                self.assertFalse(any(link.get("class") == "standalone-guide" for link in links))



class StandaloneStagedRolloutEvidenceTests(unittest.TestCase):
    def test_directory_and_finder_open_the_same_local_deployment_guardian_checklist(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        cases = {
            "en": "Fictional staged-rollout evidence checklist",
            "pt": "Checklist fictício de evidências para implantação gradual",
            "es": "Lista ficticia de evidencias para un despliegue gradual",
            "fr": "Liste fictive des preuves pour un déploiement progressif",
            "de": "Fiktive Checkliste zur Nachweisprüfung bei schrittweiser Einführung"
        }
        finder_labels = {
            "en": "Fictional example: incomplete observation is not approval",
            "pt": "Exemplo fictício: observação incompleta não é aprovação",
            "es": "Ejemplo ficticio: una observación incompleta no es una aprobación",
            "fr": "Exemple fictif : une observation incomplète ne vaut pas approbation",
            "de": "Fiktives Beispiel: Eine unvollständige Beobachtung ist keine Freigabe",
        }
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "AI and technology")
        for locale, label in cases.items():
            with self.subTest(locale=locale):
                expected_lang = DATA["guide-ui"][locale]["lang"]
                original = "/deployment-guardian-ai/" + ("" if locale == "en" else f"index-{expected_lang.lower()}.html")
                route = original + "#rollout-example"
                directory_meta = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=directory_meta, site={"data": directory_data})
                details = html.split('<summary>' + category["title"][locale] + ' (', 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")].index(route), 7)
                paths = [a["href"] for a in Document(details).attrs("a")]
                self.assertEqual(paths[6:8], [f"/zion-app-network/CATALOG-BATCH91-REVIEW.html#{locale}", route])
                self.assertEqual(html.count(f'href="{route}"'), 1)
                self.assertIn(f'href="{route}">{label}</a>', details)
                page = finder.render(page=finder_meta, site={"data": DATA})
                parsed = Links(page)
                self.assertEqual(parsed.projects["p-deployment-guardian-ai"], (original, expected_lang))
                row = page.split('id="p-deployment-guardian-ai"', 1)[1].split("</article>", 1)[0]
                links = Document(row).attrs("a")
                self.assertEqual(len(parsed.projects), len(DATA["project_map"]))
                self.assertEqual([a["href"] for a in links], [
                    original, f"/zion-app-network/collections-{locale}.html#batch50-sept26", route,
                    "#p-oncall-optimizer-ai", "#p-deployment-guardian-ai", "#p-sli-slo-tracker",
                ])
                self.assertEqual([a for a in links if a.get("class") == "standalone-guide"], [
                    {"class": "standalone-guide", "href": route, "hreflang": expected_lang},
                ])
                self.assertIn(f'>{finder_labels[locale]}</a>', row)
                self.assertFalse(any("sample" in a.get("class", "").split() for a in links))
                self.assertEqual(page.count(f'href="{route}"'), 1)



class StandaloneDispatchWindowLocaleTests(unittest.TestCase):
    def test_directory_and_finder_open_the_published_native_workload_estimator(self):
        import json
        from test_project_finder import DATA, Links

        directory = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        directory_data = {**DATA, "more_guides": more_guides}
        group = next(g for g in more_guides["groups"] if g["title"]["en"] == "Field services and suppliers")
        expected = {
            "en": ("", "Estimate weekly field workload"),
            "pt": ("index-pt-br.html", "Estimar a carga semanal de atendimento"),
            "es": ("index-es.html", "Estimar la carga semanal de atención"),
            "fr": ("index-fr.html", "Estimer la charge hebdomadaire des interventions"),
            "de": ("index-de.html", "Wöchentliche Einsatzauslastung schätzen"),
        }
        for locale, (route, label) in expected.items():
            with self.subTest(locale=locale):
                expected_url = "/dispatch-window-optimizer/" + route
                expected_lang = DATA["guide-ui"][locale]["lang"]
                dir_page = yaml.safe_load((ROOT / f"directory-{locale}.html").read_text().split("---")[1])
                finder_page = yaml.safe_load((ROOT / f"projects-{locale}.html").read_text().split("---")[1])
                html = directory.render(page=dir_page, site={"data": directory_data})
                details = html.split('<summary>' + group["title"][locale] + " (", 1)[1].split("</details>", 1)[0]
                self.assertEqual([a["href"] for a in Document(details).attrs("a")][-1], expected_url)
                self.assertIn(f'href="{expected_url}">{label}</a>', details)
                self.assertEqual(html.count(f'href="{expected_url}"'), 1)
                matches = Links(finder.render(page=finder_page, site={"data": DATA})).projects
                self.assertEqual(matches["p-dispatch-window-optimizer"], (expected_url, expected_lang))
                self.assertEqual(list(matches.values()).count((expected_url, expected_lang)), 1)


if __name__=='__main__': unittest.main(verbosity=2)

class StandaloneCloudCostEstimatorLocaleTests(unittest.TestCase):
    def test_directory_and_finder_offer_the_matching_calculator_without_replacing_the_profile(self):
        import json
        from test_project_finder import DATA, Links

        env = Environment()
        directory = env.from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = env.from_string((ROOT / "_layouts/project_finder.html").read_text())
        more_guides = json.loads((ROOT / "_data/more_guides.json").read_text())
        category = next(group for group in more_guides["groups"]
                        if group["title"]["en"] == "Pilots, costs and reporting")
        cases = {
            "en": ("en", "", "Estimate monthly cloud costs (USD)"),
            "pt": ("pt-BR", "index-pt-br.html", "Estimar o custo mensal de nuvem (USD)"),
            "es": ("es", "index-es.html", "Estimar el coste mensual de la nube (USD)"),
            "fr": ("fr", "index-fr.html", "Estimer le coût mensuel du cloud (USD)"),
            "de": ("de", "index-de.html", "Monatliche Cloud-Kosten schätzen (USD)"),
        }
        for code, (language, filename, label) in cases.items():
            with self.subTest(locale=code):
                target = "/cloud-cost-estimator/" + filename + "#estimator-title"
                profile = f"/{code}/cloud-cost-estimator/"
                directory_source = (ROOT / f"directory-{code}.html").read_text()
                directory_meta = yaml.safe_load(directory_source.split("---")[1])
                directory_html = directory.render(page=directory_meta, site={"data": {**DATA, "more_guides": more_guides}})
                details = directory_html.split("<summary>" + category["title"][code] + " (", 1)[1].split("</details>", 1)[0]
                links = [link["href"] for link in Document(details).attrs("a")]
                suffix = "" if code == "en" else f"-{language.lower()}"
                self.assertEqual(links[8:12], [
                    "/llm-cost-optimizer/" + filename + "#cost-comparison",
                    f"/terraform-cost-guard/cost-review{suffix}.html#cost-example",
                    f"/report-scheduler-ai/report-freshness{suffix}.html#freshness-example",
                    target,
                ])
                self.assertEqual(directory_html.count(f'href="{target}"'), 1)
                self.assertIn(f'href="{target}">{label}</a>', details)

                finder_meta = yaml.safe_load((ROOT / f"projects-{code}.html").read_text().split("---")[1])
                finder_html = finder.render(page=finder_meta, site={"data": DATA})
                parsed = Links(finder_html)
                self.assertEqual(len(parsed.projects), len(DATA["project_map"]))
                self.assertEqual(parsed.projects["p-cloud-cost-estimator"], (profile, language))
                self.assertIn(profile + "#task-example", parsed.examples)
                row = finder_html.split('id="p-cloud-cost-estimator"', 1)[1].split("</article>", 1)[0]
                secondary = [link for link in Document(row).attrs("a") if link.get("class") == "standalone-guide"]
                self.assertEqual(secondary, [{"class": "standalone-guide", "href": target, "hreflang": language}])
                self.assertIn(f'hreflang="{language}">{label}</a>', row)

class StandaloneRecoveryAndCloudPickerTests(unittest.TestCase):
    def test_new_tools_are_not_aliases_or_examples_of_historical_projects(self):
        import json
        from test_project_finder import DATA, Links

        env = Environment()
        directory = env.from_string((ROOT / "_layouts/network_directory.html").read_text())
        finder = env.from_string((ROOT / "_layouts/project_finder.html").read_text())
        more = json.loads((ROOT / "_data/more_guides.json").read_text())
        tools = (("rto-rpo-planner", "#planner-title"), ("green-cloud-picker", ""),
                 ("energy-usage-optimizer", "#energy-title"))
        category = next(group for group in more["groups"] if group["title"]["en"] == "AI and technology")
        self.assertEqual(len(category["links"]), 12)
        for code, language in {"en":"en", "pt":"pt-BR", "es":"es", "fr":"fr", "de":"de"}.items():
            with self.subTest(locale=code):
                directory_meta = yaml.safe_load((ROOT / f"directory-{code}.html").read_text().split("---")[1])
                finder_meta = yaml.safe_load((ROOT / f"projects-{code}.html").read_text().split("---")[1])
                directory_html = directory.render(page=directory_meta, site={"data": {**DATA, "more_guides": more}})
                finder_html = finder.render(page=finder_meta, site={"data": DATA})
                details = directory_html.split("<summary>" + category["title"][code] + " (", 1)[1].split("</details>", 1)[0]
                directory_links = [link["href"] for link in Document(details).attrs("a")]
                self.assertEqual(len(directory_links), 12)
                suffix = "" if code == "en" else f"-{language.lower()}"
                cpu_guide = f"/k8s-rightsizer-ai/cpu-requests{suffix}.html#cpu-request-example"
                self.assertEqual(directory_links[11], cpu_guide)
                self.assertEqual(directory_html.count(f'href="{cpu_guide}"'), 1)
                projects = Links(finder_html)
                for offset, (slug, anchor) in enumerate(tools):
                    path = f"/{slug}/" + (f"index-{language.lower()}.html" if code != "en" else "")
                    target = path + anchor
                    self.assertEqual(directory_links[8 + offset], target)
                    self.assertEqual(directory_html.count(f'href="{target}"'), 1)
                    self.assertEqual(projects.projects["p-" + slug], (target, language))
                    row = finder_html.split(f'id="p-{slug}"', 1)[1].split("</article>", 1)[0]
                    self.assertFalse(any("sample" in link.get("class", "").split()
                                         for link in Document(row).attrs("a")))
                    self.assertNotIn(path + "#task-example", projects.examples)
