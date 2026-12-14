"""Render archived collections in all supported languages with python-liquid."""
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest
from urllib.parse import urlsplit

import yaml
from liquid import Environment

ROOT = Path(__file__).resolve().parents[1]
CODES = ('en', 'pt', 'es', 'fr', 'de')


def render(code):
    data = {name: json.loads((ROOT / f'_data/{name}.json').read_text())
            for name in ('collection_index', 'guide-ui')}
    source = (ROOT / f'collections-{code}.html').read_text()
    page = yaml.safe_load(source.split('---', 2)[1])
    template = Environment().from_string((ROOT / '_layouts/collection_index.html').read_text())
    return template.render(page=page, site={'data': data})


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.ids = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'a':
            self.links.append(a['href'])
        if tag == 'article':
            self.ids.append(a['id'])


class Collections(unittest.TestCase):
    def test_localized_directories(self):
        index = json.loads((ROOT / '_data/collection_index.json').read_text())
        self.assertEqual(len(index), 60)
        self.assertEqual(len({r['id'] for r in index}), len(index))
        for code in CODES:
            page = Page(render(code))
            self.assertEqual(page.ids, [row['id'] for row in index])
            self.assertTrue(all(href.startswith(('/', '#')) and not urlsplit(href).netloc for href in page.links))
            for row in index:
                self.assertTrue(row['titles'][code])
                self.assertTrue(row['projects'], row['file'])
                self.assertIn('/zion-app-network/' + row['file'], page.links)
                for target in row['projects']:
                    link = target.get(code, target.get('base'))
                    self.assertIn(link['url'], page.links)
                    self.assertIn(link['lang'].split('-')[0], CODES)
                    self.assertTrue(link['name'])
                for filename in {row['file'], row.get('portuguese', row['file'])}:
                    source = (ROOT / filename).read_text()
                    self.assertEqual(source.count('data-collection-index'), 1)
                    self.assertIn(f'/zion-app-network/collections-{code}.html#{row["id"]}', source)
