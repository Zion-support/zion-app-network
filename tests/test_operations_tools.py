"""Cross-repository contracts for the independent operations tools."""
from html.parser import HTMLParser
from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://ziontechgroup.com'


class Tags(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.items = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        self.items.append((tag, dict(attrs)))

    def all(self, name):
        return [attrs for tag, attrs in self.items if tag == name]


class Tools(unittest.TestCase):
    def test_localized_exports(self):
        index = json.loads((ROOT / '_data/collection_index.json').read_text())
        directory = json.loads((ROOT / '_data/project_map.json').read_text())
        nav = json.loads((ROOT / '_data/guide-ui.json').read_text())
        script = ROOT / 'scripts/operations_tools/render.py'
        with TemporaryDirectory() as folder:
            subprocess.run([sys.executable, '-B', script, folder], check=True)
            subprocess.run([sys.executable, '-B', script, folder, '--check'], check=True)
            apps = sorted(path.name for path in Path(folder).iterdir())
            self.assertEqual(len(apps), 6)
            def standalone(slug, code):
                i, j = directory[slug]['ref']
                url = index[i]['projects'][j][code]['url']
                if url.startswith('/zion-app-network/lab/'):
                    return '/' + slug + '/' + (code + '/' if code != 'en' else '')
                return url

            for slug in apps:
                item = directory[slug]
                self.assertTrue(item['example'])
                i, j = item['ref']
                group = index[i]['projects'][j]
                sources = {code: HOST + standalone(slug, code) for code in nav}
                for code, locale in nav.items():
                    with self.subTest(code=code, slug=slug):
                        url = standalone(slug, code)
                        html = Tags(Path(folder) / url.strip('/') / 'index.html')
                        self.assertEqual(html.all('html')[0]['lang'], locale['lang'])
                        self.assertEqual(group[code]['lang'], locale['lang'])
                        self.assertEqual([l['href'] for l in html.all('link') if l['rel']=='canonical'], [HOST + url])
                        alts = {l['hreflang']: l['href'] for l in html.all('link') if l['rel']=='alternate'}
                        self.assertEqual(alts['x-default'], HOST + '/' + slug + '/')
                        self.assertEqual({tag['lang']: sources[c] for c,tag in nav.items()},
                                         {k:v for k,v in alts.items() if k != 'x-default'})
                        links = {a['href'] for a in html.all('a')}
                        self.assertIn(f'/zion-app-network/projects-{code}.html#p-{slug}', links)
                        for other in apps:
                            self.assertIn(standalone(other, code), links)
                        self.assertEqual(len(html.all('select')), 10 if slug == 'managed-it-health-check' else 0)
                        self.assertTrue(all('required' in x for x in html.all('select') + html.all('input')))
                        self.assertFalse(any('selected' in x for x in html.all('option')))
