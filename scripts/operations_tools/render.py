"""Build the six independent GitHub Pages apps from one source.

Run python scripts/operations_tools/render.py <directory containing the six clones>.
Use --check to verify that the exported pages and assets are current.
"""
import argparse
from html import escape as e
import json
from pathlib import Path
from phrases import COPY, LABELS, LANGS, QUESTIONS, SLUGS, UI

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / '_data'
NAV = json.loads((DATA / 'guide-ui.json').read_text())
FINDER = json.loads((DATA / 'finder_copy.json').read_text())
HOST = 'https://ziontechgroup.com'
# Default, minimum, maximum and step.
FIELDS = {
    'cpu': [(45,0,100,'any'), (92,0,100,'any'), (8,.001,100,'any')],
    'capacity': [(50,1,1000000,1), (20,1,1000000,1), (10,1,1000000,1), (25,0,100,'any'), (3,1,5,1)],
    'sla': [(8,.01,100000,'any'), (5,0,100000,'any'), (20,0,1000000,1)],
    'carbon': [(2.4,0,100000,'any'), (100000,0,10000000000,1)],
    'context': [(32000,1,1000000000,1)] + [(v,0,1000000000,1) for v in (2000,8000,6000,4000,4000)]
}
ROOT_LANGUAGE = {'health':'pt'}


def route(key, code):
    suffix = '' if code == ROOT_LANGUAGE.get(key, 'en') else code + '/'
    return '/' + SLUGS[key] + '/' + suffix


def controls(key, code):
    if key == 'health':
        for i, (weight, scores, group) in enumerate(QUESTIONS, 1):
            name, *answers = group[code]
            assert len(answers) == len(scores)
            options = ''.join(f'<option value="{value}">{e(answer)}</option>'
                              for value, answer in zip(scores, answers))
            yield (f'<label><span>{i}. {e(name)}</span>'
                   f'<select required id="q{i}" data-weight="{weight}" data-example="{1 if i == 6 else 2}">'
                   f'<option value="">{e(UI[code][9])}</option>{options}</select></label>')
    else:
        for i, (value, low, high, step) in enumerate(FIELDS[key]):
            yield (f'<label><span>{e(LABELS[key][code][i])}</span>'
                   f'<input id="v{i}" type="number" required step="{step}" min="{low}" max="{high}" '
                   f'value="{value}" inputmode="{"numeric" if step == 1 else "decimal"}">'
                   f'<small>{low} – {high}</small></label>')


def render(key, code):
    nav, u = NAV[code], UI[code]
    title, lead, example, method, label, *messages = COPY[key][code]
    root = '/' + SLUGS[key] + '/'
    alt = ''.join(f'<link rel="alternate" hreflang="{NAV[c]["lang"]}" href="{HOST}{route(key,c)}">\n' for c in LANGS)
    langs = ''.join(f'<a href="{route(key,c)}" lang="{NAV[c]["lang"]}" hreflang="{NAV[c]["lang"]}"'
                    + (' aria-current="page"' if code == c else '') + f'>{NAV[c]["name"]}</a>' for c in LANGS)
    related = ''.join(f'<a href="{route(k,code)}">{e(COPY[k][code][0])} <span aria-hidden="true">→</span></a>'
                      for k in SLUGS if k != key)
    meta = {'messages':messages, 'label':label, 'error':u[11 if key=='health' else 4], 'points':u[12]}
    if key == 'capacity':
        meta['columns'] = [u[13], *LABELS[key][code][-2:], 'Gbit/s']
    finder = f'/zion-app-network/projects-{code}.html#p-{SLUGS[key]}'
    discovery = ('' if code == 'pt' else '/' + code) + '/discovery/#dq'
    fields = '\n'.join(controls(key, code))
    return f'''<!doctype html>
<html lang="{nav["lang"]}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} | Zion Tech Group</title>
<meta name="description" content="{e(lead)}">
<link rel="canonical" href="{HOST}{route(key,code)}">
{alt}<link rel="alternate" hreflang="x-default" href="{HOST}{root}">
<link rel="stylesheet" href="{root}planner.css">
<script defer src="{root}planner.js"></script>
</head>
<body>
<a class="skip" href="#main">{e(nav["skip"])}</a>
<header><div class="wrap top"><a class="brand" href="/{code}/">Zion Tech Group</a>
<nav aria-label="{e(nav["directory"])}"><a href="{finder}">{e(FINDER[code]["title"])}</a>
<a href="{discovery}">{e(nav["discovery"])}</a></nav></div>
<nav class="wrap languages" aria-label="{e(nav["languages"])}">{langs}</nav></header>
<main id="main" class="wrap" tabindex="-1">
<p class="eyebrow">{e(u[0])}</p><h1>{e(title)}</h1><p class="lead">{e(lead)}</p>
<div class="desk">
<form hidden novalidate data-tool="{key}" data-text="{e(json.dumps(meta,ensure_ascii=False))}">
<div class="inputs">{fields}</div>
<div class="actions"><button type="submit">{e(u[10])}</button>
<button id="demo" type="button">{e(u[1])}</button>
<button type="reset">{e(u[2])}</button></div>
<p class="error" role="alert"></p>
<section id="result" tabindex="-1" aria-label="{e(u[8])}" aria-live="polite" aria-atomic="true"></section>
<small>{e(u[3])}</small></form>
<noscript>{e(u[7])}</noscript>
<aside id="task-example"><h2>{e(nav["example"])}</h2><p>{e(example)}</p>
<h2>{e(u[5])}</h2><p>{e(method)}</p></aside></div>
<section class="more"><h2>{e(u[6])}</h2><nav>{related}</nav></section>
</main>
<footer class="wrap"><a href="{finder}">{e(FINDER[code]["title"])}</a>
<a href="https://github.com/Zion-support/{SLUGS[key]}" hreflang="en">{e(nav["source"])}</a></footer>
</body></html>
'''


def export(directory, check):
    for key, slug in SLUGS.items():
        directory.joinpath(slug).mkdir(parents=True, exist_ok=True)
        files = {directory / route(key, code).strip('/') / 'index.html':render(key,code) for code in LANGS}
        for name in ('planner.css', 'planner.js'):
            files[directory / slug / name] = (HERE / name).read_text()
        for path, content in files.items():
            if check:
                if not path.exists() or path.read_text() != content:
                    raise SystemExit(f'Stale file: {path}')
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    export(args.directory, args.check)
