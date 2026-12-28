"""Build the two operations guides from the same destinations used by the index."""
import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = '/zion-app-network/'
SITE = 'https://ziontechgroup.com'
GITHUB = 'https://github.com/Zion-support/'
INCIDENT, VISIT = 'batch50-sept26', 'batch91-oct05'


def load(name):
    return json.loads((ROOT / '_data' / (name + '.json')).read_text())


UI = load('guide-ui')
COPY = load('operations_cases')
ROWS = {row['id']: row for row in load('collection_index')}


def path(key, locale):
    return BASE + ROWS[key]['guide'] + ('' if locale == 'en' else '-' + locale) + '.html'


def link(url, name, attrs=''):
    return f'<a href="{escape(url)}"{attrs}>{escape(name)}</a>'


def render(key, locale):
    c, ui = COPY[locale], UI[locale]
    lang = ui['lang']
    row = ROWS[key]
    incident = key == INCIDENT
    title = c['incident' if incident else 'visit']
    intro = c['intro' if incident else 'brief']
    other = VISIT if incident else INCIDENT
    times = ([('09:04', 'first'), ('09:08', 'second'), ('09:16', 'third')] if incident else
             [('09:00', 'entry'), ('10:00', 'test'), ('10:10', 'close')])
    sequence = ''.join(f'<li><time datetime="{t}">{t}</time><p>{escape(c[name])}</p></li>' for t, name in times)
    canonical = SITE + path(key, locale)
    alternates, languages, indices = [], [], []
    for code, u in UI.items():
        dest = path(key, code)
        tag = u['lang']
        alternates.append(f'<link rel="alternate" hreflang="{tag}" href="{SITE}{dest}">')
        attrs = f' lang="{tag}" hreflang="{tag}"'
        current = ' aria-current="page"' if locale == code else ''
        languages.append(link(dest, u['name'], attrs + current))
        indices.append(link(f'{BASE}collections-{code}.html#{key}', u['name'], attrs))
    cards = []
    for i, item in enumerate(row['projects']):
        d = item.get(locale, item.get('base'))
        question = c[('p' if incident else 'v') + str(i)]
        target = link(d['url'], d['name'], f' hreflang="{d["lang"]}"')
        source = ''
        if not incident:
            repo = item['en']['url'].split('/')[1]
            source = link(GITHUB + repo, ui['source'], ' hreflang="en"')
        cards.append(f'<li><p>{escape(question)}</p><div class="card-links">{target}<small>{d["lang"][:2].upper()}</small>{source}</div></li>')
    if not incident:
        # This project's deployment opens the corporate shell. Keep the verified repository.
        source = link(GITHUB + 'zion-ai-code-assistant', 'AI Code Assistant · ' + ui['source'], ' hreflang="en"')
        cards.append(f'<li><p>{escape(c["v3"])}</p><div class="card-links">{source}<small>EN</small></div></li>')
    prefix = '' if locale == 'en' else '/' + locale
    discovery = ('' if locale == 'pt' else '/' + locale) + '/discovery/#dq'
    heading = escape(title)
    description = escape(intro)
    visit_report = ''
    if not incident:
        report_suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
        report_href = BASE + 'field-service-completion-pack-2026' + report_suffix + '.html#report'
        report_link = link(report_href, c['visitReportLink'], f' hreflang="{lang}" data-visit-report-handoff')
        visit_report = f'\n<p>{escape(c["visitReportPending"])} {report_link}.</p>'
        representative_href = BASE + 'field-service-completion-pack-2026' + report_suffix + '.html#representative-test'
        representative_link = link(representative_href, c['visitRepresentativeLink'],
                                   f' hreflang="{lang}" data-visit-representative-test')
        visit_report += f'\n<p>{escape(c["visitRepresentativePending"])} {representative_link}.</p>'
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{heading} | Zion Tech Group</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{canonical}">
{chr(10).join(alternates)}
<link rel="alternate" hreflang="x-default" href="{SITE}{path(key,'en')}">
<meta property="og:title" content="{heading}"><meta property="og:description" content="{description}"><meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="{BASE}assets/network-guides.css">
<link rel="stylesheet" href="{BASE}assets/operations-cases.css">
</head><body>
<a class="skip" href="#main">{escape(ui['skip'])}</a>
<header><div class="wrap top"><a class="brand" href="/{locale}/">Zion Tech Group</a>
<nav aria-label="{escape(ui['directory'])}">{link(BASE+'collections-'+locale+'.html#'+key,c['more'])}{link(prefix+'/apps-network/',ui['catalog'])}{link(discovery,ui['discovery'])}</nav></div>
<nav class="wrap languages" aria-label="{escape(ui['languages'])}">{''.join(languages)}</nav></header>
<main class="wrap" id="main" tabindex="-1">
<section class="hero"><p class="eyebrow">{escape(ui['example'])} · {escape(row['titles'][locale])}</p>
<h1>{heading}</h1><p class="lead">{description}</p></section>
<ol class="timeline">{sequence}</ol>
<details class="answer"><summary>{escape(c['inspect'])}</summary>
<p>{escape(c['finding' if incident else 'decision'])}</p>{visit_report}</details>
<section class="section" id="tools"><h2>{escape(c['tools'])}</h2>
<p class="section-intro">{escape(c['note'])}</p>
<ul class="grid resources">{chr(10).join(cards)}</ul></section>
<section class="section"><h2>{escape(ui['related'])}</h2><nav class="related">{link(path(other,locale),c['visit' if incident else 'incident'])}{link(BASE+'app-network-batch49-sept26'+('' if locale=='en' else '-'+locale)+'.html',ROWS[VISIT]['projects'][1][locale]['name']+' · FS-90')}</nav></section>
</main>
<footer><div class="wrap"><p>{escape(c['more'])}</p><nav data-collection-index aria-label="{escape(c['more'])}">{''.join(indices)}</nav>
<nav>{link(BASE+'directory-'+locale+'.html',ui['directory'])}{link(GITHUB+'zion-app-network',ui['source'])}</nav></div></footer>
</body></html>
"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for key in (INCIDENT, VISIT):
        for locale in UI:
            target = ROOT / path(key, locale).removeprefix(BASE)
            output = render(key, locale)
            if args.check:
                if not target.exists() or target.read_text() != output:
                    raise SystemExit('Stale guide: ' + target.name)
            else:
                target.write_text(output)
    print('10 operations guides verified' if args.check else '10 operations guides rendered')
