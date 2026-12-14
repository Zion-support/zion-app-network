"""Validate each translated field route against the collection and the finder."""
import json
from pathlib import Path
import unittest

from liquid import Environment
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = {key: json.loads((ROOT / '_data' / (key + '.json')).read_text()) for key in (
    'guide-ui', 'finder_copy', 'field_projects', 'collection_index')}
BASE = '/zion-app-network/'


class FieldProjects(unittest.TestCase):
    def test_field_routes(self):
        layout = Environment().from_string((ROOT / '_layouts/field_project.html').read_text())
        projects = DATA['field_projects']['projects']
        current = first = next(iter(projects))
        visited = set()
        for _ in projects:
            self.assertNotIn(current, visited)
            visited.add(current)
            current = projects[current]['next']
        self.assertEqual(current, first)
        self.assertEqual(len(visited), 8)
        for slug, project in projects.items():
            sources = [item for group in DATA['collection_index'] for item in group['projects']
                       if item.get('en', {}).get('url') == '/' + slug + '/']
            self.assertTrue(sources, slug)
            for code in ('pt', 'es', 'fr', 'de'):
                path = f'field/{code}/{slug}.html'
                page = yaml.safe_load((ROOT / path).read_text().split('---', 2)[1])
                self.assertEqual(page['layout'], 'field_project')
                self.assertEqual(page['project'], slug)
                self.assertEqual(page['locale'], code)
                self.assertEqual(page['lang'], DATA['guide-ui'][code]['lang'])
                html = layout.render(site={'data': DATA}, page=page)
                for source in sources:
                    self.assertEqual(source[code]['url'], BASE + path)
                    self.assertEqual(source[code]['name'], project[code]['title'])
                self.assertIn(f"<h1>{project[code]['title']}</h1>", html)
                self.assertIn(project[code]['example'], html)
                self.assertIn(f'{BASE}projects-{code}.html#p-{slug}', html)
                self.assertIn(f'href="/{slug}/"', html)
                self.assertEqual(html.count('rel="alternate"'), 6)
                self.assertEqual(html.count('aria-current="page"'), 1)
                self.assertEqual('id="capacity"' in html, slug == 'sla-risk-forecaster')
                for target in ('next', 'related'):
                    other = project[target]
                    self.assertIn(other, projects)
                    self.assertIn(f'href="{BASE}field/{code}/{other}.html"', html)
                for other in ('pt', 'es', 'fr', 'de'):
                    self.assertIn(f'href="{BASE}field/{other}/{slug}.html"', html)
