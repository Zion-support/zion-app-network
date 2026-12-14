"""Generate the minimal GitHub Pages routes for the translated project notes."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def routes():
    data = json.loads((ROOT / '_data/project_briefs.json').read_text())
    for slug, item in data['items'].items():
        for code in data['ui']:
            path = ROOT / 'brief' / code / (slug + '.html')
            yield path, f'---\nlayout: project_brief\nlocale: {code}\nproject: {slug}\n---\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for path, contents in routes():
        if args.check:
            if not path.exists() or path.read_text() != contents:
                raise SystemExit(f'Unexpected route: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents)
