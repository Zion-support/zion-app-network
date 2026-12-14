"""Build the language routes and connect the archived stories to the shared layout."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = '/zion-app-network/'
NAV = re.compile(r'<nav data-collection-index\b.*?</nav>', re.S)
READER = re.compile(r'<nav data-reader-languages\b.*?</nav>', re.S)


def data(key):
    return json.loads((ROOT / '_data' / (key + '.json')).read_text())


def save(path, content, check):
    if check:
        if not path.is_file() or path.read_text() != content:
            raise SystemExit('Stale file: ' + str(path.relative_to(ROOT)))
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)


def build(check=False):
    ui = data('guide-ui')
    notes = data('reading_notes')
    rows = data('collection_index')
    expected = {row['id'] for row in rows if not (row.get('calculator') or row.get('guide'))}
    if set(notes) != expected:
        raise ValueError('Every collection must have exactly one type of localized page')
    for row in rows:
        key = row['id']
        if key not in notes:
            continue
        if set(notes[key]) != set(ui) or not all(notes[key].values()):
            raise ValueError('Incomplete translations: ' + key)
        for lang, item in ui.items():
            # Pages builds the shared Liquid layout. Keep the versioned route files minimal.
            content = f'---\nlayout: collection_reader\nlocale: {lang}\nentry_key: {key}\n---\n'
            save(ROOT / 'read' / lang / (key + '.html'), content, check)
        for file in filter(None, (row['file'], row.get('portuguese'))):
            path = ROOT / file
            src = path.read_text()
            old = NAV.search(src).group()
            links = ''.join(
                f'<a lang="{lang["lang"]}" hreflang="{lang["lang"]}" '
                f'href="{BASE}read/{code}/{key}.html" '
                'style="display:inline-flex;align-items:center;min-height:44px;color:#86e6ff;'
                f'text-decoration:underline;padding:0 .45rem">{lang["name"]}</a>'
                for code, lang in ui.items())
            caption = 'Ler esta coleção' if file == row.get('portuguese') else 'Read this collection'
            nav = (f'<nav data-reader-languages aria-label="{caption}" style="display:flex;flex-wrap:wrap;'
                   'align-items:center;justify-content:center;gap:.3rem;padding:.65rem;background:#101c30;'
                   f'color:#f4f7ff;font:500 1rem/1.4 system-ui"><strong>{caption}</strong>{links}</nav>')
            if READER.search(src):
                src = READER.sub(lambda _: nav, src, count=1)
            else:
                if src.count('</body>') != 1:
                    raise ValueError('Missing closing body in ' + file)
                src = src.replace(old, nav, 1).replace('</body>', old + '</body>', 1)
            save(path, src, check)
    print(f'{len(notes) * len(ui)} localized reading routes across {len(notes)} collections')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(parser.parse_args().check)
