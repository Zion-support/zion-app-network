#!/usr/bin/env python3
"""Render maintained five-language guides without runtime dependencies."""
from __future__ import annotations
import argparse
import html
import json
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'https://ziontechgroup.com'
LOCALES = ('en', 'pt', 'es', 'fr', 'de')
RELEASE = 'network-guides-2026-10-30-v1'
UI = json.loads((ROOT / '_data/guide-ui.json').read_text())

def esc(value):
    return html.escape(str(value), quote=True)

def route(guide, locale):
    suffix = '' if locale == 'en' else '-pt-br' if locale == 'pt' else '-' + locale
    suffix = guide.get('localeSuffixes', {}).get(locale, suffix)
    return '/zion-app-network/' + guide['basePath'] + suffix + '.html'

def local_path(guide, locale):
    return route(guide, locale).removeprefix('/zion-app-network/')

def valid_href(value):
    if value == 'mailto:commercial@ziontechgroup.com':
        return value
    parsed = urlparse(value)
    if value.startswith('/') and not value.startswith('//'):
        return value
    if parsed.scheme == 'https' and parsed.netloc in {'ziontechgroup.com', 'github.com'}:
        return value
    raise ValueError('Unapproved guide URL: ' + value)

def link(href, label, attrs=''):
    return f'<a href="{esc(valid_href(href))}"{attrs}>{esc(label)}</a>'

def comparison_table(table):
    if not table:
        return ''
    headings = ''.join(f'<th scope="col">{esc(label)}</th>' for label in table['columns'])
    rows = []
    for item, *values in table['rows']:
        if len(values) + 1 != len(table['columns']):
            raise ValueError('Table row does not match its column headings')
        cells = ''.join(f'<td>{esc(value)}</td>' for value in values)
        rows.append(f'<tr><th scope="row">{esc(item)}</th>{cells}</tr>')
    return (f'<table class="guide-table"><caption>{esc(table["caption"])}</caption>'
            f'<thead><tr>{headings}</tr></thead><tbody>{"".join(rows)}</tbody></table>')

def load_guides():
    files = sorted((ROOT / '_data').glob('guide-*.json'))
    guides = [json.loads(f.read_text()) for f in files if f.name != 'guide-ui.json']
    for guide in guides:
        if set(guide['locales']) != set(LOCALES):
            raise ValueError('Incomplete locales: ' + guide['id'])
    return guides

def render(guide, locale, guides):
    c, u = guide['locales'][locale], UI[locale]
    prefix = '/' if locale == 'en' else '/' + locale + '/'
    catalog_path = prefix + ('apps-network/' if guide['id'] == 'catalog-navigation' or guide.get('fullCatalog', False) else 'apps/')
    discovery_path = c.get('discoveryPath', '/' + locale + '/discovery/')
    discovery_cta_path = (urlparse(discovery_path)._replace(fragment='dq').geturl()
                          if guide.get('directDiscoveryCta') else discovery_path)
    home = '/' + locale + '/'
    canonical = ORIGIN + route(guide, locale)
    # Keep crawlable page URLs unchanged; only the browser opts into this section.
    preserve_planning_paths = guide['id'] == 'industry-planning'
    language_nav_attrs = ' data-preserve-planning-paths' if preserve_planning_paths else ''
    language_script = '<script defer src="/zion-app-network/assets/preserve-planning-paths-v2.js"></script>' if preserve_planning_paths else ''
    if guide['id'] == 'asset-return-verification':
        language_nav_attrs = ' data-preserve-return-guide'
        language_script = '<script defer src="/zion-app-network/assets/preserve-return-guide-v2.js"></script>'
    if guide['id'] == 'field-service':
        language_nav_attrs = ' data-field-guide-fragment="service-intake"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=field-service-workflow"></script>'
    if guide['id'] == 'service-request':
        language_nav_attrs = ' data-field-guide-fragment="review-handoff"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=service-request-po-site"></script>'
    if guide['id'] == 'govtech':
        language_nav_attrs = ' data-field-guide-fragment="services"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=govtech-review-sections"></script>'
    if guide['id'] == 'legal-ops':
        language_nav_attrs = ' data-field-guide-fragment="documents"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=legal-review-sections"></script>'
    if guide['id'] == 'storage-maintenance':
        language_nav_attrs = ' data-field-guide-fragment="client-review"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=storage-execution-evidence"></script>'
    if guide['id'] == 'people-energy':
        language_nav_attrs = ' data-field-guide-fragment="people-planning"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=people-energy-baseline"></script>'
    if guide['id'] == 'mining-planning':
        language_nav_attrs = ' data-field-guide-fragment="sample-coverage"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=mining-sample-coverage"></script>'
    if guide['id'] == 'reliability-sre':
        language_nav_attrs = ' data-field-guide-fragment="controlled-change"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=incident-evidence"></script>'
    if guide['id'] == 'q4-showcase':
        language_nav_attrs = ' data-field-guide-fragment="property"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=q4-showcase-sections"></script>'
    if guide['id'] == 'real-estate':
        language_nav_attrs = ' data-field-guide-fragment="property-resources"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=property-resources"></script>'
    if guide['id'] == 'form-builder-planning':
        language_nav_attrs = ' data-field-guide-fragment="request-to-completion"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=form-builder-starting-point"></script>'
    if guide['id'] == 'calculator-planning':
        language_nav_attrs = ' data-field-guide-fragment="planning-tools"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=calculator-planning-sections"></script>'
    if guide['id'] == 'green-education':
        language_nav_attrs = ' data-field-guide-fragment="education"'
        language_script = '<script defer src="/zion-app-network/assets/preserve-field-guide-fragments-v2.js?v=green-education-energy-anchor"></script>'
    if guide['id'] == 'catalog-navigation':
        language_nav_attrs = ' data-preserve-catalog-resource-path'
        language_script = '<script defer src="/zion-app-network/assets/preserve-catalog-resource-path.js?v=translated-collections"></script>'
    guide_style = ('<style>#reliability:focus{outline:2px solid var(--focus);outline-offset:4px}</style>'
                   if guide['id'] == 'infrastructure' else '')
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{UI[l]["lang"]}" href="{ORIGIN + route(guide,l)}">' for l in LOCALES)
    languages = ''.join(link(route(guide,l), UI[l]['name'], f' lang="{UI[l]["lang"]}" hreflang="{UI[l]["lang"]}"' + (' aria-current="page"' if l == locale else '')) for l in LOCALES)
    navigation = link(home,u['home']) + link(catalog_path,u['catalog']) + link('/zion-app-network/directory-'+locale+'.html',u['directory']) + link(discovery_path,u['discovery'])
    toc = ''.join(f'<a href="#{esc(s["id"])}">{esc(s["title"])}</a>' for s in c['sections'])
    sections = []
    for section in c['sections']:
        cards = []
        for resource in section['resources']:
            source_attrs = f' aria-label="{esc(u["source"] + ": " + resource["name"])}"'
            source = link(resource['source'],u['source'],source_attrs) if resource.get('source') else ''
            lang = resource.get('language', locale)
            language_note = f'<span class="language-note">{esc(u["english"])}</span>' if lang == 'en' and locale != 'en' else ''
            attrs = f' hreflang="{esc(UI.get(lang,{"lang":lang})["lang"])}"'
            if resource['href'].startswith('mailto:'):
                language_note, attrs = '', ''
            elif lang == 'und':
                language_note = f'<span class="language-note">{esc(u["unverifiedLanguage"])}</span>'
                attrs = ''
            label = resource.get("linkLabel",u["open"])
            if label == u["open"]:
                attrs += f' aria-label="{esc(label + ": " + resource["name"])}"'
            related = resource.get("relatedLink")
            related_links = resource.get("relatedLinks", [related] if related else [])
            nearby = "".join(
                link(item["href"], item["label"], f' hreflang="{esc(u["lang"])}"')
                for item in related_links
            )
            card_attrs, heading_attrs = '', ''
            if anchor := resource.get('anchorId'):
                heading_id = anchor + '-title'
                card_attrs = f' id="{esc(anchor)}" tabindex="-1" aria-labelledby="{esc(heading_id)}"'
                heading_attrs = f' id="{esc(heading_id)}"'
            recovery_note, recovery_link = '', ''
            if guide['id'] == 'infrastructure' and section['id'] == 'reliability':
                if recovery := resource.get('recoveryExample'):
                    recovery_note = f'<p>{esc(recovery["note"])}</p>'
                    recovery_link = link(recovery['href'], recovery['label'], f' hreflang="{esc(u["lang"])}"')
                    recovery_link = recovery_link.replace('<a ', '<a data-recovery-data-gap ', 1)
            cards.append(f'<article class="card"{card_attrs}><h3{heading_attrs}>{esc(resource["name"])}</h3><p>{esc(resource["description"])}</p>{recovery_note}<div class="card-links">{link(resource["href"],label,attrs)}{nearby}{recovery_link}{source}</div>{language_note}</article>')
        table = comparison_table(section.get('table'))
        focus = ' tabindex="-1"' if (guide['id'], section['id']) in {('people-energy', 'energy-water'), ('mining-planning', 'sample-coverage'), ('reliability-sre', 'controlled-change'), ('reliability-sre', 'incident-evidence'), ('reliability-sre', 'on-call-planning'), ('reliability-sre', 'azure-pipelines-hosted-image-readiness'), ('reliability-sre', 'ibm-cloud-elasticsearch-gen1-readiness'), ('reliability-sre', 'splunk-uba-continuity-readiness'), ('reliability-sre', 'cloud-sql-mysql-80-extended-support-readiness'), ('reliability-sre', 'azure-cli-contract-readiness'), ('reliability-sre', 'apigee-llm-gateway-readiness'), ('reliability-sre', 'databricks-january-2027-readiness'), ('reliability-sre', 'snowflake-data-quality-privilege-readiness'), ('reliability-sre', 'aws-data-exchange-daas-continuity-readiness'), ('reliability-sre', 'apple-developer-id-g2-continuity-readiness'), ('reliability-sre', 'dynatrace-account-api-continuity-readiness'), ('reliability-sre', 'dynatrace-ai-observability-evaluations-readiness'), ('service-request', 'review-handoff'), ('service-request', 'ibm-hpcs-private-pki-readiness'), ('service-request', 'amazon-workmail-continuity-readiness'), ('service-request', 'ibm-maas360-support-channel-readiness'), ('service-request', 'azure-apss-continuity-readiness'), ('service-request', 'rescheduled-installation'), ('service-request', 'define-request'), ('service-request', 'prepare-quote'), ('field-service', 'service-intake'), ('field-service', 'service-workflow'), ('field-service', 'field-resources'), ('form-builder-planning', 'request-to-completion'), ('storage-maintenance', 'maintenance-brief'), ('storage-maintenance', 'client-review'), ('storage-maintenance', 'spare-readiness'), ('storage-maintenance', 'execution-evidence'), ('storage-maintenance', 'ontap-tools-106-readiness'), ('storage-maintenance', 'oracle-autonomous-backup-retention-readiness'), ('storage-maintenance', 'ibm-vpc-file-storage-nfs-readiness'), ('storage-maintenance', 'dell-vplex-vs2-continuity-readiness'), ('storage-maintenance', 'veeam-data-cloud-salesforce-retention-readiness'), ('calculator-planning', 'more-planning'), ('calculator-planning', 'planning-tools'), ('govtech', 'services'), ('govtech', 'operations'), ('legal-ops', 'documents'), ('legal-ops', 'review-status'), ('industry-planning', 'planning-paths'), ('industry-planning', 'logistics-shift-handoff'), ('infrastructure', 'reliability'), ('infrastructure', 'azure-blueprints-retirement-readiness'), ('infrastructure', 'ibm-cos-flex-to-csi-readiness'), ('infrastructure', 'red-hat-satellite-620-readiness'), ('infrastructure', 'azure-front-door-classic-readiness'), ('infrastructure', 'rhosp-director-operator-continuity-readiness'), ('infrastructure', 'session-smart-router-62-continuity-readiness'), ('infrastructure', 'suse-edge-32-continuity-readiness'), ('infrastructure', 'model-armor-v4-readiness'), ('infrastructure', 'prisma-access-colo-connect-100g-readiness'), ('infrastructure', 'cisco-x2-optics-continuity-readiness'), ('infrastructure', 'cisco-industrial-ios-15-2-7e-continuity-readiness'), ('infrastructure', 'azure-ai-gateway-resource-migration-readiness'), ('infrastructure', 'red-hat-rhel6-els-long-life-readiness'), ('infrastructure', 'ibm-rational-clearcase-clearquest-continuity-readiness'), ('asset-return-verification', 'split-custody'), ('asset-return-verification', 'rental-kit'), ('asset-return-verification', 'verify-return'), ('people-energy', 'people-planning'), ('real-estate', 'property-resources'), ('q4-showcase', 'property'), ('q4-showcase', 'education'), ('q4-showcase', 'energy'), ('q4-showcase', 'space'), ('q4-showcase', 'platform'), ('q4-showcase', 'governance'), ('green-education', 'pilot-decision'), ('green-education', 'education'), ('green-education', 'energy'), ('form-builder-planning', 'starting-point'), ('form-builder-planning', 'tray-fit'), ('form-builder-planning', 'return-intake')} else ''
        if guide['id'] == 'catalog-navigation' and section['id'] in {
            f'start-here-{locale}', f'resource-path-{locale}', f'operational-planning-{locale}', f'field-ticket-{locale}',
            f'translated-collections-{locale}',
        }:
            focus = ' tabindex="-1"'
        return_action = ''
        if destination := section.get('returnLink'):
            return_action = '<p>' + link(
                destination['href'], destination['label'],
                f' hreflang="{esc(u["lang"])}" data-guide-section-return',
            ) + '</p>'
        follow_up_action = ''
        if follow_up := section.get('followUpLink'):
            follow_up_action = '<p>' + link(
                follow_up['href'], follow_up['label'],
                f' hreflang="{esc(u["lang"])}" data-guide-section-follow-up',
            ) + ' ' + esc(follow_up['note']) + '</p>'
        section_languages = ''
        if guide['id'] == 'infrastructure' and section['id'] == 'reliability':
            language_label = {
                'en': 'Read this recovery section in another language',
                'pt': 'Leia esta seção de recuperação em outro idioma',
                'es': 'Lee esta sección de recuperación en otro idioma',
                'fr': 'Lire cette section sur la reprise dans une autre langue',
                'de': 'Diesen Wiederherstellungsabschnitt in einer anderen Sprache lesen',
            }[locale]
            section_links = ''.join(
                link(route(guide, l) + '#reliability', UI[l]['name'],
                     f' lang="{UI[l]["lang"]}" hreflang="{UI[l]["lang"]}"')
                for l in LOCALES if l != locale
            )
            section_languages = (
                f'\n<p id="recovery-section-languages-label"><strong>{esc(language_label)}</strong></p>'
                f'\n<nav class="recovery-section-languages" aria-labelledby="recovery-section-languages-label">'
                f'{section_links}</nav>\n'
            )
        sections.append(f'<section class="section" id="{esc(section["id"])}"{focus} aria-labelledby="{esc(section["id"])}-title"><h2 id="{esc(section["id"])}-title">{esc(section["title"])}</h2>{section_languages}<p class="section-intro">{esc(section["intro"])}</p>{table}{return_action}{follow_up_action}<div class="grid">{"".join(cards)}</div></section>')
    def render_step(step):
        resource = step.get('link')
        action = ''
        if resource:
            action = '<p>' + link(resource['href'], resource['label'], f' hreflang="{esc(u["lang"])}"') + '</p>'
        return f'<li><h3>{esc(step["title"])}</h3><p>{esc(step["body"])}</p>{action}</li>'

    steps = ''.join(render_step(step) for step in c['steps'])
    practice_focus = ' tabindex="-1"' if guide['id'] in {'form-builder-planning', 'service-request'} else ''
    # A staged family can link outward without rewriting every existing guide.
    related_ids = set(guide.get('relatedGuideIds', []))
    related = ''.join(link(route(g,locale),g['locales'][locale]['title']) for g in guides if g['id'] != guide['id'] and (g.get('showInRelatedGuides', True) or g['id'] in related_ids))
    legacy = ''
    if guide.get('legacyLinks'):
        legacy_links = ''.join(link(item['href'],u['collection']+' '+str(item['number']),' hreflang="en"') for item in guide['legacyLinks'])
        legacy = f'<p>{esc(u["legacy"])}</p><nav aria-label="{esc(u["legacy"])}">{legacy_links}</nav>'
    structured = json.dumps({'@context':'https://schema.org','@type':'CollectionPage','name':c['title'],'description':c['description'],'url':canonical,'inLanguage':u['lang']},ensure_ascii=False).replace('<','\\u003c')
    return f'''<!doctype html>
<html lang="{u['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(c['title'])} | Zion Tech Group</title><meta name="description" content="{esc(c['description'])}"><meta name="robots" content="index,follow">
<link rel="canonical" href="{canonical}">
{alternates}
<link rel="alternate" hreflang="x-default" href="{ORIGIN+route(guide,'en')}">
<meta property="og:title" content="{esc(c['title'])}"><meta property="og:description" content="{esc(c['description'])}"><meta property="og:url" content="{canonical}"><meta property="og:type" content="website">
<link rel="stylesheet" href="/zion-app-network/assets/network-guides.css"><script type="application/ld+json">{structured}</script>{language_script}{guide_style}</head>
<body data-guide-release="{RELEASE}" data-guide="{esc(guide['id'])}">
<a class="skip" href="#main">{esc(u['skip'])}</a>
<header><div class="wrap top"><a class="brand" href="{home}">Zion Tech Group<span>Apps Network</span></a><nav aria-label="{esc(u['catalog'])}">{navigation}</nav></div><nav class="wrap languages"{language_nav_attrs} aria-label="{esc(u['languages'])}">{languages}</nav></header>
<main class="wrap" id="main" tabindex="-1"><section class="hero" aria-labelledby="page-title"><p class="eyebrow">{esc(u['guide'])}</p><h1 id="page-title">{esc(c['title'])}</h1><p class="lead">{esc(c['intro'])}</p></section>
<div class="guide-contents"><p>{esc(u['contents'])}</p><nav aria-label="{esc(u['contents'])}">{toc}<a href="#practice">{esc(u['steps'])}</a></nav></div>
{''.join(sections)}
<section class="section" id="practice"{practice_focus} aria-labelledby="practice-title"><h2 id="practice-title">{esc(u['steps'])}</h2><ol class="steps">{steps}</ol><div class="example"><p class="eyebrow">{esc(u['example'])}</p><h3>{esc(c['example']['title'])}</h3><p>{esc(c['example']['body'])}</p></div><aside class="scope" aria-labelledby="scope-title"><h2 id="scope-title">{esc(u['scope'])}</h2><p>{esc(c['scope'])}</p></aside></section>
<section class="section" aria-labelledby="related-title"><h2 id="related-title">{esc(u['related'])}</h2><p class="section-intro">{esc(u['relatedText'])}</p><nav class="related" aria-label="{esc(u['related'])}">{related}</nav>{legacy}</section>
<section class="section discovery" aria-labelledby="discovery-title"><h2 id="discovery-title">{esc(u['discovery'])}</h2><p>{esc(u['discoveryText'])}</p><div class="actions">{link(discovery_cta_path,u['discovery'],' class="button"')}{link(catalog_path,u['catalog'])}</div></section>
</main><footer><div class="wrap"><p>{esc(u['footer'])}</p><nav aria-label="{esc(u['catalog'])}">{navigation}{link('https://github.com/Zion-support/zion-app-network',u['source'])}</nav><p>Zion Tech Group</p></div></footer></body></html>
'''

def run(check=False):
    guides = load_guides()
    mismatches = []
    for guide in guides:
        for locale in LOCALES:
            target = ROOT / local_path(guide,locale)
            output = render(guide,locale,guides)
            if check:
                if not target.exists() or target.read_text() != output:
                    mismatches.append(str(target.relative_to(ROOT)))
            else:
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text(output)
    if mismatches:
        raise SystemExit('Run render_localized_guides.py; stale output: ' + ', '.join(mismatches))
    print(f'{"Verified" if check else "Rendered"} {len(guides)*len(LOCALES)} pages from {len(guides)} guide families.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true')
    run(parser.parse_args().check)
