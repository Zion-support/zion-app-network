"""Check the Jekyll practice routes against the localized directory and app examples."""
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest

from liquid import Environment
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = '/zion-app-network/'
CODES = ('en', 'pt', 'es', 'fr', 'de')
DATA = {path.stem: json.loads(path.read_text()) for path in (ROOT / '_data').glob('*.json')
        if path.stem in ('guide-ui', 'field_calculators', 'project_topics', 'collection_index') or path.stem.startswith('practice_')}


def render(name):
    page = yaml.safe_load((ROOT / name).read_text().split('---', 2)[1])
    source = ROOT / '_layouts' / (page['layout'] + '.html')
    return Environment().from_string(source.read_text()).render(page=page, site={'data': DATA})


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.ids, self.links = [], []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs['href'])


class Practice(unittest.TestCase):
    def test_topic_coverage(self):
        topics = DATA['practice_topics']
        cases = DATA['practice_cases']
        ids = [row['id'] for row in DATA['collection_index']]
        self.assertCountEqual(ids, [key for t in topics.values() for key in t['items']])
        self.assertCountEqual(ids, cases.keys())
        for name, topic in topics.items():
            self.assertEqual(len(topic['items']), 6)
            self.assertEqual({cases[key]['correct'] for key in topic['items']}, {True, False})
            for key in topic['items']:
                self.assertEqual(cases[key]['topic'], name)
                self.assertEqual(set(cases[key]['statement']), set(CODES))

    def test_routes_and_examples(self):
        rows = {r['id']: r for r in DATA['collection_index']}
        for code in CODES:
            index = BASE + 'collections-' + code + '.html'
            directory = Page(render('collections-' + code + '.html'))
            profiles = []
            for slug, topic in DATA['practice_topics'].items():
                path = f'practice/{slug}-{code}.html'
                source = render(path)
                page = Page(source)
                self.assertEqual(len(page.ids), len(set(page.ids)))
                self.assertEqual(source.count('data-correct="'), 6)
                self.assertEqual(source.count('class="solution"'), 6)
                self.assertEqual(source.count('rel="alternate"'), 6)
                self.assertEqual(source.count('<h1>'), 1)
                for other in DATA['practice_topics']:
                    self.assertIn(BASE + f'practice/{other}-{code}.html', page.links)
                for language in CODES:
                    self.assertIn(BASE + f'practice/{slug}-{language}.html', page.links)
                for href in page.links:
                    if href.startswith('#'):
                        self.assertIn(href[1:], page.ids)
                for key in topic['items']:
                    self.assertIn(key, page.ids)
                    self.assertIn(BASE + path + '#' + key, directory.links)
                    self.assertIn(index + '#' + key, page.links)
                    for project in rows[key]['projects']:
                        dest = project.get(code, project.get('base'))
                        self.assertIn(dest['url'], page.links)
                    for profile in DATA['practice_profiles'].get(key, []):
                        url, name = profile[code]
                        self.assertTrue(name)
                        self.assertIn(url + '#task-example', page.links)
                        profiles.append(url)
            self.assertIn(BASE + f'brief/{code}/ai-content-translator.html', profiles)
            self.assertEqual(len(profiles), 71)
            self.assertEqual(len(set(profiles)), 71)
