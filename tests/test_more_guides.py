"""Render the additional directory links and their localized sector destinations."""
from pathlib import Path
from html import unescape
import json
import unittest
import yaml
from liquid import Environment

from test_practice import Page

ROOT = Path(__file__).resolve().parents[1]
BASE = '/zion-app-network/'
DATA = {f.stem: json.loads(f.read_text()) for f in (ROOT / '_data').glob('*.json')}
ENV = Environment()


def render(path):
    page = yaml.safe_load((ROOT / path).read_text().split('---', 2)[1])
    layout = (ROOT / '_layouts' / (page['layout'] + '.html')).read_text()
    return ENV.from_string(layout).render(site={'data': DATA}, page=page)


class DirectoryCoverage(unittest.TestCase):
    def test_additional_guides(self):
        for lang in DATA['guide-ui']:
            source = render(f'directory-{lang}.html')
            links = Page(source).links
            self.assertIn('#more-guides', links)
            self.assertEqual(source.count('id="more-guides"'), 1)
            destinations = set()
            for group in DATA['more_guides']['groups']:
                self.assertIn(group['title'][lang], unescape(source))
                for item in group['links']:
                    target = item['href'][lang]
                    self.assertIn(target, links)
                    self.assertIn(item['label'][lang], unescape(source))
                    self.assertNotIn(target, destinations)
                    destinations.add(target)
                    route, _, fragment = target.partition('#')
                    doc = (ROOT / route.removeprefix(BASE)).read_text()
                    if fragment:
                        self.assertEqual(fragment, lang)
                        self.assertIn(f'id="{lang}"', doc)
            self.assertEqual(len(destinations), 68)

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
