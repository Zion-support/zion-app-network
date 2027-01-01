"""Exercise the same route definitions as the finder and collection readers."""
import json
from pathlib import Path
import unittest

from liquid import Environment
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = {name: json.loads((ROOT / f'_data/{name}.json').read_text())
        for name in ('scenarios', 'project_map', 'finder_copy', 'guide-ui',
                     'collection_index', 'field_calculators')}


class ScenarioPages(unittest.TestCase):
    def test_links_and_inputs(self):
        lab = DATA['scenarios']
        template = Environment().from_string((ROOT / '_layouts/scenario.html').read_text())
        for slug, project in lab['projects'].items():
            expected_links = 4 if slug == 'ai-inventory-forecaster' else 3
            self.assertEqual(len(project['links']), expected_links)
            self.assertEqual(len(set(project['links']) - {slug}), expected_links)
            if slug == 'ai-inventory-forecaster':
                self.assertEqual(project['links'], ['inventory-forecast-ai', 'ai-pricing-optimizer',
                                                     'ai-infrastructure-monitor', 'ai-capacity-planner'])
            group, position = DATA['project_map'][slug]['ref']
            routes = DATA['collection_index'][group]['projects'][position]
            model = lab['models'][project['model']]
            for code, ui in DATA['guide-ui'].items():
                with self.subTest(project=slug, locale=code):
                    url = f'/zion-app-network/lab/{code}/{slug}.html'
                    self.assertEqual(routes[code]['url'], url)
                    self.assertEqual(routes[code]['lang'], ui['lang'])
                    page = ROOT / 'lab' / code / (slug + '.html')
                    meta = yaml.safe_load(page.read_text().split('---')[1])
                    html = template.render(site={'data': DATA}, page=meta)
                    self.assertIn(f'<html lang="{ui["lang"]}">', html)
                    self.assertIn(f'href="https://ziontechgroup.com{url}"', html)
                    return_href = f'/zion-app-network/projects-{code}.html?labs=1#p-{slug}'
                    return_label = lab['ui'][code]['finder_return']
                    self.assertTrue(return_label.strip())
                    self.assertEqual(html.count(f'href="{return_href}">{return_label}</a>'), 2)
                    self.assertNotIn(f'projects-{code}.html#p-{slug}', html)
                    if slug in ('ai-capacity-planner', 'ai-infrastructure-monitor', 'website-carbon-estimator'):
                        origin = '/' + slug + '/' + (code + '/' if code != 'en' else '')
                        self.assertIn(f'href="{origin}" hreflang="{ui["lang"]}"', html)
                    self.assertIn('id="task-example"', html)
                    self.assertEqual(html.count('<input '), len(model[code]['labels']))
                    self.assertEqual(len(model[code]['labels']), len(model['inputs']))
                    self.assertNotIn('href=""', html)
                    self.assertNotIn('<h2></h2>', html)
                    if slug == 'ai-inventory-forecaster':
                        self.assertIn(f'href="/zion-app-network/lab/{code}/inventory-forecast-ai.html#task-example"', html)
                    for related in project['links']:
                        self.assertIn(related, lab['projects'])
                        self.assertIn(f'lab/{code}/{related}.html', html)
                    for alt in DATA['guide-ui']:
                        self.assertIn(f'lab/{alt}/{slug}.html', html)
