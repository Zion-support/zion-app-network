#!/usr/bin/env python3
import importlib.util
import tempfile
from pathlib import Path
from unittest import TestCase, main

SCRIPT=Path(__file__).with_name('verify_network_source_contract.py')
spec=importlib.util.spec_from_file_location('source_contract',SCRIPT)
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)

def html(family,i):
    entries=mod.FAMILIES[family]
    routes=[r for _,r in entries]
    route=routes[i]
    other='evidence' if family=='ops' else 'ops'
    other_route=mod.FAMILIES[other][i][1]
    alts=''.join(f'<link rel="alternate" hreflang="{lang}" href="{mod.SITE}{target}">' for lang,target in zip(mod.LANGS,routes))
    alts+=f'<link rel="alternate" hreflang="x-default" href="{mod.SITE}{routes[0]}">'
    links=''.join(f'<a href="{target}" lang="{lang}" hreflang="{lang}">{label}</a>'
                  if target!=route else f'<span lang="{lang}" aria-current="page">{label}</span>'
                  for lang,target,label in zip(mod.LANGS,routes,mod.LANGUAGE_NAMES))
    if family=='evidence':
        overview='/discovery/' if mod.LANGS[i]=='pt-BR' else mod.localized_discovery(i)
        links+=f'<a href="{overview}">Discovery nav</a><a href="{overview}#dq">Discovery body</a>'
    else:
        overview='/discovery/' if mod.LANGS[i]=='pt-BR' else mod.localized_discovery(i)
        links+=f'<a href="{overview}">Discovery nav</a>'
        if mod.LANGS[i] in {'en','pt-BR'}:
            links+=f'<a href="{overview}">Discovery pilot</a>'
        links+=f'<a href="{overview}#dq">Discovery action</a>'
    if family=='ops' and mod.LANGS[i]=='pt-BR':
        links+='<a href="/zion-app-network/home-pt.html">Network nav</a><a href="/zion-app-network/home-pt.html">Explore network</a>'
    if family=='ops' and mod.LANGS[i] in ('es','fr','de'):
        links+=f'<a href="/zion-app-network/home-{mod.LANGS[i]}.html">Network nav</a>'
    if family=='ops' and mod.LANGS[i]=='pt-BR':
        links+='<a href="/pt/">Zion Tech Group</a><a href="/pt/">Back to Zion</a>'
    if family=='ops' and mod.LANGS[i] in ('es','fr','de'):
        links+=f'<a href="/{mod.LANGS[i]}/">Zion Tech Group</a>'
    if family=='ops':
        lang=mod.LANGS[i]
        catalog=mod.catalog_prefix(lang)+'/apps-network/'
        links+=''.join(f'<a href="{catalog}">App catalog {j}</a>'
                       for j in range(mod.OPERATIONS_CATALOG_COUNTS[lang]))
    if family=='ops':
        lang=mod.LANGS[i]
        links+=f'<a href="{mod.diagnostic_baseline(lang)}" hreflang="{lang}">Diagnostic baseline</a>'
    links+=f'<a href="{other_route}">Sibling</a>'
    subsection = f'<h2 id="{mod.OPERATIONS_EVIDENCE_ANCHOR}">Evidence</h2>' if family=='ops' else ''
    return f'<html lang="{mod.LANGS[i]}"><head><link rel="canonical" href="{mod.SITE}{route}">{alts}</head><body><h1>{family} {mod.LANGS[i]}</h1>{subsection}{links}</body></html>'

class SourceContractTests(TestCase):
    def fixture(self,mutate=None):
        td=tempfile.TemporaryDirectory(); root=Path(td.name)
        for family,entries in mod.FAMILIES.items():
            for i,(filename,_) in enumerate(entries):
                body=html(family,i)
                if mutate:
                    body=mutate(family,i,filename,body)
                (root/filename).write_text(body,encoding='utf-8')
        for index,lang in enumerate(mod.LANGS):
            path=mod.diagnostic_baseline(lang).split('/')[-1].split('#',1)[0]
            route=mod.FAMILIES['ops'][index][1]
            return_link=f'<a href="{route}#{mod.OPERATIONS_EVIDENCE_ANCHOR}" hreflang="{lang}">Return to evidence</a>'
            prefix=mod.catalog_prefix(lang)
            dest_home='/zion-app-network/'+('' if not prefix else f'home-{prefix.lstrip("/")}.html')
            tool=f'<a href="{prefix}/roi-calc/" hreflang="{lang}" data-diagnostic-cost-tool>Cost tool</a>'
            rework=f'<a href="{prefix}/roi-calc/" hreflang="{lang}" data-diagnostic-rework-cost>Rework cost</a>'
            home=f'<a href="{dest_home}" hreflang="{lang}" data-diagnostic-network>App Network home</a>'
            footer=(f'<a href="{dest_home}#operations-reliability-2026" hreflang="{lang}" '
                    'data-diagnostic-footer-network>Return to Operations</a>')
            baseline='<a href="#diagnostic-baseline-title">Review the baseline</a>'
            (root/path).write_text(
                f'<html lang="{lang}"><h2 id="diagnostic-baseline-title">Baseline</h2>'
                f'{baseline}{tool}{return_link}{rework}{home}{footer}</html>', encoding='utf-8')
        return td,root
    def test_operations_rejects_wrong_diagnostic_locale_and_missing_fragment(self):
        for lang in mod.LANGS:
            with self.subTest(locale=lang):
                target=mod.diagnostic_baseline(lang)
                other=mod.diagnostic_baseline('en' if lang!='en' else 'es')
                def mutate(family,i,filename,body):
                    if family=='ops' and mod.LANGS[i]==lang:
                        return body.replace(target,other)
                    return body
                td,root=self.fixture(mutate)
                try:
                    self.assertTrue(any('expected one same-language diagnostic baseline link' in e
                                        for e in mod.verify(root)))
                finally:
                    td.cleanup()
                td,root=self.fixture()
                try:
                    dest=root/target.split('/')[-1].split('#',1)[0]
                    dest.write_text(f'<html lang="{lang}"><h2>Baseline</h2></html>',encoding='utf-8')
                    self.assertTrue(any('wrong diagnostic baseline language or fragment' in e
                                        for e in mod.verify(root)))
                finally:
                    td.cleanup()

    def test_diagnostic_return_rejects_wrong_locale_or_section(self):
        for index,lang in enumerate(mod.LANGS):
            route=mod.FAMILIES['ops'][index][1]
            other=mod.FAMILIES['ops'][(index+1)%len(mod.LANGS)][1]
            target=route+'#'+mod.OPERATIONS_EVIDENCE_ANCHOR
            for broken in (other+'#'+mod.OPERATIONS_EVIDENCE_ANCHOR,route):
                with self.subTest(lang=lang,broken=broken):
                    td,root=self.fixture()
                    try:
                        name=mod.diagnostic_baseline(lang).split('/')[-1].split('#',1)[0]
                        page=root/name
                        page.write_text(page.read_text(encoding='utf-8').replace(target,broken),encoding='utf-8')
                        self.assertTrue(any('expected one same-language return to SLA and service evidence' in e
                                            for e in mod.verify(root)))
                    finally:
                        td.cleanup()

    def test_diagnostic_rejects_english_home_and_dead_link_on_localized_guide(self):
        td,root=self.fixture()
        try:
            page=root/'app-network-operations-diagnostic-2026-pt.html'
            body=page.read_text(encoding='utf-8')
            page.write_text(body.replace('/zion-app-network/home-pt.html','/zion-app-network/')
                            .replace('</html>','<a href="/ops-diagnostic-sprint/">Live</a></html>'), encoding='utf-8')
            errors=mod.verify(root)
            self.assertTrue(any('same-language cost tool and App Network home' in e for e in errors))
            self.assertTrue(any('unavailable diagnostic app or source URL' in e for e in errors))
        finally:
            td.cleanup()

    def test_diagnostic_rejects_wrong_rework_roles_and_footer_return(self):
        mutations = (
            ('hreflang="pt-BR" data-diagnostic-rework-cost', 'hreflang="en" data-diagnostic-rework-cost'),
            ('href="/pt/roi-calc/" hreflang="pt-BR" data-diagnostic-rework-cost',
             'href="/roi-calc/" hreflang="pt-BR" data-diagnostic-rework-cost'),
            ('data-diagnostic-rework-cost', 'data-diagnostic-cost-tool'),
            ('#operations-reliability-2026', '#resources'),
            ('</html>', '<a href="/pt/roi-calc/" hreflang="pt-BR">Extra copy</a></html>'),
        )
        for original, replacement in mutations:
            with self.subTest(replacement=replacement):
                td,root=self.fixture()
                try:
                    page=root/'app-network-operations-diagnostic-2026-pt.html'
                    body=page.read_text(encoding='utf-8')
                    self.assertIn(original, body)
                    page.write_text(body.replace(original,replacement), encoding='utf-8')
                    errors=mod.verify(root)
                    self.assertTrue(any('same-language cost tool and App Network home' in e for e in errors))
                finally:
                    td.cleanup()

    def test_valid_family_passes(self):
        td,root=self.fixture()
        try: self.assertEqual(mod.verify(root),[])
        finally: td.cleanup()
    def test_portuguese_checklist_rejects_discovery_alias_in_either_link(self):
        for label,fragment in (('Discovery nav',''),('Discovery body','#dq')):
            with self.subTest(label=label):
                def mutate(family,i,filename,body):
                    if family=='evidence' and mod.LANGS[i]=='pt-BR':
                        return body.replace(f'href="/discovery/{fragment}">{label}', f'href="/pt/discovery/{fragment}">{label}')
                    return body
                td,root=self.fixture(mutate)
                try: self.assertTrue(any('canonical Discovery overview and its #dq questionnaire' in e for e in mod.verify(root)))
                finally: td.cleanup()

    def test_evidence_rejects_wrong_questionnaire_or_overview_in_each_language(self):
        for index,lang in enumerate(mod.LANGS):
            overview='/discovery/' if lang=='pt-BR' else mod.localized_discovery(index)
            for old,new in ((f'{overview}#dq',overview),
                            (f'{overview}#dq',f'{overview}#elsewhere'),
                            (f'{overview}#dq','/fr/discovery/#dq' if lang=='en' else '/en/discovery/#dq'),
                            (f'{overview}">Discovery nav',f'{overview}#dq">Discovery nav')):
                with self.subTest(lang=lang,new=new):
                    def mutate(family,i,filename,body):
                        return body.replace(old,new) if family=='evidence' and i==index else body
                    td,root=self.fixture(mutate)
                    try: self.assertTrue(any('canonical Discovery overview and its #dq questionnaire' in e for e in mod.verify(root)))
                    finally: td.cleanup()

    def test_operations_hub_rejects_alias_wrong_locale_and_wrong_fragment(self):
        for index,lang in enumerate(mod.LANGS):
            overview='/discovery/' if lang=='pt-BR' else mod.localized_discovery(index)
            wrong_locale='/fr/discovery/' if lang=='en' else '/en/discovery/'
            cases=[
                ('Discovery nav','',wrong_locale),
                ('Discovery action','#dq',overview),
                ('Discovery action','#dq',overview+'#other'),
                ('Discovery action','#dq',wrong_locale+'#dq'),
            ]
            if lang=='pt-BR':
                cases += [
                    ('Discovery nav','','/pt/discovery/'),
                    ('Discovery pilot','','/pt/discovery/'),
                    ('Discovery action','#dq','/pt/discovery/#dq'),
                ]
            for label,fragment,replacement in cases:
                with self.subTest(lang=lang,label=label,replacement=replacement):
                    def mutate(family,i,filename,body):
                        if family=='ops' and i==index:
                            return body.replace(f'href="{overview}{fragment}">{label}',
                                                f'href="{replacement}">{label}')
                        return body
                    td,root=self.fixture(mutate)
                    try: self.assertTrue(any('and one #dq action' in e for e in mod.verify(root)))
                    finally: td.cleanup()

    def test_portuguese_operations_hub_rejects_english_network_in_either_link(self):
        for label in ('Network nav', 'Explore network'):
            with self.subTest(label=label):
                def mutate(family,i,filename,body):
                    if family=='ops' and mod.LANGS[i]=='pt-BR':
                        return body.replace(f'href="/zion-app-network/home-pt.html">{label}', f'href="/zion-app-network/">{label}')
                    return body
                td,root=self.fixture(mutate)
                try: self.assertTrue(any('expected 2 same-language app network link(s)' in e for e in mod.verify(root)))
                finally: td.cleanup()

    def test_other_non_english_operations_hubs_reject_wrong_network_language(self):
        for locale in ('es','fr','de'):
            for target in ('/zion-app-network/','/zion-app-network/home-pt.html'):
                with self.subTest(locale=locale,target=target):
                    def mutate(family,i,filename,body):
                        if family=='ops' and mod.LANGS[i]==locale:
                            return body.replace(f'href="/zion-app-network/home-{locale}.html">Network nav',
                                                f'href="{target}">Network nav')
                        return body
                    td,root=self.fixture(mutate)
                    try: self.assertTrue(any('expected 1 same-language app network link(s)' in e for e in mod.verify(root)))
                    finally: td.cleanup()

    def test_operations_hubs_reject_old_or_wrong_language_catalog(self):
        for index,lang in enumerate(mod.LANGS):
            prefix=mod.catalog_prefix(lang)
            foreign='/pt/apps-network/' if lang=='en' else '/apps-network/'
            for wrong in (prefix+'/apps/',foreign):
                for j in range(mod.OPERATIONS_CATALOG_COUNTS[lang]):
                    with self.subTest(lang=lang,wrong=wrong,link=j):
                        def mutate(family,i,filename,body):
                            if family=='ops' and i==index:
                                return body.replace(f'href="{prefix}/apps-network/">App catalog {j}',
                                                    f'href="{wrong}">App catalog {j}')
                            return body
                        td,root=self.fixture(mutate)
                        try:
                            self.assertTrue(any('full same-language catalog links' in e for e in mod.verify(root)))
                        finally:
                            td.cleanup()

    def test_localized_operations_hubs_reject_wrong_zion_homepage(self):
        labels={'pt-BR':('Zion Tech Group','Back to Zion'),
                'es':('Zion Tech Group',),'fr':('Zion Tech Group',),'de':('Zion Tech Group',)}
        for language,names in labels.items():
            locale='pt' if language=='pt-BR' else language
            for label in names:
                for destination in ('/','/en/','/de/' if locale!='de' else '/fr/'):
                    with self.subTest(language=language,label=label,destination=destination):
                        def mutate(family,i,filename,body):
                            if family=='ops' and mod.LANGS[i]==language:
                                return body.replace(f'href="/{locale}/">{label}', f'href="{destination}">{label}')
                            return body
                        td,root=self.fixture(mutate)
                        try: self.assertTrue(any('same-language Zion homepage link(s)' in e for e in mod.verify(root)))
                        finally: td.cleanup()

    def test_switcher_requires_native_name_and_language_metadata(self):
        old='lang="fr" hreflang="fr">Français'
        for expected_family in ('ops','evidence'):
            for replacement in ('lang="fr" hreflang="fr">FR','>Français','lang="es" hreflang="fr">Français',
                                'lang="fr" hreflang="en">Français'):
                with self.subTest(family=expected_family,replacement=replacement):
                    def mutate(family,i,filename,body):
                        return body.replace(old,replacement) if family==expected_family and i==0 else body
                    td,root=self.fixture(mutate)
                    try: self.assertTrue(any('language links must name each destination' in e for e in mod.verify(root)))
                    finally: td.cleanup()

    def test_switcher_requires_current_language_marker(self):
        for expected_family in ('ops','evidence'):
            with self.subTest(family=expected_family):
                def mutate(family,i,filename,body):
                    return body.replace('aria-current="page"','aria-current="false"') if family==expected_family and i==4 else body
                td,root=self.fixture(mutate)
                try: self.assertTrue(any('language switch must mark the current edition' in e for e in mod.verify(root)))
                finally: td.cleanup()

    def test_missing_locale_file_fails(self):
        td,root=self.fixture()
        try:
            (root/mod.FAMILIES['ops'][4][0]).unlink()
            self.assertTrue(any('missing source file' in e for e in mod.verify(root)))
        finally: td.cleanup()
    def test_wrong_canonical_fails(self):
        def mutate(family,i,filename,body):
            if family=='evidence' and i==2:
                return body.replace('rel="canonical" href="','rel="canonical" href="https://invalid.example/')
            return body
        td,root=self.fixture(mutate)
        try: self.assertTrue(any('canonical must be exactly' in e for e in mod.verify(root)))
        finally: td.cleanup()
    def test_switcher_rejects_self_link_for_current_language(self):
        for expected_family in ('ops','evidence'):
            with self.subTest(family=expected_family):
                def mutate(family,i,filename,body):
                    if family==expected_family and i==0:
                        _,route=mod.FAMILIES[family][i]
                        return body.replace('<span lang="en" aria-current="page">English</span>',
                                            f'<a href="{route}" lang="en" hreflang="en">English</a>')
                    return body
                td,root=self.fixture(mutate)
                try: self.assertTrue(any('language switch must mark the current edition' in e for e in mod.verify(root)))
                finally: td.cleanup()

    def test_missing_foreign_language_switch_fails(self):
        def mutate(family,i,filename,body):
            if family=='ops' and i==0:
                target=mod.FAMILIES[family][4][1]
                return body.replace(f'<a href="{target}" lang="de" hreflang="de">Deutsch</a>','')
            return body
        td,root=self.fixture(mutate)
        try: self.assertTrue(any('missing language switch to' in e for e in mod.verify(root)))
        finally: td.cleanup()

    def test_missing_interlink_fails(self):
        def mutate(family,i,filename,body):
            if family=='ops' and i==1:
                target=mod.FAMILIES['evidence'][i][1]
                return body.replace(f'<a href="{target}">Sibling</a>','')
            return body
        td,root=self.fixture(mutate)
        try: self.assertTrue(any('missing matching Evidence' in e for e in mod.verify(root)))
        finally: td.cleanup()

if __name__=='__main__': main()
