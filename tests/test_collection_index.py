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
            for name in ('collection_index', 'guide-ui', 'project_topics', 'field_calculators', 'reading_notes')}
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
                if not row.get('guide') and not row.get('calculator'):
                    self.assertIn(f'/zion-app-network/read/{code}/{row["id"]}.html', page.links)
                if row.get('calculator'):
                    suffix = '' if code == 'en' else '-' + code
                    local = row['file'][:-5] + suffix + '.html'
                    self.assertIn('/zion-app-network/' + local, page.links)
                    self.assertTrue((ROOT / local).is_file())
                for target in row['projects']:
                    link = target.get(code, target.get('base'))
                    self.assertIn(link['url'], page.links)
                    self.assertIn(link['lang'].split('-')[0], CODES)
                    self.assertTrue(link['name'])
                for filename in {row['file'], row.get('portuguese', row['file'])}:
                    source = (ROOT / filename).read_text()
                    self.assertEqual(source.count('data-collection-index'), 1)
                    self.assertIn(f'/zion-app-network/collections-{code}.html#{row["id"]}', source)

    def test_all_exercises_form_one_localized_cycle(self):
        rows = json.loads((ROOT / '_data/collection_index.json').read_text())
        by_id = {row['id']: row for row in rows}
        for code in CODES:
            source = render(code)
            page = Page(source)
            current = rows[0]['id']
            seen = set()
            for _ in rows:
                self.assertNotIn(current, seen)
                seen.add(current)
                row = by_id[current]
                self.assertEqual(set(row['practice']), set(CODES))
                question = row['practice'][code]
                self.assertTrue(question['question'].endswith('?') and question['answer'])
                self.assertIn('data-topic="' + row['topic'] + '"', source)
                self.assertIn('value="' + row['topic'] + '"', source)
                self.assertIn('class="follow previous" href="#' + row['id'] + '"', source)
                self.assertIn('href="#' + row['next'] + '"><span>', source)
                if row.get('guide'):
                    suffix = '' if code == 'en' else '-' + code
                    path = row['guide'] + suffix + '.html'
                    self.assertIn('/zion-app-network/' + path, page.links)
                    guide = (ROOT / path).read_text()
                    self.assertEqual(guide.count('<time '), 3)
                    for target in row['projects']:
                        dest = target.get(code, target.get('base'))
                        self.assertIn('href="' + dest['url'] + '"', guide)
                    for lang in CODES:
                        alt = '' if lang == 'en' else '-' + lang
                        self.assertIn('/zion-app-network/' + row['guide'] + alt + '.html', guide)
                current = row['next']
            self.assertEqual(current, rows[0]['id'])
            self.assertEqual(source.count('<details>'), len(rows))

    def test_project_topics_preserve_source_names_and_languages(self):
        from html import unescape
        topics = json.loads((ROOT / '_data/project_topics.json').read_text())
        rows = json.loads((ROOT / '_data/collection_index.json').read_text())
        entries = [entry for row in rows for entry in row['projects'] if 'base' in entry]
        targets = [entry['base'] for entry in entries]
        localized_base = {'/deployment-guardian-ai/', '/ai-readiness-assessment/',
                          '/ai-model-cost-calculator/', '/llm-cost-optimizer/',
                          '/proposal-builder-ai/', '/seo-content-optimizer/', '/cloud-budget-guard/',
                          '/it-asset-lifecycle-tracker/', '/contract-obligation-tracker/'}
        self.assertEqual({entry['base']['url'] for entry in entries if set(entry) != {'base'}}, localized_base)
        for entry in entries:
            if entry['base']['url'] in localized_base:
                self.assertTrue(set(CODES) - {'en'} <= set(entry))
        native_projects = {'/knowledge-gap-finder/', '/ai-vendor-comparator/'}
        self.assertEqual(set(topics), {dest['url'] for dest in targets} | native_projects)
        # These formerly English-only projects now have real localized destinations.
        migrated = [entry for row in rows for entry in row['projects']
                    if entry.get('en', {}).get('url') in native_projects]
        self.assertCountEqual([entry['en']['url'] for entry in migrated],
                              ['/knowledge-gap-finder/', '/knowledge-gap-finder/', '/ai-vendor-comparator/'])
        for entry in migrated:
            self.assertEqual(set(entry), set(CODES))
            for code in CODES:
                self.assertEqual(entry[code]['url'], entry['en']['url'] + ('' if code == 'en' else code + '/'))
                self.assertEqual(entry[code]['lang'], 'pt-BR' if code == 'pt' else code)
        for labels in topics.values():
            self.assertEqual(set(labels), set(CODES) - {'en'})
            self.assertTrue(all(label.strip() for label in labels.values()))
        for code in CODES:
            source = unescape(render(code))
            fallback = [entry['base'] for entry in entries if code not in entry]
            self.assertEqual(len(fallback), len(targets) if code == 'en' else len(targets) - 9)
            count = len(fallback) if code != 'en' else 0
            self.assertEqual(source.count('class="project-name"'), count)
            for entry in migrated:
                dest = entry[code]
                self.assertIn(f'<a href="{dest["url"]}" hreflang="{dest["lang"]}"><span>{dest["name"]}</span>', source)
            for entry in entries:
                if code in entry:
                    dest = entry[code]
                    self.assertEqual(dest['lang'], 'pt-BR' if code == 'pt' else code)
                    self.assertIn(f'<a href="{dest["url"]}" hreflang="{dest["lang"]}"><span>{dest["name"]}</span>', source)
            for dest in fallback:
                name = dest['name']
                self.assertIn(name, source)
                if code != 'en':
                    label = topics[dest['url']][code]
                    self.assertIn(f'{label} <span class="project-name" lang="{dest["lang"]}">{name}</span>', source)
