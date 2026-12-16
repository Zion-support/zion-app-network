"""Build the FS-90 collection and optionally stage each standalone Pages project.

Run with --projects DIR to stage app files in DIR/<repository>/.
Only the five collection pages belong in the network project.
"""
import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://ziontechgroup.com'
DATA = json.loads((ROOT / '_data/field-visit.json').read_text())
UI = json.loads((ROOT / '_data/guide-ui.json').read_text())
ORDER = DATA['order']
HUB = 'app-network-batch49-sept26'
STYLE = """
.case-grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(1rem,4vw,3.5rem);align-items:start;margin-block:3rem}
.case-grid h1{font-size:clamp(2rem,4vw,3.25rem)}
.review{padding:clamp(1rem,3vw,2rem);border-radius:1rem;border:1px solid #45567a;background:#111d33}
.review h2{font-size:1.4rem}.review label,.review .count{display:flex;gap:.8rem;align-items:center;min-height:48px}
.review label{padding-block:.7rem;border-top:1px solid #344360;cursor:pointer;overflow-wrap:anywhere}
.review input{flex:none;width:1.3rem;height:1.3rem;accent-color:#67e8f9;margin:0}
.review button,.review summary{font:inherit;font-weight:650;color:#8beaff;cursor:pointer;min-height:44px;padding-block:.55rem}
.review button{background:none;border:0;text-decoration:underline;text-underline-offset:.25rem}
.review :focus-visible{outline:3px solid #fde68a;outline-offset:3px}
.review .count{justify-content:space-between;flex-wrap:wrap;color:#ddd6fe;padding-top:.65rem}
.review progress{width:100%;height:.6rem;accent-color:#67e8f9}
.review details{border-top:1px solid #45567a;padding-top:.5rem}.review details p{color:#dce8ff}
[hidden]{display:none!important}.step-label{color:var(--violet);font-weight:700;font-variant-numeric:tabular-nums}
.related a span{margin-right:.6rem}.card h2{font-size:1.35rem}.card .step-label{color:var(--violet)}
@media(max-width:760px){.case-grid{grid-template-columns:1fr;margin-block:1.5rem}}
@media print{.review{color:#111;background:white}.review button{display:none}}
"""
SCRIPT = """(() => {
  const box = document.querySelector('.review');
  const inputs = Array.from(box.querySelectorAll('input'));
  const progress = box.querySelector('progress');
  const total = box.querySelector('output');
  function refresh() {
    const count = inputs.filter(input => input.checked).length;
    progress.value = count;
    total.textContent = total.dataset.label + ' · ' + count + ' / ' + inputs.length;
  }
  box.addEventListener('change', refresh);
  box.querySelector('button').addEventListener('click', () => {
    for (const input of inputs) { input.checked = false; }
    box.querySelector('details').open = false;
    refresh();
    inputs[0].focus();
  });
  window.addEventListener('pageshow', refresh);
  refresh();
  box.querySelector('[hidden]').hidden = false;
})();"""


def route(code, slug=None):
    if slug:
        return '/' + slug + '/' + ('' if code == 'en' else code + '/')
    return '/zion-app-network/' + HUB + ('' if code == 'en' else '-' + code) + '.html'


def link(url, text, attrs=''):
    return f'<a href="{escape(url)}"{attrs}>{escape(text)}</a>'


def review(card, c):
    labels = ''.join(f'<label><input type="checkbox">{escape(item)}</label>' for item in card['items'])
    return f"""<section class="review" aria-labelledby="review-heading">
<h2 id="review-heading">{escape(c['review'])}</h2>{labels}
<div hidden><div class="count"><output aria-live="polite" data-label="{escape(c['checked'])}"></output>
<button type="button">{escape(c['reset'])}</button></div><progress aria-hidden="true" max="3" value="0"></progress></div>
<details><summary>{escape(c['answer'])}</summary><p>{escape(card['answer'])}</p></details>
</section>"""


def render(code, slug=None):
    c, ui = DATA['locales'][code], UI[code]
    alt, language = [], []
    for key, item in UI.items():
        lang = item['lang']
        href = route(key, slug)
        alt.append(f'<link rel="alternate" hreflang="{lang}" href="{ORIGIN}{href}">')
        current = ' aria-current="page"' if key == code else ''
        language.append(link(href, item['name'], f' lang="{lang}" hreflang="{lang}"{current}'))
    alt.append(f'<link rel="alternate" hreflang="x-default" href="{ORIGIN}{route("en", slug)}">')
    prefix = '/' if code == 'en' else f'/{code}/'
    catalog = prefix + 'apps-network/#field'
    discovery = ('/' if code == 'pt' else f'/{code}/') + 'discovery/#dq'
    suffix = {'en':'', 'pt':'-pt-br'}.get(code, '-' + code)
    guide = '/zion-app-network/app/network-field-service-showcase' + suffix + '.html#service-workflow'
    nav = link('/' + code + '/', ui['home']) + link(catalog, ui['catalog']) + link(discovery, ui['discovery'])
    actions = link(prefix + 'zion-ai-hours-tracker/#task-example', c['record'], ' class="button"') + link(guide, c['verify'])
    cards = list(zip(ORDER, c['cards'], strict=True))
    links = []
    for n, (name, card) in enumerate(cards, 1):
        if name == slug:
            continue
        target = route(code, name)
        if slug:
            links.append(f'<a href="{target}"><span class="step-label">{n:02}</span>{escape(card["title"])}</a>')
        else:
            links.append(f'<article class="card"><p class="step-label">{escape(c["step"])} {n:02}</p>'
                         f'<h2>{link(target, card["title"])}</h2><p>{escape(card["case"])}</p></article>')
    script = ''
    if slug:
        index = ORDER.index(slug)
        card = c['cards'][index]
        title, description = card['title'], card['case']
        active = link(route(code), c['title'])
        content = f"""<div class="case-grid"><div><p class="eyebrow">{escape(c['scenario'])} · {index+1} / 6</p>
<h1>{escape(title)}</h1><p class="lead">{escape(description)}</p><p>{escape(c['intro'])}</p>{active}</div>
{review(card, c)}</div><h2 id="steps">{escape(c['browse'])}</h2><nav class="related" aria-labelledby="steps">{''.join(links)}</nav>"""
        script = '<script>' + SCRIPT + '</script>'
    else:
        title, description = c['title'], c['summary']
        content = f"""<section class="hero"><p class="eyebrow">{escape(c['scenario'])}</p>
<h1>{escape(title)}</h1><p class="lead">{escape(description)}</p></section><div class="grid">{''.join(links)}</div>"""
    repo = slug or 'zion-app-network'
    plans_path, plans_lang = ('/plans/', 'pt-BR') if code == 'pt' else ('/en/plans/', 'en')
    footer = link(plans_path, c['plans'], f' hreflang="{plans_lang}"') + link('https://github.com/Zion-support/' + repo, c['source'])
    return f"""<!doctype html>
<html lang="{ui['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | Zion Tech Group</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{ORIGIN}{route(code,slug)}">{''.join(alt)}
<link rel="stylesheet" href="/zion-app-network/assets/network-guides.css"><style>{STYLE}</style></head>
<body><a class="skip" href="#main">{escape(ui['skip'])}</a>
<header><div class="wrap top"><a class="brand" href="/{code}/">Zion Tech Group<span>FS-90</span></a>
<nav aria-label="{escape(ui['catalog'])}">{nav}</nav></div>
<nav class="wrap languages" aria-label="{escape(ui['languages'])}">{''.join(language)}</nav></header>
<main class="wrap" id="main" tabindex="-1">{content}
<aside class="scope"><p>{escape(c['scope'])}</p><nav class="actions" aria-label="{escape(ui['resources'])}">{actions}</nav></aside></main>
<footer><div class="wrap"><nav aria-label="{escape(ui['directory'])}">{link('/zion-app-network/directory-' + code + '.html', ui['directory'])}{footer}</nav></div></footer>
{script}</body></html>
"""


def build(projects=None, check=False):
    if set(DATA['locales']) != set(UI) or len(set(ORDER)) != 6:
        raise ValueError('Incomplete FS-90 editions')
    for code in UI:
        for slug in [None] + (ORDER if projects else []):
            path = route(code, slug)
            target = projects / path[1:] / 'index.html' if slug else ROOT / Path(path).name
            source = render(code, slug)
            if check:
                if source != target.read_text():
                    raise ValueError(f'Stale edition {target}')
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(source)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--projects', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    build(args.projects, args.check)
