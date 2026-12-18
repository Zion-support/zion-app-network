"""Verify each brief, language switch, source and both directions of the cycle."""
from html import unescape
import json
from pathlib import Path
import unittest

from liquid import Environment
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = {k: json.loads((ROOT / f'_data/{k}.json').read_text()) for k in
        ('project_briefs', 'work_cases', 'guide-ui', 'project_map', 'collection_index', 'finder_copy')}


class Briefs(unittest.TestCase):
    def test_briefs(self):
        template = Environment().from_string((ROOT / '_layouts/project_brief.html').read_text())
        items = DATA['project_briefs']['items']
        self.assertEqual(len(items), 67)
        first = current = next(iter(items))
        visited = set()
        for number in range(1, len(items) + 1):
            self.assertNotIn(current, visited)
            visited.add(current)
            row = items[current]
            self.assertEqual(row['number'], number)
            self.assertEqual(items[row['next']]['prev'], current)
            i, j = DATA['project_map'][current]['ref']
            sources = DATA['collection_index'][i]['projects'][j]
            for code, ui in DATA['guide-ui'].items():
                with self.subTest(slug=current, code=code):
                    path = f'brief/{code}/{current}.html'
                    meta = yaml.safe_load((ROOT / path).read_text().split('---')[1])
                    html = unescape(template.render(page=meta, site={'data':DATA}))
                    self.assertEqual(sources[code]['url'], '/zion-app-network/' + path)
                    self.assertEqual(sources[code]['name'], row['titles'][code])
                    self.assertIn(f'<html lang="{ui["lang"]}">', html)
                    self.assertIn(f'<h1>{row["titles"][code]}</h1>', html)
                    self.assertIn(f'<p>{row["tasks"][code]}</p>', html)
                    self.assertIn(f'projects-{code}.html#p-{current}', html)
                    self.assertIn(f'href="/{current}/" hreflang="en"', html)
                    self.assertEqual(html.count('aria-current="page"'), 1)
                    self.assertEqual(html.count('rel="alternate"'), 6)
                    self.assertIn(f'{number}/{len(items)}', html)
                    story = DATA['work_cases'][row['path']]
                    self.assertIn('id="task-example"', html)
                    self.assertIn(story['result'][code], unescape(html))
                    self.assertEqual(html.count('aria-current="step"'), 1)
                    for step, copy in story['steps'].items():
                        self.assertIn(copy[code], unescape(html))
                        if step != current:
                            self.assertIn(f'brief/{code}/{step}.html#task-example', html)
                    for link in ('prev','next'):
                        self.assertIn(f'brief/{code}/{row[link]}.html', html)
                    for lang in DATA['guide-ui']:
                        self.assertIn(f'brief/{lang}/{current}.html', html)
            current = row['next']
        self.assertEqual(first,current)

    def test_case_index(self):
        layout = Environment().from_string((ROOT / '_layouts/work_cases.html').read_text())
        cases = DATA['work_cases']
        guides = DATA['project_briefs']['items']
        self.assertEqual(len(cases), 22)
        self.assertCountEqual([s for case in cases.values() for s in case['steps']], list(guides))
        for code, ui in DATA['guide-ui'].items():
            page = yaml.safe_load((ROOT / f'cases-{code}.html').read_text().split('---')[1])
            result = layout.render(site={'data': DATA}, page=page)
            self.assertIn(f'<html lang="{ui["lang"]}">', result)
            self.assertEqual(result.count('rel="alternate"'), 6)
            self.assertIn('id="case-list" class="case-menu" tabindex="-1"', result)
            self.assertEqual(result.count('href="#case-list"'), len(cases))
            self.assertEqual(result.count(DATA['project_briefs']['ui'][code]['backToCases']), len(cases))
            self.assertIn('class="skip" href="#main"', result)
            for key, case in cases.items():
                self.assertIn(f'href="#{key}"', result)
                self.assertIn(f'id="{key}"', result)
                self.assertIn(case['name'][code], unescape(result))
                self.assertEqual(len(set(case['result'].values())), 5)
                for slug, step in case['steps'].items():
                    self.assertEqual(guides[slug]['path'], key)
                    self.assertIn(step[code], unescape(result))
                    self.assertIn(f'brief/{code}/{slug}.html#task-example', result)
