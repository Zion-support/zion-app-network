"""Rebuild the directory from the collections and an assembled homepage (out/).

Usage: python3 scripts/index_projects.py ../zion-support.github.io/out
The map stores references to collection items so edits to titles and translations
take effect in every view. No network request is made during a Pages build.
"""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LANGS = ('en', 'pt', 'es', 'fr', 'de')


class Catalog(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.cards = {}
        self.slug = self.href = None
        self.feed(path.read_text())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'div' and attrs.get('class') == 'card' and attrs.get('id', '').startswith('app-'):
            self.slug = attrs['id'][4:]
        if tag == 'a' and self.slug:
            self.href = attrs['href']

    def handle_data(self, text):
        if self.slug and self.href:
            if self.slug in self.cards or not self.href.endswith('/' + self.slug + '/'):
                raise ValueError((self.slug, self.href))
            self.cards[self.slug] = (self.href, text.strip())
            self.slug = self.href = None


def build(out):
    rows = json.loads((ROOT / '_data/collection_index.json').read_text())
    profiles = {}
    for lang in LANGS:
        prefix = '' if lang == 'en' else lang
        cards = Catalog(out / prefix / 'apps-network/index.html').cards
        if not cards or (profiles and profiles.keys() != cards.keys()):
            raise ValueError(f'Catalog mismatch in {lang}')
        for slug, (url, title) in cards.items():
            card = profiles.setdefault(slug, {'names': {}, 'groups': []})
            if lang == 'en' and url == f'/{slug}/':
                card['root'] = True
            elif url != f'/{lang}/{slug}/':
                raise ValueError(url)
            card['names'][lang] = title

    for i, row in enumerate(rows):
        for j, dest in enumerate(row['projects']):
            url = (dest.get('base') or dest['en'])['url']
            parts = url.strip('/').split('/')
            # Standalone apps may keep the original Portuguese page at /slug/.
            slug = parts[-2] if len(parts) == 2 and parts[-1] in LANGS else parts[-1].removesuffix('.html')
            if not re.fullmatch('[a-z0-9-]+', slug):
                raise ValueError(url)
            entry = profiles.setdefault(slug, {'ref': [i, j], 'groups': []})
            if 'names' in entry:
                for lang in LANGS:
                    prefix = '' if lang == 'en' and entry.get('root') else '/' + lang
                    if dest[lang]['url'] != f'{prefix}/{slug}/':
                        raise ValueError(f'Conflicting paths for {slug}')
            else:
                group, item = entry['ref']
                if rows[group]['projects'][item] != dest:
                    raise ValueError(f'Conflicting translations for {slug}')
            if i not in entry['groups']:
                entry['groups'].append(i)
    # Preserve display order explicitly. Each project has a permanent fragment
    # and a next link, even with scripting disabled.
    from operations_tools.phrases import SLUGS
    for slug in (*SLUGS.values(), 'finops-spend-analyzer', 'ai-compliance-guardian', 'returns-optimization-ai'):
        profiles[slug]['example'] = True
    order = list(profiles)
    for index, record in enumerate(profiles.values()):
        record['next'] = order[(index + 1) % len(order)]
    return profiles


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    data = build(args.out)
    lines = [json.dumps(k) + ':' + json.dumps(v, ensure_ascii=False, separators=(',', ':'))
             for k, v in data.items()]
    (ROOT / '_data/project_map.json').write_text('{\n' + ',\n'.join(lines) + '\n}\n')
    print(len(lines), 'projects')
