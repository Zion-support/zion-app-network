"""Render the additional directory links and their localized sector destinations."""
from pathlib import Path
from html import unescape
from html.parser import HTMLParser
import json
import unittest
import yaml
from urllib.parse import urlsplit
from liquid import Environment

from test_practice import Page

ROOT = Path(__file__).resolve().parents[1]
BASE = '/zion-app-network/'
DATA = {f.stem: json.loads(f.read_text()) for f in (ROOT / '_data').glob('*.json')}
ENV = Environment()

# Fixed cross-repository route contract, in EN/PT/ES/FR/DE order.
# Match full paths and fragments exactly; a standalone page is not a local file.
CODES = ('en', 'pt', 'es', 'fr', 'de')
APP_ROUTES = {
    'cloud-budget-guard': (
        '/',
        '/pt/',
        '/es/',
        '/fr/',
        '/de/',
    ),
    'cloud-cost-estimator': (
        '/#estimator-title',
        '/index-pt-br.html#estimator-title',
        '/index-es.html#estimator-title',
        '/index-fr.html#estimator-title',
        '/index-de.html#estimator-title',
    ),
    'contract-obligation-tracker': (
        '/#obligation-example',
        '/index-pt-br.html#obligation-example',
        '/index-es.html#obligation-example',
        '/index-fr.html#obligation-example',
        '/index-de.html#obligation-example',
    ),
    'deployment-guardian-ai': (
        '/#rollout-example',
        '/index-pt-br.html#rollout-example',
        '/index-es.html#rollout-example',
        '/index-fr.html#rollout-example',
        '/index-de.html#rollout-example',
    ),
    'depot-stock-balancer': (
        '/transfer-readiness.html#transfer-example',
        '/transfer-readiness-pt-br.html#transfer-example',
        '/transfer-readiness-es.html#transfer-example',
        '/transfer-readiness-fr.html#transfer-example',
        '/transfer-readiness-de.html#transfer-example',
    ),
    'dispatch-window-optimizer': (
        '/',
        '/index-pt-br.html',
        '/index-es.html',
        '/index-fr.html',
        '/index-de.html',
    ),
    'energy-usage-optimizer': (
        '/#energy-title',
        '/index-pt-br.html#energy-title',
        '/index-es.html#energy-title',
        '/index-fr.html#energy-title',
        '/index-de.html#energy-title',
    ),
    'green-cloud-picker': (
        '/',
        '/index-pt-br.html',
        '/index-es.html',
        '/index-fr.html',
        '/index-de.html',
    ),
    'it-asset-lifecycle-tracker': (
        '/',
        '/pt/',
        '/es/',
        '/fr/',
        '/de/',
    ),
    'k8s-rightsizer-ai': (
        '/cpu-requests.html#cpu-request-example',
        '/cpu-requests-pt-br.html#cpu-request-example',
        '/cpu-requests-es.html#cpu-request-example',
        '/cpu-requests-fr.html#cpu-request-example',
        '/cpu-requests-de.html#cpu-request-example',
    ),
    'llm-cost-optimizer': (
        '/#cost-comparison',
        '/index-pt-br.html#cost-comparison',
        '/index-es.html#cost-comparison',
        '/index-fr.html#cost-comparison',
        '/index-de.html#cost-comparison',
    ),
    'proposal-builder-ai': (
        '/',
        '/pt/',
        '/es/',
        '/fr/',
        '/de/',
    ),
    'report-scheduler-ai': (
        '/report-freshness.html#freshness-example',
        '/report-freshness-pt-br.html#freshness-example',
        '/report-freshness-es.html#freshness-example',
        '/report-freshness-fr.html#freshness-example',
        '/report-freshness-de.html#freshness-example',
    ),
    'rto-rpo-planner': (
        '/#planner-title',
        '/index-pt-br.html#planner-title',
        '/index-es.html#planner-title',
        '/index-fr.html#planner-title',
        '/index-de.html#planner-title',
    ),
    'seo-content-optimizer': (
        '/',
        '/pt/',
        '/es/',
        '/fr/',
        '/de/',
    ),
    'sla-risk-forecaster': (
        '/#workload-calculator',
        '/index-pt-br.html#workload-calculator',
        '/index-es.html#workload-calculator',
        '/index-fr.html#workload-calculator',
        '/index-de.html#workload-calculator',
    ),
    'smart-dispatch-optimizer': (
        '/',
        '/index-pt-br.html',
        '/index-es.html',
        '/index-fr.html',
        '/index-de.html',
    ),
    'terraform-cost-guard': (
        '/cost-review.html#cost-example',
        '/cost-review-pt-br.html#cost-example',
        '/cost-review-es.html#cost-example',
        '/cost-review-fr.html#cost-example',
        '/cost-review-de.html#cost-example',
    ),
    'ticket-triage-ai': (
        '/#triage-example',
        '/index-pt-br.html#triage-example',
        '/index-es.html#triage-example',
        '/index-fr.html#triage-example',
        '/index-de.html#triage-example',
    ),
    'vendor-onboarding-copilot': (
        '/#onboarding-example',
        '/index-pt-br.html#onboarding-example',
        '/index-es.html#onboarding-example',
        '/index-fr.html#onboarding-example',
        '/index-de.html#onboarding-example',
    ),
    'zion-ai-rma-tracker': (
        '/#rma-example',
        '/index-pt-br.html#rma-example',
        '/index-es.html#rma-example',
        '/index-fr.html#rma-example',
        '/index-de.html#rma-example',
    ),
    'zion-ai-site-survey-planner': (
        '/#visit-checklist',
        '/index-pt-br.html#visit-checklist',
        '/index-es.html#visit-checklist',
        '/index-fr.html#visit-checklist',
        '/index-de.html#visit-checklist',
    ),
}


def render(path):
    page = yaml.safe_load((ROOT / path).read_text().split('---', 2)[1])
    layout = (ROOT / '_layouts' / (page['layout'] + '.html')).read_text()
    return ENV.from_string(layout).render(site={'data': DATA}, page=page)


class DirectoryCoverage(unittest.TestCase):
    def test_additional_guides(self):
        self.assertEqual(set(DATA['guide-ui']), set(CODES))
        self.assertEqual(len(APP_ROUTES), 22)
        self.assertTrue(all(len(routes) == len(CODES) for routes in APP_ROUTES.values()))
        for lang in CODES:
            source = render(f'directory-{lang}.html')
            links = Page(source).links
            self.assertIn('#more-guides', links)
            self.assertEqual(source.count('id="more-guides"'), 1)
            destinations = set()
            local, app = set(), set()
            for group in DATA['more_guides']['groups']:
                self.assertIn(group['title'][lang], unescape(source))
                for item in group['links']:
                    target = item['href'][lang]
                    self.assertIn(target, links)
                    self.assertIn(item['label'][lang], unescape(source))
                    self.assertNotIn(target, destinations)
                    destinations.add(target)
                    url = urlsplit(target)
                    self.assertFalse(url.scheme or url.netloc or url.query)
                    self.assertTrue(url.path.startswith('/'))
                    route, fragment = url.path, url.fragment
                    if route.startswith(BASE):
                        local.add(target)
                        doc_path = ROOT / route.removeprefix(BASE)
                        # GitHub Pages generates .html routes from tracked Markdown.
                        if not doc_path.is_file() and doc_path.suffix == '.html':
                            doc_path = doc_path.with_suffix('.md')
                        self.assertTrue(doc_path.is_file(), route)
                        doc = doc_path.read_text()
                        if fragment:
                            self.assertEqual(fragment, lang)
                            self.assertIn(f'id="{lang}"', doc)
                    else:
                        # Root-level standalone apps are maintained outside this repository.
                        root = route.split('/')[1]
                        self.assertIn(root, APP_ROUTES)
                        expected = f'/{root}{APP_ROUTES[root][CODES.index(lang)]}'
                        self.assertEqual(target, expected)
                        self.assertNotIn(root, app)
                        app.add(root)
            self.assertEqual(app, set(APP_ROUTES))
            self.assertEqual(len(local), 69)
            self.assertEqual(len(destinations), 91)

    def test_task_paths_return_to_the_same_language_network_hub(self):
        class Attributes(HTMLParser):
            def __init__(self, html):
                super().__init__()
                self.tags = []
                self.feed(html)

            def handle_starttag(self, tag, attrs):
                self.tags.append((tag, dict(attrs)))

        source = (ROOT / 'task-paths.html').read_text()
        document = Attributes(source)
        for code in CODES:
            with self.subTest(code=code):
                lang = DATA['guide-ui'][code]['lang']
                filename = 'index.html' if code == 'en' else f'home-{code}.html'
                href = BASE if code == 'en' else BASE + filename
                entry = BASE + 'task-paths.html#' + code
                self.assertEqual(Page(render(f'directory-{code}.html')).links.count(entry), 1)
                articles = [attrs for tag, attrs in document.tags
                            if tag == 'article' and attrs.get('id') == code]
                self.assertEqual(len(articles), 1)
                self.assertEqual(articles[0]['lang'], lang)
                self.assertEqual(articles[0]['tabindex'], '-1')
                article = source.split(f'id="{code}"', 1)[1].split('</article>', 1)[0]
                links = [attrs for tag, attrs in Attributes(article).tags if tag == 'a']
                self.assertEqual(len(links), 10)
                self.assertEqual([a for a in links if a['href'] == BASE + 'supplier-evidence.html#' + code],
                                 [{'href': BASE + 'supplier-evidence.html#' + code, 'hreflang': lang}])
                self.assertEqual(links[-2]['href'], BASE + 'CATALOG-SUPPLIER-EVIDENCE.html')
                self.assertEqual(links[-1], {'href': href, 'hreflang': lang})
                self.assertEqual(sum(a['href'] == href for a in links), 1)
                target = Attributes((ROOT / filename).read_text())
                self.assertEqual([attrs.get('lang') for tag, attrs in target.tags if tag == 'html'], [lang])

    def test_sector_language_and_practice_links(self):
        for sector in DATA['sectors'].values():
            key = sector['key']
            for lang, filename in sector['paths'].items():
                source = render(filename)
                page = Page(source)
                self.assertIn(f'<html lang="{DATA["guide-ui"][lang]["lang"]}">', source)
                self.assertIn(sector['example'][lang], unescape(source))
                self.assertEqual(source.count('aria-current="page"'), 1)
                for alternate in sector['paths'].values():
                    self.assertIn(BASE + alternate, page.links)
                for project in sector['links']:
                    if 'profile' in project:
                        self.assertIn(f'/{lang}/{project["profile"]}/#task-example', page.links)
                        self.assertIn(f'id="{project["id"]}"', source)
                        self.assertIn(project['question'][lang], unescape(source))
                        anchor = project["id"]
                        self.assertEqual(source.count(f'id="{anchor}-title" lang="en"'), 1)
                        self.assertEqual(source.count(f'id="{anchor}-example-label"'), 1)
                        self.assertEqual(source.count(f'id="{anchor}-question"'), 1)
                        self.assertIn(f'hreflang="{DATA["guide-ui"][lang]["lang"]}" '
                                      f'aria-labelledby="{anchor}-example-label {anchor}-title" '
                                      f'aria-describedby="{anchor}-question"', source)
                        link = BASE + sector['paths']['en'] + '#' + project['id']
                        self.assertIn(link, (ROOT / 'APPS_INDEX.md').read_text())
                    else:
                        self.assertIn(project['url'], page.links)
                reader = f'read/{lang}/{key}.html'
                self.assertIn(BASE + reader, page.links)
                self.assertIn(BASE + filename, Page(render(reader)).links)
                quiz = DATA['practice_cases'][key]['topic']
                self.assertIn(f'{BASE}practice/{quiz}-{lang}.html#{key}', page.links)
                self.assertIn(BASE + filename, Page(render(f'directory-{lang}.html')).links)
                self.assertNotIn('app-network-learning-paths.html', source)
