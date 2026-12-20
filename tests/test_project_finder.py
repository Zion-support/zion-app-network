"""Guard the five renderings against stale map references and language leaks."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest

from liquid import Environment
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = {key: json.loads((ROOT / f'_data/{key}.json').read_text()) for key in
        ('collection_index', 'project_topics', 'project_map', 'finder_copy', 'project_briefs', 'field_calculators', 'guide-ui')}


class Links(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.projects, self.edges, self.examples = {}, {}, set()
        self.back = {}
        self.walkthroughs = {}
        self.groups, self.ids, self.links = [], [], set()
        self.feed(source)

    def handle_endtag(self, tag):
        if tag == 'h2':
            self.in_title = False
        if tag == 'article':
            del self.current

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            self.ids.append(a['id'])
        if tag == 'article':
            self.current = a['id']
        if tag == 'h2' and hasattr(self, 'current'):
            self.in_title = True
        if tag != 'a':
            return
        url = a['href']
        self.links.add(url)
        if 'hreflang' in a and getattr(self, 'in_title', False) and hasattr(self, 'current'):
            self.projects[self.current] = (url, a['hreflang'])
        if a.get('class') == 'standalone-guide':
            self.walkthroughs.setdefault(self.current, []).append((url, a['hreflang']))
        if a.get('class') == 'previous':
            self.back[self.current] = url[1:]
        if a.get('class') == 'next':
            self.edges[self.current] = url[1:]
        if 'sample' in a.get('class', '').split():
            self.examples.add(url)
        if '/collections-' in url and '#' in url:
            self.groups.append((self.current, url))


class Finder(unittest.TestCase):
    def test_localized_app_paths(self):
        # The website owns language prefixes, standalone apps use suffixes.
        prefixed = {'sql-query-explainer', 'zion-agent-observability', 'ai-meeting-notes-copilot'}
        suffixed = {'ai-compliance-auditor', 'incident-comms-writer', 'outbound-sequencer-ai',
                    'quote-builder-ai', 'sales-call-analyzer', 'security-awareness-coach',
                    'synthetic-data-lab', 'zion-ai-threat-modeler', 'zion-ai-ticket-sentinel'}
        for slug in prefixed | suffixed:
            group, index = DATA['project_map'][slug]['ref']
            item = DATA['collection_index'][group]['projects'][index]
            self.assertEqual(item['en']['url'], '/' + slug + '/')
            for code in ('pt', 'es', 'fr', 'de'):
                url = f'/{code}/{slug}/' if slug in prefixed else f'/{slug}/{code}/'
                self.assertEqual(item[code]['url'], url)
                self.assertEqual(item[code]['lang'], DATA['guide-ui'][code]['lang'])

    def test_comparison_examples(self):
        for slug in ('returns-optimization-ai', 'ai-compliance-guardian'):
            item = DATA['project_map'][slug]
            self.assertTrue(item['example'])
            i, j = item['ref']
            record = DATA['collection_index'][i]['projects'][j]
            for locale, metadata in DATA['guide-ui'].items():
                suffix = '' if locale == 'en' else locale + '/'
                self.assertEqual(record[locale]['url'], f'/{slug}/{suffix}')
                self.assertEqual(record[locale]['lang'], metadata['lang'])

    def test_spend_analyzer(self):
        item = DATA['project_map']['finops-spend-analyzer']
        self.assertTrue(item['example'])
        i, j = item['ref']
        record = DATA['collection_index'][i]['projects'][j]
        for locale, metadata in DATA['guide-ui'].items():
            suffix = '' if locale == 'pt' else locale + '/'
            self.assertEqual(record[locale]['url'], '/finops-spend-analyzer/' + suffix)
            self.assertEqual(record[locale]['lang'], metadata['lang'])

    def test_all_editions(self):
        template = Environment().from_string((ROOT / '_layouts/project_finder.html').read_text())
        rows = DATA['collection_index']
        for code, ui in DATA['guide-ui'].items():
            with self.subTest(code=code):
                path = f'projects-{code}.html'
                page = yaml.safe_load((ROOT / path).read_text().split('---')[1])
                html = template.render(site={'data': DATA}, page=page)
                parsed = Links(html)
                self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
                self.assertEqual(len(parsed.projects), 482)
                self.assertEqual(len(set(parsed.projects.values())), 482)
                forecast = 'p-forecast-accuracy-ai'
                self.assertEqual(parsed.projects[forecast], ('/forecast-accuracy-ai/', 'en'))
                suffix = '' if code == 'en' else f'index-{ui["lang"].lower()}.html'
                self.assertEqual(parsed.walkthroughs[forecast], [
                    (f'/forecast-accuracy-ai/{suffix}#accuracy-example', ui['lang']),
                ])
                self.assertEqual(sum("/lab/" not in link for link in parsed.examples), 76 + len(DATA["project_briefs"]["items"]))
                self.assertEqual(sum('/lab/' in link for link in parsed.examples), 24)
                self.assertIn(f'<html lang="{ui["lang"]}">', html)
                self.assertIn(f'https://ziontechgroup.com/zion-app-network/{path}', html)
                self.assertNotIn('href=""', html)
                for alt in DATA['guide-ui']:
                    self.assertIn(f'/zion-app-network/projects-{alt}.html', parsed.links)
                for link in parsed.links:
                    if link.endswith('#task-example'):
                        self.assertIn(link, parsed.examples)
                        self.assertIn((link.split('#')[0], ui['lang']), parsed.projects.values())
                assigned = []
                for row in rows:
                    for project in row['projects']:
                        item = project.get(code, project.get('base'))
                        dest = (item['url'], item['lang'])
                        self.assertIn(dest, parsed.projects.values())
                        ref = next(k for k, v in parsed.projects.items() if v == dest)
                        assigned.append((ref, f'/zion-app-network/collections-{code}.html#{row["id"]}'))
                self.assertEqual(Counter(assigned), Counter(parsed.groups))
                direct = {"p-rto-rpo-planner", "p-green-cloud-picker"}
                energy = "p-energy-usage-optimizer"
                self.assertEqual(list(parsed.projects)[-3:], ["p-rto-rpo-planner", "p-green-cloud-picker", energy])
                self.assertNotIn(energy, parsed.edges)
                self.assertNotIn(energy, parsed.back)
                for project in direct:
                    other, = direct - {project}
                    self.assertEqual(parsed.edges[project], other)
                    self.assertEqual(parsed.back[project], other)
                original = set(parsed.projects) - direct - {energy}
                self.assertEqual(len(original), 479)
                first = current = next(iter(parsed.projects))
                seen = set()
                for _ in original:
                    self.assertNotIn(current, seen)
                    seen.add(current)
                    self.assertEqual(parsed.back[parsed.edges[current]], current)
                    current = parsed.edges[current]
                self.assertEqual(first, current)
                self.assertEqual(seen, original)

    def test_pages_compatible_lookups(self):
        # Nested lookup expressions pass python-liquid but fail on GitHub Pages.
        template = (ROOT / '_layouts/project_finder.html').read_text()
        self.assertNotRegex(template, r'\[[^\]\n]*\[')
