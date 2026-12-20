#!/usr/bin/env python3
"""Offline source contract for the current multilingual Operations release.

Reads repository HTML only. No network, browser, forms, secrets or external actions.
"""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

SITE='https://ziontechgroup.com'
LANGS=['en','pt-BR','es','fr','de']
LANGUAGE_NAMES=['English','Português','Español','Français','Deutsch']
OPERATIONS_CATALOG_COUNTS={'en':3,'pt-BR':3,'es':2,'fr':2,'de':2}
OPERATIONS_NETWORK_LINKS={'pt-BR':('pt',2),'es':('es',1),'fr':('fr',1),'de':('de',1)}

OPERATIONS_EVIDENCE_ANCHOR='sla-and-service-evidence'

FAMILIES={
    'ops':[
        ('app-network-operations-reliability-2026.html','/zion-app-network/app-network-operations-reliability-2026.html'),
        ('app-network-operations-reliability-2026-pt-br.html','/zion-app-network/app-network-operations-reliability-2026-pt-br.html'),
        ('app-network-operations-reliability-2026-es.html','/zion-app-network/app-network-operations-reliability-2026-es.html'),
        ('app-network-operations-reliability-2026-fr.html','/zion-app-network/app-network-operations-reliability-2026-fr.html'),
        ('app-network-operations-reliability-2026-de.html','/zion-app-network/app-network-operations-reliability-2026-de.html'),
    ],
    'evidence':[
        ('app-network-operations-evidence-checklist-2026.html','/zion-app-network/app-network-operations-evidence-checklist-2026.html'),
        ('app-network-operations-evidence-checklist-2026-pt-br.html','/zion-app-network/app-network-operations-evidence-checklist-2026-pt-br.html'),
        ('app-network-operations-evidence-checklist-2026-es.html','/zion-app-network/app-network-operations-evidence-checklist-2026-es.html'),
        ('app-network-operations-evidence-checklist-2026-fr.html','/zion-app-network/app-network-operations-evidence-checklist-2026-fr.html'),
        ('app-network-operations-evidence-checklist-2026-de.html','/zion-app-network/app-network-operations-evidence-checklist-2026-de.html'),
    ],
}

class Page(HTMLParser):
    def __init__(self,text):
        super().__init__()
        self.lang=''
        self.canonical=[]
        self.alternates={}
        self.links=[]
        self.localized_links=[]
        self.link_attributes=[]
        self.current_languages=[]
        self.language_fragment=None
        self.ids=[]
        self.h1=[]
        self.in_h1=False
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):
            self.ids.append(a['id'])
        if tag=='html':
            self.lang=a.get('lang','')
        elif tag=='a' and a.get('href'):
            self.links.append(a['href'])
            self.link_attributes.append(a)
            if a.get('lang') or a.get('hreflang'):
                self.language_fragment=(tag,a,[])
        elif tag=='span' and a.get('aria-current')=='page' and a.get('lang'):
            self.language_fragment=(tag,a,[])
        elif tag=='h1':
            self.in_h1=True
        elif tag=='link':
            rel=(a.get('rel') or '').split()
            if 'canonical' in rel:
                self.canonical.append(a.get('href',''))
            if 'alternate' in rel and a.get('hreflang'):
                self.alternates.setdefault(a['hreflang'],[]).append(a.get('href',''))
    def handle_endtag(self,tag):
        if tag=='h1':
            self.in_h1=False
        if self.language_fragment and tag==self.language_fragment[0]:
            _,attrs,parts=self.language_fragment
            label=' '.join(''.join(parts).split())
            if tag=='a':
                self.localized_links.append((attrs['href'],attrs.get('lang'),attrs.get('hreflang'),label))
            else:
                self.current_languages.append((attrs['lang'],label))
            self.language_fragment=None
    def handle_data(self,data):
        if self.language_fragment:
            self.language_fragment[2].append(data)
        if self.in_h1 and data.strip():
            self.h1.append(data.strip())

def localized_discovery(i):
    locale = 'pt' if LANGS[i] == 'pt-BR' else LANGS[i]
    return f'/{locale}/discovery/'

def catalog_prefix(lang):
    return '' if lang=='en' else '/'+('pt' if lang=='pt-BR' else lang)

def diagnostic_baseline(lang):
    suffix = catalog_prefix(lang).replace('/', '-')
    return f'/zion-app-network/app-network-operations-diagnostic-2026{suffix}.html#diagnostic-baseline-title'

def verify(root:Path):
    errors=[]
    headings={name:[] for name in FAMILIES}
    parsed={}
    for family,entries in FAMILIES.items():
        routes=[route for _,route in entries]
        for i,(filename,route) in enumerate(entries):
            path=root/filename
            if not path.is_file():
                errors.append(f'{family}: missing source file {filename}')
                continue
            page=Page(path.read_text(encoding='utf-8'))
            parsed[(family,i)]=page
            heading=' '.join(page.h1)
            headings[family].append(heading)
            if not heading:
                errors.append(f'{filename}: missing h1')
            if page.lang.lower()!=LANGS[i].lower():
                errors.append(f'{filename}: wrong lang {page.lang!r}, expected {LANGS[i]!r}')
            expected=SITE+route
            if page.canonical != [expected]:
                errors.append(f'{filename}: canonical must be exactly {expected}')
            for lang,target in zip(LANGS,routes):
                wanted=SITE+target
                if page.alternates.get(lang) != [wanted]:
                    errors.append(f'{filename}: hreflang {lang} must be exactly {wanted}')
            if page.alternates.get('x-default') != [SITE+routes[0]]:
                errors.append(f'{filename}: wrong or missing x-default')
            absolute={urljoin(expected,href) for href in page.links}
            for target in routes:
                if target != route and SITE+target not in absolute:
                    errors.append(f'{filename}: missing language switch to {target}')
            switch_urls={SITE+target for target in routes}
            actual=[(urljoin(expected,href),lang,hreflang,label)
                    for href,lang,hreflang,label in page.localized_links
                    if urljoin(expected,href) in switch_urls]
            wanted=[(SITE+target,lang,lang,label)
                    for target,lang,label in zip(routes,LANGS,LANGUAGE_NAMES) if target!=route]
            if sorted(actual,key=lambda item:item[0]) != sorted(wanted,key=lambda item:item[0]):
                errors.append(f'{filename}: language links must name each destination in its own language')
            if page.current_languages != [(LANGS[i],LANGUAGE_NAMES[i])]:
                errors.append(f'{filename}: language switch must mark the current edition')
            if family=='evidence':
                canonical=SITE+('/discovery/' if LANGS[i]=='pt-BR' else localized_discovery(i))
                discovery_links=[url for url in (urljoin(expected,href) for href in page.links)
                                 if urlsplit(url).path.rstrip('/').endswith('/discovery')]
                if discovery_links != [canonical, canonical+'#dq']:
                    errors.append(f'{filename}: use the canonical Discovery overview and its #dq questionnaire')
            else:
                canonical=SITE+('/discovery/' if LANGS[i]=='pt-BR' else localized_discovery(i))
                discovery_links=[url for url in (urljoin(expected,href) for href in page.links)
                                 if urlsplit(url).path.rstrip('/').endswith('/discovery')]
                overview_count=2 if LANGS[i] in {'en','pt-BR'} else 1
                if discovery_links != [canonical]*overview_count + [canonical+'#dq']:
                    errors.append(f'{filename}: use {overview_count} canonical Discovery overview link(s) and one #dq action')
            if family=='ops':
                catalog_paths={
                    f'{prefix}/{kind}/'
                    for prefix in {catalog_prefix(lang) for lang in LANGS} | {'/en'}
                    for kind in ('apps','apps-network')
                }
                catalog=SITE+catalog_prefix(LANGS[i])+'/apps-network/'
                catalog_links=[url for url in (urljoin(expected,href) for href in page.links)
                               if urlsplit(url).netloc==urlsplit(SITE).netloc
                               and urlsplit(url).path.rstrip('/')+'/' in catalog_paths]
                count=OPERATIONS_CATALOG_COUNTS[LANGS[i]]
                if catalog_links != [catalog]*count:
                    errors.append(f'{filename}: expected {count} full same-language catalog links to {catalog}')
            if family=='ops':
                target=SITE+diagnostic_baseline(LANGS[i])
                basename='app-network-operations-diagnostic-2026'
                actual=[(urljoin(expected,href),lang) for href,_,lang,_ in page.localized_links
                        if basename in urlsplit(href).path]
                all_diagnostic_links=[href for href in page.links if basename in urlsplit(href).path]
                if actual != [(target,LANGS[i])] or len(all_diagnostic_links)!=1:
                    errors.append(f'{filename}: expected one same-language diagnostic baseline link to {target}')
                path, fragment=diagnostic_baseline(LANGS[i]).removeprefix('/zion-app-network/').split('#',1)
                doc=root/path
                if not doc.is_file():
                    errors.append(f'{filename}: missing diagnostic baseline destination {path}')
                else:
                    destination=Page(doc.read_text(encoding='utf-8'))
                    if destination.lang!=LANGS[i] or destination.ids.count(fragment)!=1:
                        errors.append(f'{filename}: wrong diagnostic baseline language or fragment in {path}')
                    if page.ids.count(OPERATIONS_EVIDENCE_ANCHOR)!=1:
                        errors.append(f'{filename}: missing unique SLA and service evidence anchor')
                    returns=[(urljoin(SITE+diagnostic_baseline(LANGS[i]),href),lang)
                             for href,_,lang,_ in destination.localized_links
                             if 'app-network-operations-reliability-2026' in urlsplit(href).path]
                    all_returns=[href for href in destination.links
                                 if 'app-network-operations-reliability-2026' in urlsplit(href).path]
                    if returns != [(expected+'#'+OPERATIONS_EVIDENCE_ANCHOR,LANGS[i])] or len(all_returns)!=1:
                        errors.append(f'{path}: expected one same-language return to SLA and service evidence')
                    lang=LANGS[i]
                    prefix=catalog_prefix(lang)
                    home='/zion-app-network/'+('' if not prefix else f'home-{prefix.lstrip("/")}.html')
                    tool=prefix+'/roi-calc/'
                    scoped_paths={'/zion-app-network/', tool} | {
                        '/zion-app-network/home-'+catalog_prefix(loc).lstrip('/')+'.html'
                        for loc in LANGS if catalog_prefix(loc)
                    } | {catalog_prefix(loc)+'/roi-calc/' for loc in LANGS}
                    expected_resources=[
                        (tool, lang, ('data-diagnostic-cost-tool',)),
                        (tool, lang, ('data-diagnostic-rework-cost',)),
                        (home, lang, ('data-diagnostic-network',)),
                        (home+'#operations-reliability-2026', lang, ('data-diagnostic-footer-network',)),
                    ]
                    resource_roles={role for _,_,roles in expected_resources for role in roles}
                    actual_resources=[]
                    for attrs in destination.link_attributes:
                        roles=tuple(sorted(resource_roles.intersection(attrs)))
                        if roles or urlsplit(attrs['href']).path in scoped_paths:
                            actual_resources.append((attrs['href'],attrs.get('hreflang'),roles))
                    if actual_resources!=expected_resources:
                        errors.append(f'{path}: expected the exact same-language cost tool and App Network home routes '
                                      'for the baseline, rework and footer links')
                    broken={'/ops-diagnostic-sprint/','/Zion-support/zion-ops-diagnostic-sprint'}
                    if any(urlsplit(href).path in broken for href in destination.links):
                        errors.append(f'{path}: do not reintroduce the unavailable diagnostic app or source URL')
                    if destination.links.count('#diagnostic-baseline-title')!=1:
                        errors.append(f'{path}: expected one link to the on-page diagnostic baseline')
            if family=='ops' and LANGS[i] in OPERATIONS_NETWORK_LINKS:
                locale,want=OPERATIONS_NETWORK_LINKS[LANGS[i]]
                network_root=SITE+'/zion-app-network/'
                localized_home=network_root+f'home-{locale}.html'
                network_destinations={network_root,network_root+'index.html'} | {
                    network_root+f'home-{loc}.html' for loc,_ in OPERATIONS_NETWORK_LINKS.values()
                }
                network_links=[url for url in (urljoin(expected,href) for href in page.links)
                               if url in network_destinations]
                if network_links != [localized_home]*want:
                    errors.append(f'{filename}: expected {want} same-language app network link(s) to {localized_home}')
                company_home=SITE+f'/{locale}/'
                home_destinations={SITE+'/',SITE+'/en/'} | {
                    SITE+f'/{loc}/' for loc,_ in OPERATIONS_NETWORK_LINKS.values()
                }
                home_links=[url for url in (urljoin(expected,href) for href in page.links)
                            if url in home_destinations]
                home_count=2 if LANGS[i]=='pt-BR' else 1
                if home_links != [company_home]*home_count:
                    errors.append(f'{filename}: expected {home_count} same-language Zion homepage link(s) to {company_home}')

    for family,values in headings.items():
        if len(values)==5 and len(set(values))!=5:
            errors.append(f'{family}: translated h1 values are duplicated')

    for i in range(5):
        ops=parsed.get(('ops',i))
        evidence=parsed.get(('evidence',i))
        if ops and evidence:
            ops_url=SITE+FAMILIES['ops'][i][1]
            evidence_url=SITE+FAMILIES['evidence'][i][1]
            ops_links={urljoin(ops_url,x) for x in ops.links}
            evidence_links={urljoin(evidence_url,x) for x in evidence.links}
            if evidence_url not in ops_links:
                errors.append(f'{FAMILIES["ops"][i][0]}: missing matching Evidence checklist interlink')
            if ops_url not in evidence_links:
                errors.append(f'{FAMILIES["evidence"][i][0]}: missing matching Operations interlink')
    return errors

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default='.')
    args=parser.parse_args()
    errors=verify(Path(args.root))
    if errors:
        for error in errors:
            print('ERROR:',error)
        raise SystemExit(1)
    print('PASS: source contract for 10 Operations/Evidence locale files')
