"""All public language paths, navigation and verified project destinations."""
from html import unescape
from pathlib import Path
import json
import unittest
import yaml
from liquid import Environment
from test_collection_index import Page

ROOT = Path(__file__).resolve().parents[1]
CODES = ('en', 'pt', 'es', 'fr', 'de')
BASE = '/zion-app-network/'
DATA = {name: json.loads((ROOT / '_data' / (name + '.json')).read_text())
        for name in ('guide-ui', 'collection_index', 'reading_notes', 'field_calculators', 'project_topics',
                     'practice_cases', 'practice_ui', 'sectors')}
TEMPLATE = Environment().from_string((ROOT / '_layouts/collection_reader.html').read_text())


def render(key, code):
    stub = ROOT / 'read' / code / (key + '.html')
    page = yaml.safe_load(stub.read_text().split('---', 2)[1])
    assert page['layout'] == 'collection_reader'
    return TEMPLATE.render(page=page, site={'data': DATA})


class ReaderTests(unittest.TestCase):
    def test_every_language_and_destination(self):
        rows = DATA['collection_index']
        notes = DATA['reading_notes']
        # The delay collection is deliberately available as both a reader and a calculator.
        dual_reader = 'batch67-sept27'
        self.assertEqual(set(notes), {r['id'] for r in rows if not (r.get('guide') or r.get('calculator'))} | {dual_reader})
        self.assertEqual(len(notes), 55)
        self.assertEqual(next(r for r in rows if r['id'] == dual_reader)['calculator'], 'delay')
        for row in rows:
            key = row['id']
            if key not in notes:
                continue
            self.assertEqual(set(notes[key]), set(CODES))
            self.assertEqual(len(set(notes[key].values())), len(CODES))
            for code in CODES:
                html = render(key, code)
                page = Page(html)
                lang = DATA['guide-ui'][code]['lang']
                self.assertIn(f'<html lang="{lang}">', html)
                self.assertIn(notes[key][code], unescape(html))
                topic_index = f'{BASE}collections-{code}.html?topic={row["topic"]}#{key}'
                self.assertEqual(page.links.count(topic_index), 3)
                self.assertNotIn(f'{BASE}collections-{code}.html#{key}', page.links)
                label = DATA['field_calculators'][code]['ui']['topicCollections']
                self.assertEqual(unescape(html).count(
                    f'<a href="{topic_index}" hreflang="{lang}">{label}</a>'), 2)
                self.assertIn(row['practice'][code]['answer'], unescape(html))
                quiz = DATA['practice_cases'][key]['topic']
                self.assertIn(f'{BASE}practice/{quiz}-{code}.html#{key}', page.links)
                self.assertEqual(html.count('rel="alternate"'), 6)
                self.assertEqual(html.count('aria-current="page"'), 1)
                for other in CODES:
                    url = f'{BASE}read/{other}/{key}.html'
                    self.assertIn(url, page.links)
                    if key != dual_reader:
                        self.assertIn(url, (ROOT / row['file']).read_text())
                if key == dual_reader:
                    suffix = '' if code == 'en' else '-' + code
                    calculator = row['file'].removesuffix('.html') + suffix + '.html'
                    self.assertEqual(page.links.count(BASE + calculator + '#v0'), 1)
                    self.assertIn(f'href="{BASE + calculator}#v0" hreflang="{lang}"', html)
                    calculator_html = (ROOT / calculator).read_text()
                    back = f'{BASE}read/{code}/{key}.html#example'
                    self.assertEqual(Page(calculator_html).links.count(back), 1)
                    self.assertIn(f'href="{back}" hreflang="{lang}">{DATA["field_calculators"][code]["ui"]["read"]}</a>', calculator_html)
                    self.assertEqual(html.count('id="example" tabindex="-1"'), 1)
                    self.assertIn(f'{BASE}collections-{code}.html#{key}', Page(calculator_html).links)
                for item in row['projects']:
                    dest = item.get(code, item.get('base'))
                    self.assertIn(dest['url'], page.links)
                    self.assertIn(dest['name'], unescape(html))
                neighbors = [r for r in rows if r['next'] == key or r['id'] == row['next']]
                self.assertEqual(len(neighbors), 2)
                for r in neighbors:
                    name = (f'read/{code}/{r["id"]}.html' if r['id'] in notes else
                            r['file'][:-5] + ('' if code == 'en' else '-' + code) + '.html')
                    self.assertIn(BASE + name, page.links)
                    self.assertTrue((ROOT / name).is_file())
