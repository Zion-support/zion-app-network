"""Verify navigation for Markdown pages rendered by GitHub Pages."""
from pathlib import Path
import json
import unittest

from liquid import Environment
from test_practice import Page

ROOT = Path(__file__).resolve().parents[1]
DATA = {f.stem: json.loads(f.read_text()) for f in (ROOT / '_data').glob('*.json')}
BASE = '/zion-app-network/'
CODES = ('en', 'pt', 'es', 'fr', 'de')
SOURCE = (ROOT / '_layouts/default.html').read_text().replace('{% seo %}', '')
LAYOUT = Environment().from_string(SOURCE)


def render(url, content):
    return LAYOUT.render(site={'data': DATA}, page={'url': '/' + url}, content=content)


class Documents(unittest.TestCase):
    def test_reader_and_directory(self):
        for row in DATA['collection_index']:
            content = '<p>' + BASE + row['file'] + '</p>'
            html = render('entry.html', content)
            page = Page(html)
            self.assertEqual(html.count(content), 1)
            for c in CODES:
                if row['id'] == 'batch67-sept27':
                    # Archive language options intentionally open the translated reader, which links the delay calculator.
                    self.assertEqual(row['calculator'], 'delay')
                    target = f'read/{c}/{row["id"]}.html'
                elif row.get('guide') or row.get('calculator'):
                    suffix = '' if c == 'en' else '-' + c
                    target = row['file'].removesuffix('.html') + suffix + '.html'
                else:
                    target = f'read/{c}/{row["id"]}.html'
                self.assertTrue((ROOT / target).is_file())
                self.assertIn(BASE + target, page.links)
                self.assertIn(f'{BASE}directory-{c}.html', page.links)
                self.assertIn(DATA['archive_labels'][c]['guide'], html)

    def test_guide(self):
        reader_files = {row['file'] for row in DATA['collection_index']}
        for group in DATA['more_guides']['groups']:
            for item in group['links']:
                path = item['href']['en']
                if path.removeprefix(BASE) in reader_files:
                    continue
                page = Page(render('entry.html', path))
                for c in CODES:
                    self.assertIn(item['href'][c], page.links)

    def test_local_sections(self):
        for path, targets in DATA['archive_sections'].items():
            self.assertTrue((ROOT / path).with_suffix('.md').is_file())
            page = Page(render(path, '<p>Body</p>'))
            for c in CODES:
                self.assertIn('#' + targets[c], page.links)

    def test_uncertain_or_multiple_destinations(self):
        for content in ('<p>Example</p>', ' '.join(r['file'] for r in DATA['collection_index'][:2])):
            page = Page(render('entry.html', content))
            for c in CODES:
                self.assertIn(f'{BASE}projects-{c}.html', page.links)
                self.assertTrue((ROOT / f'projects-{c}.html').is_file())
