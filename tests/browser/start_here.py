"""Browser contracts for localized Start Here guides and Discovery interlinks.

Run from the repository root with Playwright Chromium installed:
    python -m playwright install chromium
    python tests/browser/start_here.py
"""
import os
from pathlib import Path
import unittest

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[2]
ORIGIN = "https://ziontechgroup.com"
GUIDE_ROOT = "/zion-app-network/"
LOCALES = {
    "en": ("", "Skip to main content"),
    "pt-BR": ("-pt-br", "Ir para o conteúdo principal"),
    "es": ("-es", "Saltar al contenido principal"),
    "fr": ("-fr", "Aller au contenu principal"),
    "de": ("-de", "Zum Hauptinhalt springen"),
}
GUIDES = {
    locale: f"{GUIDE_ROOT}app-network-start-here-2026{suffix}.html"
    for locale, (suffix, _) in LOCALES.items()
}

DISCOVERY_SOURCES = {
    "scorecard": ("app-selection-evidence-scorecard-2026", "#criterion-0-example a"),
    "showcase": ("app-network-consolidated-2026-10-23", 'a[href$="#discovery-scope-example"]'),
}


class StartHereBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = playwright.chromium.launch(
            executable_path=os.environ.get("CHROMIUM_EXECUTABLE")
        )
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        # Serve the exact tracked pages without hitting the deployed site;
        # keep their production URLs so root-relative navigation is exercised.
        context = self.browser.new_context()
        self.addCleanup(context.close)
        tracked = {ORIGIN + path: ROOT / Path(path).name for path in GUIDES.values()}

        for suffix, _ in LOCALES.values():
            for filename in (
                "app-to-pilot-paths-2026",
                "field-quote-readiness-2026",
                "app-network-operations-evidence-checklist-2026",
                "field-documentation-readiness",
                *(name for name, _ in DISCOVERY_SOURCES.values()),
            ):
                name = f"{filename}{suffix}.html"
                tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name
        for locale, (suffix, _) in LOCALES.items():
            support_suffix = "-pt" if locale == "pt-BR" else suffix
            name = f"app-network-ai-customer-support-2026{support_suffix}.html"
            tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name
            success = f"app-network-customer-success-suite-2026{support_suffix}.html"
            tracked[ORIGIN + GUIDE_ROOT + success] = ROOT / success
        for locale in LOCALES:
            code = "pt" if locale == "pt-BR" else locale
            suffix = "" if code == "en" else f"-{code}"
            for family in ("ai-data-analytics", "ai-voice-omnichannel", "sales-leadgen"):
                name = f"app-network-{family}-2026{suffix}.html"
                tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name
        tracked[ORIGIN + GUIDE_ROOT + "support-review.css"] = ROOT / "support-review.css"
        tracked[ORIGIN + GUIDE_ROOT] = ROOT / "index.html"
        for code in ("pt", "es", "fr", "de"):
            name = f"home-{code}.html"
            tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name
        for name in ("assets/visit-window.js", "assets/network-guides.css", "assets/network-home.css"):
            tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name
        for name in (
            "app-selection-evidence-scorecard-2026.js",
            "assets/preserve-field-guide-fragments.js",
            "assets/preserve-field-guide-fragments-v2.js",
        ):
            tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name

        def serve(route):
            path = tracked.get(route.request.url)
            if path is not None:
                content_type = {".js": "text/javascript", ".css": "text/css"}.get(path.suffix, "text/html")
                route.fulfill(path=path, content_type=content_type + "; charset=utf-8")
            elif route.request.url in analytics_discovery:
                lang = analytics_discovery[route.request.url]
                # A local landing marker, not the live questionnaire.
                route.fulfill(
                    content_type="text/html; charset=utf-8",
                    body=f'<html lang="{lang}"><body><main id="dq">Discovery</main></body></html>',
                )
            else:
                route.abort()

        analytics_discovery = {
            ORIGIN + ("/discovery/" if locale == "pt-BR" else f"/{locale}/discovery/"): locale
            for locale in LOCALES
        }
        context.route("**/*", serve)
        self.page = context.new_page()
        self.page.set_default_timeout(3000)

    def test_sre_restoration_timing_round_trip_preserves_local_keyboard_focus(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            evidence = f"app-network-batch57-sept27{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            anchor = "tempos-do-incidente" if locale == "pt-BR" else "incident-timing"
            for filename in (evidence, report):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    entry = root + evidence + "#incident-evidence"
                    self.assertEqual(page.goto(entry).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    guide = page.locator("#incident-evidence")
                    expect(guide).to_be_focused()
                    actions = guide.get_by_role("link")
                    expect(actions).to_have_count(13)
                    timing = actions.nth(6)
                    url = root + report + "#" + anchor
                    expect(timing).to_have_attribute("href", url)
                    expect(timing).to_have_attribute("hreflang", locale)
                    for index in range(7):
                        page.keyboard.press("Tab")
                        expect(actions.nth(index)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    heading = page.locator(f"h2#{anchor}")
                    expect(heading).to_be_focused()
                    expect(heading).to_be_in_viewport()
                    example = page.locator(f'section[aria-labelledby="{anchor}"]')
                    expect(example.locator("ol li")).to_have_count(3)
                    next_links = example.get_by_role("link")
                    expect(next_links).to_have_count(3)
                    back = next_links.last
                    expect(back).to_have_attribute("href", evidence + "#incident-evidence")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(next_links.nth(index)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(entry)
                    expect(guide).to_be_focused()

    def test_signed_report_correction_opens_the_local_evidence_request(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 768})
            for locale, (suffix, _) in LOCALES.items():
                source = root + f"field-service-completion-pack-2026{suffix}.html"
                request = root + f"field-documentation-readiness{suffix}.html#pedido-titulo"
                filename = ROOT / Path(source).name
                legal_name = f"app-network-batch80-oct05{suffix}.html"
                legal = root + legal_name
                page.route(legal, lambda route, *, path=ROOT / legal_name: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
                page.route(source, lambda route, *, path=filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
                with self.subTest(locale=locale, width=width):
                    self.assertEqual(page.goto(source + "#report").status, 200)
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    self.assertTrue(page.evaluate(
                        "() => document.documentElement.scrollWidth === document.documentElement.clientWidth"))
                    links = page.locator("#report a")
                    expect(links).to_have_count(15)
                    expect(links.nth(11)).to_have_attribute("data-report-timestamp-return", "")
                    expect(links.nth(11)).to_have_attribute(
                        "href", f"field-documentation-readiness{suffix}.html#timestamp-reconciliation-example")
                    expect(links.nth(11)).to_have_attribute("hreflang", locale)
                    expect(links.nth(12)).to_have_attribute("class", "report-photo-restriction")
                    expect(links.nth(13)).to_have_attribute("data-shared-time-example", "")
                    for link in links.all():
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                    prior = "pt" if locale == "pt-BR" else locale
                    expect(links.nth(14)).to_have_attribute(
                        "href", GUIDE_ROOT + f"directory-{prior}.html#service-planning-title")
                    example = page.locator('#report + section[aria-labelledby="signed-report-correction"]')
                    expect(example.locator("h2")).to_have_attribute("tabindex", "-1")
                    expect(example).to_contain_text("DEMO-41")
                    expect(example).to_contain_text("F-08")
                    action = example.locator(".report-correction-request")
                    page.keyboard.press("Tab")
                    expect(action).to_be_focused()
                    expect(action).to_have_attribute("hreflang", locale)
                    self.assertEqual(action.evaluate("a => a.href"), request)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(request)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pedido-titulo")).to_be_focused()
                    self.assertEqual(page.locator("form").count(), 0)
                    back = page.locator("#pedido .signed-report-correction-example")
                    expect(back).to_have_attribute("hreflang", locale)
                    self.assertEqual(back.evaluate("a => a.href"), source + "#signed-report-correction")
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source + "#signed-report-correction")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#signed-report-correction")).to_be_focused()
                    expect(page.locator("#signed-report-correction")).to_be_in_viewport()
                    expect(example).to_contain_text("DEMO-41")
                    page.keyboard.press("Tab")
                    expect(action).to_be_focused()
                    page.keyboard.press("Tab")
                    signature = example.locator(".report-correction-signature-review")
                    expect(signature).to_be_focused()
                    expect(signature).to_be_in_viewport()
                    expect(signature).to_have_attribute("href", legal_name + "#review-status")
                    expect(signature).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(legal + "#review-status")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#review-status")).to_be_focused()

    def test_form_rehearsal_opens_the_local_pilot_checklist_by_keyboard(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            form = f"form-builder-planning-guide{suffix}.html"
            pilot = f"app-to-pilot-paths-2026{suffix}.html"
            for filename in (form, pilot):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(root + form + "#practice").status, 200)
                action = page.locator("#practice ol a")
                expect(action).to_have_count(1)
                expect(action).to_have_attribute("href", GUIDE_ROOT + pilot + "#pilot-privacy-title")
                expect(action).to_have_attribute("hreflang", locale)
                action.press("Enter")
                expect(page).to_have_url(root + pilot + "#pilot-privacy-title")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#pilot-privacy-title")).to_be_focused()
                back = page.locator(f'a[href="{GUIDE_ROOT}{form}#practice"]')
                expect(back).to_have_count(1)
                expect(back).to_have_attribute("hreflang", locale)
                page.locator("a[data-pilot-data-criterion]").press("Tab")
                expect(back).to_be_focused()
                page.keyboard.press("Enter")
                expect(page).to_have_url(root + form + "#practice")
                expect(page.locator("#practice")).to_be_focused()


    def test_form_acceptance_table_opens_with_keyboard_and_lists_the_quantity_change(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        cases = {"en":"R-01 · Quantity changed from 1 to 2 laptops","pt":"R-01 · Quantidade mudou de 1 para 2 notebooks","es":"R-01 · La cantidad cambia de 1 a 2 portátiles","fr":"R-01 · La quantité passe de 1 à 2 ordinateurs portables","de":"R-01 · Menge von 1 auf 2 Notebooks geändert"}
        for locale, (suffix, _) in LOCALES.items():
            file = f"form-builder-planning-guide{suffix}.html"
            page.route(root + file, lambda route, *, path=ROOT / file: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(root + file).status, 200)
                page.locator('.guide-contents a[href="#starting-point"]').press("Enter")
                expect(page).to_have_url(root + file + "#starting-point")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#starting-point")).to_be_focused()
                rows = page.locator("#starting-point tbody tr")
                expect(rows).to_have_count(4)
                expect(rows.last.locator('th[scope="row"]')).to_have_text(cases[locale[:2]])
                expect(rows.last.locator("td")).to_have_count(2)
                expect(page.locator("#starting-point form")).to_have_count(0)

    def test_energy_education_stop_rule_returns_to_local_decision_with_mobile_keyboard(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            decision = f"app/network-green-energy-education-showcase{suffix}.html"
            example = f"app-to-pilot-paths-2026{suffix}.html"
            for name in (decision, example):
                page.route(root + name, lambda route, *, path=ROOT / name: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(root + decision + "#pilot-decision").status, 200)
                expect(page.locator("#pilot-decision")).to_be_focused()
                forward = page.locator(f'#pilot-decision a[href="{GUIDE_ROOT}{example}#pilot-acceptance-example"]')
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(root + example + "#pilot-acceptance-example")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#pilot-acceptance-example")).to_be_focused()
                back = page.locator(f'#pilot-acceptance-example a[href="{GUIDE_ROOT}{decision}#pilot-decision"]')
                expect(back).to_have_attribute("hreflang", locale)
                page.locator('#pilot-acceptance-example a[href$="#models"]').press("Tab")
                expect(back).to_be_focused()
                page.keyboard.press("Enter")
                expect(page).to_have_url(root + decision + "#pilot-decision")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#pilot-decision")).to_be_focused()

    def test_late_po_window_example_preserves_local_before_work_actions(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            for filename in (checklist, handoff):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    response = page.goto(root + checklist + "#before-work")
                    self.assertEqual(response.status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#before-work")).to_be_focused()
                    heading = page.locator("#late-po-window-example")
                    expect(heading).to_be_visible()
                    page.keyboard.press("Tab")
                    expect(page.locator(":focus")).to_have_attribute("href", handoff + "#checklist-title")
                    page.keyboard.press("Tab")
                    directory = "pt" if locale == "pt-BR" else locale
                    expect(page.locator(":focus")).to_have_attribute(
                        "href", f"{GUIDE_ROOT}directory-{directory}.html#service-planning-title")
                    page.keyboard.press("Tab")
                    rack = page.locator("[data-before-work-rack-return]")
                    expect(rack).to_be_focused()
                    expect(rack).to_have_attribute("href", handoff + "#rack-access-evidence")
                    expect(rack).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    link = page.locator("[data-late-po-window]")
                    expect(link).to_be_focused()
                    expect(link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    page.wait_for_url(root + handoff + "#sample-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#sample-handoff")).to_be_focused()
                    sample = page.locator('aside[aria-labelledby="sample-handoff"]')
                    links = sample.locator("a")
                    expect(links).to_have_count(5)
                    legacy_suffix = "" if locale == "en" else f"-{locale[:2]}"
                    previous_hrefs = (
                        f"app-network-batch67-sept27{legacy_suffix}.html#calculator",
                        f"field-documentation-readiness{suffix}.html#pedido-titulo",
                        f"app-network-ai-customer-support-2026{legacy_suffix}.html#support-handoff-worked-example",
                        f"equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-destination-example",
                    )
                    for old_href in previous_hrefs:
                        page.keyboard.press("Tab")
                        expect(page.locator(":focus")).to_have_attribute("href", old_href)
                    page.keyboard.press("Tab")
                    return_link = sample.locator("[data-expired-hold-example]")
                    expect(return_link).to_be_focused()
                    expect(return_link).to_be_in_viewport()
                    expect(return_link).to_have_attribute("href", checklist + "#late-po-window-example")
                    expect(return_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    page.wait_for_url(root + checklist + "#late-po-window-example", wait_until="commit")
                    expect(heading).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_scope_change_and_confirmed_quote_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        hub = "supplier-coverage.html"
        page.route(root + hub, lambda route: route.fulfill(
            path=ROOT / hub, content_type="text/html; charset=utf-8"))
        for suffix, _ in LOCALES.values():
            name = f"field-visit-handoff-2026{suffix}.html"
            page.route(root + name, lambda route, *, file=name: route.fulfill(
                path=ROOT / file, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    code = lang[:2]
                    handoff = f"field-visit-handoff-2026{suffix}.html"
                    start = root + handoff + "#scope-change-message"
                    target = f"#confirmed-quote-{code}"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(start).status, 200)
                    template = page.locator("#scope-change-message")
                    expect(template).to_be_focused()
                    for selector in ('#scope-change-example a[href$="#quote-cost-evidence-example"]',
                                     '#scope-change-example a[href$="#report"]',
                                     '[data-confirmed-quote-example]'):
                        page.keyboard.press("Tab")
                        expect(page.locator(selector)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + hub + target)
                    example = page.locator(target)
                    expect(example).to_be_focused()
                    expect(example.locator("h3")).to_be_in_viewport()
                    expect(page.locator(f"section#{code}")).to_have_attribute("lang", lang)
                    expect(example.locator("p").first).to_contain_text("868")
                    page.keyboard.press("Tab")
                    back = example.locator("[data-confirmed-quote-return]")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(start)
                    expect(template).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_directory_supplier_coverage_opens_field_quote_in_the_same_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text())
                for name in ("more_guides", "practice_ui", "sectors")}
        hub = "supplier-coverage.html"
        page.route(root + hub, lambda route: route.fulfill(path=ROOT / hub, content_type="text/html; charset=utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            directory = f"directory-{lang[:2]}.html"
            meta = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=meta, site={"data": data})
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            target = f"field-quote-readiness-2026{suffix}.html"
            page.route(root + target, lambda route, *, name=target: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    locale = lang[:2]
                    entry = f'supplier-coverage.html#{locale}'
                    target = f"field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + f"directory-{locale}.html#more-guides").status, 200)
                    selector = f'a[href="{GUIDE_ROOT}{entry}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(selector))
                    group.locator("summary").press("Enter")
                    group.locator(selector).press("Enter")
                    expect(page).to_have_url(root + entry)
                    card = page.locator(f"section#{locale}")
                    expect(card).to_have_attribute("lang", lang)
                    expect(card).to_be_focused()
                    expect(card.locator("h2")).to_be_in_viewport()
                    expect(card.locator("[data-coverage-comparison]")).to_contain_text("500")
                    expect(card.locator("[data-coverage-comparison]")).to_contain_text("620")
                    link = card.locator("[data-coverage-field-quote]")
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_attribute("href", GUIDE_ROOT + target)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + target)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#quote-cost-evidence-example")).to_be_focused()
                    expect(page.locator("#quote-cost-evidence-title")).to_be_in_viewport()
                    quote_example = page.locator("#quote-cost-evidence-example")
                    links = quote_example.get_by_role("link")
                    expect(links).to_have_count(10)
                    back = quote_example.locator("[data-quote-coverage-return]")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + entry)
                    expect(back).to_have_attribute("hreflang", lang)
                    for index in range(10):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + entry)
                    expect(card).to_be_focused()
                    expect(card.locator("h2")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()

    def test_directory_discovery_intro_opens_readiness_without_a_questionnaire(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text())
                for name in ("more_guides", "practice_ui", "sectors")}
        paths = {}
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=metadata, site={"data": data})
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            intro_suffix = "" if code == "en" else f".{code}"
            intro = f"app-network-oct06-discovery{intro_suffix}.html"
            guide = f"app-to-pilot-paths-2026{suffix}.html"
            for file in (intro, guide):
                page.route(root + file, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            paths[locale] = (directory, intro, guide)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (directory, intro, guide) in paths.items():
                with self.subTest(locale=locale, width=width):
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{intro}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    chosen = group.locator(entry)
                    expect(chosen).to_be_visible()
                    chosen.press("Enter")
                    expect(page).to_have_url(root + intro)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("form")).to_have_count(0)
                    browse = page.locator("main .button.alt")
                    browse.press("Tab")
                    link = page.locator(".card [data-first-pilot-readiness]")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    expect(link).to_have_attribute("hreflang", locale)
                    expect(link).to_have_attribute("href", GUIDE_ROOT + guide + "#pilot-readiness-gap")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#pilot-readiness-gap")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pilot-readiness-gap")).to_be_focused()
                    expect(page.locator("#pilot-readiness-gap-title")).to_be_in_viewport()

    def test_pilot_planning_directory_opens_the_manual_cost_calculator_in_the_same_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        guide_path = GUIDE_ROOT + "pilot-planner-languages.html"
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text())
                for name in ("more_guides", "practice_ui", "sectors")}
        page.route(ORIGIN + guide_path, lambda route: route.fulfill(
            path=ROOT / "pilot-planner-languages.html", content_type="text/html; charset=utf-8"))
        labels = {
            "en": "Estimate manual workload costs",
            "pt": "Estimar os custos do trabalho manual",
            "es": "Estimar los costes del trabajo manual",
            "fr": "Estimer le coût du travail manuel",
            "de": "Kosten manueller Arbeit schätzen",
        }
        for locale in LOCALES:
            code = locale[:2]
            name = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / name).read_text().split("---")[1])
            rendered = template.render(page=metadata, site={"data": data})
            directory = root + name
            page.route(directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            path = ("" if code == "en" else f"/{code}") + "/roi-calc/"
            calculator = ORIGIN + path
            # Use a local marker for the institutional destination; verify the real calculator after deploy.
            page.route(calculator, lambda route, *, lang=locale: route.fulfill(
                content_type="text/html; charset=utf-8",
                body=f'<html lang="{lang}"><main>Manual workload costs</main></html>'))
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(directory + "#more-guides").status, 200)
                    entry_path = guide_path + "#" + code
                    group = page.locator("#more-guides details").filter(
                        has=page.locator(f'a[href="{entry_path}"]'))
                    group.locator("summary").press("Enter")
                    entry = group.locator(f'a[href="{entry_path}"]')
                    expect(entry).to_be_visible()
                    entry.press("Enter")
                    expect(page).to_have_url(ORIGIN + entry_path)
                    section = page.locator(f"section#{code}")
                    expect(section).to_have_attribute("lang", locale)
                    expect(section.locator("a")).to_have_count(6)
                    link = section.get_by_role("link", name=labels[code], exact=True)
                    expect(link).to_have_attribute("href", path)
                    expect(link).to_have_attribute("hreflang", locale)
                    expect(page.locator(f'a[href="{path}"]')).to_have_count(1)
                    section.locator('a[href$="#pilot-acceptance-example"]').press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(calculator)

    def test_reporting_sections_open_the_local_roi_calculator_with_mobile_keyboard(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        resources = ORIGIN + GUIDE_ROOT + "reporting-resources.html"
        page.route(resources, lambda route: route.fulfill(
            path=ROOT / "reporting-resources.html", content_type="text/html; charset=utf-8"))
        for locale in LOCALES:
            code = locale[:2]
            calculator = ORIGIN + "/roi-calculator/" + (code + "/" if code != "en" else "")
            # A local destination marker; the public calculators are verified separately.
            page.route(calculator, lambda route, *, lang=locale: route.fulfill(
                content_type="text/html; charset=utf-8",
                body=f'<html lang="{lang}"><main>ROI</main></html>'))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(resources + "#" + code).status, 200)
                link = page.locator(f'section#{code} a[hreflang="{locale}"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("href", calculator)
                link.focus()
                expect(link).to_be_focused()
                expect(link).to_be_in_viewport()
                page.keyboard.press("Enter")
                expect(page).to_have_url(calculator)

    def test_completion_report_and_local_planned_access_example_round_trip_with_mobile_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            report_name = f"field-service-completion-pack-2026{suffix}.html"
            quote_name = f"field-quote-readiness-2026{suffix}.html"
            for name in (report_name, quote_name):
                page.route(root + name, lambda route, *, path=ROOT / name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + report_name + "#report").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    report = page.locator("#report")
                    expect(report).to_be_focused()
                    report_links = report.get_by_role("link")
                    link = report.locator(f'a[href="{quote_name}#quote-fixed-and-extra"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", locale)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(report_links.nth(index)).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + quote_name + "#quote-fixed-and-extra")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#quote-fixed-and-extra")
                    expect(example).to_be_focused()
                    expect(page.locator("#quote-fixed-and-extra-title")).to_be_in_viewport()
                    example_links = example.get_by_role("link")
                    expect(example_links).to_have_count(3)
                    return_link = example.locator(f'a[href="{report_name}#report"]')
                    expect(return_link).to_have_count(1)
                    expect(return_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(example_links.first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(return_link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report_name + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(report).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(report_links.first).to_be_focused()

    def test_catalog_field_report_card_opens_partial_verification_with_mobile_keyboard(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            catalog = f"catalog-navigation{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for name in (catalog, report):
                page.route(root + name, lambda route, *, path=ROOT / name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(root + catalog + f"#field-ticket-{code}").status, 200)
                link = page.locator(f'#field-ticket-{code} a[href="{root + report}#partial-verification"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                link.press("Enter")
                expect(page).to_have_url(root + report + "#partial-verification")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#partial-verification")).to_be_focused()
                expect(page.locator("#partial-verification-title")).to_be_in_viewport()

    def test_catalog_milestones_round_trip_keeps_native_focus_in_the_local_guide(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            catalog = f"catalog-navigation{suffix}.html"
            field = f"app/network-field-service-showcase{suffix}.html"
            for name in (catalog, field):
                page.route(root + name, lambda route, *, filename=name: route.fulfill(
                    path=ROOT / filename, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    catalog_url = root + catalog + f"#field-ticket-{code}"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(catalog_url).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    ticket = page.locator(f"#field-ticket-{code}")
                    expect(ticket).to_be_focused()
                    ticket_links = ticket.get_by_role("link")
                    expect(ticket_links).to_have_count(11)
                    milestones = ticket_links.nth(3)
                    expect(milestones).to_have_attribute("href", GUIDE_ROOT + field + "#service-workflow")
                    expect(milestones).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(ticket_links.nth(index)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + field + "#service-workflow")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    workflow = page.locator("#service-workflow")
                    expect(workflow).to_be_focused()
                    expect(workflow.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(workflow.locator("table caption")).to_contain_text("SW-07")
                    workflow_links = workflow.get_by_role("link")
                    expect(workflow_links).to_have_count(9)
                    back = workflow_links.last
                    expect(back).to_have_attribute("href", GUIDE_ROOT + catalog + f"#field-ticket-{code}")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(9):
                        page.keyboard.press("Tab")
                        expect(workflow_links.nth(index)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(catalog_url)
                    expect(ticket).to_be_focused()

    def test_equipment_warranty_cost_opens_the_local_provisional_quote_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        labels = {
            "en": "See how to keep a repair quote provisional until costs are confirmed",
            "pt-BR": "Veja como manter a cotação do reparo provisória até confirmar os custos",
            "es": "Vea cómo mantener provisional la cotización de la reparación hasta confirmar los costes",
            "fr": "Voir comment garder le devis de réparation provisoire tant que les coûts ne sont pas confirmés",
            "de": "So bleibt das Reparaturangebot vorläufig, bis die Kosten bestätigt sind",
        }
        for locale, (suffix, _) in LOCALES.items():
            equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            quote = f"field-quote-readiness-2026{suffix}.html"
            for name in (equipment, quote):
                page.route(root + name, lambda route, *, filename=name: route.fulfill(
                    path=ROOT / filename, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + equipment + "#warranty-repair-cost-example").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#warranty-repair-cost-example")
                    expect(example).to_be_focused()
                    choices = example.get_by_role("link")
                    expect(choices).to_have_count(3)
                    compare = choices.nth(0)
                    expect(compare).to_have_attribute("data-warranty-cost-example", "")
                    expect(compare).to_have_attribute("hreflang", locale)
                    provisional = choices.nth(1)
                    expect(provisional).to_have_text(labels[locale])
                    expect(provisional).to_have_attribute("href", quote + "#quote-cost-evidence-example")
                    expect(provisional).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(compare).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(provisional).to_be_focused()
                    expect(provisional).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + quote + "#quote-cost-evidence-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#quote-cost-evidence-example")).to_be_focused()
                    expect(page.locator("#quote-cost-evidence-title")).to_be_in_viewport()
                    evidence = page.locator("#quote-cost-evidence-example")
                    links = evidence.get_by_role("link")
                    expect(links).to_have_count(10)
                    back = evidence.locator("[data-quote-warranty-return]")
                    expect(back).to_have_attribute("href", equipment + "#warranty-repair-cost-example")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(9):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#warranty-repair-cost-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_partial_field_verification_opens_local_written_rack_access_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        labels = {
            "en": "See what written proof of rack access looks like before a return visit",
            "pt-BR": "Veja o que confirmar por escrito sobre o acesso ao rack antes de voltar",
            "es": "Vea qué confirmar por escrito sobre el acceso al rack antes de volver",
            "fr": "Voir ce qu’il faut confirmer par écrit pour accéder à la baie avant de revenir",
            "de": "Vor dem nächsten Einsatz prüfen, was zum Rackzugang schriftlich bestätigt sein muss",
        }
        for locale, (suffix, _) in LOCALES.items():
            report = f"field-service-completion-pack-2026{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            request = f"field-documentation-readiness{suffix}.html"
            storage = f"storage-maintenance-briefing-2026{suffix}.html"
            for name in (report, handoff, request, storage):
                page.route(root + name, lambda route, *, filename=name: route.fulfill(
                    path=ROOT / filename, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + report + "#partial-verification").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#partial-verification")
                    expect(example).to_be_focused()
                    choices = example.get_by_role("link")
                    expect(choices).to_have_count(4)
                    report_link = choices.nth(0)
                    expect(report_link).to_have_attribute("href", "#report")
                    access_link = choices.nth(1)
                    expect(access_link).to_have_text(labels[locale])
                    expect(access_link).to_have_attribute("href", handoff + "#rack-access-evidence")
                    expect(access_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(access_link).to_be_focused()
                    expect(access_link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#rack-access-evidence")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#rack-access-evidence")).to_be_focused()
                    expect(page.locator("#rack-access-evidence-title")).to_be_in_viewport()
                    rack = page.locator("#rack-access-evidence")
                    rack_links = rack.get_by_role("link")
                    expect(rack_links).to_have_count(2)
                    expect(rack_links.nth(0)).to_have_attribute(
                        "href", f"app-network-operations-evidence-checklist-2026{suffix}.html#before-work")
                    expect(rack_links.nth(0)).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(rack_links.nth(0)).to_be_focused()
                    page.keyboard.press("Tab")
                    back_to_partial = rack.locator("[data-rack-partial-return]")
                    expect(back_to_partial).to_be_focused()
                    expect(back_to_partial).to_be_in_viewport()
                    expect(back_to_partial).to_have_attribute("href", GUIDE_ROOT + report + "#partial-verification")
                    expect(back_to_partial).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#partial-verification")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(example).to_be_focused()
                    expect(example.locator("#partial-verification-title")).to_be_in_viewport()

                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + report + "#partial-verification").status, 200)
                    expect(example).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(access_link).to_be_focused()
                    page.keyboard.press("Tab")
                    request_link = choices.nth(2)
                    expect(request_link).to_be_focused()
                    expect(request_link).to_be_in_viewport()
                    expect(request_link).to_have_attribute("href", request + "#pedido-titulo")
                    expect(request_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + request + "#pedido-titulo")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pedido-titulo")).to_be_focused()
                    links = page.locator("#pedido a")
                    expect(links).to_have_count(8)
                    expect(links.nth(7)).to_have_attribute("href", GUIDE_ROOT +
                        f"storage-maintenance-briefing-2026{suffix}.html#maintenance-brief")
                    expect(links.nth(7)).to_have_attribute("hreflang", locale)
                    directory = "pt" if locale == "pt-BR" else locale
                    ordered = (
                        report + "#signed-report-correction",
                        f"app-network-operations-evidence-checklist-2026{suffix}.html#before-closure",
                        f"equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-purchase-lot",
                        GUIDE_ROOT + f"asset-return-verification-guide{suffix}.html#split-custody",
                        GUIDE_ROOT + f"directory-{directory}.html#field-documentation-card",
                        report + "#partial-verification",
                    )
                    for index, href in enumerate(ordered):
                        page.keyboard.press("Tab")
                        action = links.nth(index)
                        expect(action).to_be_focused()
                        expect(action).to_have_attribute("href", href)
                        expect(action).to_have_attribute("hreflang", locale)
                    expect(links.nth(6)).to_have_attribute("class", "field-documentation-serial-return")
                    expect(links.nth(6)).to_have_attribute(
                        "href", GUIDE_ROOT + f"asset-return-verification-guide{suffix}.html#verify-return")
                    expect(links.nth(6)).to_have_attribute("hreflang", locale)
                    back = links.nth(5)
                    expect(back).to_have_class("field-documentation-partial-return")
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#partial-verification")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(example).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(access_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(request_link).to_be_focused()
                    page.keyboard.press("Tab")
                    limited = example.locator("[data-partial-limited-acceptance]")
                    expect(limited).to_be_focused()
                    expect(limited).to_be_in_viewport()
                    expect(limited).to_have_attribute("href", storage + "#client-review")
                    expect(limited).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#client-review")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#client-review")).to_be_focused()
                    expect(page.locator("#client-review-title")).to_be_in_viewport()
                    expect(page.locator("#client-review")).to_contain_text("ST-12")
                    review = page.locator("#client-review")
                    review_links = review.get_by_role("link")
                    expect(review_links).to_have_count(5)
                    back_to_partial = review_links.last
                    expect(back_to_partial).to_have_attribute("href", GUIDE_ROOT + report + "#partial-verification")
                    expect(back_to_partial).to_have_attribute("hreflang", locale)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(review_links.nth(index)).to_be_focused()
                    expect(back_to_partial).to_be_focused()
                    expect(back_to_partial).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#partial-verification")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(example).to_be_focused()
                    expect(example.locator("#partial-verification-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()


    def test_a_to_z_showcases_open_the_local_directory_on_mobile_keyboard(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale in LOCALES:
            code = "pt" if locale == "pt-BR" else locale
            suffix = "" if code == "en" else f"-{code}"
            source = f"app/network-complete-a-z-2026-showcase{suffix}.html"
            destination = f"app/network-master-directory-2026{suffix}.html"
            for name in (source, destination):
                page.route(root + name, lambda route, *, file=ROOT / name:
                           route.fulfill(path=file, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(root + source).status, 200)
                links = page.locator(f'a[href="{root + destination}"][hreflang="{locale}"]')
                expect(links).to_have_count(2)
                links.first.press("Enter")
                expect(page).to_have_url(root + destination)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", root + destination)
                back = page.locator(f'main a[href="{root + source}"][hreflang="{locale}"]')
                expect(back).to_have_count(1)
                back.focus()
                expect(back).to_be_focused()
                back.press("Enter")
                expect(page).to_have_url(root + source)
                expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_a_to_z_restored_slices_open_in_the_directory_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        bands = ("a-e", "c-e", "d-e", "f", "g-l", "m-p", "q-z")
        labels = {
            "en": "Restored",
            "pt-BR": "Apps restaurados",
            "es": "Apps restauradas",
            "fr": "Apps restaurées",
            "de": "Wiederhergestellte Apps",
        }
        routes = {}
        for locale in LOCALES:
            code = "pt" if locale == "pt-BR" else locale
            suffix = "" if code == "en" else f"-{code}"
            entry = f"app/network-master-directory-2026{suffix}.html"
            source = f"app/network-complete-a-z-2026-showcase{suffix}.html"
            destinations = [f"app/network-restored-{band}-2026-showcase{suffix}.html" for band in bands]
            routes[locale] = (entry, source, destinations)
            for name in (entry, source, *destinations):
                page.route(root + name, lambda route, *, file=ROOT / name:
                           route.fulfill(path=file, content_type="text/html; charset=utf-8"))

        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (entry, source, destinations) in routes.items():
                with self.subTest(width=width, locale=locale):
                    self.assertEqual(page.goto(root + entry).status, 200)
                    showcase_link = page.locator(f'main a[href="{root + source}"][hreflang="{locale}"]')
                    expect(showcase_link).to_have_count(1)
                    showcase_link.press("Enter")
                    expect(page).to_have_url(root + source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    links = page.locator('main h2 + ul').first.get_by_role("link")
                    expect(links).to_have_count(len(bands))

                    for index, (band, destination) in enumerate(zip(bands, destinations)):
                        with self.subTest(band=band):
                            slice_link = links.nth(index)
                            range_label = band.upper().replace("-", "–")
                            expect(slice_link).to_have_text(f"{labels[locale]} {range_label} 2026")
                            expect(slice_link).to_have_attribute("href", root + destination)
                            expect(slice_link).to_have_attribute("hreflang", locale)
                            slice_link.focus()
                            expect(slice_link).to_be_focused()
                            expect(slice_link).to_be_in_viewport()
                            page.keyboard.press("Enter")
                            expect(page).to_have_url(root + destination)
                            expect(page.locator("html")).to_have_attribute("lang", locale)
                            # The Q–Z destination retains its historical heading spelling (Q-Z).
                            heading = page.get_by_role("heading", level=1).inner_text()
                            self.assertIn(f"{range_label} 2026", heading.replace("-", "–"))
                            expect(page.locator('head link[rel="canonical"]')).to_have_attribute(
                                "href", root + destination
                            )
                            page.go_back()
                            expect(page).to_have_url(root + source)

    def test_a_to_z_discovery_cta_opens_the_local_questionnaire_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT + "app/"
        locales = {
            "en": ("", "Free AI Discovery", "Start the free AI Discovery questionnaire", "/en/discovery/"),
            "pt-BR": ("-pt", "Diagnóstico gratuito de IA",
                      "Iniciar o questionário gratuito de diagnóstico de IA", "/discovery/"),
            "es": ("-es", "Diagnóstico gratuito de IA",
                   "Iniciar el cuestionario gratuito de diagnóstico de IA", "/es/discovery/"),
            "fr": ("-fr", "Diagnostic IA gratuit",
                   "Démarrer le questionnaire gratuit de diagnostic IA", "/fr/discovery/"),
            "de": ("-de", "Kostenloser KI-Check",
                   "Kostenlosen KI-Fragebogen starten", "/de/discovery/"),
        }
        for locale, (suffix, _, _, path) in locales.items():
            for slug in ("network-master-directory-2026", "network-complete-a-z-2026-showcase"):
                name = f"{slug}{suffix}.html"
                page.route(root + name, lambda route, *, file=ROOT / "app" / name:
                           route.fulfill(path=file, content_type="text/html; charset=utf-8"))
            # This suite is offline: the public questionnaire is verified separately.
            page.route(ORIGIN + path, lambda route, *, lang=locale: route.fulfill(
                content_type="text/html; charset=utf-8",
                body=f'<html lang="{lang}"><main><h1>Discovery fixture</h1></main></html>',
            ))

        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, heading, label, path) in locales.items():
                with self.subTest(width=width, locale=locale):
                    entry = root + f"network-master-directory-2026{suffix}.html"
                    showcase = root + f"network-complete-a-z-2026-showcase{suffix}.html"
                    self.assertEqual(page.goto(entry).status, 200)
                    page.locator(f'main a[href="{showcase}"][hreflang="{locale}"]').press("Enter")
                    expect(page).to_have_url(showcase)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.get_by_role("heading", level=2, name=heading, exact=True)).to_have_count(1)
                    cta = page.locator("main").get_by_role("link", name=label, exact=True)
                    expect(cta).to_have_count(1)
                    expect(cta).to_have_attribute("href", ORIGIN + path)
                    expect(cta).to_have_attribute("hreflang", locale)
                    cta.focus()
                    expect(cta).to_be_focused()
                    expect(cta).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + path)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.get_by_role("heading", level=1)).to_have_text("Discovery fixture")

    def test_a_to_z_showcase_institutional_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        labels = {"en": "Homepage", "pt-BR": "Página inicial", "es": "Página principal",
                  "fr": "Accueil", "de": "Startseite"}
        for lang, label in labels.items():
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            directory = f"app/network-master-directory-2026{suffix}.html"
            guide = f"app/network-complete-a-z-2026-showcase{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            site = ORIGIN + "/" + ("" if code == "en" else f"{code}/")
            footer = ORIGIN if code == "en" else site
            for url, file in ((root + directory, directory), (root + guide, guide), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory).status, 200)
                    incoming = page.locator('main a[href="' + root + guide + '"][hreflang="' + lang + '"]')
                    expect(incoming).to_have_count(1)
                    incoming.press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    nav = page.locator("nav.top a")
                    brand = nav.nth(0)
                    expect(brand).to_have_attribute("href", site)
                    expect(brand).to_have_attribute("hreflang", lang)
                    main_home = page.locator('main a[href="' + site + '"]')
                    expect(main_home).to_have_count(2)
                    for link in (main_home.nth(0), main_home.nth(1)):
                        expect(link).to_have_attribute("hreflang", lang)
                    expect(main_home.nth(1)).to_have_text(label)
                    footer_home = page.locator("footer a").nth(0)
                    expect(footer_home).to_have_attribute("href", footer)
                    expect(footer_home).to_have_attribute("hreflang", lang)
                    # Check native focus order without activating institutional or mail links.
                    brand.press("Tab")
                    expect(nav.nth(1)).to_be_focused()
                    expect(nav.nth(1)).to_be_in_viewport()
                    expect(nav.nth(1)).to_have_attribute("href", root + home)
                    expect(nav.nth(1)).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Shift+Tab")
                    expect(brand).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(nav.nth(1)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_a_to_z_header_and_inline_navigation_stay_in_the_selected_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        # Hub and form destinations are independently verified on the public site.
        sites = {
            "en": ("", "/en/discovery/", "App Network", "Free AI Discovery", "free AI Discovery", "index.html"),
            "pt-BR": ("-pt", "/discovery/", "Rede de apps", "Diagnóstico gratuito de IA",
                      "diagnóstico gratuito de IA", "home-pt.html"),
            "es": ("-es", "/es/discovery/", "Red de apps", "Diagnóstico gratuito de IA",
                   "diagnóstico gratuito de IA", "home-es.html"),
            "fr": ("-fr", "/fr/discovery/", "Réseau d’apps", "Diagnostic IA gratuit",
                   "diagnostic IA gratuit", "home-fr.html"),
            "de": ("-de", "/de/discovery/", "App-Netzwerk", "Kostenloser KI-Check",
                   "kostenlosen KI-Check", "home-de.html"),
        }
        for locale, (suffix, form, _, _, _, hub) in sites.items():
            for stem in ("network-master-directory-2026", "network-complete-a-z-2026-showcase"):
                name = f"app/{stem}{suffix}.html"
                page.route(root + name, lambda route, *, path=ROOT / name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            page.route(root + (hub if suffix else ""), lambda route, *, path=ROOT / hub:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            page.route(ORIGIN + form, lambda route, *, lang=locale: route.fulfill(
                content_type="text/html; charset=utf-8",
                body=f'<html lang="{lang}"><main><h1>Discovery fixture</h1></main></html>',
            ))

        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, form, hub_label, header_label, inline_label, hub) in sites.items():
                entry = root + f"app/network-master-directory-2026{suffix}.html"
                showcase = root + f"app/network-complete-a-z-2026-showcase{suffix}.html"
                self.assertEqual(page.goto(entry).status, 200)
                page.locator(f'main a[href="{showcase}"][hreflang="{locale}"]').press("Enter")
                expect(page).to_have_url(showcase)
                for selector, label, url in (
                    ("nav.top", hub_label, root + (hub if suffix else "")),
                    ("nav.top", header_label, ORIGIN + form),
                    ("main p", inline_label, ORIGIN + form),
                ):
                    with self.subTest(width=width, locale=locale, selector=selector, label=label):
                        link = page.locator(selector).get_by_role("link", name=label, exact=True)
                        expect(link).to_have_count(1)
                        expect(link).to_have_attribute("href", url)
                        expect(link).to_have_attribute("hreflang", locale)
                        link.focus()
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(url)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        if url.startswith(root):
                            expect(page.locator("h1#network-start-title")).to_have_count(1)
                            expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", url)
                        else:
                            expect(page.get_by_role("heading", level=1)).to_have_text("Discovery fixture")
                        page.go_back()
                        expect(page).to_have_url(showcase)

    def test_a_to_z_secondary_resources_keep_the_directory_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        slugs = (
            "consolidation", "vertical-suites", "ops-platform", "next-wave",
            "people-process-trust", "growth-media-experience", "trusted-hiring-claims",
        )
        hub_labels = {
            "en": "App Network Hub", "pt-BR": "Rede de apps", "es": "Red de apps",
            "fr": "Réseau d’apps", "de": "App-Netzwerk",
        }
        routes = {}
        for locale in LOCALES:
            suffix = "" if locale == "en" else f"-{locale[:2]}"
            entry = f"app/network-master-directory-2026{suffix}.html"
            source = f"app/network-complete-a-z-2026-showcase{suffix}.html"
            guides = [f"app/network-{slug}-2026-showcase{suffix}.html" for slug in slugs]
            hub = f"home{suffix}.html" if suffix else ""
            routes[locale] = (entry, source, guides, hub)
            for path in (entry, source, *guides, hub):
                page.route(root + path, lambda route, *, file=ROOT / (path or "index.html"):
                           route.fulfill(path=file, content_type="text/html; charset=utf-8"))

        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (entry, source, guides, hub) in routes.items():
                self.assertEqual(page.goto(root + entry).status, 200)
                page.locator(f'main a[href="{root + source}"][hreflang="{locale}"]').press("Enter")
                expect(page).to_have_url(root + source)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                resources = page.locator("main h2 + ul").nth(1).get_by_role("link")
                expect(resources).to_have_count(10)
                expect(resources.nth(7)).to_have_attribute("href", root + entry)
                site = ORIGIN + "/" + ("" if locale == "en" else f"{locale[:2]}/")
                expect(resources.nth(9)).to_have_attribute("href", site)
                expect(resources.nth(9)).to_have_attribute("hreflang", locale)
                for index, path in (*enumerate(guides), (8, hub)):
                    with self.subTest(width=width, locale=locale, resource=path or "app hub"):
                        link = resources.nth(index)
                        expect(link).to_have_attribute("href", root + path)
                        expect(link).to_have_attribute("hreflang", locale)
                        if index == 8:
                            expect(link).to_have_text(hub_labels[locale])
                        else:
                            expect(link).to_contain_text("2026")
                        link.focus()
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + path)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", root + path)
                        expect(page.get_by_role("heading", level=1)).to_have_count(1)
                        page.go_back()
                        expect(page).to_have_url(root + source)

    def test_consolidation_guide_uses_localized_category_headings(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT + "app/"
        texts = {
            "en": ("Voice & Communications AI — Batch 98", "Growth, Sales & Marketing AI",
                   "Education, Platform & Content AI"),
            "pt-BR": ("IA para voz e comunicações — Lote 98", "IA para crescimento, vendas e marketing",
                      "IA para educação, plataformas e conteúdo"),
            "es": ("IA para voz y comunicaciones — Lote 98", "IA para crecimiento, ventas y marketing",
                   "IA para educación, plataformas y contenidos"),
            "fr": ("IA pour la voix et les communications — Lot 98",
                   "IA pour la croissance, les ventes et le marketing",
                   "IA pour l’éducation, les plateformes et les contenus"),
            "de": ("KI für Sprache und Kommunikation — Batch 98", "KI für Wachstum, Vertrieb und Marketing",
                   "KI für Bildung, Plattformen und Inhalte"),
        }
        routes = {}
        for locale in LOCALES:
            suffix = "" if locale == "en" else f"-{locale[:2]}"
            entry = f"network-complete-a-z-2026-showcase{suffix}.html"
            guide = f"network-consolidation-2026-showcase{suffix}.html"
            routes[locale] = (entry, guide)
            for path in (entry, guide):
                page.route(root + path, lambda route, *, file=ROOT / "app" / path:
                           route.fulfill(path=file, content_type="text/html; charset=utf-8"))

        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (entry, guide) in routes.items():
                with self.subTest(width=width, locale=locale):
                    self.assertEqual(page.goto(root + entry).status, 200)
                    link = page.locator(f'main a[href="{root + guide}"][hreflang="{locale}"]')
                    expect(link).to_have_count(1)
                    link.focus()
                    expect(link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    for index, (headline, count) in enumerate(zip(texts[locale], (4, 6, 12))):
                        expect(page.get_by_role("heading", level=2).nth(index)).to_have_text(headline)
                        cards = page.locator("main h2 + ul").nth(index).get_by_role("link")
                        expect(cards).to_have_count(count)
                        cards.first.focus()
                        expect(cards.first).to_be_focused()
                        expect(cards.first).to_be_in_viewport()

    def test_sales_leadgen_field_request_opens_local_service_intake_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=service-request-po-site", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for lang, (suffix, _) in LOCALES.items():
            lead_suffix = "-pt" if lang == "pt-BR" else suffix
            source = f"app-network-sales-leadgen-2026{lead_suffix}.html"
            destination = f"datacenter-service-request-guide-2026{suffix}.html"
            for name in (source, destination):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            entry = root + source + "#lead-field-request"
            target = root + destination + "#define-request"
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(entry).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    case = page.locator("#lead-field-request")
                    expect(case).to_be_focused()
                    expect(case).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    link = case.get_by_role("link")
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("data-lead-field-request", "")
                    expect(link).to_have_attribute("href", GUIDE_ROOT + destination + "#define-request")
                    expect(link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#define-request")
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.go_back()
                    expect(page).to_have_url(entry)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(case).to_be_in_viewport()
                    expect(link).to_have_attribute("href", GUIDE_ROOT + destination + "#define-request")
                    page.goto(root + source + "#lead-triage-example")
                    expect(page).to_have_url(root + source + "#lead-triage-example")
                    expect(page.locator("#lead-triage-example")).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_sales_leadgen_mobile_keyboard_opens_local_triage(self):
        page = self.page
        for locale in LOCALES:
            code = "pt" if locale == "pt-BR" else locale
            suffix = "" if code == "en" else f"-{code}"
            url = ORIGIN + GUIDE_ROOT + f"app-network-sales-leadgen-2026{suffix}.html"
            anchor = "#lead-triage-example"
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(url).status, 200)
                    page.locator(f'main a[href="{anchor}"]').press("Enter")
                    expect(page).to_have_url(url + anchor)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor)).to_be_in_viewport()
                    score_url = ORIGIN + "/lead-score-copilot/" + (code + "/" if suffix else "")
                    expect(page.locator(f'{anchor} a[hreflang="{locale}"]')).to_have_attribute(
                        "href", score_url
                    )
                    page.keyboard.press("Tab")
                    expect(page.locator(f'{anchor} a[hreflang="{locale}"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    free_discovery = page.locator("main .disc a.cta.green")
                    expect(free_discovery).to_have_count(1)
                    expect(free_discovery).to_be_focused()
                    expect(free_discovery).to_have_attribute("href", f"{ORIGIN}/{code}/discovery/")
                    page.keyboard.press("Tab")
                    network_home = page.locator("main .disc a.cta.alt")
                    expect(network_home).to_be_focused()
                    expect(network_home).to_be_in_viewport()
                    network_url = ORIGIN + GUIDE_ROOT + ("" if code == "en" else f"home-{code}.html")
                    expect(network_home).to_have_attribute("href", network_url)
                    expect(network_home).to_have_attribute("hreflang", locale)
                    institutional_url = ORIGIN if code == "en" else f"{ORIGIN}/{code}/"
                    for selector in ("main > p:last-child > a:first-child", "footer a"):
                        home_link = page.locator(selector)
                        expect(home_link).to_have_count(1)
                        expect(home_link).to_have_attribute("href", institutional_url)
                        expect(home_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(network_url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_catalog_logistics_handoff_round_trip_preserves_language_and_focus(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    catalog = f"catalog-navigation{suffix}.html"
                    handoff = f"app/network-industry-planning{suffix}.html"
                    for filename in (catalog, handoff):
                        page.route(root + filename, lambda route, *, path=ROOT / filename:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + catalog).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section_id = f"resource-path-{locale[:2]}"
                    page.locator(f'.guide-contents a[href="#{section_id}"]').press("Enter")
                    resources = page.locator(f"#{section_id}")
                    expect(resources).to_be_focused()
                    forward = resources.locator(f'a[href="{GUIDE_ROOT}{handoff}#logistics-shift-handoff"]')
                    resources.locator('a[href*="/apps/discovery-showcase"]').press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#logistics-shift-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#logistics-shift-handoff")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(section.locator("tbody tr")).to_have_count(3)
                    expect(section.locator("tbody")).to_contain_text("L-204")
                    back = section.locator(f'a[href="{GUIDE_ROOT}{catalog}#{section_id}"]')
                    section.locator('a[href*="/practice/field-"][href$="#batch74-oct04"]').press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + catalog + "#" + section_id)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(resources).to_be_focused()

    def test_logistics_handoff_opens_local_written_evidence_request_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                handoff = f"app/network-industry-planning{suffix}.html"
                request = f"field-documentation-readiness{suffix}.html"
                for filename in (handoff, request):
                    page.route(root + filename, lambda route, *, source=ROOT / filename:
                               route.fulfill(path=source, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(root + handoff + "#logistics-shift-handoff").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                section = page.locator("#logistics-shift-handoff")
                expect(section).to_be_focused()
                original = section.locator(f'a[href$="form-builder-planning-guide{suffix}.html"]')
                written = section.locator(f'a[href="{GUIDE_ROOT}{request}#pedido-titulo"]')
                expect(original).to_have_count(1)
                expect(written).to_have_attribute("hreflang", locale)
                original.press("Tab")
                expect(written).to_be_focused()
                page.keyboard.press("Enter")
                expect(page).to_have_url(root + request + "#pedido-titulo")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#pedido-titulo")).to_be_focused()
                expect(page.locator("#pedido-titulo")).to_be_in_viewport()

    def test_logistics_handoff_opens_the_local_pending_customer_acceptance_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            handoff = f"app/network-industry-planning{suffix}.html"
            review = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            for filename in (handoff, review):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + handoff + "#logistics-shift-handoff").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#logistics-shift-handoff")
                    expect(section).to_be_focused()
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(7)
                    evidence = choices.nth(3)
                    expect(evidence).to_have_attribute("href",
                        GUIDE_ROOT + f"field-documentation-readiness{suffix}.html#pedido-titulo")
                    acceptance = choices.nth(4)
                    expect(acceptance).to_have_attribute("href",
                        GUIDE_ROOT + review + "#acceptance-pending-example")
                    expect(acceptance).to_have_attribute("hreflang", locale)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(acceptance).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + review + "#acceptance-pending-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    anchor = page.locator("#acceptance-pending-example")
                    expect(anchor).to_be_focused()
                    expect(anchor).to_be_in_viewport()

    def test_second_ticket_opens_the_local_follow_up_preparation_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                report = f"field-service-completion-pack-2026{suffix}.html"
                preparation = f"datacenter-service-request-guide-2026{suffix}.html"
                for filename in (report, preparation):
                    page.route(root + filename, lambda route, *, source=ROOT / filename:
                               route.fulfill(path=source, content_type="text/html; charset=utf-8"))
                anchor = "#dois-chamados" if locale == "pt-BR" else "#two-tickets"
                self.assertEqual(page.goto(root + report + anchor).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(anchor)).to_be_focused()
                region = page.locator(f'section[aria-labelledby="{anchor[1:]}"]')
                lead = region.locator("[data-follow-up-visit]")
                expect(lead).to_have_attribute("hreflang", locale)
                lead.press("Enter")
                expect(page).to_have_url(root + preparation + "#prepare-quote")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#prepare-quote")).to_be_focused()
                expect(page.locator("#prepare-quote-title")).to_be_in_viewport()

    def test_two_tickets_and_shared_time_have_local_keyboard_roundtrip(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            filename = f"field-service-completion-pack-2026{suffix}.html"
            anchor = "#dois-chamados" if locale == "pt-BR" else "#two-tickets"
            page.route(root + filename, lambda route, *, source=ROOT / filename:
                       route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + filename + anchor).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(anchor)).to_be_focused()
                    section = page.locator(f'section[aria-labelledby="{anchor[1:]}"]')
                    links = section.get_by_role("link")
                    expect(links).to_have_count(5)
                    for i in range(5):
                        page.keyboard.press("Tab")
                        expect(links.nth(i)).to_be_focused()
                    added = section.locator("[data-two-ticket-shared-time]")
                    expect(added).to_be_focused()
                    expect(added).to_have_attribute("href", "#shared-ticket-time")
                    expect(added).to_have_attribute("hreflang", locale)
                    expect(added).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + filename + "#shared-ticket-time")
                    shared = page.locator("#shared-ticket-time")
                    expect(shared).to_be_focused()
                    expect(shared.locator("ol li")).to_have_count(3)
                    shared_links = shared.get_by_role("link")
                    expect(shared_links).to_have_count(3)
                    expect(shared_links.nth(0)).to_have_attribute("data-shared-time-tool", "")
                    expect(shared_links.nth(1)).to_have_attribute("href", "#report")
                    for i in range(3):
                        page.keyboard.press("Tab")
                        expect(shared_links.nth(i)).to_be_focused()
                    back = shared.locator("[data-shared-time-two-tickets]")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("href", anchor)
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + filename + anchor)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_two_tickets_open_local_split_custody_evidence_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            report = f"field-service-completion-pack-2026{suffix}.html"
            guide = f"asset-return-verification-guide{suffix}.html"
            anchor = "#dois-chamados" if locale == "pt-BR" else "#two-tickets"
            for filename in (report, guide):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + report + anchor).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(anchor)).to_be_focused()
                    section = page.locator(f'section[aria-labelledby="{anchor[1:]}"]')
                    links = section.get_by_role("link")
                    expect(links).to_have_count(5)
                    expect(links.first).to_have_attribute("data-follow-up-visit", "")
                    expect(links.nth(4)).to_have_attribute("href", "#shared-ticket-time")
                    expect(links.nth(4)).to_have_attribute("hreflang", locale)
                    for i in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(i)).to_be_focused()
                    added = section.locator("[data-independent-return-evidence]")
                    expect(added).to_be_focused()
                    expect(added).to_be_in_viewport()
                    expect(added).to_have_attribute("href", GUIDE_ROOT + guide + "#split-custody")
                    expect(added).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#split-custody")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    target = page.locator("#split-custody")
                    expect(target).to_be_focused()
                    expect(target.get_by_role("heading").first).to_be_in_viewport()

    def test_solar_worked_example_uses_local_pilot_evidence_with_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        target = "#pilot-decision"
        for locale, (suffix, _) in LOCALES.items():
            guide = f"app-network-batch78-oct04{suffix}.html"
            pilot = f"app/network-green-energy-education-showcase{suffix}.html"
            for filename in (guide, pilot):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    page.locator('.guide-contents a[href="#energy-water"]').press("Enter")
                    expect(page.locator("#energy-water")).to_be_focused()
                    evidence = page.locator(f'#energy-water a[href="{GUIDE_ROOT}{pilot}{target}"]')
                    expect(evidence).to_have_attribute("hreflang", locale)
                    example = evidence.locator("xpath=ancestor::article[1]")
                    for value in ("50 kWh", "20 kWh", "80 kWh", "30 kWh", "110 kWh", "(50 − 20)", "(30 + 80)"):
                        expect(example).to_contain_text(value)
                    expect(example.locator("xpath=preceding-sibling::article[1]//h3")).to_have_text(
                        "Solar ROI Optimizer")
                    evidence.press("Enter")
                    expect(page).to_have_url(root + pilot + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(target)).to_be_focused()
                    expect(page.locator(target + "-title")).to_be_in_viewport()

    def test_observability_examples_have_distinct_accessible_names_in_every_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("more_guides", "practice_ui", "sectors", "practice_cases",
                      "guide-ui", "field_calculators")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text())
        sector_layout = env.from_string((ROOT / "_layouts/sector.html").read_text())
        observability = data["sectors"]["observability"]
        for lang in LOCALES:
            code = lang[:2]
            directory = f"directory-{code}.html"
            sector = observability["paths"][code]
            for name, template in ((directory, directory_layout), (sector, sector_layout)):
                meta = yaml.safe_load((ROOT / name).read_text().split("---")[1])
                rendered = template.render(page=meta, site={"data": data})
                page.route(root + name, lambda route, *, rendered=rendered: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory).status, 200)
                    sector_link = page.locator("#more-guides .actions").get_by_role(
                        "link", name=observability["title"][code], exact=True)
                    expect(sector_link).to_have_attribute("href", f"{GUIDE_ROOT}{sector}")
                    sector_link.press("Enter")
                    expect(page).to_have_url(root + sector)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    area = page.locator('section[aria-labelledby="apps-title"]')
                    expect(area.get_by_role("link")).to_have_count(5)
                    example = data["guide-ui"][code]["example"]
                    expect(area.get_by_role("link", name=example, exact=True)).to_have_count(0)
                    page.locator(".example .actions a").last.press("Tab")
                    for index, project in enumerate(observability["links"]):
                        label = f'{example} {project["name"]}'
                        link = area.get_by_role("link", name=label, exact=True)
                        expect(link).to_have_count(1)
                        expect(link).to_have_accessible_description(project["question"][code])
                        expect(link).to_have_attribute("href", f'/{code}/{project["profile"]}/#task-example')
                        expect(link).to_have_attribute("hreflang", lang)
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        if index < len(observability["links"]) - 1:
                            page.keyboard.press("Tab")

    def test_field_evidence_language_menu_and_bookmarks_focus_the_local_guide(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        guide = "field-evidence-languages.html"
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                for name in ("more_guides", "practice_ui", "sectors")}
        page.route(root + guide, lambda route: route.fulfill(
            path=ROOT / guide, content_type="text/html; charset=utf-8"))
        language_order = tuple(LOCALES)
        for index, locale in enumerate(language_order):
            code = locale[:2]
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=metadata, site={"data": data})
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            next_locale = language_order[(index + 1) % len(language_order)]
            next_code = next_locale[:2]
            suffix = "" if code == "en" else "." + locale.lower()
            complete = ORIGIN + f"/apps/field-service-evidence-guide{suffix}.html"
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}#{code}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide + "#" + code)
                    section = page.locator(f"section#{code}")
                    expect(section).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    links = section.get_by_role("link")
                    expect(links).to_have_count(3)
                    page.keyboard.press("Tab")
                    expect(links.first).to_be_focused()
                    expect(links.first).to_have_attribute("href", complete)
                    page.keyboard.press("Tab")
                    expect(links.nth(1)).to_be_focused()
                    expect(links.nth(1)).to_have_attribute("href", f"{ORIGIN}/{code}/discovery/")
                    page.keyboard.press("Tab")
                    back = section.locator("[data-field-evidence-language-return]")
                    expect(back).to_be_focused()
                    back.press("Enter")
                    expect(page).to_have_url(root + guide + "#guide-languages")
                    menu = page.locator("nav#guide-languages")
                    expect(menu).to_be_focused()
                    expect(menu.get_by_role("link")).to_have_count(5)
                    page.keyboard.press("Tab")
                    expect(menu.locator('a[href="#en"]')).to_be_focused()
                    link = menu.locator(f'a[href="#{next_code}"]')
                    expect(link).to_have_attribute("lang", next_locale)
                    link.press("Enter")
                    expect(page).to_have_url(root + guide + "#" + next_code)
                    target = page.locator(f"section#{next_code}")
                    expect(target).to_be_focused()
                    expect(target).to_have_attribute("lang", next_locale)
                    page.keyboard.press("Tab")
                    expect(target.get_by_role("link").first).to_be_focused()

    def test_insurance_evidence_locale_and_fictional_example_receive_native_focus(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        guide = "insurance-evidence-network.html"
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                for name in ("more_guides", "practice_ui", "sectors")}
        page.route(root + guide, lambda route: route.fulfill(
            path=ROOT / guide, content_type="text/html; charset=utf-8"))
        for locale in LOCALES:
            code = locale[:2]
            directory = f"directory-{code}.html"
            meta = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            body = template.render(page=meta, site={"data": data})
            page.route(root + directory, lambda route, *, rendered=body: route.fulfill(
                body=rendered, content_type="text/html; charset=utf-8"))
            planning = f"app-network-batch113-oct07{'-' + code if code != 'en' else ''}.html"
            page.route(root + planning, lambda route, *, path=planning: route.fulfill(
                path=ROOT / path, content_type="text/html; charset=utf-8"))
            language_order = tuple(LOCALES)
            next_locale = language_order[(language_order.index(locale) + 1) % len(language_order)][:2]
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    directory_url = root + directory + "#more-guides"
                    self.assertEqual(page.goto(directory_url).status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}#{code}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide + "#" + code)
                    section = page.locator(f"section#{code}")
                    expect(section).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    worked = section.locator("[data-claims-example]")
                    expect(worked).to_be_focused()
                    expect(worked).to_have_attribute("href", f"#claims-evidence-{code}")
                    worked.press("Enter")
                    expect(page).to_have_url(root + guide + f"#claims-evidence-{code}")
                    example = section.locator(f"article#claims-evidence-{code}")
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading", level=3)).to_be_in_viewport()
                    expect(example.locator("p")).to_contain_text("20")
                    expect(example.locator("p")).to_contain_text("3")
                    expect(section.locator("form, input, textarea")).to_have_count(0)

                    planning_link = section.locator("[data-insurance-planning]")
                    expect(planning_link).to_have_attribute("href", GUIDE_ROOT + planning)
                    expect(planning_link).to_have_attribute("hreflang", locale)
                    planning_link.press("Enter")
                    expect(page).to_have_url(root + planning)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    read_example = page.locator("[data-insurance-evidence-example]")
                    if code == "en":
                        expect(read_example).to_have_count(0)
                        expect(page.locator('a[href="/apps/insurance-evidence-workbench.html"]')).to_have_count(1)
                    else:
                        expect(page.locator('a[href*="insurance-evidence-workbench"]')).to_have_count(0)
                        expect(read_example).to_have_attribute(
                            "href", GUIDE_ROOT + guide + f"#claims-evidence-{code}")
                        expect(read_example).to_have_attribute("hreflang", locale)
                        read_example.press("Enter")
                        expect(page).to_have_url(root + guide + f"#claims-evidence-{code}")
                        expect(example).to_be_focused()
                        expect(example.get_by_role("heading", level=3)).to_be_in_viewport()
                        expect(example.locator("p")).to_contain_text("20")
                        expect(example.locator("p")).to_contain_text("3")
                        page.go_back()
                        expect(page).to_have_url(root + planning)
                    page.go_back()
                    expect(page).to_have_url(root + guide + f"#claims-evidence-{code}")
                    page.locator(f'nav a[href="#{next_locale}"]').press("Enter")
                    expect(page).to_have_url(root + guide + f"#{next_locale}")
                    expect(page.locator(f"section#{next_locale}")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator(f"section#{next_locale} [data-claims-example]")).to_be_focused()

    def test_sector_directory_returns_to_the_visible_local_sector_choices(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("more_guides", "practice_ui", "sectors", "practice_cases",
                      "guide-ui", "field_calculators")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(
            encoding="utf-8"))
        sector_layout = env.from_string((ROOT / "_layouts/sector.html").read_text(encoding="utf-8"))

        for lang in LOCALES:
            code = lang[:2]
            directory = f"directory-{code}.html"
            directory_section = root + directory + "#more-guides"
            ui = data["guide-ui"][code]
            copy = data["practice_ui"][code]

            def serve(name, template):
                meta = yaml.safe_load((ROOT / name).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=meta, site={"data": data})
                page.route(root + name, lambda route: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))

            serve(directory, directory_layout)
            for sector in data["sectors"].values():
                name = sector["paths"][code]
                serve(name, sector_layout)
                for width, height in ((390, 640), (1366, 768)):
                    with self.subTest(lang=lang, sector=name, width=width):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(directory_section).status, 200)
                        title = sector["title"][code]
                        outbound = page.locator("#more-guides .actions").get_by_role(
                            "link", name=title, exact=True)
                        expect(outbound).to_have_attribute("href", GUIDE_ROOT + name)
                        outbound.press("Enter")
                        expect(page).to_have_url(root + name)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.get_by_role("heading", name=title, level=1)).to_be_visible()

                        nav = page.locator("header .top nav")
                        links = nav.get_by_role("link")
                        expect(links).to_have_count(3)
                        expect(links).to_have_text([ui["directory"], ui["catalog"], ui["discovery"]])
                        expect(links.nth(1)).to_have_attribute("href", copy["catalog"])
                        expect(links.nth(2)).to_have_attribute("href", copy["discovery"])
                        back = links.first
                        expect(back).to_have_attribute("href", GUIDE_ROOT + directory + "#more-guides")
                        expect(back).to_have_attribute("hreflang", lang)
                        page.locator("header .brand").press("Tab")
                        expect(back).to_be_focused()
                        back.press("Enter")
                        expect(page).to_have_url(directory_section)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("#more-guides")).to_be_focused()
                        expect(page.locator("#more-guides-title")).to_be_in_viewport()
                        page.keyboard.press("Tab")
                        expect(page.locator("#more-guides summary").first).to_be_focused()

    def test_on_call_peak_card_opens_the_local_shift_qualification_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            sre = f"app-network-batch57-sept27{suffix}.html"
            people = f"app-network-batch78-oct04{suffix}.html"
            for filename in (sre, people):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + sre + "#on-call-planning").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    cards = page.locator("#on-call-planning").get_by_role("article")
                    expect(cards).to_have_count(2)
                    actions = cards.last.get_by_role("link")
                    expect(actions).to_have_count(2)
                    primary, direct = actions.first, actions.last
                    expect(primary).to_have_attribute("href", root + people + "#people-planning")
                    expect(primary).to_have_attribute("hreflang", locale)
                    expect(direct).to_have_attribute("href", GUIDE_ROOT + people + "#shift-qualification-example")
                    expect(direct).to_have_attribute("hreflang", locale)
                    primary.focus()
                    page.keyboard.press("Tab")
                    expect(direct).to_be_focused()
                    expect(direct).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + people + "#shift-qualification-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#shift-qualification-example")
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(example.get_by_role("link").first).to_be_focused()
                    expect(example.get_by_role("link")).to_have_count(2)
                    back = example.locator(f'a[href="{GUIDE_ROOT}{sre}#on-call-planning"]')
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + sre + "#on-call-planning")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    source = page.locator("#on-call-planning")
                    expect(source).to_be_focused()
                    expect(source.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(source.get_by_role("link").first).to_be_focused()

    def test_missing_meter_reading_round_trip_keeps_local_keyboard_focus(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang, (suffix, _) in LOCALES.items():
            baseline = f"app-network-batch78-oct04{suffix}.html"
            missing = f"app/network-green-energy-education-showcase{suffix}.html"
            for filename in (baseline, missing):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + baseline + "#energy-water").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    comparison = page.locator("#energy-water")
                    expect(comparison).to_be_focused()
                    comparison_links = comparison.get_by_role("link")
                    expect(comparison_links).to_have_count(14)
                    for index in range(13):
                        page.keyboard.press("Tab")
                        expect(comparison_links.nth(index)).to_be_focused()
                    forward = comparison_links.nth(12)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + missing + "#energy")
                    expect(forward).to_have_attribute("hreflang", lang)
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")

                    expect(page).to_have_url(root + missing + "#energy")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    energy = page.locator("#energy")
                    expect(energy).to_be_focused()
                    expect(energy.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(energy.get_by_role("table")).to_contain_text("117 kWh")
                    energy_links = energy.get_by_role("link")
                    expect(energy_links).to_have_count(6)
                    page.keyboard.press("Tab")
                    expect(energy_links.first).to_be_focused()
                    page.keyboard.press("Tab")
                    back = energy_links.nth(1)
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("href", root + baseline + "#energy-water")
                    expect(back).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")

                    expect(page).to_have_url(root + baseline + "#energy-water")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(comparison).to_be_focused()
                    expect(comparison.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(comparison_links.first).to_be_focused()

    def test_energy_example_language_switch_preserves_the_focused_meter_section(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=green-education-energy-anchor", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        guides = {lang: f"app/network-green-energy-education-showcase{suffix}.html"
                  for lang, (suffix, _) in LOCALES.items()}
        for filename in guides.values():
            page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
        languages = list(guides)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for index, source in enumerate(languages):
                target = languages[(index + 1) % len(languages)]
                with self.subTest(width=width, source=source, target=target):
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guides[source] + "#energy").status, 200)
                    section = page.locator("#energy")
                    expect(section).to_be_focused()
                    nav = page.locator("nav.languages")
                    links = nav.get_by_role("link")
                    expect(links).to_have_count(5)
                    for lang, filename in guides.items():
                        expect(nav.locator(f'a[hreflang="{lang}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + filename + "#energy")
                    # Approach the destination through a neighboring language control.
                    previous_index = index if target != languages[0] else 1
                    links.nth(previous_index).focus()
                    page.keyboard.press("Tab" if target != languages[0] else "Shift+Tab")
                    switch = nav.locator(f'a[hreflang="{target}"]')
                    expect(switch).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guides[target] + "#energy")
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guides[target])
                    page.keyboard.press("Tab")
                    expect(section.get_by_role("link").first).to_be_focused()

                    # Existing supported anchors are retained, not replaced by #energy.
                    for fragment in ("#education", "#pilot-decision", "", "#practice", "#energy-extra"):
                        page.goto(root + guides[source] + fragment)
                        preserved = fragment if fragment in ("#education", "#pilot-decision") else ""
                        expect(switch).to_have_attribute("href", GUIDE_ROOT + guides[target] + preserved)

    def test_energy_meter_examples_round_trip_from_the_local_directory(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        env = Environment()
        names = ("more_guides", "practice_ui", "sectors", "practice_cases", "guide-ui", "field_calculators")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        sector_layout = env.from_string((ROOT / "_layouts/sector.html").read_text(encoding="utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            directory = f"directory-{code}.html"
            sector = f"app-network-energy-utilities{suffix}.html"
            guide = f"app-network-batch78-oct04{suffix}.html"
            for filename, template in ((directory, directory_layout), (sector, sector_layout)):
                meta = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=meta, site={"data": data})
                page.route(root + filename, lambda route, *, rendered=rendered: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, guide=guide: route.fulfill(
                path=ROOT / guide, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto(root + directory)
                    page.locator(f'main a[href="{GUIDE_ROOT}{sector}"]').press("Enter")
                    expect(page).to_have_url(root + sector)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    sample = page.locator("#operating-hours")
                    for value in ("500 kWh", "425 kWh", "5 kWh"):
                        expect(sample).to_contain_text(value)
                    start = sample.locator("a[data-sector-linked-example]")
                    expect(start).to_have_attribute("href", GUIDE_ROOT + guide + "#energy-water")
                    expect(start).to_have_attribute("hreflang", lang)
                    start.press("Enter")
                    expect(page).to_have_url(root + guide + "#energy-water")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    compare = page.locator("#energy-water")
                    expect(compare).to_be_focused()
                    expect(compare.locator("h2")).to_be_in_viewport()
                    for value in ("M-07", "M-12", "420 kWh", "330 kWh"):
                        expect(compare.locator("table")).to_contain_text(value)
                    back = compare.locator("a[data-guide-section-return]")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + sector + "#operating-hours")
                    expect(back).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + sector + "#operating-hours")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(sample).to_be_focused()
                    expect(sample.locator("h2")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(start).to_be_focused()

    def test_energy_sector_language_switch_preserves_operating_hours(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=energy-operating-hours", lambda route: route.fulfill(
            path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        names = ("practice_ui", "sectors", "practice_cases", "guide-ui", "field_calculators")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/sector.html").read_text(encoding="utf-8"))
        energy = {}
        for lang, (suffix, _) in LOCALES.items():
            sector = f"app-network-energy-utilities{suffix}.html"
            energy[lang] = sector
            meta = yaml.safe_load((ROOT / sector).read_text(encoding="utf-8").split("---")[1])
            rendered = layout.render(page=meta, site={"data": data})
            page.route(root + sector, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))

        anchor = "#operating-hours"
        order = list(energy)
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 768})
            for lang, dest in zip(order, order[1:] + order[:1]):
                with self.subTest(lang=lang, destination=dest, width=width):
                    entry = root + energy[lang]
                    target = root + energy[dest]
                    switcher = lambda code: page.locator(f'nav.languages a[hreflang="{code}"]')
                    for outside in ("", "#apps-title"):
                        page.goto("about:blank")
                        self.assertEqual(page.goto(entry + outside).status, 200)
                        expect(switcher(dest)).to_have_attribute("href", GUIDE_ROOT + energy[dest])
                    page.goto("about:blank")
                    self.assertEqual(page.goto(entry + anchor).status, 200)
                    expect(page.locator(anchor)).to_be_focused()
                    for language, target_file in energy.items():
                        expect(switcher(language)).to_have_attribute("href", GUIDE_ROOT + target_file + anchor)
                    switcher(dest).press("Enter")
                    expect(page).to_have_url(target + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", dest)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", target)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor + " h2")).to_be_in_viewport()
                    for sample in ("500 kWh", "425 kWh", "5 kWh"):
                        expect(page.locator(anchor)).to_contain_text(sample)
                    page.keyboard.press("Tab")
                    expect(page.locator(f"{anchor} a[data-sector-linked-example]")).to_be_focused()

    def test_catalog_reliability_examples_round_trip_with_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        target = "#operations-worked-examples"
        for locale, (suffix, _) in LOCALES.items():
            catalog = f"catalog-navigation{suffix}.html"
            guide = f"app-network-operations-reliability-2026{suffix}.html"
            for filename in (catalog, guide):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            lane = "#operational-planning-" + locale.split("-")[0]
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + catalog).status, 200)
                    contents = page.locator(f'.guide-contents a[href="{lane}"]')
                    contents.press("Enter")
                    expect(page.locator(lane)).to_be_focused()
                    forward = page.locator(f'{lane} a[href="{GUIDE_ROOT}{guide}{target}"]')
                    expect(forward).to_have_attribute("hreflang", locale)
                    forward.press("Enter")
                    expect(page).to_have_url(root + guide + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(target)).to_be_focused()
                    expect(page.locator(target + "-title")).to_be_in_viewport()
                    expect(page.locator(f'{target} ul a[href$="#task-example"]')).to_have_count(3)
                    back = page.locator(f"{target} [data-operations-catalog-return]")
                    expect(back).to_have_attribute("hreflang", locale)
                    back.press("Enter")
                    expect(page).to_have_url(root + catalog + lane)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(lane)).to_be_focused()
                    expect(page.locator(lane + "-title")).to_be_in_viewport()

    def test_monthly_cost_comparison_returns_to_local_catalog_lane_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                catalog = f"catalog-navigation{suffix}.html"
                tools = f"app-network-batch40-sept25{suffix}.html"
                for filename in (catalog, tools):
                    page.route(root + filename, lambda route, *, source=ROOT / filename:
                               route.fulfill(path=source, content_type="text/html; charset=utf-8"))
                lane = "#operational-planning-" + locale.split("-")[0]
                example = "#more-planning"
                self.assertEqual(page.goto(root + catalog + lane).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(lane)).to_be_focused()
                forward = page.locator(f'{lane} a[href$="{tools}{example}"]')
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(root + tools + example)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(example)).to_be_focused()
                back = page.locator(f'{example} [data-guide-section-return]')
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(root + catalog + lane)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(lane)).to_be_focused()
                expect(page.locator(lane + "-title")).to_be_in_viewport()

    def test_field_service_workflow_language_switch_preserves_report_context(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=field-service-workflow", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        guides = {lang: f"app/network-field-service-showcase{suffix}.html"
                  for lang, (suffix, _) in LOCALES.items()}
        for name in guides.values():
            page.route(root + name, lambda route, *, name=name:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
        languages = list(guides)
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 720})
            for index, (lang, source) in enumerate(guides.items()):
                with self.subTest(width=width, lang=lang):
                    next_lang = languages[(index + 1) % len(languages)]
                    target = guides[next_lang]
                    fragment = "#service-workflow"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + source + fragment).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(fragment)).to_be_focused()
                    for code, path in guides.items():
                        expect(page.locator(f'nav.languages a[hreflang="{code}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + path + fragment)
                    switcher = page.locator(f'nav.languages a[hreflang="{next_lang}"]')
                    preceding = page.locator("nav.languages a, .guide-contents a, #service-intake a").all()
                    for previous in reversed(preceding):
                        page.keyboard.press("Shift+Tab")
                        expect(previous).to_be_focused()
                        if switcher.evaluate("el => el === document.activeElement"):
                            break
                    expect(switcher).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + target + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", next_lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + target)
                    section = page.locator(fragment)
                    expect(section).to_be_focused()
                    expect(section.locator("#service-workflow-title")).to_be_in_viewport()
                    next_suffix = LOCALES[next_lang][0]
                    expected = (
                        root + f"app-network-operations-evidence-checklist-2026{next_suffix}.html",
                        root + f"field-visit-handoff-2026{next_suffix}.html#checklist-title",
                        GUIDE_ROOT + f"field-visit-handoff-2026{next_suffix}.html#replacement-serial-mismatch",
                        root + f"field-service-completion-pack-2026{next_suffix}.html#report",
                    )
                    links = section.locator("a")
                    expect(links).to_have_count(9)
                    for link_index, href in enumerate(expected):
                        link = links.nth(link_index)
                        expect(link).to_have_attribute("href", href)
                        expect(link).to_have_attribute("hreflang", next_lang)
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                    expect(links.nth(3)).to_be_in_viewport()


    def test_field_service_language_switch_preserves_intake_and_six_decisions(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=field-service-workflow", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        guides = {lang: f"app/network-field-service-showcase{suffix}.html"
                  for lang, (suffix, _) in LOCALES.items()}
        for name in guides.values():
            page.route(root + name, lambda route, *, name=name:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
        languages = list(guides)
        preserved = {"#service-intake", "#field-resources"}
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 720})
            for index, (lang, source) in enumerate(guides.items()):
                next_lang = languages[(index + 1) % len(languages)]
                target = guides[next_lang]
                for fragment in ("#service-intake", "#field-resources", "", "#unknown-field-service-section", "#practice"):
                    with self.subTest(width=width, lang=lang, fragment=fragment):
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + source + fragment).status, 200)
                        if fragment in preserved:
                            expect(page.locator(fragment)).to_be_focused()
                        for code, path in guides.items():
                            link = page.locator(f'nav.languages a[hreflang="{code}"]')
                            expected_hash = fragment if fragment in preserved else ""
                            expect(link).to_have_attribute("href", GUIDE_ROOT + path + expected_hash)
                        switcher = page.locator(f'nav.languages a[hreflang="{next_lang}"]')
                        switcher.press("Enter")
                        expect(page).to_have_url(root + target + expected_hash)
                        expect(page.locator("html")).to_have_attribute("lang", next_lang)
                        expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + target)
                        if expected_hash:
                            expect(page.locator(expected_hash)).to_be_focused()
                            expect(page.locator(expected_hash + " h2")).to_be_in_viewport()
                            if expected_hash == "#field-resources":
                                first_decision = page.locator("#field-resources a").first
                                expect(first_decision).to_have_attribute("hreflang", next_lang)
                                page.keyboard.press("Tab")
                                expect(first_decision).to_be_focused()
                                # Changing to an unsupported section resets the same-language links.
                                page.locator('a[href="#practice"]').press("Enter")
                                expect(switcher).to_have_attribute("href", GUIDE_ROOT + target)
                        else:
                            expect(page.locator("#service-intake")).not_to_be_focused()
                            expect(page.locator("#field-resources")).not_to_be_focused()

    def test_datacenter_language_switch_retains_intake_quote_or_handoff_at_390px(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=service-request-po-site",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for suffix, _ in LOCALES.values():
            name = f"datacenter-service-request-guide-2026{suffix}.html"
            page.route(root + name, lambda route, *, path=ROOT / name:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        page.set_viewport_size({"width": 390, "height": 640})
        languages = list(LOCALES)
        for locale, destination in zip(languages, languages[1:] + languages[:1]):
            suffix, target_suffix = LOCALES[locale][0], LOCALES[destination][0]
            source = f"datacenter-service-request-guide-2026{suffix}.html"
            target = f"datacenter-service-request-guide-2026{target_suffix}.html"
            for section in ("define-request", "prepare-quote", "rescheduled-installation", "review-handoff",
                            "po-site-mismatch-example"):
                with self.subTest(locale=locale, destination=destination, section=section):
                    page.goto("about:blank")
                    anchor = "#" + section
                    self.assertEqual(page.goto(root + source + anchor).status, 200)
                    expect(page.locator(anchor)).to_be_focused()
                    link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]')
                    expect(link).to_have_attribute("href", GUIDE_ROOT + target + anchor)
                    link.press("Enter")
                    expect(page).to_have_url(root + target + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", destination)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor)).to_be_in_viewport()
                    expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", root + target)
        page.goto(root + "datacenter-service-request-guide-2026-pt-br.html#practice")
        expect(page.locator('nav[data-field-guide-fragment] a[hreflang="en"]')).to_have_attribute(
            "href", GUIDE_ROOT + "datacenter-service-request-guide-2026.html")

    def test_rescheduled_installation_opens_local_completion_report_with_native_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    request = f"datacenter-service-request-guide-2026{suffix}.html"
                    report = f"field-service-completion-pack-2026{suffix}.html"
                    for name in (request, report):
                        page.route(root + name, lambda route, *, path=ROOT / name:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + request).status, 200)
                    toc = page.locator('.guide-contents a[href="#rescheduled-installation"]')
                    toc.press("Enter")
                    expect(page).to_have_url(root + request + "#rescheduled-installation")
                    exercise = page.locator("#rescheduled-installation")
                    expect(exercise).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(exercise.locator("[data-guide-section-return]")).to_be_focused()
                    page.keyboard.press("Tab")
                    follow_up = exercise.locator("[data-guide-section-follow-up]")
                    expect(follow_up).to_be_focused()
                    expect(follow_up).to_be_in_viewport()
                    expect(follow_up).to_have_attribute("hreflang", locale)
                    self.assertLessEqual(page.locator("html").evaluate("(el) => el.scrollWidth"), width)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()

    def test_datacenter_move_and_asset_custody_have_local_keyboard_round_trips(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for viewport in ((390, 640), (1366, 768)):
            page.set_viewport_size(dict(zip(("width", "height"), viewport)))
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(viewport=viewport, locale=locale):
                    move_path = f"datacenter-service-request-guide-2026{suffix}.html"
                    asset_path = f"asset-return-verification-guide{suffix}.html"
                    move, asset = root + move_path, root + asset_path
                    for url, filename in ((move, move_path), (asset, asset_path)):
                        page.route(url, lambda route, *, path=ROOT / filename:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(move + "#review-handoff").status, 200)
                    for url, fragment, destination, target in (
                        (move, "review-handoff", asset, "split-custody"),
                        (asset, "split-custody", move, "review-handoff"),
                    ):
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        section = page.locator(f"section#{fragment}")
                        a = section.locator(f'a[href="{GUIDE_ROOT}{destination.removeprefix(root)}#{target}"]')
                        expect(a).to_have_count(1)
                        expect(a).to_have_attribute("hreflang", locale)
                        card = a.locator("xpath=ancestor::article")
                        # Datacenter links to the report page; custody has two report anchors.
                        original_selector = ('a[href*="field-service-completion-pack"]'
                                             if fragment == "review-handoff"
                                             else 'a[href*="field-service-completion-pack"][href$="#report"]')
                        original = card.locator(original_selector)
                        expect(original).to_have_count(1)
                        original.press("Tab")
                        expect(a).to_be_focused()
                        expect(a).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(destination + "#" + target)
                        expect(page.locator(f"section#{target}")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_stock_availability_and_return_hold_round_trip_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                showcase_suffix = "-pt" if locale == "pt-BR" else suffix
                showcase = f"app-network-batch99-oct08{showcase_suffix}.html"
                guide = f"asset-return-verification-guide{suffix}.html"
                for name in (showcase, guide):
                    page.route(root + name, lambda route, *, path=ROOT / name:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                stock = "#stock-availability-card"
                example = "#verify-return"
                self.assertEqual(page.goto(root + showcase + stock).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                card = page.locator(stock)
                forward = card.locator('a[href$="#verify-return"]')
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(root + guide + example)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                section = page.locator(example)
                expect(section).to_be_focused()
                expect(section.locator("h2")).to_be_in_viewport()
                back = section.locator("[data-guide-section-return]")
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(root + showcase + stock)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(card).to_be_focused()
                expect(card.locator("h3")).to_be_in_viewport()

    def test_delivery_delay_calculator_keeps_focus_when_switching_languages(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        asset = "assets/field-calculators.js"
        page.route(root + asset, lambda route: route.fulfill(
            path=ROOT / asset, content_type="text/javascript"))
        filenames = {
            locale: "app-network-batch67-sept27" + ("" if locale == "en" else f"-{locale[:2]}") + ".html"
            for locale in LOCALES
        }
        for filename in filenames.values():
            page.route(root + filename + "*", lambda route, *, name=filename: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        locales = list(filenames)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for current, target in zip(locales, locales[1:] + locales[:1]):
                with self.subTest(width=width, current=current, target=target):
                    source = root + filenames[current]
                    dest = root + filenames[target]
                    calc = page.locator("#calculator")
                    self.assertEqual(page.goto(source).status, 200)
                    expect(calc).not_to_be_focused()
                    self.assertEqual(page.goto(source + "?preview=fixture#calculator").status, 200)
                    expect(calc).to_be_focused()
                    switch = page.locator(f'nav.languages a[hreflang="{target}"]')
                    expect(switch).to_have_attribute("href", GUIDE_ROOT + filenames[target] + "#calculator")
                    switch.press("Enter")
                    expect(page).to_have_url(dest + "#calculator")
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(calc).to_be_focused()
                    expect(calc).to_be_in_viewport()
                    output = calc.locator("output")
                    expect(output).to_have_attribute("data-state", "negative")
                    expect(output.locator("strong")).to_contain_text("125")
                    expect(output.locator("span")).to_contain_text("5")
                    page.keyboard.press("Tab")
                    first = calc.locator("#v0")
                    expect(first).to_be_focused()
                    expect(first).to_have_value("120")

    def test_agent_marketplace_conversion_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-agent-marketplace-2026{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    actions = page.locator(".disc a.cta")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab and reverse Tab, never open the questionnaire.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_ai_sdr_multi_agent_conversion_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-ai-sdr-multi-agent-2026{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    actions = page.locator(".disc a.cta")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab and reverse Tab, never open the questionnaire.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_content_intelligence_geo_agent_conversion_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-content-intelligence-geo-agent-2026{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    actions = page.locator(".disc a.cta")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab and reverse Tab, never open the questionnaire.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_geo_agent_manual_cards_remain_readable_and_skip_unverified_links(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang, status, notes_text, rollup_text in (
            ("en", "Concept only — app availability not verified", "Historical concept notes (EN)", "Historical batch rollup (EN)"),
            ("pt-BR", "Apenas conceito — disponibilidade do app não verificada", "Notas históricas do conceito (EN)", "Resumo histórico do lote (EN)"),
            ("es", "Solo concepto — disponibilidad de la aplicación sin verificar", "Notas históricas del concepto (EN)", "Resumen histórico del lote (EN)"),
            ("fr", "Concept uniquement — disponibilité de l’application non vérifiée", "Notes historiques du concept (EN)", "Récapitulatif historique du lot (EN)"),
            ("de", "Nur Konzept – App-Verfügbarkeit nicht bestätigt", "Historische Konzeptnotizen (EN)", "Historische Chargenübersicht (EN)"),
        ):
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-content-intelligence-geo-agent-2026{suffix}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(".card")).to_have_count(6)
                    expect(page.locator(".card a")).to_have_count(0)
                    expect(page.locator(".app-availability")).to_have_count(6)
                    for label in page.locator(".app-availability").all():
                        expect(label).to_have_text(status)
                        expect(label).to_be_visible()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
                    discovery = page.locator(".disc a.cta.green")
                    browse = page.locator(".disc a.cta.alt")
                    notes = page.get_by_role("link", name=notes_text, exact=True)
                    rollup = page.get_by_role("link", name=rollup_text, exact=True)
                    # Cards contain no interactive controls; native Tab advances to the genuine CTA.
                    page.locator(".langbar a").last.press("Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Tab")  # Institutional homepage link.
                    page.keyboard.press("Tab")
                    expect(notes).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(rollup).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(notes).to_be_focused()

    def test_geotopics_conversion_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-geotopics-2026{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(".card")).to_have_count(6)
                    expect(page.locator(".card a")).to_have_count(0)
                    expect(page.locator(".card span.app-availability")).to_have_count(6)
                    actions = page.locator(".disc a.cta")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab and reverse Tab, never open the questionnaire.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_vertical_trust_conversion_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-vertical-trust-2026{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(".card")).to_have_count(6)
                    expect(page.locator(".card a")).to_have_count(0)
                    expect(page.locator(".card span.app-availability")).to_have_count(6)
                    actions = page.locator(".disc a.cta")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab and reverse Tab, never open the questionnaire.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_batch98_discovery_panel_keeps_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-batch98-oct06{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(".grid .card")).to_have_count(8)
                    expect(page.locator(".grid .card a")).to_have_count(16)
                    actions = page.locator(".disc a")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab and reverse Tab, without opening Discovery or an app.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_batch98_footer_returns_to_the_local_planning_directory(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in ("more_guides", "practice_ui", "sectors", "practice_cases",
                             "guide-ui", "field_calculators")}
        for lang, label in (
            ("en", "More planning guides"),
            ("pt-BR", "Mais guias de planejamento"),
            ("es", "Más guías de planificación"),
            ("fr", "Autres guides de planification"),
            ("de", "Weitere Planungsleitfäden"),
        ):
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-batch98-oct06{suffix}.html"
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=metadata, site={"data": data})
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    links = page.locator('p[style="margin-top:24px"] a')
                    expect(links).to_have_count(2)
                    expect(links.first).to_have_attribute("href", ORIGIN)
                    back = links.last
                    expect(back).to_have_text(label)
                    expect(back).to_have_attribute("href", root + directory + "#more-guides")
                    expect(back).to_have_attribute("hreflang", lang)
                    page.locator(".disc a.cta").last.press("Tab")
                    expect(links.first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + directory + "#more-guides")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#more-guides")).to_be_focused()
                    expect(page.locator("#more-guides-title")).to_be_in_viewport()
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    expect(group).to_have_count(1)
                    group.locator("summary").press("Enter")
                    chosen = group.locator(entry)
                    expect(chosen).to_be_visible()
                    chosen.press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_logistics_collection_conversion_links_keep_the_visitor_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-batch99-oct08{suffix}.html"
            directory = f"directory-{code}.html"
            home = "" if code == "en" else f"home-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for url, file in ((root + guide, guide), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    actions = page.locator(".disc a.cta")
                    expect(actions).to_have_count(2)
                    discovery = actions.first
                    browse = actions.last
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + home)
                    expect(browse).to_have_attribute("hreflang", lang)
                    # Native Tab follows the first CTA without opening the questionnaire.
                    discovery.press("Tab")
                    expect(browse).to_be_focused()
                    expect(browse).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_stock_availability_card_opens_local_purchase_lot_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=equipment-cases-2", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for lang, (suffix, _) in LOCALES.items():
            collection_suffix = "-pt" if lang == "pt-BR" else suffix
            showcase = f"app-network-batch99-oct08{collection_suffix}.html"
            equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            for name in (showcase, equipment):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + showcase + "#stock-availability-card").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    card = page.locator("#stock-availability-card")
                    expect(card).to_be_focused()
                    expect(card.locator("h3")).to_be_in_viewport()
                    links = card.get_by_role("link")
                    expect(links).to_have_count(5)
                    expect(links.nth(0)).to_have_attribute("href", "https://ziontechgroup.com/stockout-predictor/")
                    expect(links.nth(1)).to_have_attribute("href", "https://github.com/Zion-support/stockout-predictor")
                    expect(links.nth(2)).to_have_attribute(
                        "href", GUIDE_ROOT + f"asset-return-verification-guide{suffix}.html#verify-return")
                    expect(links.nth(3)).to_have_attribute("data-usable-stock-calculator", "")
                    expect(links.nth(3)).to_have_attribute(
                        "href", GUIDE_ROOT + f"app-network-batch73-oct03{collection_suffix}.html#calculator")
                    purchase = links.nth(4)
                    expect(purchase).to_have_attribute("data-stock-purchase-lot", "")
                    expect(purchase).to_have_attribute("href", GUIDE_ROOT + equipment + "#equipment-purchase-lot")
                    expect(purchase).to_have_attribute("hreflang", lang)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(purchase).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#equipment-purchase-lot")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#equipment-purchase-lot")
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()
                    try:
                        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    except AssertionError:
                        # Report the same failing layout without changing it or retrying.
                        try:
                            import json
                            geometry = page.evaluate(r"""() => {
                                const root = document.documentElement;
                                const limit = root.clientWidth;
                                const x = window.scrollX;
                                const rect = r => ({
                                    left: r.left + x, right: r.right + x, width: r.width,
                                    top: r.top, bottom: r.bottom
                                });
                                const describe = e => {
                                    const s = getComputedStyle(e);
                                    return {
                                        tag: e.tagName, id: e.id, className: e.getAttribute("class") || "",
                                        rect: rect(e.getBoundingClientRect()),
                                        scrollWidth: e.scrollWidth, clientWidth: e.clientWidth,
                                        fontSize: s.fontSize, overflowWrap: s.overflowWrap,
                                        wordBreak: s.wordBreak, whiteSpace: s.whiteSpace
                                    };
                                };
                                const elements = Array.from(document.querySelectorAll("body *"))
                                    .map(describe)
                                    .filter(e => e.rect.width > 0 &&
                                        (e.rect.right > limit + 0.5 ||
                                         (e.clientWidth > 0 && e.scrollWidth > e.clientWidth)))
                                    .sort((a, b) => b.rect.right - a.rect.right);
                                const textOverflow = [];
                                const h1Words = [];
                                const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                                for (let n; n = walker.nextNode();) {
                                    const e = n.parentElement;
                                    if (!e || e.closest("script,style,noscript") || !e.getClientRects().length) continue;
                                    const inH1 = !!e.closest("h1");
                                    for (const m of n.nodeValue.matchAll(/\S+/g)) {
                                        const range = document.createRange();
                                        range.setStart(n, m.index);
                                        range.setEnd(n, m.index + m[0].length);
                                        for (const r of Array.from(range.getClientRects()).map(rect)) {
                                            const item = {
                                                tag: e.tagName, id: e.id, length: m[0].length,
                                                rect: r
                                            };
                                            if (inH1) h1Words.push({...item, word: m[0].slice(0, 80)});
                                            if (r.width > 0 && r.right > limit + 0.5)
                                                textOverflow.push(inH1 ? {...item, word: m[0].slice(0, 80)} : item);
                                        }
                                    }
                                }
                                textOverflow.sort((a, b) => b.rect.right - a.rect.right);
                                const h1 = document.querySelector("h1");
                                return {
                                    innerWidth: window.innerWidth, clientWidth: limit,
                                    scrollWidth: root.scrollWidth, scrollX: x,
                                    visualWidth: window.visualViewport?.width ?? null,
                                    bodyScrollWidth: document.body.scrollWidth,
                                    focusedId: document.activeElement?.id ?? null,
                                    h1: h1 ? describe(h1) : null,
                                    h1Words: h1Words.slice(0, 20),
                                    elementOverflowCount: elements.length,
                                    elements: elements.slice(0, 20),
                                    textOverflowCount: textOverflow.length,
                                    textOverflow: textOverflow.slice(0, 20)
                                };
                            }""")
                            print("Stock purchase-lot overflow: " + json.dumps(geometry, ensure_ascii=False), flush=True)
                        except Exception as diagnostic_error:
                            print("Stock purchase-lot diagnostics unavailable: " + type(diagnostic_error).__name__,
                                  flush=True)
                        raise

    def test_stock_availability_card_opens_the_local_calculator_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        asset = "assets/field-calculators.js"
        page.route(root + asset, lambda route: route.fulfill(path=ROOT / asset, content_type="text/javascript"))
        filenames = {}
        for lang, (suffix, _) in LOCALES.items():
            collection_suffix = "-pt" if lang == "pt-BR" else suffix
            names = (f"asset-return-verification-guide{suffix}.html",
                     f"app-network-batch99-oct08{collection_suffix}.html",
                     f"app-network-batch73-oct03{collection_suffix}.html",
                     f"equipment-lifecycle-decision-guide-2026{suffix}.html",
                     f"storage-maintenance-briefing-2026{suffix}.html")
            filenames[lang] = names
            for name in names:
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (guide, showcase, calculator, equipment, spare) in filenames.items():
                with self.subTest(lang=lang, width=width):
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide + "#verify-return").status, 200)
                    back = page.locator("#verify-return [data-guide-section-return]")
                    expect(back).to_have_attribute("hreflang", lang)
                    back.press("Enter")
                    expect(page).to_have_url(root + showcase + "#stock-availability-card")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    card = page.locator("#stock-availability-card")
                    expect(card).to_be_focused()
                    links = card.get_by_role("link")
                    expect(links).to_have_count(5)
                    expect(links.nth(4)).to_have_attribute("data-stock-purchase-lot", "")
                    expect(links.nth(4)).to_have_attribute("href", GUIDE_ROOT + equipment + "#equipment-purchase-lot")
                    expect(links.nth(4)).to_have_attribute("hreflang", lang)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    action = card.locator("[data-usable-stock-calculator]")
                    expect(action).to_have_attribute("hreflang", lang)
                    expect(action).to_have_attribute("href", GUIDE_ROOT + calculator + "#calculator")
                    expect(action).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + calculator + "#calculator")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    target = page.locator("#calculator")
                    expect(target).to_be_focused()
                    expect(target.locator(".sample h2")).to_be_in_viewport()
                    output = target.locator('[data-calculator="stock"] output')
                    expect(output).to_have_attribute("data-state", "negative")
                    expect(output.locator("strong")).to_contain_text("19")
                    expect(output.locator("span")).to_have_text(output.get_attribute("data-negative").replace("{d}", "2"))
                    for selector in ("#v0", "#v1", "#v2", "#v3", '[data-calculator="stock"] button',
                                     'a[href$="#spare-readiness"]', '[data-stock-request-example]'):
                        page.keyboard.press("Tab")
                        expect(page.locator(selector)).to_be_focused()
                    request = page.locator("[data-stock-request-example]")
                    expect(request).to_have_attribute("hreflang", lang)
                    expect(request).to_have_attribute("href", GUIDE_ROOT + equipment + "#equipment-purchase-lot")
                    expect(request).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#equipment-purchase-lot")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    case = page.locator("#equipment-purchase-lot")
                    expect(case).to_be_focused()
                    expect(case.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(case.locator(".purchase-lot-supplier-reply")).to_be_visible()
                    lot_links = case.get_by_role("link")
                    expect(lot_links).to_have_count(5)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(lot_links.nth(index)).to_be_focused()
                    spare_link = case.locator("[data-purchase-lot-spare-readiness]")
                    expect(spare_link).to_be_focused()
                    expect(spare_link).to_be_in_viewport()
                    expect(spare_link).to_have_attribute("href", spare + "#spare-readiness")
                    expect(spare_link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + spare + "#spare-readiness")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    readiness = page.locator("#spare-readiness")
                    expect(readiness).to_be_focused()
                    expect(readiness.get_by_role("heading", level=2)).to_be_in_viewport()
                    readiness_links = readiness.get_by_role("link")
                    expect(readiness_links).to_have_count(4)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(readiness_links.nth(index)).to_be_focused()
                    back_to_lot = readiness.locator(f'a[href="{GUIDE_ROOT}{equipment}#equipment-purchase-lot"]')
                    expect(back_to_lot).to_be_focused()
                    expect(back_to_lot).to_be_in_viewport()
                    expect(back_to_lot).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#equipment-purchase-lot")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(case).to_be_focused()
                    expect(case.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_returned_rental_kit_links_back_to_local_rental_decision_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                guide = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                kit = f"asset-return-verification-guide{suffix}.html"
                source = ORIGIN + GUIDE_ROOT + guide
                destination = ORIGIN + GUIDE_ROOT + kit
                for url, filename in ((source, guide), (destination, kit)):
                    page.route(url, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                example = "#equipment-availability-example"
                self.assertEqual(page.goto(source + example).status, 200)
                forward = page.locator(f'{example} a[href="{kit}#rental-kit"]')
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(destination + "#rental-kit")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                kit_section = page.locator("#rental-kit")
                expect(kit_section).to_be_focused()
                expect(kit_section.locator("tbody tr")).to_have_count(4)
                first_action = kit_section.locator('a[href$="#return-intake"]')
                expect(first_action).to_have_count(1)
                kit_section.press("Tab")
                expect(first_action).to_be_focused()
                calculator = kit_section.locator('a[href$="#returns"]')
                expect(calculator).to_have_count(1)
                back = kit_section.locator(f'a[href="{GUIDE_ROOT}{guide}{example}"]')
                expect(back).to_have_count(1)
                expect(back).to_have_attribute("hreflang", locale)
                calculator.press("Tab")
                expect(back).to_be_focused()
                expect(back).to_be_in_viewport()
                back.press("Enter")
                expect(page).to_have_url(source + example)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#equipment-availability-title")).to_be_in_viewport()

    def test_return_count_distinguishes_duplicate_serial_and_opens_local_evidence(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        language = {
            "en": ("same serial number appears twice", "nine distinct serial numbers", "tenth item pending"),
            "pt-BR": ("mesmo número de série aparece duas vezes", "nove números de série distintos", "décimo item pendente"),
            "es": ("mismo número de serie aparece dos veces", "nueve números de serie distintos", "pendiente el décimo"),
            "fr": ("même numéro de série apparaît deux fois", "neuf numéros de série distincts", "dixième article en attente"),
            "de": ("Dieselbe Seriennummer erscheint zweimal", "neun verschiedene Seriennummern", "zehnten Artikel offen"),
        }
        for name in ("assets/field-calculators.js", "assets/field-calculators.css", "assets/operations-cases.css"):
            page.route(root + name, lambda route, *, name=name: route.fulfill(
                path=ROOT / name, content_type="text/javascript" if name.endswith(".js") else "text/css"))
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 768})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    collection_suffix = "-pt" if lang == "pt-BR" else suffix
                    calculator = f"app-network-batch73-oct03{collection_suffix}.html"
                    guide = f"asset-return-verification-guide{suffix}.html"
                    if width == 390:
                        for name in (calculator, guide):
                            page.route(root + name, lambda route, *, name=name: route.fulfill(
                                path=ROOT / name, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + guide + "#rental-kit").status, 200)
                    kit = page.locator("#rental-kit")
                    expect(kit).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(kit.locator('a[href$="#return-intake"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    entry = kit.locator(f'a[href="{GUIDE_ROOT}{calculator}#returns"]')
                    expect(entry).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + calculator + "#returns")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    returns = page.locator("#returns")
                    expect(returns).to_be_focused()
                    example = returns.locator("#return-serial-example")
                    for text in language[lang]:
                        expect(example).to_contain_text(text)
                    output = returns.locator("output")
                    expect(returns.locator("input")).to_have_count(3)
                    for field, value in (("#r0", "10"), ("#r1", "8"), ("#r2", "2")):
                        expect(returns.locator(field)).to_have_value(value)
                    expect(output).to_have_attribute("data-state", "zero")
                    expect(output.locator("strong")).to_have_text(output.get_attribute("data-metric").replace("{n}", "10"))
                    returns.locator("#r2").fill("1")
                    expect(output).to_have_attribute("data-state", "negative")
                    expect(output.locator("strong")).to_have_text(output.get_attribute("data-metric").replace("{n}", "9"))
                    expect(output.locator("span")).to_have_text(output.get_attribute("data-negative").replace("{d}", "1"))
                    returns.get_by_role("button").press("Enter")
                    expect(returns.locator("#r0")).to_be_focused()
                    expect(returns.locator("#r2")).to_have_value("2")
                    expect(output).to_have_attribute("data-state", "zero")
                    page.keyboard.press("Shift+Tab")
                    link = example.get_by_role("link")
                    expect(link).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(returns.locator('a[href$="#rental-kit"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_attribute("href", GUIDE_ROOT + guide + "#verify-return")
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#verify-return")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    expect(page.locator("#verify-return")).to_be_focused()
                    expect(page.locator("#verify-return h2")).to_be_in_viewport()

    def test_simulator_returns_focus_the_local_home_shortcuts_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for asset in ("network-home.css", "network-guides.css", "visit-window.js",
                      "operations-cases.css", "field-calculators.css", "field-calculators.js"):
            mime = "text/javascript" if asset.endswith(".js") else "text/css"
            page.route(root + "assets/" + asset, lambda route, *, path=ROOT / "assets" / asset, mime=mime:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            home = "" if code == "en" else f"home-{code}.html"
            home_url = root + home
            target = "#field-calculators"
            filenames = [f"app-network-batch{batch}{suffix}.html"
                         for batch in ("67-sept27", "55-sept27", "73-oct03", "59-sept27")]
            page.route(home_url, lambda route, *, path=ROOT / (home or "index.html"):
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for filename in filenames:
                page.route(root + filename, lambda route, *, path=ROOT / filename:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                for selected, filename in enumerate(filenames):
                    with self.subTest(locale=locale, width=width, filename=filename):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + filename).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        back = page.locator(f'nav.related a[href="{GUIDE_ROOT + home + target}"]')
                        expect(back).to_have_count(1)
                        previous = back.locator("xpath=preceding-sibling::a[1]")
                        expect(previous).to_have_count(1)
                        previous.focus()
                        page.keyboard.press("Tab")
                        expect(back).to_be_focused()
                        expect(back).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(home_url + target)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        panel = page.locator(target)
                        expect(panel).to_be_focused()
                        expect(panel.get_by_role("heading")).to_be_in_viewport()
                        choices = panel.get_by_role("link")
                        self.assertEqual(choices.evaluate_all(
                            "(links) => links.map((link) => link.getAttribute('href'))"),
                            [GUIDE_ROOT + item + "#calculator" for item in filenames])
                        for index in range(selected + 1):
                            page.keyboard.press("Tab")
                            expect(choices.nth(index)).to_be_focused()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + filename + "#calculator")
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator("#calculator")).to_be_focused()

    def test_second_technician_handoff_and_local_shift_calculator_round_trip_at_390px(self):
        page = self.page
        for asset in ("operations-cases.css", "field-calculators.css", "field-calculators.js"):
            asset_path = f"assets/{asset}"
            asset_type = "text/javascript" if asset.endswith(".js") else "text/css"
            page.route(ORIGIN + GUIDE_ROOT + asset_path, lambda route, *,
                       path=ROOT / asset_path, mime=asset_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))

        for locale, (suffix, _) in LOCALES.items():
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    source = f"field-visit-handoff-2026{suffix}.html"
                    calculator_suffix = "-pt" if locale == "pt-BR" else suffix
                    target = f"app-network-batch55-sept27{calculator_suffix}.html"
                    source_url = ORIGIN + GUIDE_ROOT + source
                    target_url = ORIGIN + GUIDE_ROOT + target
                    for url, name in ((source_url, source), (target_url, target)):
                        page.route(url, lambda route, *, path=ROOT / name:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(source_url + "#assisted-installation").status, 200)
                    expect(page.locator("#assisted-installation")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator('section[aria-labelledby="assisted-installation"]')
                    expect(section.locator('a[href$="#quote-cost-evidence-example"]')).to_have_count(1)
                    link = section.locator(f'a[href="{target}#calculator"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", locale)
                    link.scroll_into_view_if_needed()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(section.locator('a[href$="#quote-cost-evidence-example"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target_url + "#calculator")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    calculator = page.locator("#calculator")
                    expect(calculator).to_be_focused()
                    expect(calculator.locator(".sample h2")).to_be_in_viewport()
                    expect(calculator.locator("[data-calculator=team]")).to_be_visible()
                    expect(calculator.locator("input")).to_have_count(3)
                    unavailable = calculator.locator("#v2")
                    expect(unavailable).to_have_value("2")
                    expect(calculator.locator("output strong")).to_contain_text("2")
                    page.keyboard.press("Tab")
                    expect(calculator.locator(".sample a")).to_be_focused()
                    for field in ("#v0", "#v1", "#v2"):
                        page.keyboard.press("Tab")
                        expect(calculator.locator(field)).to_be_focused()
                    unavailable.fill("1")
                    expect(calculator.locator("output strong")).to_contain_text("3")
                    back = page.locator(f'main a[href="{GUIDE_ROOT + source}#assisted-installation"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(calculator.locator('button[type="button"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source_url + "#assisted-installation")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#assisted-installation")).to_be_focused()
                    expect(page.locator("#assisted-installation")).to_be_in_viewport()

    def test_completion_workflow_focuses_the_local_visit_handoff_checklist(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            report = f"field-service-completion-pack-2026{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            for filename in (report, handoff):
                page.route(root + filename, lambda route, *, path=ROOT / filename:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + report).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    resources = page.locator('section[aria-labelledby="explore"]')
                    previous = resources.locator(
                        f'a[href="field-documentation-readiness{suffix}.html#pedido-titulo"]')
                    expect(previous).to_have_count(1)
                    previous.press("Tab")
                    link = resources.locator(f'a[href="{handoff}#checklist-title"]')
                    expect(link).to_be_focused()
                    expect(link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#checklist-title")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    heading = page.locator("#checklist-title")
                    expect(heading).to_be_focused()
                    expect(heading).to_be_in_viewport()
                    expect(page.locator("input[data-gate]")).to_have_count(12)
                    expect(page.locator("input[data-gate]:checked")).to_have_count(0)
                    page.keyboard.press("Tab")
                    example = page.locator(
                        f'section[aria-labelledby="checklist-title"] '
                        f'a[href="{report}#scanner-incident-handoff"]')
                    expect(example).to_be_focused()
                    expect(example).to_have_attribute("hreflang", locale)

    def test_field_handoff_opens_local_scanner_evidence_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                source = f"field-visit-handoff-2026{suffix}.html"
                target = f"field-service-completion-pack-2026{suffix}.html"
                start = ORIGIN + GUIDE_ROOT + source
                destination = ORIGIN + GUIDE_ROOT + target
                evidence = f"app-network-batch57-sept27{suffix}.html"
                incident = ORIGIN + GUIDE_ROOT + evidence
                for url, filename in ((start, source), (destination, target), (incident, evidence)):
                    page.route(url, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(start + "#checklist-title").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("input[data-gate]")).to_have_count(12)
                section = "scanner-incident-handoff"
                link = page.locator(f'section[aria-labelledby="checklist-title"] a[href="{target}#{section}"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                link.scroll_into_view_if_needed()
                expect(link).to_be_in_viewport()
                link.press("Enter")
                expect(page).to_have_url(destination + "#" + section)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                example = page.locator("#" + section)
                expect(example).to_be_focused()
                expect(example.get_by_role("heading", level=2)).to_be_in_viewport()
                for count in ("20", "17", "3"):
                    self.assertIn(count, example.inner_text())
                expect(example.locator("li")).to_have_count(2)
                expect(page.locator("#report")).to_have_count(1)
                expect(page.locator("#representative-test")).to_have_count(1)
                for width, height in ((390, 640), (1366, 768)):
                    with self.subTest(width=width):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(destination + "#" + section).status, 200)
                        expect(example).to_be_focused()
                        expect(example.get_by_role("link")).to_have_count(2)
                        expect(example.locator("[data-scanner-field-resources-return]")).to_have_attribute(
                            "href", GUIDE_ROOT + f"app/network-field-service-showcase{suffix}.html#field-resources")
                        page.keyboard.press("Tab")
                        next_step = example.locator("[data-scanner-incident-evidence]")
                        expect(next_step).to_be_focused()
                        expect(next_step).to_be_in_viewport()
                        expect(next_step).to_have_attribute("href", evidence + "#incident-evidence")
                        expect(next_step).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(incident + "#incident-evidence")
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator("#incident-evidence")).to_be_focused()
                        guide = page.locator("#incident-evidence")
                        guide_links = guide.get_by_role("link")
                        expect(guide_links).to_have_count(13)
                        back = guide_links.nth(7)
                        expect(back).to_have_attribute("href", GUIDE_ROOT + target + "#" + section)
                        expect(back).to_have_attribute("hreflang", locale)
                        for index in range(8):
                            page.keyboard.press("Tab")
                            expect(guide_links.nth(index)).to_be_focused()
                        expect(back).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(destination + "#" + section)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(example).to_be_focused()
                        expect(example.get_by_role("heading", level=2)).to_be_in_viewport()
                        page.keyboard.press("Tab")
                        expect(next_step).to_be_focused()
                page.set_viewport_size({"width": 390, "height": 640})

    def test_fictional_pos_dual_barcode_quantity_example_keeps_evidence_separate(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            report = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + report, lambda route, *, path=ROOT / report:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    url = root + report
                    self.assertEqual(page.goto(url + "#scanner-incident-handoff").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    scanner = page.locator("#scanner-incident-handoff")
                    expect(scanner).to_be_focused()
                    old_links = scanner.get_by_role("link")
                    expect(old_links).to_have_count(2)
                    for index in range(2):
                        page.keyboard.press("Tab")
                        expect(old_links.nth(index)).to_be_focused()
                    forward = page.locator("[data-pos-dual-barcode-forward]")
                    expect(forward).to_have_count(1)
                    expect(forward).to_have_attribute("href", "#pos-dual-barcode-test")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#pos-dual-barcode-test")
                    example = page.locator("#pos-dual-barcode-test")
                    expect(example).to_be_focused()
                    expect(example).to_have_css("outline-style", "solid")
                    expect(example.get_by_role("heading", level=2)).to_be_visible()
                    rows = example.locator("li[data-expected-quantity-delta]")
                    expect(rows).to_have_count(4)
                    for index, delta in enumerate((1, 1, 1, 2)):
                        expect(rows.nth(index)).to_have_attribute("data-expected-quantity-delta", str(delta))
                        expect(rows.nth(index).locator("strong")).to_have_text(f"+{delta}")
                    expect(example.locator("[data-pos-test-evidence]")).to_be_visible()
                    expect(example.locator("[data-pos-test-boundary]")).to_be_visible()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("href",
                        "https://ref.gs1.org/guidelines/2d-in-retail/1.2.0/")
                    expect(links.nth(0)).to_have_attribute("hreflang", "en")
                    expect(links.nth(1)).to_have_attribute("href", "#scanner-incident-handoff")
                    expect(links.nth(1)).to_have_attribute("hreflang", locale)
                    expect(links.nth(2)).to_have_attribute("href", "#report")
                    expect(links.nth(2)).to_have_attribute("hreflang", locale)
                    # Tab past the source without opening the external website.
                    page.keyboard.press("Tab")
                    expect(links.nth(0)).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(links.nth(1)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#scanner-incident-handoff")
                    expect(scanner).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(old_links.first).to_be_focused()
                    # Reopen the example and navigate to the local report.
                    forward.press("Enter")
                    expect(example).to_be_focused()
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#report")
                    expect(page.locator("#report")).to_be_focused()

    def test_field_resources_and_scanner_handoff_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            showcase = f"app/network-field-service-showcase{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for filename in (showcase, report):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + showcase + "#field-resources").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    resources = page.locator("#field-resources")
                    expect(resources).to_be_focused()
                    links = resources.get_by_role("link")
                    expect(links).to_have_count(8)
                    for index in range(6):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    forward = links.nth(5)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + report + "#scanner-incident-handoff")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#scanner-incident-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    scanner = page.locator("#scanner-incident-handoff")
                    expect(scanner).to_be_focused()
                    actions = scanner.get_by_role("link")
                    expect(actions).to_have_count(2)
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()
                    expect(actions.first).to_have_attribute("href",
                        f"app-network-batch57-sept27{suffix}.html#incident-evidence")
                    expect(actions.first).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    back = actions.last
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("data-scanner-field-resources-return", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + showcase + "#field-resources")
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + showcase + "#field-resources")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(resources).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(links.first).to_be_focused()

    def test_equipment_quote_lot_example_reaches_the_local_warranty_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                filename = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                url = ORIGIN + GUIDE_ROOT + filename
                target = f"{ORIGIN}/{locale[:2]}/warranty-lens/"
                page.route(url, lambda route, *, path=ROOT / filename:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                # Warranty Lens is owned by the institutional site. Do not make
                # a live request in CI; verify the real destination after Pages.
                page.route(target, lambda route, *, lang=locale: route.fulfill(
                    body=f'<!doctype html><html lang="{lang}"><main><h1 id="task-example">Example</h1></main></html>',
                    content_type="text/html"))
                self.assertEqual(page.goto(url + "#equipment-purchase-lot").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                case = page.locator("#equipment-purchase-lot")
                expect(case.get_by_role("heading", level=2)).to_be_visible()
                for qty in ("6", "4", "2"):
                    self.assertIn(qty, case.inner_text())
                expect(page.locator("#equipment-availability-example")).to_have_count(1)
                expect(page.locator("#equipment-destination-example")).to_have_count(1)
                expect(case.get_by_role("link")).to_have_count(5)
                expect(case.locator("[data-purchase-lot-spare-readiness]")).to_have_count(1)
                expect(case.locator("a.purchase-lot-field-request")).to_have_count(1)
                queue = case.locator("a.purchase-lot-shared-queue")
                expect(queue).to_have_count(1)
                expect(queue).to_have_attribute("href", f"/zion-app-network/cases-{locale[:2]}.html#agents")
                expect(queue).to_have_attribute("hreflang", locale)
                link = case.locator(f'a[href="/{locale[:2]}/warranty-lens/#task-example"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                link.scroll_into_view_if_needed()
                expect(link).to_be_in_viewport()
                link.press("Enter")
                expect(page).to_have_url(target + "#task-example")

    def test_customer_success_missing_visit_report_opens_local_request_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=field-photo-example", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for lang, (suffix, _) in LOCALES.items():
            success_suffix = "-pt" if lang == "pt-BR" else suffix
            source = f"app-network-customer-success-suite-2026{success_suffix}.html"
            destination = f"field-documentation-readiness{suffix}.html"
            for name in (source, destination):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + source + "#customer-documentation-pending-title").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    heading = page.locator("#customer-documentation-pending-title")
                    expect(heading).to_be_focused()
                    expect(heading).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    card = page.locator('section[aria-labelledby="customer-documentation-pending-title"]')
                    link = card.get_by_role("link")
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("data-customer-missing-evidence", "")
                    expect(link).to_have_attribute("href", GUIDE_ROOT + destination + "#pedido-titulo")
                    expect(link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + destination + "#pedido-titulo")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#pedido-titulo")).to_be_focused()
                    expect(page.locator("#pedido-titulo")).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_customer_acceptance_returns_to_the_local_success_section_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                success_suffix = "-pt" if locale == "pt-BR" else suffix
                origin = root + f"app-network-customer-success-suite-2026{success_suffix}.html"
                checklist = root + f"app-network-operations-evidence-checklist-2026{suffix}.html"
                source = "#customer-case-acceptance-title"
                example = "#acceptance-pending-example"
                self.assertEqual(page.goto(origin + source).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                forward = page.locator("[data-customer-acceptance-guide]")
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(checklist + example)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(example)).to_be_focused()
                expect(page.locator(example)).to_be_in_viewport()
                back = page.locator("[data-customer-acceptance-return]")
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(origin + source)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(source)).to_be_focused()
                expect(page.locator(source)).to_be_in_viewport()

    def test_support_handoff_opens_the_local_late_purchase_order_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(locale=locale, width=width):
                    support_suffix = "-pt" if locale == "pt-BR" else suffix
                    source = root + f"app-network-ai-customer-support-2026{support_suffix}.html"
                    filename = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                    target = root + filename + "#late-po-window-example"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(source + "#support-handoff-worked-example").status, 200)
                    expect(page.locator("#support-handoff-worked-example")).to_be_focused()
                    for alternate in page.locator(".support-example-language a").all():
                        page.keyboard.press("Tab")
                        expect(alternate).to_be_focused()
                    for name in (".support-purchase-lot-example", ".support-field-receipt-example"):
                        page.keyboard.press("Tab")
                        expect(page.locator(name)).to_be_focused()
                    page.keyboard.press("Tab")
                    link = page.locator(".support-late-po-window-example")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    expect(link).to_have_attribute("hreflang", locale)
                    expect(link).to_have_attribute("href", filename + "#late-po-window-example")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#late-po-window-example")).to_be_focused()

                    page.keyboard.press("Tab")
                    expect(page.locator("[data-late-po-window]")).to_be_focused()
                    expect(page.locator("[data-late-po-window]")).to_have_attribute(
                        "href", f"field-visit-handoff-2026{suffix}.html#sample-handoff")
                    page.keyboard.press("Tab")
                    expect(page.locator("[data-po-site-mismatch-return]")).to_be_focused()
                    expect(page.locator("[data-po-site-mismatch-return]")).to_have_attribute(
                        "href", GUIDE_ROOT + f"datacenter-service-request-guide-2026{suffix}.html#po-site-mismatch-example")
                    page.keyboard.press("Tab")
                    back = page.locator("[data-late-po-support-return]")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_have_attribute("href",
                        f"app-network-ai-customer-support-2026{support_suffix}.html#support-handoff-worked-example")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source + "#support-handoff-worked-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#support-handoff-worked-example")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator(".support-example-language a").first).to_be_focused()

    def test_support_purchase_lot_round_trip_by_keyboard_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                support_suffix = "-pt" if locale == "pt-BR" else suffix
                support = ORIGIN + GUIDE_ROOT + f"app-network-ai-customer-support-2026{support_suffix}.html"
                filename = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                equipment = ORIGIN + GUIDE_ROOT + filename
                page.route(equipment, lambda route, *, path=ROOT / filename:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                handoff = "#support-handoff-worked-example"
                example = "#equipment-purchase-lot"
                self.assertEqual(page.goto(support + handoff).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                forward = page.locator(".support-purchase-lot-example")
                expect(forward).to_have_count(1)
                expect(forward).to_have_attribute("hreflang", locale)
                expect(forward).to_be_visible()
                forward.press("Enter")
                expect(page).to_have_url(equipment + example)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(example)).to_be_focused()
                back = page.locator(example + " .purchase-lot-support-example")
                expect(back).to_have_count(1)
                expect(back).to_have_attribute("hreflang", locale)
                expect(back).to_be_visible()
                back.press("Enter")
                expect(page).to_have_url(support + handoff)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(handoff)).to_be_focused()


    def test_equipment_destination_reaches_split_custody_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            returns = f"asset-return-verification-guide{suffix}.html"
            for filename in (equipment, returns):
                page.route(base + filename, lambda route, *, path=ROOT / filename:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale):
                self.assertEqual(page.goto(base + equipment + "#equipment-destination-example").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                source = page.locator("#equipment-destination-example")
                link = source.locator(f'a[href="{returns}#split-custody"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                expect(link).to_be_visible()
                expect(source.locator(f'a[href="{returns}#verify-return"]')).to_have_count(1)
                link.press("Enter")
                expect(page).to_have_url(base + returns + "#split-custody")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#split-custody")).to_be_focused()
                target = GUIDE_ROOT + equipment + "#equipment-destination-example"
                return_link = page.locator(f'#split-custody a[href="{target}"]')
                expect(return_link).to_have_count(1)
                expect(return_link).to_have_attribute("hreflang", locale)
                expect(return_link).to_be_visible()
                return_link.press("Enter")
                expect(page).to_have_url(base + equipment + "#equipment-destination-example")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#equipment-destination-example")).to_be_focused()

    def test_field_evidence_request_and_equipment_lot_round_trip_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                field = f"field-documentation-readiness{suffix}.html"
                equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                for filename in (field, equipment):
                    page.route(base + filename, lambda route, *, asset=ROOT / filename:
                               route.fulfill(path=asset, content_type="text/html; charset=utf-8"))
                field_fragment = "#pedido-titulo"
                lot_fragment = "#equipment-purchase-lot"
                self.assertEqual(page.goto(base + field + field_fragment).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                forward = page.locator("#pedido a.request-purchase-lot-example")
                expect(forward).to_have_count(1)
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(base + equipment + lot_fragment)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(lot_fragment)).to_be_focused()
                expect(page.locator(lot_fragment + " .purchase-lot-supplier-reply")).to_be_visible()
                back = page.locator(lot_fragment + " a.purchase-lot-field-request")
                expect(back).to_have_count(1)
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(base + field + field_fragment)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(field_fragment)).to_be_focused()

    def test_equipment_guide_language_switch_keeps_each_worked_example_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        asset = "assets/preserve-field-guide-fragments-v2.js"
        version = asset + "?v=equipment-cases-2"
        page.route(base + version, lambda route: route.fulfill(
            path=ROOT / asset, content_type="text/javascript"
        ))
        urls = {
            locale: f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            for locale, (suffix, _) in LOCALES.items()
        }
        for filename in urls.values():
            page.route(base + filename, lambda route, *, path=ROOT / filename:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        sections = ("equipment-availability-example", "equipment-purchase-lot", "equipment-destination-example",
                    "warranty-repair-cost-example")
        locales = list(urls)
        for index, locale in enumerate(locales):
            other = locales[(index + 1) % len(locales)]
            for section in sections:
                with self.subTest(locale=locale, target=other, section=section):
                    fragment = "#" + section
                    self.assertEqual(page.goto(base + urls[locale] + fragment).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    link = page.locator(f'nav[data-field-guide-fragment] a[lang="{other}"]')
                    expect(link).to_have_attribute("href", urls[other] + fragment)
                    link.press("Enter")
                    expect(page).to_have_url(base + urls[other] + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    expect(page.locator(fragment)).to_be_focused()
            with self.subTest(locale=locale, section="unknown"):
                # A same-document hashchange must clear the last case and keep
                # the regular link when the fragment isn't shared by the guides.
                page.goto(base + urls[other] + "#not-a-shared-example")
                fallback = page.locator(f'nav[data-field-guide-fragment] a[lang="{locale}"]')
                expect(fallback).to_have_attribute("href", urls[locale])
                fallback.press("Enter")
                expect(page).to_have_url(base + urls[locale])
                expect(page.locator("html")).to_have_attribute("lang", locale)

        # Without JavaScript the original human-readable language links work.
        context = self.browser.new_context(java_script_enabled=False)
        self.addCleanup(context.close)
        no_script = context.new_page()
        for filename in (urls["pt-BR"], urls["en"]):
            no_script.route(base + filename, lambda route, *, path=ROOT / filename:
                            route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        no_script.route("**/*.js?*", lambda route: route.abort())
        self.assertEqual(no_script.goto(base + urls["pt-BR"] + "#equipment-purchase-lot").status, 200)
        fallback = no_script.locator('nav[data-field-guide-fragment] a[lang="en"]')
        expect(fallback).to_have_attribute("href", urls["en"])
        fallback.press("Enter")
        expect(no_script).to_have_url(base + urls["en"])

    def test_reader_returns_to_the_same_collection_topic_at_both_viewports(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        key = "batch67-sept27"
        names = ("guide-ui", "collection_index", "field_calculators", "reading_notes", "practice_cases",
                 "practice_ui", "sectors", "project_topics", "finder_copy")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        templates = {name: Environment().from_string(
            (ROOT / "_layouts" / f"{name}.html").read_text(encoding="utf-8"))
            for name in ("collection_index", "collection_reader")}
        page.route(root + "assets/collection-index.js", lambda route: route.fulfill(
            path=ROOT / "assets/collection-index.js", content_type="text/javascript"))
        page.route(root + "assets/collection-reader.css", lambda route: route.fulfill(
            path=ROOT / "assets/collection-reader.css", content_type="text/css"))
        for lang in LOCALES:
            code = lang[:2]
            index, reader = f"collections-{code}.html", f"read/{code}/{key}.html"
            url = root + index + "?topic=service"
            for path, kind, route_url in ((index, "collection_index", url),
                                          (reader, "collection_reader", root + reader)):
                meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                rendered = templates[kind].render(page=meta, site={"data": data})
                page.route(route_url, lambda route, *, body=rendered: route.fulfill(
                    body=body, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1280, 800)):
                page.set_viewport_size({"width": width, "height": height})
                for area in ("header", "footer"):
                    with self.subTest(locale=lang, width=width, area=area):
                        # The last return is already at this exact fragment; start a new document.
                        page.goto("about:blank")
                        self.assertEqual(page.goto(url + "#" + key).status, 200)
                        card = page.locator("#" + key)
                        opening = card.locator(f'a.full-guide[href="{GUIDE_ROOT}{reader}"]')
                        expect(page.locator("#topic")).to_have_value("service")
                        opening.press("Enter")
                        expect(page).to_have_url(root + reader)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        back = page.locator(f'{area} nav a[href*="collections-"]')
                        expect(back).to_have_attribute("hreflang", lang)
                        expect(back).to_have_attribute("href", url.removeprefix(ORIGIN) + "#" + key)
                        back.press("Enter")
                        expect(page).to_have_url(url + "#" + key)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("#topic")).to_have_value("service")
                        expect(page.locator("#term")).to_have_value("")
                        expect(page.locator("#collections article:not([hidden])")).to_have_count(7)
                        expect(card).to_be_focused()
                        page.keyboard.press("Tab")
                        expect(card.locator("h2 a")).to_be_focused()
                        expect(card.locator("h2 a")).to_be_in_viewport()

    def test_reader_locale_switch_preserves_direct_and_scrolled_sections_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        asset = "assets/preserve-reader-sections-v1.js"
        ref = asset + "?v=scroll-section-1"
        layout = (ROOT / "_layouts/collection_reader.html").read_text(encoding="utf-8")
        self.assertIn(ref, layout)
        page.route(root + ref,
                   lambda route: route.fulfill(path=ROOT / asset, content_type="text/javascript"))
        urls = {locale: root + f"read/{locale[:2]}/guide-batch91-showcase.html" for locale in LOCALES}
        nav = "".join(f'<a hreflang="{locale}" href="{url.removeprefix(ORIGIN)}">{locale}</a>'
                      for locale, url in urls.items())
        for language, url in urls.items():
            markup = f"""<!doctype html><html lang="{language}"><head>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <script defer src="{root}{ref}"></script></head>
                <body><header><nav data-preserve-reader-sections>{nav}</nav></header>
                <main><div style="min-height: 700px"><h1>Reader heading</h1>
                <a href="#example">Example</a> <a href="#projects">Projects</a></div>
                <section id="example" tabindex="-1" style="min-height: 680px">
                <h2>Example ({language})</h2></section>
                <section id="projects" tabindex="-1" style="min-height: 680px">
                <h2>Projects ({language})</h2><a href="#projects">Project card</a></section>
                </main><footer style="min-height: 690px">Footer</footer></body></html>"""
            page.route(lambda candidate, *, expected=url: candidate.split("?", 1)[0] == expected,
                       lambda route, *, html=markup: route.fulfill(body=html, content_type="text/html"))

        pt, es = urls["pt-BR"], urls["es"]
        selector = page.locator('[data-preserve-reader-sections] a[hreflang="es"]')
        for section in ("example", "projects"):
            for manual in (False, True):
                with self.subTest(section=section, manual=manual):
                    page.goto(pt + ("" if manual else "#" + section))
                    if manual:
                        page.locator("#" + section).scroll_into_view_if_needed()
                        expect(page).to_have_url(pt)
                        # Returning to the top does not forget the reading section.
                        expect(selector).to_have_attribute("href", es.removeprefix(ORIGIN) + "#" + section)
                        page.keyboard.press("Control+Home")
                    expect(selector).to_have_attribute("href", es.removeprefix(ORIGIN) + "#" + section)
                    selector.press("Enter")
                    expect(page).to_have_url(es + "#" + section)
                    expect(page.locator("html")).to_have_attribute("lang", "es")
                    target = page.locator("#" + section)
                    expect(target).to_be_focused()
                    expect(target.get_by_role("heading")).to_be_in_viewport()
        page.goto(pt + "#not-a-section")
        expect(selector).to_have_attribute("href", es.removeprefix(ORIGIN))
        selector.press("Enter")
        expect(page).to_have_url(es)
        page.goto(pt + "?local-demo=1#projects")
        for locale, target in urls.items():
            expect(page.locator(f'[data-preserve-reader-sections] a[hreflang="{locale}"]')).to_have_attribute(
                "href", target.removeprefix(ORIGIN) + "#projects"
            )

    def test_versioned_approval_returns_to_local_quote_extra_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            filename = f"datacenter-service-request-guide-2026{suffix}.html"
            page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 800)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(locale=locale, width=width):
                    request = f"datacenter-service-request-guide-2026{suffix}.html#review-handoff"
                    quote = f"field-quote-readiness-2026{suffix}.html#quote-fixed-and-extra"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + request).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#review-handoff")
                    expect(section).to_be_focused()
                    links = section.locator("a")
                    expect(links).to_have_count(9)
                    expect(links.nth(0)).to_have_attribute("data-guide-section-follow-up", "")
                    expect(links.nth(7)).to_have_attribute("href", GUIDE_ROOT +
                        f"app-network-operations-evidence-checklist-2026{suffix}.html#late-po-window-example")
                    for i in range(9):
                        page.keyboard.press("Tab")
                        expect(links.nth(i)).to_be_focused()
                    back = links.nth(8)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + quote)
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + quote)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#quote-fixed-and-extra")
                    expect(example).to_be_focused()
                    quote_links = example.locator("a")
                    expect(quote_links).to_have_count(3)
                    for i in range(3):
                        page.keyboard.press("Tab")
                        expect(quote_links.nth(i)).to_be_focused()
                    expect(quote_links.nth(2)).to_have_attribute("href", request)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + request)
                    expect(page.locator("#review-handoff")).to_be_focused()

    def test_visit_quote_extra_opens_local_versioned_approval_evidence_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for suffix, _ in LOCALES.values():
            for filename in (f"datacenter-service-request-guide-2026{suffix}.html",
                             f"field-visit-handoff-2026{suffix}.html"):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1280, 800)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(locale=locale, width=width):
                    quote = f"field-quote-readiness-2026{suffix}.html#quote-fixed-and-extra"
                    handoff = f"datacenter-service-request-guide-2026{suffix}.html#review-handoff"
                    home = "" if locale == "en" else f"home-{locale[:2]}.html"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + quote).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    links = page.locator("#quote-fixed-and-extra a")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("href", GUIDE_ROOT + home + "#visit-window")
                    expect(links.nth(1)).to_have_attribute(
                        "href", f"field-service-completion-pack-2026{suffix}.html#report")
                    added = links.nth(2)
                    expect(added).to_have_attribute("data-revised-quote-evidence", "")
                    expect(added).to_have_attribute("href", handoff)
                    expect(added).to_have_attribute("hreflang", locale)
                    links.nth(0).press("Tab")
                    expect(links.nth(1)).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(added).to_be_focused()
                    expect(added).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    destination = page.locator("#review-handoff")
                    expect(destination).to_be_focused()
                    expect(destination.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(destination.locator("tbody tr")).to_have_count(2)
                    expect(destination.locator("tbody tr").nth(0)).to_contain_text("V2")
                    expect(destination.locator("tbody tr").nth(1)).to_contain_text("V3")
                    follow_up = destination.locator("[data-guide-section-follow-up]")
                    scope = f"field-visit-handoff-2026{suffix}.html#scope-change-title"
                    page.keyboard.press("Tab")
                    expect(follow_up).to_be_focused()
                    expect(follow_up).to_be_in_viewport()
                    expect(follow_up).to_have_attribute("href", GUIDE_ROOT + scope)
                    expect(follow_up).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + scope)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#scope-change-title")).to_be_focused()

    def test_po_site_mismatch_opens_late_purchase_order_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            review = f"datacenter-service-request-guide-2026{suffix}.html"
            checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            for filename in (review, checklist):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + review + "#review-handoff").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    handoff = page.locator("#review-handoff")
                    expect(handoff).to_be_focused()
                    expect(handoff.locator("tbody tr")).to_have_count(2)
                    choices = handoff.get_by_role("link")
                    expect(choices).to_have_count(9)
                    visit = f"field-visit-handoff-2026{suffix}.html"
                    completion = f"field-service-completion-pack-2026{suffix}.html"
                    expected_hrefs = (
                        GUIDE_ROOT + visit + "#scope-change-title",
                        root + visit + "#checklist-title",
                        root + completion + "#report",
                        root + completion,
                        GUIDE_ROOT + f"asset-return-verification-guide{suffix}.html#split-custody",
                        root + f"cases-{locale[:2]}.html#dispatch",
                        GUIDE_ROOT + visit + "#rack-access-evidence",
                        GUIDE_ROOT + checklist + "#late-po-window-example",
                    )
                    for index, href in enumerate(expected_hrefs):
                        expect(choices.nth(index)).to_have_attribute("href", href)
                        expect(choices.nth(index)).to_have_attribute("hreflang", locale)
                    expect(choices.nth(8)).to_have_attribute("href", GUIDE_ROOT +
                        f"field-quote-readiness-2026{suffix}.html#quote-fixed-and-extra")
                    expect(choices.nth(8)).to_have_attribute("hreflang", locale)
                    sample = handoff.locator("#po-site-mismatch-example")
                    expect(sample).to_have_attribute("tabindex", "-1")
                    link = sample.get_by_role("link")
                    anchor = "#late-po-window-example"
                    expect(link).to_have_attribute("href", GUIDE_ROOT + checklist + anchor)
                    expect(link).to_have_attribute("hreflang", locale)
                    for index in range(len(expected_hrefs)):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + checklist + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(page.locator("[data-late-po-window]")).to_be_focused()
                    page.keyboard.press("Tab")
                    added = page.locator("[data-po-site-mismatch-return]")
                    expect(added).to_be_focused()
                    expect(added).to_be_in_viewport()
                    expect(added).to_have_attribute("href", GUIDE_ROOT + review + "#po-site-mismatch-example")
                    expect(added).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + review + "#po-site-mismatch-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#po-site-mismatch-example")).to_be_focused()

    def test_visit_quote_extra_time_opens_local_calculator_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                home = "" if locale == "en" else f"home-{locale[:2]}.html"
                quote = ORIGIN + GUIDE_ROOT + f"field-quote-readiness-2026{suffix}.html"
                self.assertEqual(page.goto(quote + "#quote-fixed-and-extra").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                case = page.locator("#quote-fixed-and-extra")
                expect(case.get_by_role("heading", level=3)).to_be_visible()
                for minutes in ("120", "110", "140", "45"):
                    self.assertIn(minutes, case.inner_text())
                link = case.locator(f'a[href="{GUIDE_ROOT}{home}#visit-window"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                link.scroll_into_view_if_needed()
                expect(link).to_be_in_viewport()
                link.press("Enter")
                expect(page).to_have_url(ORIGIN + GUIDE_ROOT + home + "#visit-window")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                planner = page.locator("#visit-window")
                access = planner.locator("#visit-access")
                total = planner.locator("output span")
                change = planner.locator("output strong")
                expect(access).to_have_value("15")
                expect(total).to_contain_text("110")
                access.fill("45")
                expect(total).to_contain_text("140")
                expect(change).to_contain_text("20")
                expect(planner.locator("output")).to_have_attribute("data-state", "over")
                planner.locator(".visit-controls button").press("Enter")
                expect(access).to_have_value("15")
                expect(total).to_contain_text("110")

    def test_pilot_readiness_and_scorecard_example_round_trip_preserves_keyboard_focus(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            pilot = f"app-to-pilot-paths-2026{suffix}.html"
            scorecard = f"app-selection-evidence-scorecard-2026{suffix}.html"
            for filename in (pilot, scorecard):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + pilot + "#pilot-readiness-gap").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    gap = page.locator("#pilot-readiness-gap")
                    expect(gap).to_be_focused()
                    actions = gap.get_by_role("link")
                    expect(actions).to_have_count(2)
                    expect(actions.first).to_have_attribute("href", "#pilot-privacy-title")
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()
                    page.keyboard.press("Tab")
                    forward = actions.nth(1)
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("href", scorecard + "#scorecard-pilot-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + scorecard + "#scorecard-pilot-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#scorecard-pilot-example")
                    expect(example).to_be_focused()
                    expect(example).to_be_in_viewport()
                    expect(example).to_have_css("outline-style", "solid")
                    expect(example).to_have_css("outline-width", "3px")
                    expect(example).to_have_css("outline-offset", "3px")
                    expect(example).to_have_css("outline-color", "rgb(254, 240, 138)")
                    links = example.get_by_role("link")
                    expect(links).to_have_count(2)
                    back = links.first
                    expect(back).to_have_attribute("href", root + pilot + "#pilot-readiness-gap")
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(links.nth(1)).to_have_attribute("href", root + pilot + "#pilot-privacy-title")
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + pilot + "#pilot-readiness-gap")
                    expect(gap).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()

    def test_pilot_privacy_guidance_opens_local_data_and_access_criterion_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                scorecard = f"app-selection-evidence-scorecard-2026{suffix}.html"
                score_url = root + scorecard
                privacy_url = root + f"app-to-pilot-paths-2026{suffix}.html#pilot-privacy-title"
                page.route(score_url, lambda route, *, source=ROOT / scorecard:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(score_url).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                forward = page.locator('#scorecard-pilot-example a[href$="#pilot-privacy-title"]')
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(privacy_url)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#pilot-privacy-title")).to_be_focused()
                back = page.locator('[aria-labelledby="pilot-privacy-title"] [data-pilot-data-criterion]')
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(score_url + "#criterion-2")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                criterion = page.locator("select#criterion-2")
                expect(criterion).to_be_focused()
                expect(criterion).to_be_in_viewport()
                expect(criterion).to_be_enabled()

    def test_pilot_and_ticket_review_round_trip_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                support_suffix = "-pt" if locale == "pt-BR" else suffix
                pilot = f"app-to-pilot-paths-2026{suffix}.html#pilot-acceptance-example"
                support = f"app-network-ai-customer-support-2026{support_suffix}.html#steps"
                start = ORIGIN + GUIDE_ROOT + pilot
                target = ORIGIN + GUIDE_ROOT + support
                self.assertEqual(page.goto(start).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                forward = page.locator(f'#pilot-acceptance-example a[href="{support}"]')
                expect(forward).to_have_count(1)
                expect(forward).to_have_attribute("hreflang", locale)
                forward.scroll_into_view_if_needed()
                expect(forward).to_be_in_viewport()
                forward.press("Enter")
                expect(page).to_have_url(target)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#steps")).to_be_focused()
                expect(page.locator("#steps article")).to_have_count(3)
                back = page.locator(f'main section a[href="{pilot}"]')
                expect(back).to_have_count(1)
                expect(back).to_have_attribute("hreflang", locale)
                back.scroll_into_view_if_needed()
                expect(back).to_be_in_viewport()
                back.press("Enter")
                expect(page).to_have_url(start)
                expect(page.locator("#pilot-acceptance-example")).to_be_focused()

    def test_finder_search_shortcut_retains_filters_and_keyboard_focus(self):
        script = ROOT / "assets/project-finder.js"
        layout = (ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8")
        asset = "/zion-app-network/assets/project-finder.js?v=finder-standalone-navigation"
        self.assertIn('assets/project-finder.js?v=finder-standalone-navigation', layout)
        self.assertIn('id="search" hidden role="search" aria-label="{{ copy.title | escape }}" tabindex="-1"', layout)
        css = (ROOT / "assets/project-finder.css").read_text(encoding="utf-8")
        self.assertIn("#search:focus-visible", css)
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        page.route(ORIGIN + asset, lambda route: route.fulfill(path=script, content_type="text/javascript"))
        for lang in LOCALES:
            code = lang[:2]
            links = "".join(f'<a hreflang="{other}" href="{base}projects-{other[:2]}.html">{other}</a>'
                            for other in LOCALES)
            source = f"""<!doctype html><html lang="{lang}"><head>
                <meta name="viewport" content="width=device-width, initial-scale=1">
                <script defer src="{asset}"></script>
                </head><body><nav class="languages">{links}</nav>
                <div id="main" tabindex="-1" style="height: 750px">Intro</div>
                <div id="search" hidden role="search" aria-label="Find apps" tabindex="-1"><input type="search" id="find" aria-label="Find">
                <input type="checkbox" id="local"><input type="checkbox" id="samples">
                <input type="checkbox" id="labs"><input type="checkbox" id="briefs">
                <button type="button">Clear</button><output data-label="Projects" data-none="None"></output></div>
                <div id="projects" style="margin-top: 900px"><article id="p-example" tabindex="-1"><h2><a hreflang="{lang}" href="/app/">Lab</a></h2>
                <a class="scenario" href="/lab/">Scenario</a><a class="previous"></a><a class="next"></a></article>
                <article id="p-no-lab"><h2><a hreflang="{lang}" href="/other/">Other</a></h2>
                <a class="previous"></a><a class="next"></a></article></div>
                <div style="height: 900px"></div><a class="back" href="#main">Back</a></body></html>"""
            page.route(base + f"projects-{code}.html?labs=1",
                       lambda route, *, source=source: route.fulfill(body=source, content_type="text/html; charset=utf-8"))
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            page.goto("about:blank")
            page.goto(base + "projects-pt.html?labs=1")
            expect(page.locator("#search")).not_to_be_focused()
            expect(page.locator("#find")).not_to_be_focused()
            page.goto(base + "projects-pt.html?labs=1#search")
            expect(page.locator("#search")).to_be_focused()
            expect(page.locator("#find")).to_be_in_viewport()
            page.keyboard.press("Tab")
            expect(page.locator("#find")).to_be_focused()
            page.locator("#find").fill("unique search text")
            for lang in ("en", "es", "fr", "de", "pt-BR"):
                with self.subTest(locale=lang, width=width):
                    dest = base + f"projects-{lang[:2]}.html?labs=1#search"
                    link = page.locator(f'.languages a[hreflang="{lang}"]')
                    expect(link).to_have_attribute("href", dest)
                    link.press("Enter")
                    expect(page).to_have_url(dest)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#search")).to_be_focused()
                    expect(page.locator("#find")).to_be_in_viewport()
                    expect(page.locator("#find")).to_have_value("")
                    expect(page.locator("#labs")).to_be_checked()
                    expect(page.locator("output")).to_contain_text("1 / 2")
                    expect(page.locator("#p-example")).to_be_visible()
                    expect(page.locator("#p-no-lab")).to_be_hidden()
                    page.keyboard.press("Tab")
                    expect(page.locator("#find")).to_be_focused()
                    page.locator("#find").fill("Lab")
                    page.goto(dest.replace("#search", "#p-example"))
                    expect(page.locator("#p-example")).to_be_focused()
                    expect(page.locator(".back")).to_be_visible()
                    page.locator(".back").press("Enter")
                    expect(page).to_have_url(dest)
                    expect(page.locator("#search")).to_be_focused()
                    expect(page.locator("#find")).to_have_value("Lab")
                    expect(page.locator("#labs")).to_be_checked()
                    for href in page.locator(".languages a").all():
                        self.assertTrue(href.get_attribute("href").endswith("?labs=1#search"))
                    page.keyboard.press("Tab")
                    expect(page.locator("#find")).to_be_focused()

    def test_catalog_and_finder_open_the_same_language_original_model_cost_calculator(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                 "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        expected = {
            "en": ("", "AI Model Cost Calculator"),
            "pt-BR": ("?lang=pt-br", "Calculadora de custos de modelos de IA"),
            "es": ("?lang=es", "Calculadora de costes de modelos de IA"),
            "fr": ("?lang=fr", "Calculateur de coûts des modèles d’IA"),
            "de": ("?lang=de", "Kostenrechner für KI-Modelle"),
        }
        for lang, (query, label) in expected.items():
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            calc = "/ai-model-cost-calculator/" + query
            for filename, layout in ((f"directory-{code}.html", directory_layout),
                                     (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = layout.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # A local stub represents the separately verified live calculator path and return.
            page.route(ORIGIN + calc, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a id="catalog-return" href="{directory}">Catalog</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(directory + "#resource-paths-title").status, 200)
                    cards = page.locator('section[aria-labelledby="resource-paths-title"] article.card')
                    expect(cards).to_have_count(4)
                    new_link = cards.first.locator("a.model-cost-calculator")
                    expect(new_link).to_have_attribute("href", calc)
                    expect(new_link).to_have_attribute("hreflang", lang)
                    expect(new_link).to_have_text(label)
                    old_path = "/roi-calculator/" + ("" if code == "en" else f"{code}/")
                    expect(cards.first.locator("a").first).to_have_attribute("href", old_path)
                    cards.first.locator("a").first.press("Tab")
                    expect(new_link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + calc)
                    page.locator("#catalog-return").press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

                    self.assertEqual(page.goto(finder + "#p-ai-model-cost-calculator").status, 200)
                    result = page.locator("#p-ai-model-cost-calculator")
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    link = result.locator("h2 a")
                    expect(link).to_be_focused()
                    expect(link).to_have_attribute("href", calc)
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_text(label)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + calc)

    def test_catalog_and_finder_open_the_same_language_original_readiness_assessment(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                 "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        expected = {
            "en": ("", "AI Readiness Assessment"),
            "pt-BR": ("index-pt-br.html", "Avaliação de prontidão para IA"),
            "es": ("index-es.html", "Evaluación de preparación para la IA"),
            "fr": ("index-fr.html", "Évaluation de la maturité en IA"),
            "de": ("index-de.html", "KI-Reifegradbewertung"),
        }
        for lang, (leaf, label) in expected.items():
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            assessment = "/ai-readiness-assessment/" + leaf
            for filename, layout in ((f"directory-{code}.html", directory_layout),
                                     (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = layout.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # A local stub represents the separately verified live assessment and return.
            page.route(ORIGIN + assessment, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a class="directory-return" href="{directory}">Catalog</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(directory + "#resource-paths-title").status, 200)
                    cards = page.locator('section[aria-labelledby="resource-paths-title"] article.card')
                    expect(cards).to_have_count(4)
                    expect(cards.first.locator("a.model-cost-calculator")).to_have_count(1)
                    new_link = cards.nth(2).locator("a.readiness-assessment")
                    expect(new_link).to_have_count(1)
                    existing = cards.nth(2).locator("a").first
                    prefix = "" if code == "en" else f"/{code}"
                    expect(existing).to_have_attribute("href", prefix + "/apps/app-verification-guide.html")
                    existing.press("Tab")
                    expect(new_link).to_be_focused()
                    expect(new_link).to_have_attribute("href", assessment)
                    expect(new_link).to_have_attribute("hreflang", lang)
                    expect(new_link).to_have_text(label)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + assessment)
                    page.locator("a.directory-return").press("Enter")
                    expect(page).to_have_url(directory)

                    self.assertEqual(page.goto(finder + "#p-ai-readiness-assessment").status, 200)
                    result = page.locator("#p-ai-readiness-assessment")
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    link = result.locator("h2 a")
                    expect(link).to_be_focused()
                    expect(link).to_have_attribute("href", assessment)
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_text(label)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + assessment)
                    page.locator("a.directory-return").press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_seo_optimizer_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        marketing = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Marketing and languages")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            seo_path = "/seo-content-optimizer/" + ("" if code == "en" else code + "/")
            seo_url = ORIGIN + seo_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(seo_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=marketing["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{seo_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    for entry in marketing["links"]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_have_text(marketing["links"][-1]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(seo_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-seo-content-optimizer"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("href", seo_path)
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(seo_url)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_asset_tracker_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        field_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Field services and suppliers")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            asset_path = "/it-asset-lifecycle-tracker/" + ("" if code == "en" else code + "/")
            asset_url = ORIGIN + asset_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(asset_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=field_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{asset_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # Later guides can be appended without moving this established ninth link.
                    for entry in field_group["links"][:9]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(field_group["links"][8]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(asset_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-it-asset-lifecycle-tracker"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("href", asset_path)
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(asset_url)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_proposal_review_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        service_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Service and sales")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            proposal_path = "/proposal-builder-ai/" + ("" if code == "en" else code + "/")
            proposal_url = ORIGIN + proposal_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(proposal_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=service_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{proposal_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # Keep the eighth Tab stop even as later guides are appended.
                    for entry in service_group["links"][:8]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(service_group["links"][7]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(proposal_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-proposal-builder-ai"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("href", proposal_path)
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(proposal_url)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_cloud_budget_review_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        cost_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Pilots, costs and reporting")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            budget_path = "/cloud-budget-guard/" + ("" if code == "en" else code + "/")
            budget_url = ORIGIN + budget_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(budget_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=cost_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{budget_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # Leave the Cloud Budget example at its established eighth Tab stop.
                    for entry in cost_group["links"][:8]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(cost_group["links"][7]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(budget_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-cloud-budget-guard"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("href", budget_path)
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(budget_url)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_dispatch_planning_guide_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        field_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Field services and suppliers")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/smart-dispatch-optimizer/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=field_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{guide_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # Preserve the established Dispatch Tab stop under later appends.
                    for entry in field_group["links"][:10]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(field_group["links"][9]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-smart-dispatch-optimizer"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    secondary = result.locator("a.standalone-guide")
                    if code == "en":
                        expect(finder_link).to_have_attribute("href", guide_path)
                        expect(secondary).to_have_count(0)
                    else:
                        expect(finder_link).to_have_attribute("href", root.removeprefix(ORIGIN) + f"field/{code}/smart-dispatch-optimizer.html")
                        expect(secondary).to_have_count(1)
                        expect(secondary).to_have_attribute("href", guide_path)
                        expect(secondary).to_have_attribute("hreflang", lang)
                        result.locator(".context a").first.press("Tab")
                        expect(secondary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide_url)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_triage_example_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        service_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Service and sales")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/ticket-triage-ai/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#triage-example"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="triage-example" tabindex="-1">Example</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=service_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # Keep the established ninth Triage Tab stop under appends.
                    for entry in service_group["links"][:9]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(service_group["links"][8]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#triage-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-ticket-triage-ai"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    secondary = result.locator("a.standalone-guide")
                    if code == "en":
                        expect(finder_link).to_have_attribute("href", guide_path)
                        expect(secondary).to_have_count(0)
                    else:
                        expect(finder_link).to_have_attribute("href", root.removeprefix(ORIGIN) + f"field/{code}/ticket-triage-ai.html")
                        expect(secondary).to_have_count(1)
                        expect(secondary).to_have_attribute("href", example_path)
                        expect(secondary).to_have_attribute("hreflang", lang)
                        result.locator(".context a").first.press("Tab")
                        expect(secondary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide_url if code == "en" else example_url)
                    expect(page.locator("#triage-example")).to_be_visible()
                    if code != "en":
                        expect(page.locator("#triage-example")).to_be_focused()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_rma_example_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        field_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Field services and suppliers")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/zion-ai-rma-tracker/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#rma-example"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="rma-example" tabindex="-1">Example</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=field_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # Preserve the established RMA Tab stop under later appends.
                    for entry in field_group["links"][:11]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(field_group["links"][10]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#rma-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-zion-ai-rma-tracker"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    secondary = result.locator("a.standalone-guide")
                    primary_path = f"/{code}/zion-ai-rma-tracker/"
                    expect(finder_link).to_have_attribute("href", primary_path)
                    sample = result.locator("a.sample")
                    expect(sample).to_have_attribute("href", primary_path + "#task-example")
                    expect(secondary).to_have_count(1)
                    expect(secondary).to_have_attribute("href", example_path)
                    expect(secondary).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(sample).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(secondary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#rma-example")).to_be_focused()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_spare_parts_finder_keeps_the_local_example_and_adds_the_original_guide(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        finder_layout = Environment().from_string(
            (ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
            ("network-guides.css", "", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))

        slug = "zion-ai-spare-parts-matcher"
        for lang in LOCALES:
            code = lang[:2]
            filename = f"projects-{code}.html"
            finder = root + filename + "#p-" + slug
            metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
            html = finder_layout.render(page=metadata, site={"data": data})
            page.route(root + filename, lambda route, *, html=html: route.fulfill(
                body=html, content_type="text/html; charset=utf-8"))
            primary_path = f"/{code}/{slug}/"
            original_path = f"/{slug}/" + ("" if code == "en" else f"index-{lang.lower()}.html")
            # These destinations are maintained separately. Fixtures keep the QA off the live site.
            for path, fragment in ((primary_path, "task-example"), (original_path, "guide")):
                page.route(ORIGIN + path, lambda route, *, lang=lang, fragment=fragment: route.fulfill(
                    body=f'<html lang="{lang}"><main id="{fragment}" tabindex="-1">Verification</main></html>',
                    content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(finder).status, 200)
                    result = page.locator("#p-" + slug)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    title, sample, guide = (result.locator(selector) for selector in
                                            ("h2 a", "a.sample", "a.standalone-guide"))
                    expect(title).to_have_attribute("href", primary_path)
                    expect(title).to_have_attribute("hreflang", lang)
                    expect(sample).to_have_attribute("href", primary_path + "#task-example")
                    expect(guide).to_have_count(1)
                    expect(guide).to_have_attribute("href", original_path + "#guide")
                    expect(guide).to_have_attribute("hreflang", lang)
                    expect(guide).to_have_text(data["project_map"][slug]["standalone"][code]["name"])
                    for link in (title, sample, guide):
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                    expect(guide).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + original_path + "#guide")
                    expect(page.locator("#guide")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.goto(finder)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(title).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(sample).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + primary_path + "#task-example")
                    expect(page.locator("#task-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_site_survey_checklist_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        field_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Field services and suppliers")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/zion-ai-site-survey-planner/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#visit-checklist"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="visit-checklist" tabindex="-1">Replacement-part checklist</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=field_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # The Survey guide remains the twelfth keyboard destination.
                    for entry in field_group["links"][:12]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_have_text(field_group["links"][11]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#visit-checklist")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-zion-ai-site-survey-planner"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    secondary = result.locator("a.standalone-guide")
                    primary_path = f"/{code}/zion-ai-site-survey-planner/"
                    expect(finder_link).to_have_attribute("href", primary_path)
                    sample = result.locator("a.sample")
                    expect(sample).to_have_attribute("href", primary_path + "#task-example")
                    expect(secondary).to_have_count(1)
                    expect(secondary).to_have_attribute("href", example_path)
                    expect(secondary).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(sample).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(secondary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#visit-checklist")).to_be_focused()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_vendor_qualification_example_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        field_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Field services and suppliers")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/vendor-onboarding-copilot/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#onboarding-example"
            example_url = ORIGIN + example_path
            vendor_indexes = [index for index, entry in enumerate(field_group["links"])
                              if entry["href"][code] == example_path]
            self.assertEqual(len(vendor_indexes), 1, f"Expected one vendor example entry for {lang}")
            vendor_index = vendor_indexes[0]
            vendor_entry = field_group["links"][vendor_index]
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="onboarding-example" tabindex="-1">Fictional supplier qualification example</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=field_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    for entry in field_group["links"][:vendor_index + 1]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_have_text(vendor_entry["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#onboarding-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-vendor-onboarding-copilot"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", "en")
                    expect(finder_link).to_have_attribute("href", "/vendor-onboarding-copilot/")
                    secondary = result.locator("a.standalone-guide")
                    expect(secondary).to_have_count(1)
                    expect(secondary).to_have_attribute("href", example_path)
                    expect(secondary).to_have_attribute("hreflang", lang)
                    collections = result.locator('.context a:not(.standalone-guide)')
                    expect(collections).to_have_count(2)
                    for collection in collections.all():
                        page.keyboard.press("Tab")
                        expect(collection).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(secondary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#onboarding-example")).to_be_focused()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_sla_workload_calculator_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        service_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Service and sales")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/sla-risk-forecaster/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#workload-calculator"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="workload-calculator" tabindex="-1">Illustrative workload calculator</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=service_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    for entry in service_group["links"]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_have_text(service_group["links"][-1]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#workload-calculator")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-sla-risk-forecaster"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    primary_path = guide_path if code == "en" else GUIDE_ROOT + f"field/{code}/sla-risk-forecaster.html"
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    expect(finder_link).to_have_attribute("href", primary_path)
                    secondary = result.locator("a.standalone-guide")
                    expect(secondary).to_have_count(1)
                    expect(secondary).to_have_attribute("href", example_path)
                    expect(secondary).to_have_attribute("hreflang", lang)
                    collections = result.locator('.context a:not(.standalone-guide)')
                    expect(collections).to_have_count(2)
                    for collection in collections.all():
                        page.keyboard.press("Tab")
                        expect(collection).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(secondary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#workload-calculator")).to_be_focused()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_contract_obligation_review_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        governance_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Governance and assurance")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/contract-obligation-tracker/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#obligation-example"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="obligation-example" tabindex="-1">Fictional obligations</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=governance_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    for entry in governance_group["links"]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_have_text(governance_group["links"][-1]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#obligation-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-contract-obligation-tracker"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    expect(finder_link).to_have_attribute("href", guide_path)
                    expect(result.locator("a.standalone-guide")).to_have_count(0)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide_url)
                    expect(page.locator("#obligation-example")).to_be_visible()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_llm_cost_comparison_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        cost_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "Pilots, costs and reporting")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/llm-cost-optimizer/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#cost-comparison"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="cost-comparison" tabindex="-1">Illustrative model cost comparison</h2><a href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=cost_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    # The model-cost example stays at the ninth Tab stop.
                    for entry in cost_group["links"][:9]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_have_text(cost_group["links"][8]["label"][code])
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#cost-comparison")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-llm-cost-optimizer"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    expect(finder_link).to_have_attribute("href", guide_path)
                    expect(result.locator("a.standalone-guide")).to_have_count(0)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide_url)
                    expect(page.locator("#cost-comparison")).to_be_visible()
                    page.locator(f'a[href="{directory}"]').press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_catalog_and_finder_open_the_same_language_deployment_guardian_checklist_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        rollout_group = next(group for group in data["more_guides"]["groups"]
                         if group["title"]["en"] == "AI and technology")
        for lang in LOCALES:
            code = lang[:2]
            directory = root + f"directory-{code}.html"
            finder = root + f"projects-{code}.html"
            guide_path = "/deployment-guardian-ai/" + ("" if code == "en" else "-".join(("index", lang.lower())) + ".html")
            guide_url = ORIGIN + guide_path
            example_path = guide_path + "#rollout-example"
            example_url = ORIGIN + example_path
            for filename, template in ((f"directory-{code}.html", directory_layout),
                                       (f"projects-{code}.html", finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # The original app lives in its own repository. Exercise only its known return route;
            # the context's default route aborts any real external request.
            page.route(guide_url, lambda route, *, lang=lang, directory=directory: route.fulfill(
                body=f'<html lang="{lang}"><main><h2 id="rollout-example" tabindex="-1">Fictional staged-rollout evidence checklist</h2><a id="directory-return" href="{directory}">Directory</a></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page.locator("#more-guides")).to_be_focused()
                    groups = page.locator("#more-guides > details:not(.section-languages)")
                    category = groups.filter(has_text=rollout_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{example_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    expect(summary).to_be_focused()
                    expect(category).to_have_attribute("open", "")
                    for entry in rollout_group["links"]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                        if entry["href"][code] == example_path:
                            expect(link).to_have_text(entry["label"][code])
                            break
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#rollout-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.locator("#directory-return").press("Enter")
                    expect(page).to_have_url(directory)

                    anchor = "#p-deployment-guardian-ai"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    finder_link = result.locator("h2 a")
                    expect(finder_link).to_be_focused()
                    expect(finder_link).to_have_attribute("hreflang", lang)
                    expect(finder_link).to_have_attribute("href", guide_path)
                    secondary = result.locator("a.standalone-guide")
                    expect(secondary).to_have_count(1)
                    expect(secondary).to_have_attribute("href", example_path)
                    expect(secondary).to_have_attribute("hreflang", lang)
                    expect(secondary).to_have_text(
                        data["project_map"]["deployment-guardian-ai"]["standalone"][code]["name"]
                    )
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide_url)
                    expect(page.locator("#rollout-example")).to_be_visible()
                    page.locator("#directory-return").press("Enter")
                    expect(page).to_have_url(directory)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(finder_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(result.locator(f'.context a[href^="{GUIDE_ROOT}collections-{code}.html#"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(secondary).to_be_focused()
                    expect(secondary).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example_url)
                    expect(page.locator("#rollout-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.keyboard.press("Tab")
                    expect(page.locator("#directory-return")).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(directory)

    def test_simulator_return_keeps_finder_in_the_local_simulators_at_mobile_and_desktop(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        slug = "ai-capacity-planner"
        names = ("guide-ui", "scenarios", "finder_copy", "field_calculators", "project_map",
                 "collection_index", "project_topics", "project_search_labels", "project_briefs",
                 "guide-catalog-navigation")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        scenario_layout = env.from_string((ROOT / "_layouts/scenario.html").read_text(encoding="utf-8"))
        for selector, asset, kind in (
            ("project-finder.js?v=finder-standalone-navigation", "project-finder.js", "text/javascript"),
            ("project-finder.css?v=search-focus-1", "project-finder.css", "text/css"),
            ("scenario.js", "scenario.js", "text/javascript"),
            ("scenario.css", "scenario.css", "text/css"),
        ):
            page.route(root + "assets/" + selector,
                       lambda route, *, asset=asset, kind=kind: route.fulfill(
                           path=ROOT / "assets" / asset, content_type=kind))

        for lang in LOCALES:
            code = lang[:2]
            finder = f"projects-{code}.html"
            lab = f"lab/{code}/{slug}.html"
            for filename, layout in ((finder, finder_layout), (lab, scenario_layout)):
                meta = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                html = layout.render(page=meta, site={"data": data})
                query = "?labs=1" if filename == finder else ""
                page.route(root + filename + query, lambda route, *, html=html: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            finder_url = root + finder + "?labs=1"
            result = page.locator(f"#p-{slug}")
            launch = result.locator(f'h2 a[href="{GUIDE_ROOT}{lab}"]')
            label = data["scenarios"]["ui"][code]["finder_return"]
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    page.goto(finder_url + "#search")
                    expect(page.locator("#search")).to_be_focused()
                    expect(page.locator("#labs")).to_be_checked()
                    expect(page.locator("#projects article:visible")).to_have_count(24)
                    for region in ("header", "footer"):
                        launch.press("Enter")
                        expect(page).to_have_url(root + lab)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("form .metrics strong").first).to_have_text("98")
                        expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + lab)
                        back = page.locator(region).get_by_role("link", name=label, exact=True)
                        expect(back).to_have_count(1)
                        expect(back).to_have_attribute("href", GUIDE_ROOT + finder + f"?labs=1#p-{slug}")
                        back.press("Enter")
                        expect(page).to_have_url(finder_url + f"#p-{slug}")
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("#labs")).to_be_checked()
                        expect(page.locator("#find")).to_have_value("")
                        expect(page.locator("#projects article:visible")).to_have_count(24)
                        expect(result).to_be_focused()
                        expect(result.locator("h2")).to_be_in_viewport()
                        page.keyboard.press("Tab")
                        expect(launch).to_be_focused()

    def test_finder_homepage_example_opens_and_focuses_summary_across_languages(self):
        import json
        from liquid import Environment

        page = self.page
        base = ORIGIN + GUIDE_ROOT
        asset = "assets/project-finder.js?v=finder-standalone-navigation"
        page.route(base + asset, lambda route: route.fulfill(path=ROOT / "assets/project-finder.js",
                       content_type="text/javascript"))
        page.route(base + "assets/project-finder.css?v=search-focus-1",
                   lambda route: route.fulfill(path=ROOT / "assets/project-finder.css", content_type="text/css"))
        data = {key: json.loads((ROOT / "_data" / f"{key}.json").read_text(encoding="utf-8"))
                for key in ("guide-ui", "finder_copy", "field_calculators", "guide-catalog-navigation")}
        # Keep the production Finder template and translations; a single project
        # suffices because this test covers the worked examples, not the index.
        data["project_map"] = {
            "cloud-cost-estimator": {"names": {lang[:2]: "Cloud estimator" for lang in LOCALES},
                                     "next": "cloud-cost-estimator", "groups": [], "root": True},
        }
        layout = Environment().from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for lang in LOCALES:
            code = lang[:2]
            rendered = layout.render(site={"data": data}, page={"lang": lang, "locale": code})
            page.route(base + f"projects-{code}.html",
                       lambda route, *, rendered=rendered: route.fulfill(body=rendered,
                           content_type="text/html; charset=utf-8"))
        # Match the link served by the institutional homepage, without fetching
        # or modifying that separate website in this offline contract.
        page.route(ORIGIN + "/", lambda route: route.fulfill(
            body=f'<a href="{base}projects-en.html#case-3">Review the bill in three steps</a>',
            content_type="text/html; charset=utf-8"))
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            page.goto(ORIGIN + "/")
            page.get_by_role("link", name="Review the bill in three steps").press("Enter")
            for lang, following in zip(("en", "pt-BR", "es", "fr", "de"), ("pt-BR", "es", "fr", "de", "en")):
                with self.subTest(locale=lang, width=width):
                    code = lang[:2]
                    dest = f"{base}projects-{code}.html"
                    expect(page).to_have_url(dest + "#case-3")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", dest)
                    summary = page.locator("summary#case-3")
                    case = page.locator("details").filter(has=summary)
                    expect(case).to_have_js_property("open", True)
                    expect(summary).to_have_text(data["finder_copy"][code]["cards"][2][0])
                    expect(summary).to_be_focused()
                    expect(summary).to_be_in_viewport()
                    expect(page.locator("#find")).not_to_be_focused()
                    page.keyboard.press("Tab")
                    first_step = case.locator("ol a").first
                    expect(first_step).to_be_focused()
                    expect(first_step).to_have_text(data["finder_copy"][code]["cards"][2][2])
                    switch = page.locator(f'.languages a[hreflang="{following}"]')
                    expect(switch).to_have_attribute("href", f"{base}projects-{following[:2]}.html#case-3")
                    switch.press("Enter")
            expect(page.locator("summary#case-3")).to_be_focused()

    def test_scope_change_entry_and_written_template_keep_position_when_switching_language(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=handoff-worked-examples",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for suffix, _ in LOCALES.values():
            filename = f"field-visit-handoff-2026{suffix}.html"
            page.route(root + filename, lambda route, *, source=ROOT / filename:
                       route.fulfill(path=source, content_type="text/html; charset=utf-8"))
        langs = list(LOCALES)
        for fragment in ("#scope-change-example", "#scope-change-title", "#scope-change-message"):
            heading = "#scope-change-title" if fragment == "#scope-change-example" else fragment
            for current, next_lang in zip(langs, langs[1:] + langs[:1]):
                with self.subTest(fragment=fragment, current=current, next_lang=next_lang):
                    suffix, next_suffix = LOCALES[current][0], LOCALES[next_lang][0]
                    context = f"field-visit-handoff-2026{suffix}.html"
                    destination = f"field-visit-handoff-2026{next_suffix}.html"
                    # Start each case as a document navigation, not a hash-only
                    # navigation left over from the previous language switch.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + context + fragment).status, 200)
                    expect(page.locator(fragment)).to_be_focused()
                    lang_link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{next_lang}"]')
                    expect(lang_link).to_have_attribute("href", root + destination + fragment)
                    lang_link.press("Enter")
                    expect(page).to_have_url(root + destination + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", next_lang)
                    expect(page.locator(fragment)).to_be_focused()
                    expect(page.locator(heading)).to_be_in_viewport()

    def test_rack_access_evidence_returns_from_before_work_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            handoff = f"field-visit-handoff-2026{suffix}.html"
            checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            for filename in (handoff, checklist):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    start = root + handoff + "#rack-access-evidence"
                    self.assertEqual(page.goto(start).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#rack-access-evidence")
                    expect(section).to_be_focused()
                    links = section.get_by_role("link")
                    expect(links).to_have_count(2)
                    forward = links.first
                    expect(forward).to_have_attribute("href", checklist + "#before-work")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + checklist + "#before-work")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#before-work")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator(":focus")).to_have_attribute("href", handoff + "#checklist-title")
                    page.keyboard.press("Tab")
                    directory = "pt" if locale == "pt-BR" else locale
                    expect(page.locator(":focus")).to_have_attribute(
                        "href", GUIDE_ROOT + f"directory-{directory}.html#service-planning-title")
                    page.keyboard.press("Tab")
                    back = page.locator("[data-before-work-rack-return]")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("href", handoff + "#rack-access-evidence")
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(start)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.locator("#rack-access-evidence-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()

    def test_rack_access_remains_selected_across_languages_and_reaches_the_local_checklist(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=handoff-worked-examples",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for suffix, _ in LOCALES.values():
            source = f"field-visit-handoff-2026{suffix}.html"
            page.route(root + source, lambda route, *, path=ROOT / source:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        langs = list(LOCALES)
        anchor = "#rack-access-evidence"
        for current, next_lang in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(current=current, next_lang=next_lang):
                suffix, next_suffix = LOCALES[current][0], LOCALES[next_lang][0]
                page.goto("about:blank")
                page.goto(root + f"field-visit-handoff-2026{suffix}.html" + anchor)
                expect(page.locator(anchor)).to_be_focused()
                expect(page.locator("#rack-access-evidence-title")).to_be_in_viewport()
                link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{next_lang}"]')
                link.press("Enter")
                expect(page).to_have_url(root + f"field-visit-handoff-2026{next_suffix}.html" + anchor)
                expect(page.locator("html")).to_have_attribute("lang", next_lang)
                expect(page.locator(anchor)).to_be_focused()
                before_work = f"app-network-operations-evidence-checklist-2026{next_suffix}.html#before-work"
                checklist = page.locator(f'{anchor} a[href="{before_work}"][hreflang="{next_lang}"]')
                expect(checklist).to_have_count(1)
                checklist.press("Enter")
                expect(page).to_have_url(root + before_work)
                expect(page.locator("#before-work")).to_be_focused()

    def test_operations_closure_stays_focused_when_switching_languages_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=acceptance-pending-example",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        langs = list(LOCALES)
        for lang, to in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(current=lang, destination=to):
                current = f"app-network-operations-evidence-checklist-2026{LOCALES[lang][0]}.html"
                target = f"app-network-operations-evidence-checklist-2026{LOCALES[to][0]}.html"
                page.goto("about:blank")
                self.assertEqual(page.goto(root + current + "#before-closure").status, 200)
                expect(page.locator("#before-closure")).to_be_focused()
                expect(page.locator("#before-closure")).to_be_in_viewport()
                link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{to}"]')
                expect(link).to_have_attribute("href", target + "#before-closure")
                link.press("Enter")
                expect(page).to_have_url(root + target + "#before-closure")
                expect(page.locator("html")).to_have_attribute("lang", to)
                expect(page.locator("#before-closure")).to_be_focused()
                page.goto(root + target + "#before-work")
                other = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{lang}"]')
                expect(other).to_have_attribute("href", current)

    def test_pending_acceptance_example_stays_focused_when_switching_languages(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=acceptance-pending-example",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        readers = {lang: f"app-network-operations-evidence-checklist-2026{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        anchor = "#acceptance-pending-example"
        chain = ("pt-BR", "en", "es", "fr", "de", "pt-BR")
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            page.goto("about:blank")
            self.assertEqual(page.goto(root + readers[chain[0]] + anchor).status, 200)
            for source, destination in zip(chain, chain[1:]):
                with self.subTest(source=source, destination=destination, width=width):
                    expect(page.locator("html")).to_have_attribute("lang", source)
                    expect(page.locator("link[rel=canonical]")).to_have_attribute("href", root + readers[source])
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor)).to_be_in_viewport()
                    link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]')
                    expect(link).to_have_attribute("href", readers[destination] + anchor)
                    link.press("Enter")
                    expect(page).to_have_url(root + readers[destination] + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", destination)
                    expect(page.locator(anchor)).to_be_focused()
            page.goto(root + readers["pt-BR"])
            expect(page.locator('nav[data-field-guide-fragment] a[hreflang="en"]')).to_have_attribute(
                "href", readers["en"])

    def test_written_field_request_language_switch_keeps_the_template_in_view_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=field-photo-example",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        readers = {lang: f"field-documentation-readiness{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        page.goto(root + "app-network-operations-evidence-checklist-2026-pt-br.html#before-closure")
        page.locator(f'a[href$="{readers["pt-BR"]}#pedido-titulo"]').press("Enter")
        expect(page).to_have_url(root + readers["pt-BR"] + "#pedido-titulo")
        chain = ("pt-BR", "en", "es", "fr", "de", "pt-BR")
        for source, destination in zip(chain, chain[1:]):
            with self.subTest(source=source, destination=destination):
                expect(page.locator("#pedido-titulo")).to_be_focused()
                expect(page.locator("#pedido-titulo")).to_be_in_viewport()
                for lang, filename in readers.items():
                    link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{lang}"]')
                    expect(link).to_have_attribute("href", filename + "#pedido-titulo")
                page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]').press("Enter")
                expect(page).to_have_url(root + readers[destination] + "#pedido-titulo")
                expect(page.locator("html")).to_have_attribute("lang", destination)
                expect(page.locator("link[rel=canonical]")).to_have_attribute("href", root + readers[destination])
                expect(page.locator("#pedido-titulo")).to_be_focused()
        page.goto(root + readers["pt-BR"] + "#preparar")
        expect(page.locator('nav[data-field-guide-fragment] a[hreflang="en"]')).to_have_attribute(
            "href", readers["en"])

    def test_delay_simulator_and_handoff_round_trip_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        for asset in ("assets/network-guides.css", "assets/operations-cases.css",
                      "assets/field-calculators.css", "assets/field-calculators.js"):
            page.route(base + asset, lambda route, *, asset=asset: route.fulfill(path=ROOT / asset))
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                calculator_suffix = "" if locale == "en" else "-" + locale[:2]
                calculator = f"app-network-batch67-sept27{calculator_suffix}.html"
                handoff = f"field-visit-handoff-2026{suffix}.html"
                for file in (calculator, handoff):
                    page.route(base + file, lambda route, *, file=file: route.fulfill(path=ROOT / file))
                calc_url = base + calculator + "#calculator"
                page.goto(calc_url)
                expect(page.locator("#calculator output")).to_contain_text("125")
                page.locator('a[href$="#sample-handoff"]').press("Enter")
                expect(page).to_have_url(base + handoff + "#sample-handoff")
                reverse = page.locator('aside[aria-labelledby="sample-handoff"] a[href$="#calculator"]')
                expect(reverse).to_have_attribute("hreflang", locale)
                reverse.scroll_into_view_if_needed()
                expect(reverse).to_be_in_viewport()
                reverse.press("Enter")
                expect(page).to_have_url(calc_url)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#v0")).to_be_in_viewport()
                expect(page.locator("#v0")).to_have_value("120")
                expect(page.locator("#calculator output")).to_contain_text("125")

    def test_govtech_inspection_keeps_the_field_report_example_in_focus_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(base + helper + "?v=field-photo-example", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        locales = list(LOCALES)
        for index, (locale, (suffix, _)) in enumerate(LOCALES.items()):
            other = locales[(index + 1) % len(locales)]
            target_suffix = LOCALES[other][0]
            showcase = f"app-network-batch79-oct05{suffix}.html"
            guide = f"field-documentation-readiness{suffix}.html"
            destination = f"field-documentation-readiness{target_suffix}.html"
            page.route(base + showcase, lambda route, *, path=ROOT / showcase:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            with self.subTest(locale=locale, target=other):
                self.assertEqual(page.goto(base + showcase + "#operations").status, 200)
                fragment = "#report-handoff-example"
                case_link = page.locator(f'#operations a[href="{base}{guide}{fragment}"]')
                expect(case_link).to_have_attribute("hreflang", locale)
                case_link.press("Enter")
                expect(page).to_have_url(base + guide + fragment)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(fragment)).to_be_focused()
                lang_link = page.locator(f'nav.lang a[lang="{other}"]')
                expect(lang_link).to_have_attribute("href", destination + fragment)
                lang_link.press("Enter")
                expect(page).to_have_url(base + destination + fragment)
                expect(page.locator("html")).to_have_attribute("lang", other)
                expect(page.locator(fragment)).to_be_focused()
                page.goto(base + destination + "#preparar")
                expect(page.locator(f'nav.lang a[lang="{locale}"]')).to_have_attribute("href", guide)

    def test_field_documentation_keeps_worked_examples_when_switching_language(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        scenarios = {
            "#timestamp-reconciliation-example": "[data-timestamp-completion-report]",
            "#photo-restriction": "a.photo-restriction-report",
        }
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(base + helper + "?v=field-photo-example", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for suffix, _ in LOCALES.values():
            report = f"field-service-completion-pack-2026{suffix}.html"
            page.route(base + report, lambda route, *, report=report:
                       route.fulfill(path=ROOT / report, content_type="text/html; charset=utf-8"))
        locales = list(LOCALES)
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 720})
            for index, source in enumerate(locales):
                for fragment, report_selector in scenarios.items():
                    with self.subTest(width=width, source=source, fragment=fragment):
                        destination = locales[(index + 1) % len(locales)]
                        guide = f"field-documentation-readiness{LOCALES[source][0]}.html"
                        suffix = LOCALES[destination][0]
                        next_guide = f"field-documentation-readiness{suffix}.html"
                        page.goto(base + guide + fragment)
                        expect(page.locator(fragment)).to_be_focused()
                        language = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]')
                        expect(language).to_have_attribute("href", next_guide + fragment)
                        language.press("Enter")
                        expect(page).to_have_url(base + next_guide + fragment)
                        expect(page.locator("html")).to_have_attribute("lang", destination)
                        expect(page.locator(fragment)).to_be_focused()
                        expect(page.locator(fragment + " h2")).to_be_in_viewport()
                        self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                        report_link = page.locator(f"{fragment} {report_selector}")
                        page.keyboard.press("Tab")
                        expect(report_link).to_be_focused()
                        expect(report_link).to_have_attribute("hreflang", destination)
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(base + f"field-service-completion-pack-2026{suffix}.html#report")
                        expect(page.locator("html")).to_have_attribute("lang", destination)
                        expect(page.locator("#report")).to_be_focused()
                        if fragment == "#timestamp-reconciliation-example":
                            photo = page.locator("#report a.report-photo-restriction")
                            photo.press("Shift+Tab")
                            added = page.locator("#report [data-report-timestamp-return]")
                            expect(added).to_be_focused()
                            expect(added).to_be_in_viewport()
                            expect(added).to_have_attribute("href", next_guide + fragment)
                            expect(added).to_have_attribute("hreflang", destination)
                            page.keyboard.press("Enter")
                            expect(page).to_have_url(base + next_guide + fragment)
                            expect(page.locator("html")).to_have_attribute("lang", destination)
                            expect(page.locator(fragment)).to_be_focused()

    def test_incident_evidence_timestamp_round_trips_to_the_local_guide_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            incident = f"app-network-batch57-sept27{suffix}.html"
            field = f"field-documentation-readiness{suffix}.html"
            for name in (incident, field):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = root + incident + "#incident-evidence"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#incident-evidence")
                    expect(section).to_be_focused()
                    incident_links = section.get_by_role("link")
                    expect(incident_links).to_have_count(13)
                    forward = incident_links.nth(11)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + field + "#timestamp-reconciliation-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    expect(incident_links.nth(7)).to_have_attribute(
                        "href", GUIDE_ROOT + f"field-service-completion-pack-2026{suffix}.html#scanner-incident-handoff")
                    for index in range(12):
                        page.keyboard.press("Tab")
                        expect(incident_links.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + field + "#timestamp-reconciliation-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#timestamp-reconciliation-example")
                    expect(example).to_be_focused()
                    expect(example.locator("h2")).to_be_in_viewport()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(2)).to_have_attribute("data-timestamp-checklist-return", "")
                    expect(links.nth(2)).to_have_attribute(
                        "href", f"app-network-operations-evidence-checklist-2026{suffix}.html#during-work")
                    expect(links.nth(2)).to_have_attribute("hreflang", locale)
                    first = example.locator("[data-timestamp-completion-report]")
                    expect(first).to_have_attribute("href", f"field-service-completion-pack-2026{suffix}.html#report")
                    expect(first).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(first).to_be_focused()
                    back = example.locator(".timestamp-incident-evidence-return")
                    expect(back).to_have_attribute("href", incident + "#incident-evidence")
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()

    def test_operations_timestamp_example_round_trips_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            document = f"field-documentation-readiness{suffix}.html"
            entry = root + checklist + "#during-work"
            target = root + document + "#timestamp-reconciliation-example"
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(entry).status, 200)
                    heading = page.locator("#during-work")
                    expect(heading).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(heading).to_be_in_viewport()
                    forward = page.locator("[data-during-work-timestamp]")
                    expect(forward).to_have_attribute("href", document + "#timestamp-reconciliation-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#timestamp-reconciliation-example")
                    expect(example).to_be_focused()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("data-timestamp-completion-report", "")
                    expect(links.nth(1)).to_have_attribute("class", "timestamp-incident-evidence-return")
                    back = links.nth(2)
                    expect(back).to_have_attribute("data-timestamp-checklist-return", "")
                    expect(back).to_have_attribute("href", checklist + "#during-work")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(entry)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(heading).to_be_focused()
                    expect(heading).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_sre_controlled_change_storage_evidence_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            sre = f"app-network-batch57-sept27{suffix}.html"
            storage = f"storage-maintenance-briefing-2026{suffix}.html"
            for name in (sre, storage):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = root + sre + "#controlled-change"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#controlled-change")
                    expect(section).to_be_focused()
                    links = section.get_by_role("link")
                    expect(links).to_have_count(9)
                    expect(links.nth(7)).to_have_attribute("href", root + f"app-network-batch77-oct04{suffix}.html#reliability")
                    target = links.nth(8)
                    expect(target).to_have_attribute("href", GUIDE_ROOT + storage + "#execution-evidence")
                    expect(target).to_have_attribute("hreflang", locale)
                    for index in range(9):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(target).to_be_in_viewport()
                    self.assertTrue(target.evaluate("el => el.matches(':focus-visible') && getComputedStyle(el).outlineStyle !== 'none'"))
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#execution-evidence")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    evidence = page.locator("#execution-evidence")
                    expect(evidence).to_be_focused()
                    options = evidence.get_by_role("link")
                    expect(options).to_have_count(4)
                    back = options.nth(3)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + sre + "#controlled-change")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(options.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    self.assertTrue(back.evaluate("el => el.matches(':focus-visible') && getComputedStyle(el).outlineStyle !== 'none'"))
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()

    def test_govtech_document_review_table_fits_the_mobile_viewport(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        style = ROOT / "assets/network-guides.css"
        page.route(ORIGIN + GUIDE_ROOT + "assets/network-guides.css",
                   lambda route: route.fulfill(path=style))
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                name = f"app-network-batch79-oct05{suffix}.html"
                url = ORIGIN + GUIDE_ROOT + name
                page.route(url, lambda route, *, name=name: route.fulfill(path=ROOT / name))
                page.goto(url)
                page.locator('nav a[href="#services"]').press("Enter")
                expect(page).to_have_url(url + "#services")
                table = page.locator("#services table")
                expect(table.locator('th[scope="row"]')).to_have_text(["GV-01", "GV-02"])
                expect(table.locator("caption")).to_be_in_viewport()
                self.assertTrue(table.evaluate("(el) => { const r = el.getBoundingClientRect(); "
                                               "return r.left >= 0 && r.right <= innerWidth; }"))
                expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_legal_review_preserves_both_linked_examples_when_switching_language_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(base + helper + "?v=legal-review-sections", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        legal = {locale: f"app-network-batch80-oct05{suffix}.html" for locale, (suffix, _) in LOCALES.items()}
        for filename in legal.values():
            page.route(base + filename, lambda route, *, path=ROOT / filename:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        locales = list(LOCALES)
        for index, (locale, (suffix, _)) in enumerate(LOCALES.items()):
            other = locales[(index + 1) % len(locales)]
            property_suffix = "-pt" if locale == "pt-BR" else suffix
            property_name = f"app/network-batch96-showcase{property_suffix}.html"
            page.route(base + property_name, lambda route, *, path=ROOT / property_name:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            entries = (
                (f"field-quote-readiness-2026{suffix}.html#quote-deadline-conflict-title",
                 f"{legal[locale]}#documents", "documents"),
                (property_name + "#property-resources",
                 f"{base}{legal[locale]}#review-status", "review-status"),
            )
            for entry, href, anchor in entries:
                with self.subTest(locale=locale, target=other, section=anchor):
                    self.assertEqual(page.goto(base + entry).status, 200)
                    link = page.locator(f'a[href="{href}"]')
                    expect(link).to_have_attribute("hreflang", locale)
                    link.press("Enter")
                    expect(page).to_have_url(base + legal[locale] + "#" + anchor)
                    expect(page.locator("#" + anchor)).to_be_focused()
                    choice = page.locator(f'nav[data-field-guide-fragment] a[lang="{other}"]')
                    translated = GUIDE_ROOT + legal[other] + "#" + anchor
                    expect(choice).to_have_attribute("href", translated)
                    choice.press("Enter")
                    expect(page).to_have_url(ORIGIN + translated)
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    expect(page.locator("#" + anchor)).to_be_focused()

    def test_conflicting_quote_deadlines_and_local_source_review_round_trip(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(locale=locale, width=width):
                    quote = f"field-quote-readiness-2026{suffix}.html"
                    documents = f"app-network-batch80-oct05{suffix}.html"
                    page.route(base + documents, lambda route, *, path=ROOT / documents:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    deadline = "#quote-deadline-conflict-title"
                    self.assertEqual(page.goto(base + quote + deadline).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(deadline)).to_be_focused()
                    example = page.locator('section[aria-labelledby="quote-deadline-conflict-title"]')
                    link = example.locator(f'a[href="{documents}#documents"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", locale)
                    link.press("Enter")
                    expect(page).to_have_url(base + documents + "#documents")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#documents")).to_be_focused()
                    back = page.locator(f'#documents a[href="{GUIDE_ROOT}{quote}{deadline}"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", locale)
                    back.press("Enter")
                    expect(page).to_have_url(base + quote + deadline)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(deadline)).to_be_focused()
                    expect(page.locator(deadline)).to_be_in_viewport()

    def test_quote_release_opens_the_scope_change_example_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                src = f"field-quote-readiness-2026{suffix}.html"
                target = f"field-visit-handoff-2026{suffix}.html"
                root = ORIGIN + GUIDE_ROOT
                page.route(root + target, lambda route, *, target=target: route.fulfill(path=ROOT / target))
                page.goto(root + src + "#quote-written-release")
                link = page.locator('a[href$="#scope-change-title"]')
                expect(link).to_have_attribute("hreflang", locale)
                expect(link).to_be_in_viewport()
                self.assertTrue(link.evaluate("(el) => { const r = el.getBoundingClientRect(); "
                                              "return r.left >= 0 && r.right <= innerWidth; }"))
                link.press("Enter")
                expect(page).to_have_url(root + target + "#scope-change-title")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#scope-change-title")).to_be_in_viewport()
                expect(page.locator("#scope-change-message")).to_be_visible()

    def test_people_energy_source_opens_the_local_network_home_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                source = f"app-network-batch78-oct04{suffix}.html"
                dest = "index.html" if locale == "en" else f"home-{locale[:2]}.html"
                dest_url = ORIGIN + GUIDE_ROOT + ("" if locale == "en" else dest)
                for url, file in (
                    (ORIGIN + GUIDE_ROOT + source, source),
                    (dest_url, dest),
                    (ORIGIN + GUIDE_ROOT + "assets/network-guides.css", "assets/network-guides.css"),
                    (ORIGIN + GUIDE_ROOT + "assets/network-home.css", "assets/network-home.css"),
                ):
                    page.route(url, lambda route, *, file=file: route.fulfill(path=ROOT / file))
                page.goto(ORIGIN + GUIDE_ROOT + source + "#source-history")
                card = page.locator("#source-history article").first
                link = card.get_by_role("link")
                expect(link).to_have_attribute("href", dest_url)
                expect(link).to_have_attribute("hreflang", locale)
                link.scroll_into_view_if_needed()
                expect(link).to_be_in_viewport()
                self.assertTrue(link.evaluate("(el) => { const r = el.getBoundingClientRect(); "
                                              "return r.left >= 0 && r.right <= innerWidth; }"))
                link.press("Enter")
                expect(page).to_have_url(dest_url)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_network_home_opens_the_local_supplier_reply_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                home_url = root if locale == "en" else root + f"home-{locale[:2]}.html"
                target = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
                page.route(root + target, lambda route, *, target=target: route.fulfill(path=ROOT / target))
                page.goto(home_url)
                card = page.locator("#field-quote-readiness-2026")
                link = card.locator("a.supplier-stock-home-example")
                cost = card.locator("a.supplier-cost-home-example")
                quote = f"field-quote-readiness-2026{suffix}.html"
                expect(card.get_by_role("link")).to_have_count(3)
                expect(card.locator(f'a[href="{GUIDE_ROOT}{quote}"]')).to_have_count(1)
                expect(link).to_have_count(1)
                expect(cost).to_have_count(1)
                expect(cost).to_have_attribute("hreflang", locale)
                expect(cost).to_have_attribute("href", f"{GUIDE_ROOT}supplier-coverage.html#{locale[:2]}")
                expect(link).to_have_attribute("hreflang", locale)
                link.scroll_into_view_if_needed()
                expect(link).to_be_in_viewport()
                self.assertTrue(link.evaluate(
                    "(el) => { const r = el.getBoundingClientRect(); "
                    "return r.left >= 0 && r.right <= innerWidth; }"
                ))
                link.press("Enter")
                expect(page).to_have_url(root + target + "#equipment-purchase-lot")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#equipment-purchase-lot")).to_be_in_viewport()

    def test_storage_discovery_card_opens_local_fictional_evidence_request(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang, (suffix, _) in LOCALES.items():
            storage = f"storage-maintenance-briefing-2026{suffix}.html"
            documentation = f"field-documentation-readiness{suffix}.html"
            discovery = ORIGIN + ("/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/") + "#dq"
            for filename in (storage, documentation):
                page.route(root + filename, lambda route, *, name=filename:
                           route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + storage + "#maintenance-brief").status, 200)
                    section = page.locator("#maintenance-brief")
                    primary = section.locator(f'a[href="{discovery}"]')
                    evidence = section.locator(f'a[href="{GUIDE_ROOT}{documentation}#pedido-titulo"]')
                    expect(primary).to_have_attribute("hreflang", lang)
                    expect(evidence).to_have_attribute("hreflang", lang)
                    primary.press("Tab")
                    expect(evidence).to_be_focused()
                    expect(evidence).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + documentation + "#pedido-titulo")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + documentation)
                    expect(page.locator("#pedido-titulo")).to_be_focused()
                    expect(page.locator("#pedido-titulo")).to_be_in_viewport()
                    links = page.locator("#pedido a")
                    expect(links).to_have_count(8)
                    for index in range(8):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    back = links.nth(7)
                    expect(back).to_have_attribute("class", "field-documentation-maintenance-return")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + storage + "#maintenance-brief")
                    expect(back).to_have_attribute("hreflang", lang)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#maintenance-brief")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(section).to_be_focused()
                    expect(section.locator("#maintenance-brief-title")).to_be_in_viewport()
                    # No questionnaire navigation or submission occurs.

    def test_storage_evidence_toc_opens_the_local_photo_restriction_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang, (suffix, _) in LOCALES.items():
            storage = f"storage-maintenance-briefing-2026{suffix}.html"
            field = f"field-documentation-readiness{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for file in (storage, field, report):
                page.route(root + file, lambda route, *, path=file: route.fulfill(
                    path=ROOT / path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto(root + storage)
                    page.locator('.guide-contents a[href="#spare-readiness"]').press("Tab")
                    expect(page.locator('.guide-contents a[href="#execution-evidence"]')).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#execution-evidence")
                    section = page.locator("#execution-evidence")
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()
                    target = section.locator(f'a[href="{GUIDE_ROOT}{field}#photo-restriction"]')
                    expect(target).to_have_attribute("hreflang", lang)
                    for fragment in ("#report", "#signed-report-correction"):
                        page.keyboard.press("Tab")
                        expect(section.locator(f'a[href$="{fragment}"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(target).to_be_focused()
                    expect(target).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + field + "#photo-restriction")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    photo = page.locator("#photo-restriction")
                    expect(photo).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(photo.locator(".photo-restriction-report")).to_be_focused()
                    page.keyboard.press("Tab")
                    back = photo.locator(".photo-restriction-storage")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("hreflang", lang)
                    expect(back).to_have_attribute("href", storage + "#execution-evidence")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#execution-evidence")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(section).to_be_focused()
                    correction = section.locator(f'a[href="{GUIDE_ROOT}{report}#signed-report-correction"]')
                    expect(correction).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(section.locator('a[href$="#report"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(correction).to_be_focused()
                    expect(correction).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#signed-report-correction")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#signed-report-correction")).to_be_focused()
                    example = page.locator('section[aria-labelledby="signed-report-correction"]')
                    links = example.get_by_role("link")
                    expect(links).to_have_count(3)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(links.nth(0)).to_have_attribute("class", "report-correction-request")
                    expect(links.nth(1)).to_have_attribute("class", "report-correction-signature-review")
                    storage_back = example.locator(".report-correction-storage-evidence")
                    expect(storage_back).to_have_attribute("href", storage + "#execution-evidence")
                    expect(storage_back).to_have_attribute("hreflang", lang)
                    expect(storage_back).to_be_focused()
                    expect(storage_back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#execution-evidence")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()

    def test_storage_review_opens_the_local_pending_acceptance_case_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                storage = f"storage-maintenance-briefing-2026{suffix}.html"
                checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                page.route(base + storage, lambda route, *, path=ROOT / storage:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(base + storage + "#client-review").status, 200)
                rel = f"{GUIDE_ROOT}{checklist}#acceptance-pending-example"
                link = page.locator(f'#client-review a[href="{rel}"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                link.press("Enter")
                expect(page).to_have_url(base + checklist + "#acceptance-pending-example")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#acceptance-pending-example")).to_be_focused()

    def test_catalog_translated_collections_preserve_return_focus_and_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-catalog-resource-path.js"
        page.route(root + helper + "?v=translated-collections", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        catalog = {lang: f"catalog-navigation{suffix}.html" for lang, (suffix, _) in LOCALES.items()}
        industry = {lang: f"app/network-industry-planning{suffix}.html" for lang, (suffix, _) in LOCALES.items()}
        for filename in (*catalog.values(), *industry.values()):
            page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
        languages = list(catalog)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for index, source in enumerate(languages):
                target = languages[(index + 1) % len(languages)]
                with self.subTest(source=source, target=target, width=width):
                    fragment = "#translated-collections-" + source[:2]
                    expected_return = GUIDE_ROOT + catalog[source] + fragment
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + catalog[source]).status, 200)
                    page.locator(f'.guide-contents a[href="{fragment}"]').press("Enter")
                    collections = page.locator(fragment)
                    expect(collections).to_be_focused()
                    page.keyboard.press("Tab")
                    first = collections.get_by_role("link").first
                    expect(first).to_be_focused()
                    expect(first).to_have_attribute("href", GUIDE_ROOT + industry[source] + "#planning-paths")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + industry[source] + "#planning-paths")
                    expect(page.locator("#planning-paths")).to_be_focused()
                    back = page.locator("#browse-collections").get_by_role("link")
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", source)
                    expect(back).to_have_attribute("href", expected_return)
                    back.press("Enter")
                    expect(page).to_have_url(ORIGIN + expected_return)
                    expect(collections).to_be_focused()

                    nav = page.locator("nav[data-preserve-catalog-resource-path]")
                    for lang, filename in catalog.items():
                        expect(nav.locator(f'a[hreflang="{lang}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + filename + "#translated-collections-" + lang[:2])
                    switch = nav.locator(f'a[hreflang="{target}"]')
                    switch.press("Enter")
                    target_fragment = "#translated-collections-" + target[:2]
                    expect(page).to_have_url(root + catalog[target] + target_fragment)
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + catalog[target])
                    result = page.locator(target_fragment)
                    expect(result).to_be_focused()
                    expect(result.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    next_link = result.get_by_role("link").first
                    expect(next_link).to_be_focused()
                    expect(next_link).to_have_attribute("href", GUIDE_ROOT + industry[target] + "#planning-paths")

                    reverse = nav.locator(f'a[hreflang="{source}"]')
                    for fragment in ("", "#practice", "#translated-collections-unlisted", "#translated-collections-" + source[:2]):
                        page.goto(root + catalog[target] + fragment)
                        expect(reverse).to_have_attribute("href", GUIDE_ROOT + catalog[source])

    def test_catalog_operational_planning_stays_focused_when_switching_languages(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-catalog-resource-path.js"
        page.route(root + helper + "?v=translated-collections",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        catalog = {loc: f"catalog-navigation{suffix}.html" for loc, (suffix, _) in LOCALES.items()}
        for name in catalog.values():
            page.route(root + name, lambda route, *, name=name: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        locales = list(LOCALES)
        for src, dest in zip(locales, locales[1:] + locales[:1]):
            src_hash = "#operational-planning-" + src[:2]
            dest_hash = "#operational-planning-" + dest[:2]
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(src=src, dest=dest, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + catalog[src]).status, 200)
                    page.locator(f'.guide-contents a[href="{src_hash}"]').press("Enter")
                    expect(page.locator(src_hash)).to_be_focused()
                    language = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{dest}"]')
                    expect(language).to_have_attribute("href", GUIDE_ROOT + catalog[dest] + dest_hash)
                    language.press("Enter")
                    expect(page).to_have_url(root + catalog[dest] + dest_hash)
                    expect(page.locator("html")).to_have_attribute("lang", dest)
                    section = page.locator(dest_hash)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + catalog[dest])
                    page.keyboard.press("Tab")
                    first = section.locator(".card-links a").first
                    expect(first).to_be_focused()
                    expect(first).to_have_attribute("hreflang", dest)
                    page.goto(root + catalog[dest] + "#operational-planning-unlisted")
                    reverse = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{src}"]')
                    expect(reverse).to_have_attribute("href", GUIDE_ROOT + catalog[src])

    def test_quote_cost_evidence_returns_to_the_localized_planner_card_after_language_switch(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        card_id = "#service-cost-planner-card"
        example_id = "#quote-cost-evidence-example"
        locales = list(LOCALES)
        for lang, (suffix, _) in LOCALES.items():
            name = f"catalog-navigation{suffix}.html"
            page.route(root + name, lambda route, *, name=name: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        for source, lang in zip(locales, locales[1:] + locales[:1]):
            src_suffix = LOCALES[source][0]
            suffix = LOCALES[lang][0]
            src_catalog = f"catalog-navigation{src_suffix}.html"
            catalog = f"catalog-navigation{suffix}.html"
            quote = f"field-quote-readiness-2026{suffix}.html"
            original_quote = f"field-quote-readiness-2026{src_suffix}.html"
            code = lang[:2]
            planner = ORIGIN + "/quote-builder-ai/" + (f"{code}/" if lang != "en" else "")
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(source=source, return_locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(
                        root + src_catalog + f"#operational-planning-{source[:2]}").status, 200)
                    page.locator(card_id).locator(f'a[href="{GUIDE_ROOT}{original_quote}{example_id}"]').press("Enter")
                    expect(page).to_have_url(root + original_quote + example_id)
                    expect(page.locator(example_id)).to_be_focused()
                    language = page.locator(f'nav.lang a[hreflang="{lang}"]')
                    expect(language).to_have_attribute("href", quote + example_id)
                    language.press("Enter")
                    expect(page).to_have_url(root + quote + example_id)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    example = page.locator(example_id)
                    expect(example).to_be_focused()
                    return_link = example.locator(f'a[href="{GUIDE_ROOT}{catalog}{card_id}"]')
                    expect(return_link).to_have_count(1)
                    expect(return_link).to_have_attribute("hreflang", lang)
                    example.locator('a[href$="#equipment-availability-example"]').press("Tab")
                    expect(return_link).to_be_focused()
                    expect(return_link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + catalog + card_id)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    card = page.locator(card_id)
                    expect(card).to_be_focused()
                    expect(card.get_by_role("heading")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(card.locator(f'a[href="{planner}"]')).to_be_focused()

    def test_landed_cost_example_opens_the_native_supplier_comparison_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        overview = "supplier-coverage.html"
        page.route(root + overview, lambda route: route.fulfill(
            path=ROOT / overview, content_type="text/html; charset=utf-8"))
        for locale, (suffix, _) in LOCALES.items():
            quote = f"field-quote-readiness-2026{suffix}.html"
            short = locale[:2]
            target = "#confirmed-quote-" + short
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + quote + "#quote-cost-evidence-example").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    evidence = page.locator("#quote-cost-evidence-example")
                    expect(evidence).to_be_focused()
                    example = evidence.locator("#quote-landed-cost-example")
                    expect(example).to_contain_text("800 + 100 + 25 = 925")
                    expect(example).to_have_attribute("tabindex", "-1")
                    choices = evidence.get_by_role("link")
                    expect(choices).to_have_count(10)
                    expect(choices.nth(8)).to_have_attribute("data-quote-warranty-return", "")
                    link = example.get_by_role("link")
                    expect(link).to_have_attribute("href", GUIDE_ROOT + overview + target)
                    expect(link).to_have_attribute("hreflang", locale)
                    for index in range(8):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + overview + target)
                    expected = page.locator(f'section#{short}[lang="{locale}"] {target}')
                    expect(expected).to_be_focused()
                    expect(expected.get_by_role("heading")).to_be_in_viewport()
                    expect(expected.get_by_role("link")).to_have_count(2)
                    page.keyboard.press("Tab")
                    scope_return = expected.locator("[data-confirmed-quote-return]")
                    expect(scope_return).to_be_focused()
                    expect(scope_return).to_have_attribute("href", GUIDE_ROOT + f"field-visit-handoff-2026{suffix}.html#scope-change-message")
                    expect(scope_return).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    back = expected.locator("[data-landed-cost-return]")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("href", GUIDE_ROOT + quote + "#quote-landed-cost-example")
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + quote + "#quote-landed-cost-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    returned = page.locator("#quote-landed-cost-example")
                    expect(returned).to_be_focused()
                    expect(returned.get_by_role("heading")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(returned.get_by_role("link")).to_be_focused()

    def test_catalog_cost_planner_opens_local_cost_evidence_at_both_viewports(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        heading = {
            "en": "Fictional example: an unknown cost is not zero",
            "pt-BR": "Exemplo fictício: custo desconhecido não é zero",
            "es": "Ejemplo ficticio: un costo desconocido no es cero",
            "fr": "Exemple fictif : un coût inconnu n’est pas nul",
            "de": "Fiktives Beispiel: Unbekannte Kosten sind nicht null",
        }
        fragment = "#quote-cost-evidence-example"
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            catalog = f"catalog-navigation{suffix}.html"
            target = f"field-quote-readiness-2026{suffix}.html"
            page.route(root + catalog, lambda route, *, catalog=catalog: route.fulfill(
                path=ROOT / catalog, content_type="text/html; charset=utf-8"))
            planner = ORIGIN + "/quote-builder-ai/" + (f"{code}/" if lang != "en" else "")
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    section = f"#operational-planning-{code}"
                    self.assertEqual(page.goto(root + catalog + section).status, 200)
                    path = page.locator(section)
                    expect(path).to_be_focused()
                    primary = path.locator(f'a[href="{planner}"]')
                    expect(primary).to_have_count(1)
                    link = path.locator(f'a[href="{GUIDE_ROOT}{target}{fragment}"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", lang)
                    primary.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + target + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    evidence = page.locator(fragment)
                    expect(evidence).to_be_focused()
                    expect(evidence.get_by_role("heading", name=heading[lang])).to_be_in_viewport()

    def test_people_planning_checks_qualified_shift_coverage_at_both_viewports(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for asset, mime in (
            ("field-calculators.js", "text/javascript"),
            ("field-calculators.css", "text/css"),
            ("operations-cases.css", "text/css"),
        ):
            page.route(root + "assets/" + asset, lambda route, *, asset=asset, mime=mime: route.fulfill(
                path=ROOT / "assets" / asset, content_type=mime))
        for locale, (suffix, _) in LOCALES.items():
            tool_suffix = "" if locale == "en" else f"-{locale[:2]}"
            guide = f"app-network-batch78-oct04{suffix}.html"
            catalog = f"catalog-navigation{suffix}.html"
            tool = f"app-network-batch55-sept27{tool_suffix}.html"
            for filename in (guide, catalog, tool):
                page.route(root + filename, lambda route, *, filename=filename: route.fulfill(
                    path=ROOT / filename, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + catalog + f"#operational-planning-{locale[:2]}").status, 200)
                    page.locator(f'a[href$="{guide}#people-planning"]').press("Enter")
                    expect(page).to_have_url(root + guide + "#people-planning")
                    section = page.locator("#people-planning")
                    expect(section).to_be_focused()
                    case = section.locator("#shift-qualification-example")
                    expect(case.get_by_role("link")).to_have_count(2)
                    link = case.locator(f'a[href="{GUIDE_ROOT}{tool}#v0"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", locale)
                    section.locator('a[href$="#planning-tools"]').press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + tool + "#v0")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    needed = page.locator("#v0")
                    expect(needed).to_be_focused()
                    expect(needed).to_be_in_viewport()
                    expect(page.locator("#v1")).to_have_value("4")
                    needed.fill("4")
                    page.locator("#v2").fill("1")
                    output = page.locator("#calculator output")
                    expect(output.locator("strong")).to_have_text(
                        output.get_attribute("data-metric").replace("{n}", "3"))
                    expect(output.locator("span")).to_have_text(
                        output.get_attribute("data-negative").replace("{d}", "1"))

    def test_people_planning_language_picker_keeps_the_local_section(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        asset = "preserve-field-guide-fragments-v2.js"
        page.route(root + "assets/" + asset + "?v=people-energy-baseline",
                   lambda route: route.fulfill(path=ROOT / "assets" / asset,
                                               content_type="text/javascript"))
        page.route(root + "assets/network-guides.css",
                   lambda route: route.fulfill(path=ROOT / "assets/network-guides.css",
                                               content_type="text/css"))
        names = {}
        for locale, (suffix, _) in LOCALES.items():
            guide = f"app-network-batch78-oct04{suffix}.html"
            catalog = f"catalog-navigation{suffix}.html"
            names[locale] = (guide, catalog)
            for name in (guide, catalog):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))

        order = ["pt-BR", "es", "fr", "de", "en"]
        for width, height in ((1366, 768), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, following in zip(order, order[1:] + order[:1]):
                with self.subTest(locale=locale, next_locale=following, width=width):
                    guide, catalog = names[locale]
                    destination = names[following][0]
                    page.goto("about:blank")
                    page.goto(root + catalog + f"#operational-planning-{locale[:2]}")
                    source = page.locator(f'a[href$="{guide}#people-planning"]')
                    expect(source).to_have_count(1)
                    source.press("Enter")
                    expect(page).to_have_url(root + guide + "#people-planning")
                    expect(page.locator("#people-planning")).to_be_focused()
                    choice = page.locator(f'nav.languages a[lang="{following}"]')
                    expect(choice).to_have_attribute("href", GUIDE_ROOT + destination + "#people-planning")
                    choice.press("Enter")
                    expect(page.locator("html")).to_have_attribute("lang", following)
                    expect(page).to_have_url(root + destination + "#people-planning")
                    section = page.locator("#people-planning")
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href",
                                                                                  root + destination)
                    page.keyboard.press("Tab")
                    expect(section.get_by_role("link").first).to_be_focused()
                    reset = page.locator('.guide-contents a[href="#practice"]')
                    reset.press("Enter")
                    prior = page.locator(f'nav.languages a[lang="{locale}"]')
                    expect(prior).to_have_attribute("href", GUIDE_ROOT + guide)
                    prior.press("Enter")
                    expect(page).to_have_url(root + guide)

    def test_energy_baseline_language_switch_keeps_the_focused_worked_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=people-energy-baseline", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        baselines = {lang: f"app-network-batch78-oct04{suffix}.html"
                     for lang, (suffix, _) in LOCALES.items()}
        pilots = {lang: f"app/network-green-energy-education-showcase{suffix}.html"
                  for lang, (suffix, _) in LOCALES.items()}
        for name in (*baselines.values(), *pilots.values()):
            page.route(root + name, lambda route, *, name=name:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
        languages = list(LOCALES)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for source, target in zip(languages, languages[1:] + languages[:1]):
                with self.subTest(width=width, source=source, target=target):
                    page.goto("about:blank")
                    section = "#energy-water"
                    self.assertEqual(page.goto(root + pilots[source] + "#energy").status, 200)
                    forward = page.locator(f'#energy a[href$="{baselines[source]}{section}"]')
                    expect(forward).to_have_attribute("hreflang", source)
                    forward.press("Enter")
                    expect(page).to_have_url(root + baselines[source] + section)
                    expect(page.locator(section)).to_be_focused()
                    for lang, guide in baselines.items():
                        expect(page.locator(f'nav.languages a[hreflang="{lang}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + guide + section, timeout=1500)
                    lang_switch = page.locator(f'nav.languages a[hreflang="{target}"]')
                    lang_switch.press("Enter")
                    expect(page).to_have_url(root + baselines[target] + section)
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator(section)).to_be_focused()
                    expect(page.locator(section + " h2")).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + baselines[target])
                    page.keyboard.press("Tab")
                    expect(page.locator(section + " a").first).to_be_focused()
                    back = page.locator(f'{section} a[href$="{pilots[target]}#pilot-decision"]')
                    expect(back).to_have_attribute("hreflang", target)
                    back.press("Enter")
                    expect(page).to_have_url(root + pilots[target] + "#pilot-decision")
                    expect(page.locator("#pilot-decision")).to_be_focused()
                    for fragment in ("", "#practice", "#energy-water-extra"):
                        self.assertEqual(page.goto(root + baselines[source] + fragment).status, 200)
                        expect(lang_switch).to_have_attribute("href", GUIDE_ROOT + baselines[target])
                        lang_switch.press("Enter")
                        expect(page).to_have_url(root + baselines[target])
                        expect(page.locator("html")).to_have_attribute("lang", target)
                        expect(page.locator(section)).not_to_be_focused()

    def test_storage_client_review_links_to_local_load_evidence_and_back_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                storage = f"storage-maintenance-briefing-2026{suffix}.html"
                completion = f"field-service-completion-pack-2026{suffix}.html"
                for name in (storage, completion):
                    page.route(root + name, lambda route, *, name=name: route.fulfill(path=ROOT / name))
                page.goto(root + storage + "#client-review")
                outward = page.locator(f'#client-review a[href="{GUIDE_ROOT}{completion}#representative-test"]')
                back = page.locator("#representative-test a.storage-client-review")
                for link, filename, fragment in ((outward, completion, "representative-test"),
                                                 (back, storage, "client-review")):
                    expect(link).to_have_attribute("hreflang", locale)
                    link.scroll_into_view_if_needed()
                    expect(link).to_be_in_viewport()
                    self.assertTrue(link.evaluate(
                        "(el) => { const r = el.getBoundingClientRect(); "
                        "return r.left >= 0 && r.right <= innerWidth; }"
                    ))
                    link.press("Enter")
                    expect(page).to_have_url(root + filename + "#" + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#" + fragment)).to_be_focused()

    def test_planning_cost_example_can_return_to_focused_local_planning_tools(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for suffix, _ in LOCALES.values():
            filename = f"app-network-batch40-sept25{suffix}.html"
            page.route(root + filename, lambda route, *, name=filename: route.fulfill(path=ROOT / name))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    tools = f"app-network-batch40-sept25{suffix}.html"
                    pilot = f"app-to-pilot-paths-2026{suffix}.html"
                    page.goto("about:blank")
                    response = page.goto(root + tools + "#more-planning")
                    self.assertIsNotNone(response)
                    self.assertEqual(response.status, 200)
                    expect(page.locator("#more-planning")).to_be_focused()
                    source = page.locator(f'#more-planning a[href$="{pilot}#pilot-unit-cost-example"]')
                    expect(source).to_have_attribute("hreflang", locale)
                    self.activate_focused_link_with_tab(source, max_tabs=8)
                    expect(page).to_have_url(root + pilot + "#pilot-unit-cost-example")
                    expect(page.locator("#pilot-unit-cost-example")).to_be_focused()
                    back = page.locator(f'#pilot-unit-cost-example a[href="{tools}#more-planning"]')
                    expect(back).to_have_attribute("hreflang", locale)
                    self.activate_focused_link_with_tab(back, max_tabs=8)
                    expect(page).to_have_url(root + tools + "#more-planning")
                    expect(page.locator("#more-planning")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_network_home_opens_the_local_load_test_example_at_both_viewports(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            name = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + name, lambda route, *, name=name: route.fulfill(path=ROOT / name))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    home = root if locale == "en" else root + f"home-{locale[:2]}.html"
                    page.goto(home + "#field-service-completion-pack")
                    card = page.locator("#field-service-completion-pack")
                    target = f"field-service-completion-pack-2026{suffix}.html"
                    expect(card.get_by_role("link")).to_have_count(2)
                    expect(card.locator('a[href$="#report"]')).to_have_attribute(
                        "href", GUIDE_ROOT + target + "#report")
                    link = card.locator("a.representative-test-home-example")
                    expect(link).to_have_attribute("hreflang", locale)
                    link.scroll_into_view_if_needed()
                    expect(link).to_be_in_viewport()
                    self.assertTrue(link.evaluate(
                        "(el) => { const rect = el.getBoundingClientRect(); "
                        "return rect.left >= 0 && rect.right <= innerWidth; }"
                    ))
                    link.press("Enter")
                    expect(page).to_have_url(root + target + "#representative-test")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#representative-test")).to_be_focused()
                    expect(page.locator("#representative-test-title")).to_be_in_viewport()

    def test_vendor_exit_example_opens_the_local_pilot_stop_rule(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        names = ("guide-ui", "scenarios", "finder_copy", "field_calculators", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        layout = Environment().from_string((ROOT / "_layouts/scenario.html").read_text(encoding="utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                code = lang[:2]
                lab = f"lab/{code}/vendor-risk-scorecard.html"
                sibling = f"lab/{code}/audit-readiness-copilot.html"
                guide = f"app-to-pilot-paths-2026{suffix}.html"
                for path in (lab, sibling):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                href = GUIDE_ROOT + guide + "#pilot-acceptance-example"
                selector = f'#task-example a[href="{href}"]'
                page.goto(root + sibling + "#task-example")
                expect(page.locator(selector)).to_have_count(0)
                page.goto(root + lab + "#task-example")
                expect(page.locator("#task-example")).to_contain_text("CSV")
                link = page.locator(selector)
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", lang)
                link.press("Enter")
                expect(page).to_have_url(root + guide + "#pilot-acceptance-example")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                expect(page.locator("#pilot-acceptance-example")).to_be_focused()
                expect(page.locator("#pilot-acceptance-example")).to_be_in_viewport()

    def test_dashboard_example_checks_duplicate_and_missing_records_then_opens_metric_coverage(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        names = ("guide-ui", "scenarios", "finder_copy", "field_calculators", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        layout = Environment().from_string((ROOT / "_layouts/scenario.html").read_text(encoding="utf-8"))
        for lang in LOCALES:
            with self.subTest(lang=lang):
                code = lang[:2]
                lab = f"lab/{code}/zion-insight-dashboard.html"
                sibling = f"lab/{code}/ai-governance-dashboard.html"
                guide = "app-network-ai-data-analytics-2026" + ("" if code == "en" else "-" + code) + ".html"
                for path in (lab, sibling):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                href = GUIDE_ROOT + guide + "#metric-coverage"
                selector = f'#task-example a[href="{href}"]'
                page.goto(root + sibling + "#task-example")
                expect(page.locator(selector)).to_have_count(0)
                page.goto(root + lab + "#task-example")
                part = page.locator("#task-example")
                expect(part).to_contain_text("A, B, B")
                expect(part).not_to_contain_text("A, B, B, C")
                link = page.locator(selector)
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", lang)
                link.press("Enter")
                expect(page).to_have_url(root + guide + "#metric-coverage")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                expect(page.locator("#metric-coverage")).to_be_focused()
                expect(page.locator("#metric-coverage")).to_be_in_viewport()

    def test_education_coverage_round_trips_to_local_analytics_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            analytics_suffix = "-pt" if locale == "pt-BR" else suffix
            analytics = f"app-network-ai-data-analytics-2026{analytics_suffix}.html"
            education = f"app/network-green-energy-education-showcase{suffix}.html"
            for name in (analytics, education):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = root + education + "#education"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#education")
                    expect(section).to_be_focused()
                    education_links = section.get_by_role("link")
                    expect(education_links).to_have_count(8)
                    forward = education_links.nth(4)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + analytics + "#metric-coverage")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(education_links.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + analytics + "#metric-coverage")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#metric-coverage")).to_be_focused()
                    expect(page.locator("#metric-coverage")).to_be_in_viewport()
                    links = page.locator("#metric-coverage ~ p a")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("data-sample-coverage-guide", "")
                    expect(links.nth(1)).to_have_attribute("data-analytics-recovery-case", "")
                    back = links.nth(2)
                    expect(back).to_have_attribute("data-analytics-education-coverage", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + education + "#education")
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()

    def test_analytics_guide_returns_to_local_home_and_labels_english_source(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        languages = {"en": "English", "pt-BR": "em inglês", "es": "en inglés",
                     "fr": "en anglais", "de": "auf Englisch"}
        for lang in LOCALES:
            code = lang[:2]
            guide = "app-network-ai-data-analytics-2026" + ("" if code == "en" else f"-{code}") + ".html"
            homepage = "/" if code == "en" else f"/{code}/"
            home = ORIGIN + homepage
            # Stand-in for the institutional homepage. Production routes are
            # verified separately; the guide itself is the tracked HTML.
            page.route(home, lambda route, *, locale=lang: route.fulfill(
                body=f'<!doctype html><html lang="{locale}"><main>Home</main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    for region in ("main", "footer"):
                        page.goto(root + guide + "#metric-coverage")
                        expect(page.locator("#metric-coverage")).to_be_focused()
                        expect(page.locator('a[href$="/SPOTLIGHT-ai-data-analytics-2026.md"]')).to_have_count(0)
                        source = page.locator("main a[data-analytics-source]")
                        expect(source).to_have_count(1)
                        expect(source).to_have_attribute("hreflang", "en")
                        expect(source).to_have_attribute("href",
                            "https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH132-ANALYTICS.md")
                        expect(source).to_contain_text(languages[lang])
                        back = page.locator(region).locator("a[data-analytics-home]")
                        expect(back).to_have_count(1)
                        expect(back).to_have_attribute("href", homepage)
                        expect(back).to_have_attribute("hreflang", lang)
                        back.press("Enter")
                        expect(page).to_have_url(home)
                        expect(page.locator("html")).to_have_attribute("lang", lang)

    def test_field_visit_timing_exercise_opens_local_unperformed_test_report(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "field_calculators", "collection_index", "practice_ui", "practice_topics",
                 "practice_cases", "practice_profiles", "project_topics", "reading_notes")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        practice = Environment().from_string((ROOT / "_layouts/practice.html").read_text(encoding="utf-8"))
        page.route(root + "assets/practice.css", lambda route:
                   route.fulfill(path=ROOT / "assets/practice.css", content_type="text/css"))
        page.route(root + "assets/practice.js?v=topic-selector", lambda route:
                   route.fulfill(path=ROOT / "assets/practice.js", content_type="text/javascript"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    code = lang[:2]
                    path = f"practice/field-{code}.html"
                    report = data["practice_ui"][code]["report"]["route"]
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = practice.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered:
                               route.fulfill(body=body, content_type="text/html; charset=utf-8"))
                    page.route(root + report, lambda route, *, file=ROOT / report:
                               route.fulfill(path=file, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + path + "#batch91-oct05").status, 200)
                    exercise = page.locator("#batch91-oct05")
                    expect(exercise).to_be_focused()
                    expect(page.locator('nav.shortcuts a[href$="#report"]')).to_have_attribute(
                        "href", GUIDE_ROOT + report + "#report")
                    link = exercise.get_by_role("link", name=data["practice_ui"][code]["testNotRunReport"],
                                                exact=True)
                    expect(page.locator('a[href$="#representative-test"]')).to_have_count(1)
                    expect(link).to_have_attribute("href", GUIDE_ROOT + report + "#representative-test")
                    expect(link).to_have_attribute("hreflang", lang)
                    old_links = exercise.locator(".case-links a")
                    read_suffix = "" if code == "en" else "-" + code
                    self.assertEqual(old_links.evaluate_all("(xs) => xs.map(a => a.getAttribute('href'))"), [
                        GUIDE_ROOT + f"app-network-batch91-oct05{read_suffix}.html",
                        GUIDE_ROOT + report + "#representative-test",
                        GUIDE_ROOT + f"collections-{code}.html#batch91-oct05",
                        "#guide-batch91-showcase",
                    ])
                    for _ in range(12):
                        page.keyboard.press("Tab")
                        if page.locator(":focus").get_attribute("href") == old_links.first.get_attribute("href"):
                            break
                    expect(old_links.first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#representative-test")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#representative-test")).to_be_focused()
                    expect(page.locator("#representative-test-title")).to_be_in_viewport()

    def test_stock_check_and_local_stock_reservation_exercise_round_trip_at_390px(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        names = ("guide-ui", "scenarios", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "practice_ui", "practice_topics", "practice_cases", "practice_profiles", "project_topics", "reading_notes")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        scenario = env.from_string((ROOT / "_layouts/scenario.html").read_text(encoding="utf-8"))
        practice = env.from_string((ROOT / "_layouts/practice.html").read_text(encoding="utf-8"))
        for lang in LOCALES:
            with self.subTest(lang=lang):
                code = lang[:2]
                lab = f"lab/{code}/ai-inventory-forecaster.html"
                other = f"lab/{code}/inventory-forecast-ai.html"
                shop = f"practice/shop-{code}.html"
                for path, layout in ((lab, scenario), (other, scenario), (shop, practice)):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                selector = f'#task-example a[href="{GUIDE_ROOT}{shop}#batch44-sept26"]'
                page.goto(root + other + "#task-example")
                expect(page.locator(selector)).to_have_count(0)
                page.goto(root + lab + "#task-example")
                link = page.locator(selector)
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", lang)
                expect(link).not_to_have_text("")
                link.press("Enter")
                expect(page).to_have_url(root + shop + "#batch44-sept26")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + shop)
                expect(page.locator("#batch44-sept26")).to_be_focused()
                expect(page.locator("#question-batch44-sept26")).to_be_in_viewport()
                workshop = page.locator("#batch44-sept26")
                label = data["practice_ui"][code]["stockCheckReturn"]
                note = data["practice_ui"][code]["stockCheckNote"]
                self.assertTrue(label and note)
                expect(workshop.get_by_text(note, exact=True)).to_have_count(1)
                back = workshop.get_by_role("link", name=label, exact=True)
                expect(back).to_have_attribute("href", GUIDE_ROOT + lab + "#task-example")
                expect(back).to_have_attribute("hreflang", lang)
                expect(page.get_by_role("link", name=label, exact=True)).to_have_count(1)
                back.press("Enter")
                expect(page).to_have_url(root + lab + "#task-example")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + lab)
                expect(page.locator("#task-example")).to_be_focused()
                title = data["guide-ui"][code]["example"]
                heading = page.locator("#task-example").get_by_role("heading", name=title, exact=True)
                expect(heading).to_be_in_viewport()

    def test_spare_part_status_report_opens_the_local_visit_release_rule(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                code = lang[:2]
                brief = f"brief/{code}/report-scheduler-ai.html"
                other = f"brief/{code}/ai-automated-booking.html"
                handoff = f"field-visit-handoff-2026{suffix}.html"
                for path in (brief, other):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                page.route(root + handoff, lambda route, *, name=handoff: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
                href = GUIDE_ROOT + handoff + "#stop-title"
                selector = f'#task-example a[href="{href}"]'
                page.goto(root + other + "#task-example")
                expect(page.locator(selector)).to_have_count(0)
                page.goto(root + brief + "#task-example")
                link = page.locator(selector)
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", lang)
                expect(link).not_to_have_text("")
                link.press("Enter")
                expect(page).to_have_url(root + handoff + "#stop-title")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + handoff)
                expect(page.locator("#stop-title")).to_be_in_viewport()

    def test_predictive_maintenance_baseline_opens_the_local_pre_work_checklist(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))
        baseline_text = {
            "en": ("15 minutes", "comparable load"),
            "pt-BR": ("15 minutos", "carga comparável"),
            "es": ("15 minutos", "carga comparable"),
            "fr": ("15 minutes", "charge comparable"),
            "de": ("15 Minuten", "vergleichbarer Last"),
        }
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                code = lang[:2]
                brief = f"brief/{code}/predictive-maintenance-ai.html"
                neighbor = f"brief/{code}/quality-vision-inspector.html"
                guide = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                for path in (brief, neighbor):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
                href = GUIDE_ROOT + guide + "#before-work"
                selector = f'#task-example a[href="{href}"]'
                page.goto(root + neighbor + "#task-example")
                expect(page.locator(selector)).to_have_count(0)
                page.goto(root + brief + "#task-example")
                link = page.locator(selector)
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", lang)
                expect(link).not_to_have_text("")
                for part in baseline_text[lang]:
                    expect(link.locator("..")).to_contain_text(part)
                link.press("Enter")
                expect(page).to_have_url(root + guide + "#before-work")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                expect(page.locator("#before-work")).to_be_focused()
                expect(page.locator("#before-work")).to_be_in_viewport()

    def test_vision_sample_round_trips_to_the_local_representative_test(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))
        example_text = {
            "en": ("twelve unflagged parts", "does not establish a miss rate"),
            "pt-BR": ("doze peças não sinalizadas", "não mede a taxa"),
            "es": ("doce piezas sin marcar", "no permite calcular"),
            "fr": ("douze pièces non signalées", "ne suffit pas pour mesurer"),
            "de": ("zwölf nicht markierten Teilen", "nicht bestimmen"),
        }
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                code = lang[:2]
                brief = f"brief/{code}/quality-vision-inspector.html"
                neighbor = f"brief/{code}/production-schedule-ai.html"
                guide = f"field-service-completion-pack-2026{suffix}.html"
                for path in (brief, neighbor):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
                href = GUIDE_ROOT + guide + "#representative-test"
                selector = f'#task-example a[href="{href}"]'
                for width, height in ((390, 640), (1366, 768)):
                    with self.subTest(width=width, height=height):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto(root + neighbor + "#task-example")
                        expect(page.locator(selector)).to_have_count(0)
                        page.goto(root + brief + "#task-example")
                        link = page.locator(selector)
                        expect(link).to_have_count(1)
                        expect(link).to_have_attribute("hreflang", lang)
                        expect(link).not_to_have_text("")
                        for part in example_text[lang]:
                            expect(link.locator("..")).to_contain_text(part)
                        expect(page.locator("#task-example")).to_be_focused()
                        self.activate_focused_link_with_tab(link, max_tabs=2)
                        expect(page).to_have_url(root + guide + "#representative-test")
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                        expect(page.locator("#representative-test")).to_be_focused()
                        expect(page.locator("#representative-test")).to_be_in_viewport()
                        section = page.locator("#representative-test")
                        back = section.locator("a.representative-test-vision-example")
                        expect(back).to_have_attribute("href", GUIDE_ROOT + brief + "#task-example")
                        expect(back).to_have_attribute("hreflang", lang)
                        expect(back).not_to_have_text("")
                        self.activate_focused_link_with_tab(back, max_tabs=section.locator("a[href]").count())
                        expect(page).to_have_url(root + brief + "#task-example")
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("#task-example")).to_be_focused()
                        expect(page.locator("#case-title")).to_be_in_viewport()

    def test_homepage_stock_simulator_keeps_result_and_opens_local_spare_evidence(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        entry = {
            "en": "Stock until delivery", "pt-BR": "Estoque até a entrega", "es": "Existencias hasta la entrega",
            "fr": "Stock avant livraison", "de": "Bestand bis zur Lieferung",
        }
        calculator_name = lambda code: "app-network-batch73-oct03" + ("" if code == "en" else f"-{code}") + ".html"
        asset = "assets/field-calculators.js"
        page.route(root + asset, lambda route: route.fulfill(path=ROOT / asset, content_type="text/javascript"))
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            calculator = calculator_name(code)
            guide = f"storage-maintenance-briefing-2026{suffix}.html"
            for name in (calculator, guide):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            homepage = ORIGIN + ("/" if code == "en" else f"/{code}/")
            html = f'<a href="{root}{calculator}">{entry[lang]}</a>'
            page.route(homepage, lambda route, *, html=html: route.fulfill(
                body=html, content_type="text/html; charset=utf-8"))
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    code = lang[:2]
                    calculator = calculator_name(code)
                    guide = f"storage-maintenance-briefing-2026{suffix}.html"
                    page.goto(ORIGIN + ("/" if code == "en" else f"/{code}/"))
                    page.get_by_role("link", name=entry[lang], exact=True).press("Enter")
                    expect(page).to_have_url(root + calculator)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    controls = page.locator('#calculator [data-calculator="stock"]')
                    expect(controls.locator("input")).to_have_count(4)
                    output = controls.locator("output")
                    expect(output).to_have_attribute("data-state", "negative")
                    expect(output.locator("strong")).to_contain_text("19")
                    expect(output.locator("span")).to_have_text(output.get_attribute("data-negative").replace("{d}", "2"))
                    controls.locator("#v1").fill("4")
                    expect(output).to_have_attribute("data-state", "positive")
                    expect(output.locator("strong")).to_contain_text("16")
                    expect(output.locator("span")).to_have_text(output.get_attribute("data-positive").replace("{d}", "1"))
                    controls.get_by_role("button").press("Enter")
                    expect(controls.locator("#v0")).to_be_focused()
                    expect(output).to_have_attribute("data-state", "negative")
                    expect(output.locator("strong")).to_contain_text("19")
                    # The direct return opens a fresh calculator, not browser history.
                    controls.locator("#v1").fill("4")
                    expect(output.locator("strong")).to_contain_text("16")
                    link = page.locator(f'a[href="{GUIDE_ROOT}{guide}#spare-readiness"]')
                    expect(link).to_have_attribute("hreflang", lang)
                    self.activate_focused_link_with_tab(link, max_tabs=6)
                    expect(page).to_have_url(root + guide + "#spare-readiness")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#spare-readiness")).to_be_focused()
                    expect(page.locator('#spare-readiness h2')).to_be_in_viewport()
                    section = page.locator("#spare-readiness")
                    expect(section).to_contain_text("PART-B")
                    prior = section.locator('a[data-guide-section-return][href$="#define-request"]')
                    expect(prior).to_have_attribute("hreflang", lang)
                    back = section.locator('a[data-guide-section-follow-up]')
                    expect(back).to_have_attribute("hreflang", lang)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + calculator + "#calculator")
                    self.activate_focused_link_with_tab(back, max_tabs=2)
                    expect(page).to_have_url(root + calculator + "#calculator")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#calculator")).to_be_focused()
                    expect(controls.locator("#v1")).to_have_value("5")
                    expect(output).to_have_attribute("data-state", "negative")
                    expect(output.locator("strong")).to_contain_text("19")
                    expect(output.locator("span")).to_have_text(output.get_attribute("data-negative").replace("{d}", "2"))
                    page.keyboard.press("Tab")
                    expect(controls.locator("#v0")).to_be_focused()
                    expect(controls.locator("#v0")).to_be_in_viewport()

    def test_homepage_report_summary_leads_to_local_evidence_for_pending_test(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))
        summary_slug = "ai-document-summarizer"
        link_text = {
            "en": "Summarize the pending test",
            "pt-BR": "Resumir o teste pendente",
            "es": "Resumir la prueba pendiente",
            "fr": "Résumer le test en attente",
            "de": "Den ausstehenden Test zusammenfassen",
        }
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            summary_url = root + f"brief/{code}/{summary_slug}.html#task-example"
            homepage = ORIGIN + ("/" if lang == "en" else f"/{code}/")
            fixture = f'<a href="{summary_url}">{link_text[lang]}</a>'
            page.route(homepage, lambda route, *, fixture=fixture:
                       route.fulfill(body=fixture, content_type="text/html; charset=utf-8"))
            for slug in (summary_slug, "ai-document-search"):
                path = f"brief/{code}/{slug}.html"
                meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                rendered = layout.render(page=meta, site={"data": data})
                page.route(root + path, lambda route, *, body=rendered:
                           route.fulfill(body=body, content_type="text/html; charset=utf-8"))
            guide_name = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + guide_name, lambda route, *, name=guide_name: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    code = lang[:2]
                    filename = f"field-service-completion-pack-2026{suffix}.html"
                    target = f"{GUIDE_ROOT}{filename}#representative-test"
                    selector = f'#task-example a[href="{target}"]'
                    page.goto(root + f"brief/{code}/ai-document-search.html#task-example")
                    expect(page.locator(selector)).to_have_count(0)
                    page.goto(ORIGIN + ("/" if lang == "en" else f"/{code}/"))
                    page.get_by_role("link", name=link_text[lang], exact=True).press("Enter")
                    expect(page).to_have_url(root + f"brief/{code}/{summary_slug}.html#task-example")
                    expect(page.locator("#task-example")).to_be_focused()
                    expect(page.locator("#task-example [aria-current=step]")).to_have_count(1)
                    expect(page.locator(f'#task-example a[href$="cases-{code}.html#reports"]')).to_have_count(1)
                    link = page.locator(selector)
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", lang)
                    content = data["project_briefs"]["items"][summary_slug]["releaseHandoff"][code]
                    expect(link).to_have_text(content["label"])
                    expect(link.locator("..")).to_contain_text(content["note"])
                    link.press("Enter")
                    expect(page).to_have_url(ORIGIN + target)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#representative-test")).to_be_focused()
                    expect(page.locator("#representative-test-title")).to_be_in_viewport()
                    section = page.locator("#representative-test")
                    expect(section.locator(f'a[href$="cases-{code}.html#reports"]')).to_have_count(1)
                    back = section.locator(
                        f'a.representative-test-s7-summary[href="{GUIDE_ROOT}brief/{code}/{summary_slug}.html#task-example"]')
                    expect(back).to_have_attribute("hreflang", lang)
                    expect(back).to_contain_text("S7")
                    self.activate_focused_link_with_tab(back, max_tabs=section.locator("a[href]").count())
                    result = root + f"brief/{code}/{summary_slug}.html"
                    expect(page).to_have_url(result + "#task-example")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", result)
                    expect(page.locator("#task-example")).to_be_focused()
                    expect(page.locator("#case-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(page.locator(f'#task-example a[href$="cases-{code}.html#reports"]')).to_be_focused()

    def test_calibration_intake_keeps_unspecified_instrument_evidence_pending_at_390px(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        wording = {
            "en": ("responsible technician", "pending"),
            "pt-BR": ("responsável técnico", "pendente"),
            "es": ("responsable técnico", "pendiente"),
            "fr": ("responsable technique", "en suspens"),
            "de": ("technisch verantwortliche Person", "Punkt offen"),
        }
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                hub = f"app-network-operations-reliability-2026{suffix}.html"
                intake = f"app/network-field-service-showcase{suffix}.html"
                evidence = f"field-documentation-readiness{suffix}.html"
                for path in (hub, intake):
                    page.route(root + path, lambda route, *, filename=path: route.fulfill(
                        path=ROOT / filename, content_type="text/html; charset=utf-8"))
                page.goto(root + hub)
                page.locator(f'a[href="{intake}#service-intake"]').press("Enter")
                expect(page).to_have_url(root + intake + "#service-intake")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                selector = f'a[href="{GUIDE_ROOT}{evidence}#pedido-titulo"]'
                card = page.locator("#service-intake article").filter(has=page.locator(selector))
                link = card.locator(selector)
                expect(link).to_have_attribute("hreflang", lang)
                for piece in ("A07", "B14", *wording[lang]):
                    expect(card).to_contain_text(piece)
                link.press("Enter")
                expect(page).to_have_url(root + evidence + "#pedido-titulo")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator("#pedido-titulo")).to_be_focused()
                expect(page.locator("#pedido-titulo")).to_be_in_viewport()

    def test_field_industry_reference_opens_the_local_reader_resources_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        slug = "guide-industry-suites-showcase"
        archive = GUIDE_ROOT + "app/network-industry-suites-showcase.html"
        names = ("guide-ui", "collection_index", "field_calculators", "reading_notes",
                 "practice_cases", "practice_ui", "sectors", "project_topics")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        layout = Environment().from_string((ROOT / "_layouts/collection_reader.html").read_text(encoding="utf-8"))
        for asset, url, mime in (
            ("collection-reader.css", "collection-reader.css", "text/css"),
            ("preserve-reader-sections-v1.js", "preserve-reader-sections-v1.js?v=scroll-section-1", "text/javascript"),
        ):
            page.route(root + "assets/" + url, lambda route, *, asset=asset, mime=mime: route.fulfill(
                path=ROOT / "assets" / asset, content_type=mime))
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            home = "" if code == "en" else f"home-{code}.html"
            hub = f"app-network-operations-reliability-2026{suffix}.html"
            intake = f"app/network-field-service-showcase{suffix}.html"
            reader = f"read/{code}/{slug}.html"
            for path in (hub, intake):
                page.route(root + path, lambda route, *, path=path: route.fulfill(
                    path=ROOT / path, content_type="text/html; charset=utf-8"))
            meta = yaml.safe_load((ROOT / reader).read_text(encoding="utf-8").split("---")[1])
            rendered = layout.render(page=meta, site={"data": data})
            page.route(root + reader, lambda route, *, rendered=rendered: route.fulfill(
                body=rendered, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto(root + home + "#operations-reliability-2026")
                    page.locator(f'#operations-reliability-2026 a[href="{GUIDE_ROOT}{hub}"]').press("Enter")
                    expect(page).to_have_url(root + hub)
                    page.locator(f'a[href="{intake}#service-intake"]').press("Enter")
                    expect(page).to_have_url(root + intake + "#service-intake")
                    refs = page.locator("#network-references")
                    link = refs.locator(f'a[href="{GUIDE_ROOT}{reader}#projects"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(refs.locator(f'a[href$="{archive}"]')).to_have_count(0)
                    link.press("Enter")
                    expect(page).to_have_url(root + reader + "#projects")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + reader)
                    projects = page.locator("#projects")
                    expect(projects).to_be_focused()
                    expect(projects.locator("h2")).to_be_in_viewport()
                    expect(projects.locator("li")).to_have_count(47)
                    expect(page.locator(f'footer a[href="{archive}"][hreflang="en"]')).to_have_count(1)
                    page.keyboard.press("Tab")
                    expect(projects.locator("li a").first).to_be_focused()

    def test_recovery_access_review_opens_local_completion_report_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            planning = f"app-network-batch40-sept25{suffix}.html"
            guide = f"app-network-batch77-oct04{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for filename in (planning, guide, report):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + planning).status, 200)
                    page.locator('.guide-contents a[href="#planning-tools"]').press("Enter")
                    expect(page.locator("#planning-tools")).to_be_focused()
                    forward = page.locator(f'#planning-tools a[href="{root}{guide}#reliability"]')
                    expect(forward).to_have_attribute("hreflang", locale)
                    forward.press("Enter")
                    expect(page).to_have_url(root + guide + "#reliability")
                    expect(page.locator("#reliability")).to_be_focused()
                    action = page.locator(f'#reliability a[href="{GUIDE_ROOT}{report}#report"]')
                    expect(action).to_have_attribute("hreflang", locale)
                    scenario = action.locator("xpath=ancestor::article[1]")
                    expect(scenario).to_contain_text("RT-14")
                    expect(scenario).to_contain_text("200/200")
                    action.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()

    def test_recovery_evidence_language_switch_keeps_the_local_section_at_390px(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        pt_hub = "app-network-operations-reliability-2026-pt-br.html"
        readers = {lang: f"app-network-batch77-oct04{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        for path in (*readers.values(), pt_hub):
            page.route(root + path, lambda route, *, filename=path: route.fulfill(
                path=ROOT / filename, content_type="text/html; charset=utf-8"))
        page.goto(root + "home-pt.html#operations-reliability-2026")
        page.locator(f'#operations-reliability-2026 a[href="{GUIDE_ROOT}{pt_hub}"]').press("Enter")
        page.locator(f'a[href="{readers["pt-BR"]}#reliability"]').press("Enter")
        expect(page).to_have_url(root + readers["pt-BR"] + "#reliability")
        chain = ("pt-BR", "en", "es", "fr", "de", "pt-BR")
        region = page.locator("#reliability")
        for source, destination in zip(chain, chain[1:]):
            with self.subTest(source=source, destination=destination):
                local = region.locator(".recovery-section-languages")
                expect(local.get_by_role("link")).to_have_count(4)
                for lang, reader in readers.items():
                    if lang != source:
                        expect(local.locator(f'a[hreflang="{lang}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + reader + "#reliability")
                expect(page.locator(f'header nav.languages a[hreflang="{destination}"]')).to_have_attribute(
                    "href", GUIDE_ROOT + readers[destination])
                local.locator(f'a[hreflang="{destination}"]').press("Enter")
                expect(page).to_have_url(root + readers[destination] + "#reliability")
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + readers[destination])
                expect(page.locator("html")).to_have_attribute("lang", destination)
                expect(region).to_be_focused()
                expect(region.locator("h2")).to_be_in_viewport()
                expect(region.locator(f'a[href="{GUIDE_ROOT}cases-{destination[:2]}.html#restore"]')).to_be_visible()

    def test_operations_examples_language_links_preserve_context_at_390px(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        anchor = "#operations-worked-examples"
        hubs = {lang: f"app-network-operations-reliability-2026{suffix}.html"
                for lang, (suffix, _) in LOCALES.items()}
        for hub in hubs.values():
            page.route(root + hub, lambda route, *, path=hub: route.fulfill(
                path=ROOT / path, content_type="text/html; charset=utf-8"))
        page.goto(root + "home-pt.html#operations-reliability-2026")
        page.locator(f'#operations-reliability-2026 a[href="{GUIDE_ROOT}{hubs["pt-BR"]}"]').press("Enter")
        chain = ("pt-BR", "en", "es", "fr", "de", "pt-BR")
        for source, destination in zip(chain, chain[1:]):
            with self.subTest(source=source, destination=destination):
                region = page.locator(anchor)
                selector = region.locator(".operations-example-languages")
                expect(page.locator(f'main > p [aria-current="page"][lang="{source}"]')).to_have_count(1)
                expect(selector.get_by_role("link")).to_have_count(4)
                for lang, hub in hubs.items():
                    if lang != source:
                        expect(selector.locator(f'a[hreflang="{lang}"]')).to_have_attribute("href", hub + anchor)
                expect(page.locator(f'main > p a[hreflang="{destination}"]')).to_have_attribute(
                    "href", hubs[destination])
                selector.locator(f'a[hreflang="{destination}"]').press("Enter")
                expect(page).to_have_url(root + hubs[destination] + anchor)
                expect(page.locator("html")).to_have_attribute("lang", destination)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + hubs[destination])
                expect(region).to_be_focused()
                expect(region.locator("h2")).to_be_in_viewport()
                region.press("Tab")
                expect(region.locator("ul a").first).to_be_focused()

    def test_industry_operations_focuses_the_local_sensor_example_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        slug = "predictive-maintenance-ai"
        # Quality Vision has its own keyboard entry; Production Scheduling is unchanged.
        neighbor = "production-schedule-ai"
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))

        def tracked(name, mime):
            page.route(root + name, lambda route, *, path=ROOT / name: route.fulfill(
                path=path, content_type=mime + "; charset=utf-8"))

        for asset, mime in (("assets/project-brief.css", "text/css"),
                            ("assets/case-links.js", "text/javascript"),
                            ("assets/preserve-planning-paths-v2.js", "text/javascript")):
            tracked(asset, mime)

        for lang, (suffix, _) in LOCALES.items():
            code = "pt" if lang == "pt-BR" else lang
            industry = f"app/network-industry-planning{suffix}.html"
            hub = f"app-network-operations-reliability-2026{suffix}.html"
            brief = f"brief/{code}/{slug}.html"
            other = f"brief/{code}/{neighbor}.html"
            paths = "#planning-paths"
            worked = "#operations-worked-examples"
            anchor = "#task-example"
            incident = GUIDE_ROOT + f"app-network-batch57-sept27{suffix}.html#incident-evidence"
            for name in (industry, hub):
                tracked(name, "text/html")
            for name in (brief, other):
                meta = yaml.safe_load((ROOT / name).read_text(encoding="utf-8").split("---")[1])
                rendered = layout.render(page=meta, site={"data": data})
                page.route(root + name, lambda route, *, body=rendered: route.fulfill(
                    body=body, content_type="text/html; charset=utf-8"))
            with self.subTest(lang=lang, scope="neighbor"):
                page.goto(root + other + anchor)
                expect(page.locator(anchor)).to_have_count(1)
                self.assertIsNone(page.locator(anchor).get_attribute("tabindex"))
                expect(page.locator(anchor + " [data-operations-example-return]")).to_have_count(0)

            for width in (390, 1366):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": 768})
                    self.assertEqual(page.goto(root + industry + paths).status, 200)
                    operation = page.locator(f'{paths} a[href="{GUIDE_ROOT}{hub}{worked}"]')
                    old = page.locator(f'{paths} a[href="{incident}"]')
                    expect(operation).to_have_attribute("hreflang", lang)
                    old.press("Tab")
                    expect(operation).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + hub + worked)
                    expect(page.locator(worked)).to_be_focused()
                    sensor = page.locator(f'{worked} a[href="{GUIDE_ROOT}{brief}{anchor}"]')
                    expect(sensor).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(sensor).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + brief + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    example = page.locator(anchor)
                    expect(example).to_have_count(1)
                    expect(example).to_have_attribute("aria-labelledby", "case-title")
                    expect(example).to_have_attribute("tabindex", "-1")
                    expect(example).to_be_focused()
                    expect(example.locator("#case-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(example.locator(f'a.eyebrow[href^="{GUIDE_ROOT}cases-{code}.html#"]')).to_be_focused()

    def test_certificate_renewal_evidence_opens_local_report_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=completion-departure", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for lang, (suffix, _) in LOCALES.items():
            hub = f"app-network-operations-reliability-2026{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for name in (hub, report):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + hub + "#certificate-renewal-evidence").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    case = page.locator("#certificate-renewal-evidence")
                    expect(case).to_be_focused()
                    expect(case.locator("strong")).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    link = case.get_by_role("link")
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("data-certificate-renewal-report", "")
                    expect(link).to_have_attribute("href", report + "#report")
                    expect(link).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_operations_hub_curates_local_examples_and_returns_from_quality_inspection(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))
        for asset, mime in (("project-brief.css", "text/css"), ("case-links.js", "text/javascript")):
            page.route(root + f"assets/{asset}", lambda route, *, name=asset, kind=mime: route.fulfill(
                path=ROOT / f"assets/{name}", content_type=kind + "; charset=utf-8"))
        examples = (
            ("predictive-maintenance-ai", "#before-work"),
            ("quality-vision-inspector", "#representative-test"),
            ("ai-backup-recovery", "#before-closure"),
        )
        for width, height, selected_examples in ((390, 640, examples), (1366, 768, examples[1:])):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang):
                    code = lang[:2]
                    home = root if code == "en" else root + f"home-{code}.html"
                    hub = f"app-network-operations-reliability-2026{suffix}.html"
                    page.route(root + hub, lambda route, *, path=hub: route.fulfill(
                        path=ROOT / path, content_type="text/html; charset=utf-8"))
                    page.goto(home + "#operations-reliability-2026")
                    page.locator(f'#operations-reliability-2026 a[href="{GUIDE_ROOT}{hub}"]').press("Enter")
                    expect(page).to_have_url(root + hub)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#operations-worked-examples li")).to_have_count(3)
                    for slug, handoff in selected_examples:
                        path = f"brief/{code}/{slug}.html"
                        meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                        rendered = layout.render(page=meta, site={"data": data})
                        page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                            body=body, content_type="text/html; charset=utf-8"))
                        link = page.locator(f'#operations-worked-examples a[href="{GUIDE_ROOT}{path}#task-example"]')
                        expect(link).to_have_attribute("hreflang", lang)
                        if slug == "quality-vision-inspector":
                            previous = page.locator('#operations-worked-examples a[href$="/predictive-maintenance-ai.html#task-example"]')
                            previous.focus()
                            page.keyboard.press("Tab")
                        elif slug == "ai-backup-recovery":
                            page.goto(root + hub + "#operations-worked-examples")
                            expect(page.locator("#operations-worked-examples")).to_be_focused()
                            for _ in range(3):
                                page.keyboard.press("Tab")
                        else:
                            link.focus()
                        expect(link).to_be_focused()
                        link.press("Enter")
                        expect(page).to_have_url(root + path + "#task-example")
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator(f'#task-example a[href$="{handoff}"]')).to_be_in_viewport()
                        if slug in ("quality-vision-inspector", "ai-backup-recovery"):
                            example = page.locator("#task-example")
                            expect(example).to_be_focused()
                            expect(example).to_be_in_viewport()
                            expect(example).to_have_css("outline-style", "solid")
                            for next_link in (".eyebrow", f'a[href$="{handoff}"]', "[data-operations-example-return]"):
                                page.keyboard.press("Tab")
                                expect(example.locator(next_link)).to_be_focused()
                            back = example.locator("[data-operations-example-return]")
                            expect(back).to_have_attribute("hreflang", lang)
                            expect(back).to_have_attribute("href", GUIDE_ROOT + hub + "#operations-worked-examples")
                            page.keyboard.press("Enter")
                            expect(page).to_have_url(root + hub + "#operations-worked-examples")
                            expect(page.locator("html")).to_have_attribute("lang", lang)
                            expect(page.locator("#operations-worked-examples")).to_be_focused()
                            page.goto(root + hub)
                        else:
                            page.go_back()
                            expect(page).to_have_url(root + hub)

    def test_restore_data_gap_opens_the_local_closure_checklist(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy", "project_map", "collection_index")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        env = Environment()
        brief_layout = env.from_string((ROOT / "_layouts/project_brief.html").read_text(encoding="utf-8"))
        case_layout = env.from_string((ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                code = lang[:2]
                entry = f"cases-{code}.html"
                brief = f"brief/{code}/ai-backup-recovery.html"
                guide = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                for path, layout in ((entry, case_layout), (brief, brief_layout)):
                    meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                    rendered = layout.render(page=meta, site={"data": data})
                    page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                        body=body, content_type="text/html; charset=utf-8"))
                infrastructure = f"app-network-batch77-oct04{suffix}.html"
                page.route(root + infrastructure, lambda route, *, path=infrastructure: route.fulfill(
                    path=ROOT / path, content_type="text/html; charset=utf-8"))
                for width, height in ((390, 640), (1366, 768)):
                    with self.subTest(width=width, height=height):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto(root + infrastructure + "#reliability")
                        expect(page.locator("#reliability")).to_be_focused()
                        old = page.locator(f'#reliability a[href="{GUIDE_ROOT}{entry}#restore"]')
                        details = page.locator("#reliability a[data-recovery-data-gap]")
                        expect(details).to_have_attribute("href", GUIDE_ROOT + brief + "#task-example")
                        expect(details).to_have_attribute("hreflang", lang)
                        self.assertTrue(page.evaluate(
                            "() => document.documentElement.scrollWidth === document.documentElement.clientWidth"))
                        old.focus()
                        page.keyboard.press("Tab")
                        expect(details).to_be_focused()
                        expect(details).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + brief + "#task-example")
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("#task-example")).to_be_focused()
                page.set_viewport_size({"width": 390, "height": 640})
                page.goto(root + entry + "#restore")
                page.locator(f'#restore a[href^="{GUIDE_ROOT}{brief}"]').press("Enter")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + brief)
                link = page.locator(f'#task-example a[href="{GUIDE_ROOT}{guide}#before-closure"]')
                expect(link).to_have_attribute("hreflang", lang)
                for value in ("14", "13", "20", "15"):
                    expect(link.locator("..")).to_contain_text(value)
                link.press("Enter")
                expect(page).to_have_url(root + guide + "#before-closure")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator("#before-closure")).to_be_focused()
                expect(page.locator("#before-closure")).to_be_in_viewport()

    def test_legacy_catalog_resource_link_has_focus_and_opens_the_current_locale_at_390px(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        legacy = "CATALOG-NAVIGATION.html"
        source = (ROOT / "CATALOG-NAVIGATION.md").read_text(encoding="utf-8")
        # Pages renders the historical Markdown; keep its literal links in the offline fixture.
        page.route(root + legacy, lambda route: route.fulfill(
            body=source, content_type="text/html; charset=utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                name = f"catalog-navigation{suffix}.html"
                page.route(root + name, lambda route, *, file=ROOT / name: route.fulfill(
                    path=file, content_type="text/html; charset=utf-8"))
                fragment = f"resource-path-{lang[:2]}"
                page.goto("about:blank")
                page.goto(root + legacy + "#" + fragment)
                link = page.locator(f"a#{fragment}")
                expect(link).to_be_focused()
                expect(link).to_have_attribute("lang", lang)
                expect(link).to_have_attribute("hreflang", lang)
                expect(link).to_have_attribute("href", root + name + "#" + fragment)
                link.press("Enter")
                expect(page).to_have_url(root + name + "#" + fragment)
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator(f"section#{fragment}")).to_be_focused()

    def test_catalog_resource_section_stays_in_focus_and_opens_the_local_collection_at_390px(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        helper = "assets/preserve-catalog-resource-path.js"
        page.route(root + helper + "?v=translated-collections",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        collection = "CATALOG-PRODUCTIVITY-REVIEW.html"
        # Pages renders the tracked Markdown to .html. Serve its authored HTML
        # headings in the offline browser rather than requiring a generated file.
        collection_source = (ROOT / "CATALOG-PRODUCTIVITY-REVIEW.md").read_text(encoding="utf-8")
        page.route(root + collection, lambda route: route.fulfill(
            body=collection_source, content_type="text/html; charset=utf-8"))
        for suffix, _ in LOCALES.values():
            name = f"catalog-navigation{suffix}.html"
            page.route(root + name, lambda route, *, path=ROOT / name: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
        langs = list(LOCALES)
        for current, dest in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(current=current, destination=dest):
                source = f"catalog-navigation{LOCALES[current][0]}.html"
                target = f"catalog-navigation{LOCALES[dest][0]}.html"
                page.goto("about:blank")
                page.goto(root + source + "#resource-path-" + current[:2])
                expect(page.locator("#resource-path-" + current[:2])).to_be_focused()
                language = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{dest}"]')
                expect(language).to_have_attribute("href", GUIDE_ROOT + target + "#resource-path-" + dest[:2])
                language.press("Enter")
                expect(page).to_have_url(root + target + "#resource-path-" + dest[:2])
                expect(page.locator("html")).to_have_attribute("lang", dest)
                section = page.locator("#resource-path-" + dest[:2])
                expect(section).to_be_focused()
                page.goto(root + target + "#source-records-" + dest[:2])
                other_language = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{current}"]')
                expect(other_language).to_have_attribute("href", GUIDE_ROOT + source)
                page.goto(root + target + "#resource-path-" + dest[:2])
                card = section.locator(f'a[href="{root}{collection}#workflow-{dest[:2]}"]')
                expect(card).to_have_attribute("hreflang", dest)
                card.press("Enter")
                expect(page).to_have_url(root + collection + "#workflow-" + dest[:2])
                expect(page.locator("#workflow-" + dest[:2])).to_be_in_viewport()

    def test_datacenter_rack_readiness_returns_to_quote_with_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            catalog = f"catalog-navigation{suffix}.html"
            request = f"datacenter-service-request-guide-2026{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            for filename in (catalog, request, handoff):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            lane = "#field-ticket-" + locale[:2]
            quote = "#prepare-quote"
            rack = "#rack-readiness-title"
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + catalog + lane).status, 200)
                    catalog_link = page.locator(f'{lane} a[href="{root}{request}"]')
                    expect(catalog_link).to_have_attribute("hreflang", locale)
                    catalog_link.press("Enter")
                    expect(page).to_have_url(root + request)
                    page.locator(f'.guide-contents a[href="{quote}"]').press("Enter")
                    expect(page.locator(quote)).to_be_focused()
                    forward = page.locator(f'{quote} a[href="{root}{handoff}{rack}"]')
                    expect(forward).to_have_attribute("hreflang", locale)
                    forward.press("Enter")
                    expect(page).to_have_url(root + handoff + rack)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(rack)).to_be_focused()
                    expect(page.locator(rack)).to_be_in_viewport()
                    back = page.locator("#rack-site-readiness [data-rack-quote-return]")
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("hreflang", locale)
                    back.press("Enter")
                    expect(page).to_have_url(root + request + quote)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(quote)).to_be_focused()
                    expect(page.locator("#prepare-quote-title")).to_be_in_viewport()

    def test_rack_readiness_opens_local_departure_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            handoff = f"field-visit-handoff-2026{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for filename in (handoff, report):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + handoff + "#rack-readiness-title").status, 200)
                    expect(page.locator("#rack-readiness-title")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    link = page.locator("#rack-site-readiness [data-rack-departure-example]")
                    expect(link).to_have_attribute("href", report + "#departure-example-title")
                    expect(link).to_have_attribute("hreflang", locale)
                    postponed = page.locator("#rack-site-readiness a[href$='#rescheduled-installation']")
                    postponed.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#departure-example-title")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    heading = page.locator("#departure-example-title")
                    expect(heading).to_be_focused()
                    expect(heading).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(page.locator("[data-departure-acceptance-evidence]")).to_be_focused()

    def test_catalog_field_visit_language_preserves_section_and_next_tab(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-catalog-resource-path.js"
        page.route(root + helper + "?v=translated-collections",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        names = {locale: f"catalog-navigation{suffix}.html"
                 for locale, (suffix, _) in LOCALES.items()}
        for name in names.values():
            page.route(root + name, lambda route, *, path=ROOT / name:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        locales = list(LOCALES)
        for current, target in zip(locales, locales[1:] + locales[:1]):
            first = "#field-ticket-" + current[:2]
            second = "#field-ticket-" + target[:2]
            datacenter = f"datacenter-service-request-guide-2026{LOCALES[target][0]}.html"
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(current=current, target=target, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + names[current]).status, 200)
                    page.locator(f'.guide-contents a[href="{first}"]').press("Enter")
                    expect(page.locator(first)).to_be_focused()
                    selector = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{target}"]')
                    expect(selector).to_have_attribute("href", GUIDE_ROOT + names[target] + second)
                    selector.press("Enter")
                    expect(page).to_have_url(root + names[target] + second)
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator(second)).to_be_focused()
                    expect(page.locator(second + "-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    guide = page.locator(f'{second} a[href="{root}{datacenter}"]')
                    expect(guide).to_have_attribute("hreflang", target)
                    expect(guide).to_be_focused()
                    page.goto(root + names[target] + "#field-ticket-unlisted")
                    reverse = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{current}"]')
                    expect(reverse).to_have_attribute("href", GUIDE_ROOT + names[current])

    def test_asset_return_receipt_opens_local_rma_example_by_keyboard(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT

        for lang, (suffix, _) in LOCALES.items():
            filename = f"asset-return-verification-guide{suffix}.html"
            guide = base + filename
            rma = ORIGIN + "/zion-ai-rma-tracker/" + (f"index{suffix}.html" if suffix else "")
            page.route(guide, lambda route, *, file=ROOT / filename: route.fulfill(
                path=file, content_type="text/html; charset=utf-8"))
            for asset, mime in (("network-guides.css", "text/css"), ("preserve-return-guide-v2.js", "text/javascript")):
                page.route(base + "assets/" + asset, lambda route, *, file=ROOT / "assets" / asset, mime=mime:
                           route.fulfill(path=file, content_type=mime + "; charset=utf-8"))
            # The RMA project publishes independently. Model its verified heading and guide link,
            # without requesting production pages in CI.
            page.route(rma, lambda route, *, lang=lang, guide=guide: route.fulfill(
                body=f'<!doctype html><html lang="{lang}"><main><h2 id="rma-example" tabindex="-1">RMA example</h2><a href="{guide}" id="asset-return-guide">Asset return guide</a></main></html>',
                content_type="text/html; charset=utf-8"))

            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    # Reset after the previous viewport's return; a hash-only navigation has no HTTP response.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(guide + "#split-custody").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#split-custody")
                    expect(section).to_be_focused()
                    expected = rma + "#rma-example"
                    target = section.locator(f'a[href="{expected.removeprefix(ORIGIN)}"]')
                    expect(target).to_have_count(1)
                    expect(page.locator('a[href^="/zion-ai-rma-tracker/"]')).to_have_count(1)
                    expect(target).to_have_attribute("hreflang", lang)
                    links = section.locator("a")
                    expect(links).to_have_count(9)
                    ticket_anchor = "dois-chamados" if lang == "pt-BR" else "two-tickets"
                    expect(links.nth(6)).to_have_attribute("href", GUIDE_ROOT + f"field-service-completion-pack-2026{suffix}.html#{ticket_anchor}")
                    expect(links.nth(5)).to_have_attribute("href", expected.removeprefix(ORIGIN))
                    # The original receipt and RMA links still occupy the first six positions.
                    expect(links.nth(7)).to_have_attribute("href", GUIDE_ROOT + f"app/network-industry-planning{suffix}.html#logistics-shift-handoff")
                    for index in range(6):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(target).to_be_focused()
                    expect(target).to_be_in_viewport()
                    self.assertTrue(target.evaluate(
                        "link => link.getBoundingClientRect().left >= 0 && link.getBoundingClientRect().right <= innerWidth"))
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(expected)
                    expect(page.locator("#rma-example")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    page.keyboard.press("Tab")
                    expect(page.locator("#asset-return-guide")).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide)
                    print(f"{lang} {width}px: both receipt and return keyboard routes passed")

    def test_split_custody_and_two_ticket_example_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            custody = f"asset-return-verification-guide{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            anchor = "dois-chamados" if locale == "pt-BR" else "two-tickets"
            for filename in (custody, report):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + custody + "#split-custody").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#split-custody")
                    expect(section).to_be_focused()
                    links = section.get_by_role("link")
                    expect(links).to_have_count(9)
                    expect(links.nth(2)).to_have_attribute("href", GUIDE_ROOT + report + "#report")
                    expect(links.nth(7)).to_have_attribute("href", GUIDE_ROOT + f"app/network-industry-planning{suffix}.html#logistics-shift-handoff")
                    for index in range(7):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(links.nth(6)).to_have_attribute("href", GUIDE_ROOT + report + "#" + anchor)
                    expect(links.nth(6)).to_have_attribute("hreflang", locale)
                    expect(links.nth(6)).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#" + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#" + anchor)).to_be_focused()
                    example = page.locator(f'section[aria-labelledby="{anchor}"]')
                    actions = example.get_by_role("link")
                    expect(actions).to_have_count(5)
                    expect(actions.nth(4)).to_have_attribute("href", "#shared-ticket-time")
                    expect(actions.nth(4)).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(actions.nth(index)).to_be_focused()
                    back = example.locator("a[data-independent-return-evidence]")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("href", GUIDE_ROOT + custody + "#split-custody")
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + custody + "#split-custody")
                    expect(section).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(links.first).to_be_focused()

    def test_logistics_shift_and_split_custody_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            handoff = f"app/network-industry-planning{suffix}.html"
            custody = f"asset-return-verification-guide{suffix}.html"
            for filename in (handoff, custody):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + handoff + "#logistics-shift-handoff").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    shift = page.locator("#logistics-shift-handoff")
                    expect(shift).to_be_focused()
                    actions = shift.get_by_role("link")
                    expect(actions).to_have_count(7)
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()
                    page.keyboard.press("Tab")
                    target = actions.nth(1)
                    expect(target).to_be_focused()
                    expect(target).to_have_attribute("href", GUIDE_ROOT + custody + "#split-custody")
                    expect(target).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + custody + "#split-custody")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    split = page.locator("#split-custody")
                    expect(split).to_be_focused()
                    links = split.get_by_role("link")
                    expect(links).to_have_count(9)
                    for index in range(8):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    back = links.nth(7)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + handoff + "#logistics-shift-handoff")
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#logistics-shift-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(shift).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()

    def test_split_custody_written_evidence_request_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            returns = f"asset-return-verification-guide{suffix}.html"
            request = f"field-documentation-readiness{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            for name in (returns, request, report):
                page.route(root + name, lambda route, *, filename=name: route.fulfill(
                    path=ROOT / filename, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + report + "#report").status, 200)
                    receipt = page.locator(f'#report a[href="{GUIDE_ROOT}{returns}#split-custody"]')
                    expect(receipt).to_have_attribute("hreflang", locale)
                    receipt.press("Enter")
                    expect(page).to_have_url(root + returns + "#split-custody")
                    expect(page.locator("#split-custody")).to_be_focused()
                    rows = page.locator("#split-custody tbody tr")
                    expect(rows).to_have_count(4)
                    expect(rows.nth(2).locator('th[scope="row"]')).to_have_text(
                        {"en":"Later update for item B","pt":"Atualização posterior do item B",
                         "es":"Actualización posterior del artículo B",
                         "fr":"Mise à jour ultérieure pour l’article B",
                         "de":"Spätere Meldung zu Artikel B"}[locale[:2]])
                    link = page.locator(f'#split-custody a[href="{GUIDE_ROOT}{request}#pedido-titulo"]')
                    expect(link).to_have_attribute("hreflang", locale)
                    link.press("Enter")
                    expect(page).to_have_url(root + request + "#pedido-titulo")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pedido-titulo")).to_be_focused()
                    back = page.locator('#pedido .field-documentation-custody-return')
                    expect(back).to_have_attribute("hreflang", locale)
                    back.press("Enter")
                    expect(page).to_have_url(root + returns + "#split-custody")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#split-custody")).to_be_focused()
                    expect(page.locator("#split-custody-title")).to_be_in_viewport()

    def test_pending_acceptance_and_departure_examples_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        filenames = {
            locale: (f"app-network-operations-evidence-checklist-2026{suffix}.html",
                     f"field-service-completion-pack-2026{suffix}.html")
            for locale, (suffix, _) in LOCALES.items()
        }
        for paths in filenames.values():
            for filename in paths:
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (checklist, report) in filenames.items():
                with self.subTest(width=width, locale=locale):
                    pending_url = root + checklist + "#acceptance-pending-example"
                    departure_href = report + "#departure-example-title"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(pending_url).status, 200)
                    pending = page.locator("#acceptance-pending-example")
                    expect(pending).to_be_focused()
                    expect(pending).to_be_in_viewport()
                    to_departure = page.locator(f'a[href="{departure_href}"][hreflang="{locale}"]')
                    page.keyboard.press("Tab")
                    expect(to_departure).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + departure_href)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    departure = page.locator("#departure-example-title")
                    expect(departure).to_be_focused()
                    expect(departure).to_be_in_viewport()
                    to_pending = page.locator('article[aria-labelledby="departure-example-title"] '
                                              '[data-departure-acceptance-evidence]')
                    expect(to_pending).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(to_pending).to_be_focused()
                    expect(to_pending).to_be_in_viewport()
                    self.assertNotEqual(to_pending.evaluate("(el) => getComputedStyle(el).outlineStyle"), "none")
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(pending_url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(pending).to_be_focused()
                    expect(pending).to_be_in_viewport()

    def test_departure_is_not_acceptance_stays_focused_across_languages_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=completion-departure",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for suffix, _ in LOCALES.values():
            filename = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        langs = list(LOCALES)
        anchor = "#departure-example-title"
        for lang, dest in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(lang=lang, destination=dest):
                suffix, target_suffix = LOCALES[lang][0], LOCALES[dest][0]
                checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                source = f"field-service-completion-pack-2026{suffix}.html"
                target = f"field-service-completion-pack-2026{target_suffix}.html"
                page.goto("about:blank")
                self.assertEqual(page.goto(root + checklist + "#before-closure").status, 200)
                page.locator(f'a[href="{source}{anchor}"]').press("Enter")
                expect(page).to_have_url(root + source + anchor)
                expect(page.locator(anchor)).to_be_focused()
                language = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{dest}"]')
                expect(language).to_have_attribute("href", target + anchor)
                language.press("Enter")
                expect(page).to_have_url(root + target + anchor)
                expect(page.locator("html")).to_have_attribute("lang", dest)
                expect(page.locator(anchor)).to_be_focused()
                expect(page.locator(anchor)).to_be_in_viewport()

    def test_pos_quantity_example_language_switch_preserves_the_worked_section(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=completion-departure", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        for suffix, _ in LOCALES.values():
            name = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + name, lambda route, *, path=ROOT / name: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
        langs = list(LOCALES)
        anchor = "#pos-dual-barcode-test"
        for width, height in ((390, 640), (1366, 768)):
            for locale, destination in zip(langs, langs[1:] + langs[:1]):
                with self.subTest(locale=locale, destination=destination, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = f"field-service-completion-pack-2026{LOCALES[locale][0]}.html"
                    target = f"field-service-completion-pack-2026{LOCALES[destination][0]}.html"
                    self.assertEqual(page.goto(root + source + anchor).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(anchor)).to_be_focused()
                    language = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]')
                    expect(language).to_have_attribute("href", target + anchor)
                    language.press("Enter")
                    expect(page).to_have_url(root + target + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", destination)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor)).to_have_css("outline-style", "solid")
                    expect(page.locator(anchor + " li")).to_have_count(4)
                    expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", root + target)
                    back = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{locale}"]')
                    expect(back).to_have_attribute("href", source + anchor)
                    back.press("Enter")
                    expect(page).to_have_url(root + source + anchor)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    page.locator(anchor + ' a[href="#report"]').press("Enter")
                    expect(page).to_have_url(root + source + "#report")
                    expect(page.locator("#report")).to_be_focused()
                    expect(language).to_have_attribute("href", target)
                    page.goto(root + source + anchor + "-extra")
                    expect(language).to_have_attribute("href", target)

    def test_storage_and_completion_language_switch_retain_both_worked_sections(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=storage-execution-evidence",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        page.route(root + helper + "?v=completion-departure",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for suffix, _ in LOCALES.values():
            for stem in ("storage-maintenance-briefing-2026", "field-service-completion-pack-2026"):
                name = f"{stem}{suffix}.html"
                page.route(root + name, lambda route, *, name=name: route.fulfill(path=ROOT / name))
        langs = list(LOCALES)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, destination in zip(langs, langs[1:] + langs[:1]):
                with self.subTest(width=width, locale=locale, destination=destination):
                    suffix, target_suffix = LOCALES[locale][0], LOCALES[destination][0]
                    storage = root + f"storage-maintenance-briefing-2026{suffix}.html"
                    nested = root + f"field-service-completion-pack-2026{suffix}.html"
                    translated = root + f"field-service-completion-pack-2026{target_suffix}.html"
                    return_url = root + f"storage-maintenance-briefing-2026{target_suffix}.html"
                    page.goto(storage + "#client-review")
                    page.locator('#client-review a[href$="#representative-test"]').press("Enter")
                    expect(page).to_have_url(nested + "#representative-test")
                    expect(page.locator("#representative-test")).to_be_focused()
                    language = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]')
                    expect(language).to_have_attribute("href", translated.split("/")[-1] + "#representative-test")
                    language.press("Enter")
                    expect(page).to_have_url(translated + "#representative-test")
                    expect(page.locator("html")).to_have_attribute("lang", destination)
                    expect(page.locator("#representative-test")).to_be_focused()
                    page.locator("#representative-test a.storage-client-review").press("Enter")
                    expect(page).to_have_url(return_url + "#client-review")
                    expect(page.locator("#client-review")).to_be_focused()
                    original_language = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{locale}"]')
                    expect(original_language).to_have_attribute(
                        "href", GUIDE_ROOT + storage.split("/")[-1] + "#client-review")
                    original_language.press("Enter")
                    expect(page).to_have_url(storage + "#client-review")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#client-review")).to_be_focused()
                    expect(page.locator('head link[rel="canonical"]')).to_have_attribute("href", storage)
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, destination in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(locale=locale, destination=destination):
                suffix = LOCALES[locale][0]
                destination_suffix = LOCALES[destination][0]
                source = root + f"field-service-completion-pack-2026{suffix}.html"
                target = root + f"field-service-completion-pack-2026{destination_suffix}.html"
                page.goto("about:blank")
                page.goto(source + "#report")
                page.locator('#report a[href="#partial-verification"]').press("Enter")
                expect(page).to_have_url(source + "#partial-verification")
                expect(page.locator("#partial-verification")).to_be_focused()
                expect(page.locator("#partial-verification-title")).to_be_in_viewport()
                page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]').press("Enter")
                expect(page).to_have_url(target + "#partial-verification")
                expect(page.locator("#partial-verification")).to_be_focused()
                expect(page.locator("#partial-verification li")).to_have_count(3)
                page.locator('#partial-verification a[href="#report"]').press("Enter")
                expect(page).to_have_url(target + "#report")
                expect(page.locator("#report")).to_be_focused()
        page.goto(root + "storage-maintenance-briefing-2026-pt-br.html#practice")
        expect(page.locator('nav[data-field-guide-fragment] a[hreflang="en"]')).to_have_attribute(
            "href", GUIDE_ROOT + "storage-maintenance-briefing-2026.html")
        page.goto(root + "field-service-completion-pack-2026.html#report")
        expect(page.locator('nav[data-field-guide-fragment] a[hreflang="pt-BR"]')).to_have_attribute(
            "href", "field-service-completion-pack-2026-pt-br.html")

    def test_catalog_incident_evidence_preserves_keyboard_position_in_the_next_locale(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=incident-evidence", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        for suffix, _ in LOCALES.values():
            for family in ("catalog-navigation", "app-network-batch57-sept27"):
                name = f"{family}{suffix}.html"
                page.route(root + name, lambda route, *, source=ROOT / name:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
        langs = list(LOCALES)
        for locale, dest in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(locale=locale, translated=dest):
                suffix, translated = LOCALES[locale][0], LOCALES[dest][0]
                path = f"app-network-batch57-sept27{suffix}.html"
                localized = f"app-network-batch57-sept27{translated}.html"
                key = "operational-planning-" + locale.split("-")[0]
                self.assertEqual(page.goto(root + f"catalog-navigation{suffix}.html#" + key).status, 200)
                section = "#incident-evidence"
                forward = page.locator(f'#{key} a[href$="{path}{section}"]')
                expect(forward).to_have_attribute("hreflang", locale)
                forward.press("Enter")
                expect(page).to_have_url(root + path + section)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator(section)).to_be_focused()
                switch = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{dest}"]')
                expect(switch).to_have_attribute("href", GUIDE_ROOT + localized + section)
                switch.press("Enter")
                expect(page).to_have_url(root + localized + section)
                expect(page.locator("html")).to_have_attribute("lang", dest)
                expect(page.locator(section)).to_be_focused()
                expect(page.locator(section + "-title")).to_be_in_viewport()

    def test_home_change_guide_switches_locale_without_losing_change_rules(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for suffix, _ in LOCALES.values():
            filename = f"app-network-batch57-sept27{suffix}.html"
            page.route(root + filename, lambda route, *, path=ROOT / filename:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=incident-evidence", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        locales = list(LOCALES)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, dest in zip(locales, locales[1:] + locales[:1]):
                with self.subTest(width=width, locale=lang, translated=dest):
                    home = root + ("" if lang == "en" else f"home-{lang[:2]}.html")
                    dest_home = root + ("" if dest == "en" else f"home-{dest[:2]}.html")
                    filename = f"app-network-batch57-sept27{LOCALES[lang][0]}.html"
                    translated = f"app-network-batch57-sept27{LOCALES[dest][0]}.html"
                    # The prior round trip may already have returned to this URL.
                    # Start a fresh document to observe a real HTTP response.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(home + "#operations-reliability-2026").status, 200)
                    page.locator(".change-stop-home-example").press("Enter")
                    expect(page).to_have_url(root + filename + "#controlled-change")
                    expect(page.locator("#controlled-change")).to_be_focused()
                    switch = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{dest}"]')
                    expect(switch).to_have_attribute("href", GUIDE_ROOT + translated + "#controlled-change")
                    switch.press("Enter")
                    expect(page).to_have_url(root + translated + "#controlled-change")
                    expect(page.locator("html")).to_have_attribute("lang", dest)
                    expect(page.locator("head link[rel=canonical]")).to_have_attribute("href", root + translated)
                    expect(page.locator("#controlled-change")).to_be_focused()
                    page.locator('#controlled-change a[href$="#operations-reliability-2026"]').press("Enter")
                    expect(page).to_have_url(dest_home + "#operations-reliability-2026")
                    expect(page.locator("#operations-reliability-2026")).to_be_focused()
        page.goto(root + "app-network-batch57-sept27-pt-br.html#practice")
        switch = page.locator('nav[data-field-guide-fragment] a[hreflang="es"]')
        expect(switch).to_have_attribute("href", GUIDE_ROOT + "app-network-batch57-sept27-es.html")
        page.locator('a[href="#controlled-change"]').press("Enter")
        expect(switch).to_have_attribute("href", GUIDE_ROOT + "app-network-batch57-sept27-es.html#controlled-change")
        page.locator('a[href="#practice"]').press("Enter")
        expect(switch).to_have_attribute("href", GUIDE_ROOT + "app-network-batch57-sept27-es.html")

    def test_analytics_and_mining_link_the_local_sample_coverage_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=analytics-coverage", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        locale_order = list(LOCALES)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    suffix_analytics = "-pt" if locale == "pt-BR" else suffix
                    analytics = root + f"app-network-ai-data-analytics-2026{suffix_analytics}.html"
                    mining_file = f"mining-sample-planning-guide{suffix}.html"
                    mining = root + mining_file
                    page.route(mining, lambda route, *, path=ROOT / mining_file:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    self.assertEqual(page.goto(analytics).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("header [data-analytics-scope]")).to_be_visible()
                    expect(page.locator("main .card h3")).to_have_count(6)
                    page.locator("[data-analytics-example]").press("Enter")
                    expect(page).to_have_url(analytics + "#metric-coverage")
                    expect(page.locator("#metric-coverage")).to_be_focused()
                    link = page.locator("[data-sample-coverage-guide]")
                    expect(link).to_have_attribute("hreflang", locale)
                    link.press("Enter")
                    expect(page).to_have_url(mining + "#sample-coverage")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#sample-coverage")
                    expect(section).to_be_focused()
                    expect(section).to_contain_text("4/6")
                    back = section.locator('a[href$="#metric-coverage"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", locale)
                    back.press("Enter")
                    expect(page).to_have_url(analytics + "#metric-coverage")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#metric-coverage")).to_be_focused()
                    if width == 390:
                        alternate = locale_order[(locale_order.index(locale) + 1) % len(locale_order)]
                        translated_suffix = "-pt" if alternate == "pt-BR" else LOCALES[alternate][0]
                        translated = root + f"app-network-ai-data-analytics-2026{translated_suffix}.html#metric-coverage"
                        language = page.locator(f'nav.langbar a[lang="{alternate}"]')
                        expect(language).to_have_attribute("href", translated)
                        language.press("Enter")
                        expect(page).to_have_url(translated)
                        expect(page.locator("html")).to_have_attribute("lang", alternate)
                        expect(page.locator("#metric-coverage")).to_be_focused()


    def test_diagnostic_uses_local_baseline_cost_tool_and_network(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale in LOCALES:
                with self.subTest(width=width, locale=locale):
                    code = locale[:2]
                    prefix = "/" if code == "en" else f"/{code}/"
                    filename = "app-network-operations-diagnostic-2026" + ("" if code == "en" else f"-{code}") + ".html"
                    guide = root + filename
                    home = root + ("" if code == "en" else f"home-{code}.html")
                    page.route(guide, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("[data-diagnostic-availability]")).to_be_visible()
                    expect(page.locator('a[href*="ops-diagnostic-sprint"]')).to_have_count(0)
                    expect(page.locator("[data-diagnostic-cost-tool]")).to_have_attribute("href", prefix + "roi-calc/")
                    expect(page.locator("[data-diagnostic-cost-tool]")).to_have_attribute("hreflang", locale)
                    page.locator("[data-diagnostic-baseline]").press("Enter")
                    expect(page).to_have_url(guide + "#diagnostic-baseline-title")
                    expect(page.locator("#diagnostic-baseline-title")).to_be_focused()
                    local_home = page.locator("[data-diagnostic-network]")
                    expect(local_home).to_have_attribute("hreflang", locale)
                    local_home.press("Enter")
                    expect(page).to_have_url(home)
                    expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_start_here_pilot_readiness_opens_local_cost_and_rework_examples(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    pilot = f"app-to-pilot-paths-2026{suffix}.html#pilot-unit-cost-example"
                    diagnostic_suffix = "-pt" if locale == "pt-BR" else suffix
                    diagnostic = f"app-network-operations-diagnostic-2026{diagnostic_suffix}.html"
                    page.route(root + diagnostic, lambda route, *, path=diagnostic: route.fulfill(
                        path=ROOT / path, content_type="text/html; charset=utf-8"))
                    page.goto(ORIGIN + GUIDES[locale] + "#pilot-readiness-step")
                    heading = page.locator("#pilot-readiness-step")
                    expect(heading).to_be_focused()
                    cost_link = page.locator("[data-start-here-pilot-unit-cost]")
                    expect(cost_link).to_have_attribute("href", GUIDE_ROOT + pilot)
                    expect(cost_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(page.locator('article:has(#pilot-readiness-step) a').first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator('article:has(#pilot-readiness-step) a[href$="#pilot-readiness-gap"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(cost_link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + pilot)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pilot-unit-cost-example")).to_be_focused()
                    expect(page.locator("#pilot-unit-cost-title")).to_be_in_viewport()
                    page.locator("#pilot-unit-cost-example [data-pilot-rework-example]").press("Enter")
                    expect(page).to_have_url(root + diagnostic + "#diagnostic-rework-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#diagnostic-rework-example")).to_be_focused()
                    page.locator("#diagnostic-rework-example [data-diagnostic-rework-pilot]").press("Enter")
                    expect(page).to_have_url(root + pilot)
                    expect(page.locator("#pilot-unit-cost-example")).to_be_focused()

    def test_pilot_cost_example_has_a_keyboard_round_trip_from_local_contents(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        anchor = "#pilot-unit-cost-example"
        contents = "#pilot-contents"
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                local = root + f"app-to-pilot-paths-2026{suffix}.html"
                page.goto(local)
                page.locator(f'{contents} a[href="{anchor}"]').press("Enter")
                expect(page).to_have_url(local + anchor)
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator(anchor)).to_be_focused()
                expect(page.locator("#pilot-unit-cost-title")).to_be_in_viewport()
                page.locator(f'{anchor} a[href="{contents}"]').press("Enter")
                expect(page).to_have_url(local + contents)
                expect(page.locator(contents)).to_be_focused()
                expect(page.locator(f'{contents} h2')).to_be_in_viewport()
                page.keyboard.press("Tab")
                expect(page.locator(f"{contents} a").first).to_be_focused()

    def test_diagnostic_rework_companion_preserves_example_and_opens_local_pilot_cost(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        anchor = "#diagnostic-rework-example"
        hub = "app-network-operations-reliability-2026-pt-br.html"
        scope = {
            lang: ("app-network-operations-diagnostic-2026" + ("" if lang == "en" else f"-{lang[:2]}") + ".html",
                   f"app-to-pilot-paths-2026{suffix}.html")
            for lang, (suffix, _) in LOCALES.items()
        }
        for path in (hub, *(item[0] for item in scope.values())):
            page.route(root + path, lambda route, *, path=path: route.fulfill(
                path=ROOT / path, content_type="text/html; charset=utf-8"))
        page.goto(root + hub)
        page.locator(f'a[href="{scope["pt-BR"][0]}#diagnostic-baseline-title"]').press("Enter")
        page.locator("[data-diagnostic-rework-shortcut]").press("Enter")
        expect(page).to_have_url(root + scope["pt-BR"][0] + anchor)
        chain = ("pt-BR", "en", "es", "fr", "de", "pt-BR")
        for source, destination in zip(chain, chain[1:]):
            with self.subTest(source=source, destination=destination):
                region = page.locator(anchor)
                expect(region).to_be_focused()
                expect(region.locator("h2")).to_be_in_viewport()
                for figure in ("20", "22", "15", "23"):
                    expect(region.locator("[data-diagnostic-rework-case]")).to_contain_text(figure)
                cost_path = ("/" if source == "en" else f"/{source[:2]}/") + "roi-calc/"
                expect(region.locator("[data-diagnostic-rework-cost]")).to_have_attribute("href", cost_path)
                expect(region.locator("[data-diagnostic-rework-pilot]")).to_have_attribute(
                    "href", GUIDE_ROOT + scope[source][1] + "#pilot-unit-cost-example")
                languages = region.locator(".diagnostic-rework-languages")
                expect(languages.get_by_role("link")).to_have_count(4)
                alternate = languages.locator(f'a[hreflang="{destination}"]')
                expect(alternate).to_have_attribute("href", scope[destination][0] + anchor)
                alternate.press("Enter")
                expect(page).to_have_url(root + scope[destination][0] + anchor)
                expect(page.locator("html")).to_have_attribute("lang", destination)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + scope[destination][0])
        page.locator(anchor + " [data-diagnostic-rework-pilot]").press("Enter")
        expect(page).to_have_url(root + scope["pt-BR"][1] + "#pilot-unit-cost-example")
        expect(page.locator("#pilot-unit-cost-example")).to_be_focused()
        expect(page.locator("#pilot-unit-cost-title")).to_be_in_viewport()

    def test_diagnostic_guide_opens_local_free_questionnaire_without_promising_delivery(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        labels = {
            "en": "Open the free questionnaire",
            "pt-BR": "Abrir o questionário gratuito",
            "es": "Abrir el cuestionario gratuito",
            "fr": "Ouvrir le questionnaire gratuit",
            "de": "Kostenlosen Fragebogen öffnen",
        }
        for lang in LOCALES:
            suffix = "" if lang == "en" else "-" + lang[:2]
            source = f"app-network-operations-diagnostic-2026{suffix}.html"
            path = "/discovery/" if lang == "pt-BR" else f"/{lang}/discovery/"
            page.route(root + source, lambda route, *, filename=source: route.fulfill(
                path=ROOT / filename, content_type="text/html; charset=utf-8"))
            # Verify navigation only; the real questionnaire is not accessed or submitted in CI.
            page.route(ORIGIN + path, lambda route, *, code=lang: route.fulfill(
                content_type="text/html; charset=utf-8",
                body=f'<html lang="{code}"><main id="dq" tabindex="-1">Discovery fixture</main></html>'))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator(".disc")
                    cta = section.get_by_role("link", name=labels[lang], exact=True)
                    expect(cta).to_have_count(1)
                    expect(cta).to_have_attribute("href", ORIGIN + path + "#dq")
                    expect(cta).to_have_attribute("hreflang", lang)
                    cta.focus()
                    expect(cta).to_be_focused()
                    expect(cta).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + path + "#dq")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#dq")).to_be_focused()

    def test_diagnostic_footer_labels_source_language_and_returns_to_local_operations_card(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        page.set_viewport_size({"width": 390, "height": 640})
        source_notice = {"en": "English", "pt-BR": "em inglês", "es": "en inglés",
                         "fr": "en anglais", "de": "auf Englisch"}
        for lang, (suffix, _) in LOCALES.items():
            with self.subTest(lang=lang):
                code = lang[:2]
                home = "" if code == "en" else f"home-{code}.html"
                entry = root + home + "#operations-reliability-2026"
                hub = f"app-network-operations-reliability-2026{suffix}.html"
                diagnostic = "app-network-operations-diagnostic-2026" + ("" if code == "en" else f"-{code}") + ".html"
                for file in (hub, diagnostic):
                    page.route(root + file, lambda route, *, name=file: route.fulfill(
                        path=ROOT / name, content_type="text/html; charset=utf-8"))
                page.goto(entry)
                page.locator(f'#operations-reliability-2026 a[href="{GUIDE_ROOT}{hub}"]').press("Enter")
                page.locator(f'a[href="{diagnostic}#diagnostic-baseline-title"]').press("Enter")
                expect(page).to_have_url(root + diagnostic + "#diagnostic-baseline-title")
                expect(page.locator("html")).to_have_attribute("lang", lang)
                for filename in ("SPOTLIGHT-operations-diagnostic-2026.md", "APPS_INDEX-BATCH116-OPS.md"):
                    source = page.locator(f'a[data-diagnostic-source][href$="/{filename}"]')
                    expect(source).to_have_attribute("hreflang", "en")
                    expect(source).to_contain_text(source_notice[lang])
                    expect(source).not_to_have_text("Spotlight doc")
                    expect(source).not_to_have_text("Batch rollup")
                footer = page.locator("footer a[data-diagnostic-footer-network]")
                expect(footer).to_have_attribute("hreflang", lang)
                footer.press("Enter")
                expect(page).to_have_url(entry)
                expect(page.locator("html")).to_have_attribute("lang", lang)
                expect(page.locator("#operations-reliability-2026")).to_be_focused()
                expect(page.locator("#operations-reliability-heading")).to_be_in_viewport()
                # Check both viewport sizes without opening the institutional or source links.
                for width, height in ((390, 640), (1366, 768)):
                    with self.subTest(width=width):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + diagnostic + "#diagnostic-baseline-title").status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        institution = ORIGIN if code == "en" else f"{ORIGIN}/{code}/"
                        links = page.locator("main > p:last-child > a")
                        footer_links = page.locator("footer a")
                        expect(links).to_have_count(4)
                        expect(footer_links).to_have_count(2)
                        closing = links.nth(1)
                        institutional_footer = footer_links.first
                        for link in (closing, institutional_footer):
                            expect(link).to_have_attribute("href", institution)
                            expect(link).to_have_attribute("hreflang", lang)
                        links.first.press("Tab")
                        expect(closing).to_be_focused()
                        for link in (links.nth(2), links.nth(3), institutional_footer, footer):
                            page.keyboard.press("Tab")
                            expect(link).to_be_focused()
                        expect(footer).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(entry)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator("#operations-reliability-2026")).to_be_focused()
                        expect(page.locator("#operations-reliability-heading")).to_be_in_viewport()
                page.set_viewport_size({"width": 390, "height": 640})

    def test_calculator_guide_opens_the_local_fixed_staffing_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        repo = "https://github.com/Zion-support/it-staffing-calculator"
        for locale, (suffix, _) in LOCALES.items():
            guide_file = f"app-network-batch40-sept25{suffix}.html"
            people_file = f"app-network-batch78-oct04{suffix}.html"
            guide = root + guide_file
            checklist = root + people_file + "#people-planning"
            page.route(guide, lambda route, *, path=ROOT / guide_file: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
            filename = "" if locale == "en" else f"index-{locale.lower()}.html"
            target = f"{ORIGIN}/it-staffing-calculator/{filename}"
            # The separately published app has this native heading; no app calls or inputs.
            page.route(target, lambda route, *, locale=locale: route.fulfill(
                body=f'<html lang="{locale}"><h2 id="staffing-example" tabindex="-1">Example</h2></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    page.locator('a[href="#planning-tools"]').press("Enter")
                    section = page.locator("#planning-tools")
                    expect(section).to_be_focused()
                    card = section.locator('a[href*="/it-staffing-calculator/"]')
                    source_link = section.locator(f'a[href="{repo}"]')
                    old_checklist = section.locator(f'a[href="{checklist.removeprefix(ORIGIN)}"]')
                    expect(card).to_have_count(1)
                    expect(card).to_have_attribute("href", target + "#staffing-example")
                    expect(card).to_have_attribute("hreflang", locale)
                    for _ in range(section.locator("a").count()):
                        page.keyboard.press("Tab")
                        if card.evaluate("(link) => link === document.activeElement"):
                            break
                    expect(card).to_be_focused()
                    expect(card).to_be_in_viewport()
                    for action in (source_link, old_checklist):
                        page.keyboard.press("Tab")
                        expect(action).to_be_focused()
                    for action in (source_link, card):
                        page.keyboard.press("Shift+Tab")
                        expect(action).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target + "#staffing-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#staffing-example")).to_be_focused()

    def test_calculator_guide_opens_the_local_recovery_planner_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        repo = "https://github.com/Zion-support/rto-rpo-planner"
        for locale, (suffix, _) in LOCALES.items():
            guide_file = f"app-network-batch40-sept25{suffix}.html"
            restore_file = f"app-network-batch77-oct04{suffix}.html"
            guide, restore = root + guide_file, root + restore_file
            for url, filename in ((guide, guide_file), (restore, restore_file)):
                page.route(url, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            filename = "" if locale == "en" else f"index-{locale.lower()}.html"
            planner = f"{ORIGIN}/rto-rpo-planner/{filename}"
            # The standalone app lives in a separate repository. No app calls or inputs.
            page.route(planner, lambda route, *, locale=locale: route.fulfill(
                body=f'<html lang="{locale}"><h1 id="planner-title" tabindex="-1">Planner</h1></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                page.set_viewport_size({"width": width, "height": height})
                for path, fragment in ((planner, "planner-title"), (restore, "reliability")):
                    with self.subTest(locale=locale, width=width, destination=fragment):
                        # A failed destination must not turn the next case into a same-document load.
                        page.goto("about:blank")
                        response = page.goto(guide + "#planning-tools")
                        self.assertIsNotNone(response)
                        self.assertEqual(response.status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        section = page.locator("#planning-tools")
                        expect(section).to_be_focused()
                        calc = section.locator('a[href*="/rto-rpo-planner/"]')
                        expect(calc).to_have_count(1)
                        expect(calc).to_have_attribute("href", planner + "#planner-title")
                        expect(calc).to_have_attribute("hreflang", locale)
                        for _ in range(section.locator("a").count()):
                            page.keyboard.press("Tab")
                            if calc.evaluate("(link) => link === document.activeElement"):
                                break
                        expect(calc).to_be_focused()
                        expect(calc).to_be_in_viewport()
                        if path == restore:
                            for href in (repo, restore + "#reliability"):
                                page.keyboard.press("Tab")
                                expect(section.locator(f'a[href="{href}"]')).to_be_focused()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(path + "#" + fragment)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator("#" + fragment)).to_be_focused()

    def test_manual_workload_home_example_opens_local_cost_tool_and_returns(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    homepage = "" if not suffix else f"home-{locale[:2]}.html"
                    home_url = root + homepage + "#operational-planning-collection"
                    filename = f"app-network-batch40-sept25{suffix}.html"
                    guide = root + filename
                    calc = ORIGIN + ("/" if locale == "en" else f"/{locale[:2]}/") + "roi-calc/"
                    page.route(guide, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    self.assertEqual(page.goto(home_url).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    card = page.locator("#operational-planning-collection")
                    for number in ("30", "12", "6"):
                        expect(card.locator("p")).to_contain_text(number)
                    original = card.locator('.card-links a[href$="operational-planning-tools.html"]')
                    example = card.locator(".manual-workload-home-example")
                    expect(example).to_have_attribute("hreflang", locale)
                    expect(card).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(original).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(example).to_be_focused()
                    expect(example).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide + "#manual-workload-cost")
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", guide)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    tools = page.locator("#planning-tools article#manual-workload-cost")
                    expect(tools).to_have_count(1)
                    expect(tools).to_be_focused()
                    expect(tools).to_have_accessible_name(tools.locator("h3").inner_text())
                    expect(tools.locator("h3")).to_be_in_viewport()
                    manual = tools.locator(f'a[href="{calc}"]')
                    expect(manual).to_have_count(1)
                    expect(manual).to_have_attribute("hreflang", locale)
                    back = tools.locator(f'a[href="{GUIDE_ROOT}{homepage}#operational-planning-collection"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(manual).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(home_url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(card).to_be_focused()

    def test_form_builder_guide_handoff_returns_to_the_local_home_card(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    homepage = "" if not suffix else f"home-{locale[:2]}.html"
                    home_url = root + homepage + "#form-builder-planning"
                    filename = f"form-builder-planning-guide{suffix}.html"
                    guide = root + filename
                    page.route(guide, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    self.assertEqual(page.goto(home_url).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    card = page.locator("#form-builder-planning")
                    forward = card.locator(f'a[href="{GUIDE_ROOT}{filename}#request-to-completion"]')
                    expect(forward).to_have_count(1)
                    forward.press("Enter")
                    expect(page).to_have_url(guide + "#request-to-completion")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#request-to-completion")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(section.locator('a[href$="/ai-form-builder/"]')).to_have_count(1)
                    report = section.locator('a[href*="field-service-completion-pack"][href$="#report"]')
                    back = section.locator(f'a[href="{GUIDE_ROOT}{homepage}#form-builder-planning"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", locale)
                    report.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(home_url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(card).to_be_focused()

    def test_postponed_rack_installation_opens_local_exercise_with_keyboard_return(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    request = f"datacenter-service-request-guide-2026{suffix}.html"
                    handoff = f"field-visit-handoff-2026{suffix}.html"
                    for filename in (request, handoff):
                        page.route(root + filename, lambda route, *, path=ROOT / filename:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + request + "#prepare-quote").status, 200)
                    page.locator('#prepare-quote a[href$="#rack-readiness-title"]').press("Enter")
                    expect(page).to_have_url(root + handoff + "#rack-readiness-title")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    heading = page.locator("#rack-readiness-title")
                    expect(heading).to_be_focused()
                    rack = page.locator("#rack-site-readiness")
                    rack.locator('a[href$="/discovery/#dq"]').press("Tab")
                    forward = rack.locator(f'a[href="{request}#rescheduled-installation"]')
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + request + "#rescheduled-installation")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    exercise = page.locator("#rescheduled-installation")
                    expect(exercise).to_be_focused()
                    expect(exercise.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(exercise.locator("tbody tr")).to_have_count(4)
                    page.keyboard.press("Tab")
                    back = exercise.locator("a[data-guide-section-return]")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#rack-readiness-title")
                    expect(heading).to_be_focused()

    def test_field_handoff_serial_mismatch_disclosure_is_local_and_keyboard_accessible(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(locale=locale, width=width):
                    handoff = f"field-visit-handoff-2026{suffix}.html"
                    document = f"field-documentation-readiness{suffix}.html"
                    for name in (handoff, document):
                        page.route(root + name, lambda route, *, name=name:
                                   route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + handoff + "#stop-title").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    prior = page.locator('aside[aria-labelledby="stop-title"] a[href$="#define-request"]')
                    expect(prior).to_have_attribute("hreflang", locale)
                    expect(page.locator('input[type="checkbox"]')).to_have_count(12)
                    expect(page.locator('input[type="checkbox"]:checked')).to_have_count(0)
                    original_count = page.locator("#count").inner_text()
                    panel = page.locator("#replacement-serial-mismatch")
                    summary = panel.locator("summary")
                    written = panel.locator('a[href$="#pedido-titulo"]')
                    prior.press("Tab")
                    expect(summary).to_be_focused(timeout=1200)
                    expect(summary).to_be_in_viewport()
                    expect(written).to_be_hidden()
                    page.keyboard.press("Space")
                    expect(summary).to_be_focused()
                    expect(panel.locator("details[open]")).to_have_count(1)
                    expect(panel.locator("ol li")).to_have_count(3)
                    expect(panel).to_contain_text("DEMO-041")
                    expect(panel).to_contain_text("DEMO-014")
                    page.keyboard.press("Enter")
                    expect(written).to_be_hidden()
                    page.keyboard.press("Enter")
                    expect(written).to_be_visible()
                    expect(written).to_have_attribute("hreflang", locale)
                    expect(page.locator("#count")).to_have_text(original_count)
                    expect(page.locator('input[type="checkbox"]:checked')).to_have_count(0)
                    page.keyboard.press("Tab")
                    expect(written).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + document + "#pedido-titulo")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pedido-titulo")).to_be_focused()

    def test_field_handoff_keeps_both_worked_examples_when_switching_languages(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=handoff-worked-examples",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        names = {lang: f"field-visit-handoff-2026{suffix}.html" for lang, (suffix, _) in LOCALES.items()}
        for filename in names.values():
            page.route(root + filename, lambda route, *, source=ROOT / filename:
                       route.fulfill(path=source, content_type="text/html; charset=utf-8"))
        langs = list(names)
        examples = ("#replacement-serial-mismatch", "#rented-equipment-site-change")
        mapped = (*examples, "#sample-handoff")
        ordinary = ("", "#main", "#rented-equipment-site-change-extra")
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for current, next_lang in zip(langs, langs[1:] + langs[:1]):
                for fragment in (*mapped, *ordinary):
                    with self.subTest(width=width, current=current, next_lang=next_lang, fragment=fragment):
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + names[current] + fragment).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", current)
                        if fragment in mapped:
                            expect(page.locator(fragment)).to_be_focused()
                        target = root + names[next_lang] + (fragment if fragment in mapped else "")
                        link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{next_lang}"]')
                        expect(link).to_have_attribute("href", target)
                        link.press("Shift+Tab")
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(target)
                        expect(page.locator("html")).to_have_attribute("lang", next_lang)
                        if fragment in mapped:
                            heading = fragment + "-title" if fragment in examples else fragment
                            expect(page.locator(fragment)).to_be_focused()
                            expect(page.locator(heading)).to_be_in_viewport()
                        else:
                            self.assertEqual(page.evaluate("document.activeElement.tagName"), "BODY")
                        expect(page.locator('input[type="checkbox"]')).to_have_count(12)
                        expect(page.locator('input[type="checkbox"]:checked')).to_have_count(0)
                        expect(page.locator('#replacement-serial-mismatch details[open]')).to_have_count(0)

    def test_catalog_mining_sample_language_switch_keeps_the_focused_section(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=mining-sample-coverage", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        samples = {lang: f"mining-sample-planning-guide{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        catalogs = {lang: f"catalog-navigation{suffix}.html"
                    for lang, (suffix, _) in LOCALES.items()}
        for name in (*samples.values(), *catalogs.values()):
            page.route(root + name, lambda route, *, name=name:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
        languages = list(LOCALES)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for source, target in zip(languages, languages[1:] + languages[:1]):
                with self.subTest(width=width, source=source, target=target):
                    page.goto("about:blank")
                    section = "#sample-coverage"
                    entry = "#resource-path-" + source[:2]
                    self.assertEqual(page.goto(root + catalogs[source] + entry).status, 200)
                    expect(page.locator(entry)).to_be_focused()
                    forward = page.locator(f'{entry} a[href$="{samples[source]}{section}"]')
                    expect(forward).to_have_attribute("hreflang", source)
                    forward.press("Enter")
                    expect(page).to_have_url(root + samples[source] + section)
                    expect(page.locator(section)).to_be_focused()
                    for lang, guide in samples.items():
                        expect(page.locator(f'nav.languages a[hreflang="{lang}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + guide + section)
                    lang_switch = page.locator(f'nav.languages a[hreflang="{target}"]')
                    lang_switch.press("Enter")
                    expect(page).to_have_url(root + samples[target] + section)
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator(section)).to_be_focused()
                    expect(page.locator(section + " h2")).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + samples[target])
                    back_fragment = "#resource-path-" + target[:2]
                    back = page.locator(f'{section} a[href$="{catalogs[target]}{back_fragment}"]')
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("hreflang", target)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + catalogs[target] + back_fragment)
                    expect(page.locator(back_fragment)).to_be_focused()
                    for fragment in ("", "#practice", "#unknown-sample-section"):
                        page.goto(root + samples[source] + fragment)
                        expect(lang_switch).to_have_attribute("href", GUIDE_ROOT + samples[target])
                        lang_switch.press("Enter")
                        expect(page).to_have_url(root + samples[target])
                        expect(page.locator("html")).to_have_attribute("lang", target)
                        expect(page.locator(section)).not_to_be_focused()

    def test_storage_spare_language_switch_keeps_the_exact_focused_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=storage-execution-evidence", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        storage = {lang: f"storage-maintenance-briefing-2026{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        scope = {lang: f"datacenter-service-request-guide-2026{suffix}.html"
                 for lang, (suffix, _) in LOCALES.items()}
        for name in (*storage.values(), *scope.values()):
            page.route(root + name, lambda route, *, name=name:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
        languages = list(storage)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for source, target in zip(languages, languages[1:] + languages[:1]):
                with self.subTest(width=width, source=source, target=target):
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + scope[source] + "#define-request").status, 200)
                    page.locator('#define-request a[href$="#spare-readiness"]').press("Enter")
                    expect(page).to_have_url(root + storage[source] + "#spare-readiness")
                    expect(page.locator("#spare-readiness")).to_be_focused()
                    for code, path in storage.items():
                        choice = page.locator(f'nav.languages a[hreflang="{code}"]')
                        expect(choice).to_have_attribute("href", GUIDE_ROOT + path + "#spare-readiness")
                    page.locator(f'nav.languages a[hreflang="{target}"]').press("Enter")
                    expect(page).to_have_url(root + storage[target] + "#spare-readiness")
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator("#spare-readiness")).to_be_focused()
                    expect(page.locator("#spare-readiness h2")).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + storage[target])
                    page.keyboard.press("Tab")
                    back = page.locator("#spare-readiness a[data-guide-section-return]")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("hreflang", target)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + scope[target] + "#define-request")
                    expect(page.locator("#define-request")).to_be_focused()

    def test_storage_execution_evidence_language_switch_retains_checklist(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=storage-execution-evidence", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        storage = {lang: f"storage-maintenance-briefing-2026{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        documentation = {lang: f"field-documentation-readiness{suffix}.html"
                         for lang, (suffix, _) in LOCALES.items()}
        for name in (*storage.values(), *documentation.values()):
            page.route(root + name, lambda route, *, name=name:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))
        languages = list(storage)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for source, target in zip(languages, languages[1:] + languages[:1]):
                with self.subTest(width=width, source=source, target=target):
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + documentation[source] + "#photo-restriction").status, 200)
                    evidence = page.locator("#photo-restriction")
                    expect(evidence).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(evidence.locator('a[href$="#report"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    onward = evidence.locator('a[href$="#execution-evidence"]')
                    expect(onward).to_be_focused()
                    expect(onward).to_have_attribute("hreflang", source)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage[source] + "#execution-evidence")
                    expect(page.locator("#execution-evidence")).to_be_focused()
                    for code, path in storage.items():
                        expect(page.locator(f'nav.languages a[hreflang="{code}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + path + "#execution-evidence")
                    page.locator(f'nav.languages a[hreflang="{target}"]').press("Enter")
                    expect(page).to_have_url(root + storage[target] + "#execution-evidence")
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator("#execution-evidence")).to_be_focused()
                    expect(page.locator("#execution-evidence h2")).to_be_in_viewport()
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + storage[target])
                    page.keyboard.press("Tab")
                    report = page.locator('#execution-evidence a[href$="#report"]')
                    expect(report).to_be_focused()
                    expect(report).to_have_attribute("hreflang", target)
                    page.locator('.guide-contents a[href="#practice"]').press("Enter")
                    expect(page).to_have_url(root + storage[target] + "#practice")
                    for code, path in storage.items():
                        expect(page.locator(f'nav.languages a[hreflang="{code}"]')).to_have_attribute(
                            "href", GUIDE_ROOT + path)

    def test_datacenter_spare_readiness_round_trips_to_local_equipment_scope(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    scope_file = f"datacenter-service-request-guide-2026{suffix}.html"
                    spare_file = f"storage-maintenance-briefing-2026{suffix}.html"
                    for filename in (scope_file, spare_file):
                        page.route(root + filename, lambda route, *, path=ROOT / filename:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    scope_url = root + scope_file + "#define-request"
                    self.assertEqual(page.goto(scope_url).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    scope = page.locator("#define-request")
                    forward = scope.locator(f'a[href="{GUIDE_ROOT}{spare_file}#spare-readiness"]')
                    scope.locator('a[href*="form-builder-planning-guide"][href$="#practice"]').press("Tab")
                    return_to_request = scope.locator(
                        f'a[href="{GUIDE_ROOT}form-builder-planning-guide{suffix}.html#request-to-completion"]')
                    expect(return_to_request).to_be_focused()
                    expect(return_to_request).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + spare_file + "#spare-readiness")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#spare-readiness")
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(example.locator("caption")).to_contain_text("SR-24")
                    expect(example.locator("tbody tr")).to_have_count(3)
                    expect(example.locator("tbody tr").last).to_contain_text("PART-B")
                    back = example.locator("a[data-guide-section-return]")
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(scope_url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(scope).to_be_focused()

    def test_service_request_contents_focus_the_local_practice_section(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    filename = f"datacenter-service-request-guide-2026{suffix}.html"
                    guide = root + filename
                    page.route(guide, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(guide + "#main").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#main")).to_be_focused()
                    toc = page.locator(".guide-contents a")
                    expect(toc).to_have_count(5)
                    for index, fragment in enumerate(
                        ("define-request", "prepare-quote", "rescheduled-installation",
                         "review-handoff", "practice")
                    ):
                        expect(toc.nth(index)).to_have_attribute("href", "#" + fragment)
                        page.keyboard.press("Tab")
                        expect(toc.nth(index)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide + "#practice")
                    section = page.locator("#practice")
                    expect(section).to_be_focused()
                    expect(section.locator("#practice-title")).to_be_in_viewport()
                    code = locale[:2]
                    expected = [f"{GUIDE_ROOT}practice/field-{code}.html#batch67-sept27"]
                    if locale == "pt-BR":
                        expected.insert(0, "/pt/guias/preparar-chamado-de-campo/#modelo")
                    links = section.locator("a")
                    expect(links).to_have_count(len(expected))
                    for index, href in enumerate(expected):
                        expect(links.nth(index)).to_have_attribute("href", href)
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                        expect(links.nth(index)).to_be_in_viewport()


    def test_form_builder_contents_focus_the_local_worked_examples(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    homepage = "" if not suffix else f"home-{locale[:2]}.html"
                    filename = f"form-builder-planning-guide{suffix}.html"
                    guide = root + filename
                    page.route(guide, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + homepage + "#form-builder-planning").status, 200)
                    page.locator("#form-builder-planning").locator(
                        f'a[href="{GUIDE_ROOT}{filename}#request-to-completion"]'
                    ).press("Enter")
                    expect(page).to_have_url(guide + "#request-to-completion")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    for fragment, link_selector in (
                        ("tray-fit", 'a[href$="/ai-form-builder/"]'),
                        ("return-intake", 'a[href*="asset-return-verification-guide"][href$="#rental-kit"]'),
                    ):
                        page.locator(f'.guide-contents a[href="#{fragment}"]').press("Enter")
                        expect(page).to_have_url(guide + "#" + fragment)
                        section = page.locator(f"#{fragment}")
                        expect(section).to_be_focused()
                        expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                        next_link = section.locator(link_selector)
                        expect(next_link).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(next_link).to_be_focused()
                        expect(next_link).to_be_in_viewport()

    def test_form_builder_and_field_intake_round_trip_from_the_network_card(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    home = "" if locale == "en" else f"home-{locale[:2]}.html"
                    form = f"form-builder-planning-guide{suffix}.html"
                    field = f"app/network-field-service-showcase{suffix}.html"
                    for filename in (form, field):
                        page.route(root + filename, lambda route, *, path=ROOT / filename:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + home + "#form-builder-planning").status, 200)
                    form_anchor, field_anchor = "#request-to-completion", "#service-intake"
                    page.locator("#form-builder-planning").locator(
                        f'a[href="{GUIDE_ROOT}{form}{form_anchor}"]'
                    ).press("Enter")
                    expect(page).to_have_url(root + form + form_anchor)
                    expect(page.locator(form_anchor)).to_be_focused()
                    forward = page.locator(f'{form_anchor} a[href="{GUIDE_ROOT}{field}{field_anchor}"]')
                    expect(forward).to_have_attribute("hreflang", locale)
                    forward.press("Enter")
                    expect(page).to_have_url(root + field + field_anchor)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(field_anchor)).to_be_focused()
                    back = page.locator(f'{field_anchor} a[href="{GUIDE_ROOT}{form}{form_anchor}"]')
                    expect(back).to_have_attribute("hreflang", locale)
                    back.press("Enter")
                    expect(page).to_have_url(root + form + form_anchor)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(form_anchor)).to_be_focused()
                    expect(page.locator(form_anchor).get_by_role("heading", level=2)).to_be_in_viewport()

    def test_form_builder_approved_scope_opens_the_local_written_change_template_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            form = f"form-builder-planning-guide{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            for name in (form, handoff):
                page.route(root + name, lambda route, *, path=ROOT / name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(width=width, locale=locale):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + form + "#request-to-completion").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#request-to-completion")
                    expect(section).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(section.locator('a[href$="/ai-form-builder/"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(section.locator('a[href$="#define-request"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    change = section.locator('a[href$="#scope-change-message"]')
                    expect(change).to_have_attribute("href", GUIDE_ROOT + handoff + "#scope-change-message")
                    expect(change).to_have_attribute("hreflang", locale)
                    expect(change).to_be_focused()
                    expect(change).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#scope-change-message")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#scope-change-message")).to_be_focused()
                    links = page.locator("#scope-change-example a[href]")
                    expect(links).to_have_count(5)
                    expected = (
                        f"field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example",
                        f"field-service-completion-pack-2026{suffix}.html#report",
                        GUIDE_ROOT + f"supplier-coverage.html#confirmed-quote-{locale[:2]}",
                        GUIDE_ROOT + f"datacenter-service-request-guide-2026{suffix}.html#review-handoff",
                        GUIDE_ROOT + form + "#request-to-completion",
                    )
                    for index, href in enumerate(expected):
                        link = links.nth(index)
                        expect(link).to_have_attribute("href", href)
                        expect(link).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                    back = links.last
                    expect(back).to_have_attribute("data-scope-change-request-return", "")
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + form + "#request-to-completion")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_form_builder_language_switch_keeps_the_exact_example(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=form-builder-starting-point",
                   lambda route: route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        guides = {locale: f"form-builder-planning-guide{suffix}.html"
                  for locale, (suffix, _) in LOCALES.items()}
        for filename in guides.values():
            page.route(root + filename, lambda route, *, path=ROOT / filename:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        govtech = {lang: f"app-network-batch79-oct05{suffix}.html"
                   for lang, (suffix, _) in LOCALES.items()}
        for filename in govtech.values():
            page.route(root + filename, lambda route, *, path=ROOT / filename:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            locales = list(guides)
            for locale, destination in zip(locales, locales[1:] + locales[:1]):
                with self.subTest(width=width, locale=locale, destination=destination):
                    start = "#starting-point"
                    page.goto(root + govtech[locale] + "#services")
                    expect(page.locator("#services")).to_be_focused()
                    intake = page.locator(f'#services a[href="{GUIDE_ROOT}{guides[locale]}{start}"]')
                    expect(intake).to_have_attribute("hreflang", locale)
                    intake.press("Enter")
                    expect(page).to_have_url(root + guides[locale] + start)
                    expect(page.locator(start)).to_be_focused()
                    switch = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{destination}"]')
                    expect(switch).to_have_attribute("href", GUIDE_ROOT + guides[destination] + start)
                    switch.press("Enter")
                    expect(page).to_have_url(root + guides[destination] + start)
                    expect(page.locator("html")).to_have_attribute("lang", destination)
                    expect(page.locator(start)).to_be_focused()
                    expect(page.locator(start + " h2")).to_be_in_viewport()
                    expect(page.locator(start + " tbody tr")).to_have_count(4)
                    homepage = "" if locale == "en" else f"home-{locale[:2]}.html"
                    self.assertEqual(page.goto(root + homepage + "#form-builder-planning").status, 200)
                    first = "request-to-completion"
                    page.locator("#form-builder-planning").locator(
                        f'a[href="{GUIDE_ROOT}{guides[locale]}#{first}"]'
                    ).press("Enter")
                    current, target = locale, destination
                    for fragment in (first, "tray-fit", "return-intake"):
                        if fragment != first:
                            page.locator(f'.guide-contents a[href="#{fragment}"]').press("Enter")
                        expect(page).to_have_url(root + guides[current] + "#" + fragment)
                        section = page.locator(f"#{fragment}")
                        expect(section).to_be_focused()
                        nav_link = page.locator(f'nav[data-field-guide-fragment] a[hreflang="{target}"]')
                        expect(nav_link).to_have_attribute("href", GUIDE_ROOT + guides[target] + "#" + fragment)
                        nav_link.press("Enter")
                        expect(page).to_have_url(root + guides[target] + "#" + fragment)
                        expect(page.locator("html")).to_have_attribute("lang", target)
                        expect(section).to_be_focused()
                        expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                        expect(page.locator('head link[rel="canonical"]')).to_have_attribute(
                            "href", root + guides[target]
                        )
                        current, target = target, current
                    page.locator('.guide-contents a[href="#practice"]').press("Enter")
                    expect(page.locator(f'nav[data-field-guide-fragment] a[hreflang="{target}"]')).to_have_attribute(
                        "href", GUIDE_ROOT + guides[target]
                    )

    def test_sre_rollout_card_navigates_to_the_local_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        repo = "https://github.com/Zion-support/deployment-guardian-ai"
        for locale, (suffix, _) in LOCALES.items():
            filename = f"app-network-batch57-sept27{suffix}.html"
            source = root + filename
            filename_suffix = "" if locale == "en" else f"index-{locale.lower()}.html"
            example = f"{ORIGIN}/deployment-guardian-ai/{filename_suffix}"
            home = GUIDE_ROOT + ("" if locale == "en" else f"home-{locale[:2]}.html")
            page.route(source, lambda route, *, path=ROOT / filename: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
            # The standalone publishes an already focusable heading in a separate repository.
            page.route(example, lambda route, *, locale=locale: route.fulfill(
                body=f'<html lang="{locale}"><h2 id="rollout-example" tabindex="-1">Example</h2></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(source + "#controlled-change").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#controlled-change")
                    expect(section).to_be_focused()
                    expect(section.locator("caption")).to_contain_text("CH-07")
                    expect(section.locator("article.card")).to_have_count(4)
                    link = section.locator(f'a[href="{example}#rollout-example"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    return_link = section.locator(f'a[href="{home}#operations-reliability-2026"]')
                    github_link = section.locator(f'a[href="{repo}"]')
                    for control in (return_link, github_link):
                        page.keyboard.press("Tab")
                        expect(control).to_be_focused()
                    for control in (return_link, link):
                        page.keyboard.press("Shift+Tab")
                        expect(control).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(example + "#rollout-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#rollout-example")).to_be_focused()

    def test_home_rollout_stop_example_opens_and_returns_from_local_change_rules(self):
        import re

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    home = root + ("" if not suffix else f"home-{locale[:2]}.html")
                    filename = f"app-network-batch57-sept27{suffix}.html"
                    guide = root + filename
                    page.route(guide, lambda route, *, path=ROOT / filename:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    card = page.locator("#operations-reliability-2026")
                    self.assertEqual(page.goto(home + "#operations-reliability-2026").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(card.locator("p")).to_contain_text("100")
                    original = card.locator(".card-links a:first-child")
                    to_guide = card.locator(".change-stop-home-example")
                    expect(to_guide).to_have_attribute("hreflang", locale)
                    original.press("Tab")
                    expect(to_guide).to_be_focused()
                    expect(to_guide).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(guide + "#controlled-change")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#controlled-change")
                    expect(section).to_be_focused()
                    expect(section.locator("caption")).to_contain_text("CH-07")
                    rows = section.locator("table.guide-table tbody tr")
                    expect(rows).to_have_count(3)
                    retest = rows.nth(2)
                    expect(retest.get_by_role("rowheader")).to_contain_text("15")
                    for ratio in ("2/200", "0/20", "2/20"):
                        expect(retest).to_contain_text(re.compile(rf"\b{ratio}\b"))
                    return_link = section.locator('a[href$="#operations-reliability-2026"]')
                    expect(return_link).to_have_count(1)
                    expect(return_link).to_have_attribute("hreflang", locale)
                    return_link.press("Enter")
                    expect(page).to_have_url(home + "#operations-reliability-2026")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(card).to_be_focused()

    def test_home_datacenter_shortcuts_focus_the_planner_and_quote_card(self):
        page = self.page
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    base = ORIGIN + GUIDE_ROOT + ("" if not suffix else f"home-{locale[:2]}.html")
                    self.assertEqual(page.goto(base).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    card = page.locator(".path-card").filter(
                        has=page.locator('a[href="#visit-window"]')
                    )
                    expect(card).to_have_count(1)
                    for fragment, next_item in (
                        ("visit-window", "#visit-duration"),
                        ("field-quote-readiness-2026", ".card-links a:first-child"),
                    ):
                        jump = card.locator(f'a[href="#{fragment}"]')
                        expect(jump).to_have_count(1)
                        jump.press("Enter")
                        target = page.locator(f"#{fragment}")
                        expect(page).to_have_url(base + "#" + fragment)
                        expect(target).to_be_focused()
                        expect(target.locator("h2, h3").first).to_be_in_viewport()
                        page.keyboard.press("Tab")
                        expect(target.locator(next_item)).to_be_focused()
                    planner = page.locator("#visit-window")
                    expect(planner.locator("output")).to_have_attribute("data-state", "spare")
                    planner.locator('a[href="#field-quote-readiness-2026"]').press("Enter")
                    expect(page.locator("#field-quote-readiness-2026")).to_be_focused()

    def test_communications_comparison_is_local_and_keyboard_usable(self):
        page = self.page
        for asset in ("network-home.css", "network-guides.css"):
            page.route(ORIGIN + GUIDE_ROOT + "assets/" + asset,
                       lambda route, *, file=ROOT / "assets" / asset: route.fulfill(
                           path=file, content_type="text/css"))
        docs = (ROOT / "COMMUNICATIONS-DECISION-GUIDE.md").read_text(encoding="utf-8")
        guide_routes = docs.split("## Guide routes", 1)[1].split("## ", 1)[0]
        self.assertEqual(guide_routes.count("#communications-suite)"), len(LOCALES))
        for locale in LOCALES:
            code = locale[:2]
            tail = "" if code == "en" else f"home-{code}.html"
            home = ORIGIN + GUIDE_ROOT + tail
            target = home + "#communications-suite"
            file = ROOT / (tail or "index.html")
            self.assertIn(f"]({target})", guide_routes)
            page.route(home, lambda route, *, file=file: route.fulfill(
                path=file, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(target).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    card = page.locator("#communications-suite")
                    expect(card).to_be_focused()
                    expect(card.locator("h3")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    summary = card.locator("summary")
                    expect(summary).to_be_focused()
                    page.keyboard.press("Enter")
                    details = card.locator("details")
                    expect(details).to_have_js_property("open", True)
                    expect(details.locator("li")).to_have_count(4)
                    for option in details.locator("li").all():
                        expect(option).to_be_visible()
                        expect(option.locator("strong")).to_be_visible()
                    expect(details.locator("p")).to_contain_text("20")
                    self.assertTrue(card.evaluate("(card) => card.scrollWidth <= card.clientWidth"))
                    page.keyboard.press("Tab")
                    more = card.get_by_role("link")
                    suffix = "" if code == "en" else f"-{code}"
                    expect(more).to_be_focused()
                    expect(more).to_have_attribute("href", f"/apps/discovery-showcase{suffix}.html")
                    page.keyboard.press("Shift+Tab")
                    expect(summary).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(details).to_have_js_property("open", False)

    def test_institutional_sla_example_focuses_the_local_card(self):
        page = self.page
        # Match the five institutional CTA destinations and labels without
        # depending on the release schedule for that separately owned site.
        action_labels = {
            "en": "See the one-hour outage example",
            "pt-BR": "Ver o exemplo de uma interrupção de uma hora",
            "es": "Ver el ejemplo de una interrupción de una hora",
            "fr": "Voir l’exemple d’une interruption d’une heure",
            "de": "Das Beispiel mit einer Stunde Ausfall ansehen",
        }
        fragment = "#sla-planning-calculator"
        for asset in ("network-home.css", "network-guides.css"):
            page.route(ORIGIN + GUIDE_ROOT + "assets/" + asset,
                       lambda route, *, file=ROOT / "assets" / asset: route.fulfill(
                           path=file, content_type="text/css"))
        for locale, label in action_labels.items():
            prefix = "" if locale == "en" else f"/{locale[:2]}"
            tail = "" if not prefix else f"home-{locale[:2]}.html"
            home_url = ORIGIN + GUIDE_ROOT + tail
            file = ROOT / (tail or "index.html")
            page.route(home_url, lambda route, *, file=file: route.fulfill(
                path=file, content_type="text/html; charset=utf-8"))
            page.route(ORIGIN + prefix + "/", lambda route, *, tail=tail, label=label: route.fulfill(
                body=f'<a href="{GUIDE_ROOT}{tail}{fragment}">{label}</a>',
                content_type="text/html; charset=utf-8"))

            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(ORIGIN + prefix + "/").status, 200)
                    page.keyboard.press("Tab")
                    action = page.get_by_role("link", name=label, exact=True)
                    expect(action).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(home_url + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    card = page.locator(fragment)
                    expect(card).to_be_focused()
                    expect(card).to_have_accessible_name(card.locator("h3").inner_text())
                    expect(card.locator("h3")).to_be_in_viewport()
                    expect(card.locator("p")).to_contain_text(
                        "43.2" if locale == "en" else "43,2")
                    expect(card.locator("p")).to_contain_text(
                        "16.8" if locale == "en" else "16,8")
                    page.keyboard.press("Tab")
                    calculator = card.get_by_role("link")
                    expect(calculator).to_be_focused()
                    expect(calculator).to_be_in_viewport()
                    expect(calculator).to_have_attribute("href", prefix + "/sla-calculator/")

    def test_visit_window_mobile_and_locale_navigation(self):
        page = self.page
        homes = {
            locale: GUIDE_ROOT + ("" if locale == "en" else f"home-{locale[:2]}.html")
            for locale in LOCALES
        }
        for url in homes.values():
            file = ROOT / (url.removeprefix(GUIDE_ROOT) or "index.html")
            page.route(ORIGIN + url, lambda route, *, file=file: route.fulfill(path=file))
        for asset in ("network-home.css", "network-guides.css", "visit-window.js"):
            file = ROOT / "assets" / asset
            page.route(ORIGIN + GUIDE_ROOT + "assets/" + asset,
                       lambda route, *, file=file: route.fulfill(path=file))

        for locale, url in homes.items():
            with self.subTest(locale=locale):
                page.goto(ORIGIN + url + "#visit-window")
                planner = page.locator("#visit-window")
                result = planner.locator("output")
                expect(result).to_have_attribute("data-state", "spare")
                expect(result.locator("strong")).to_contain_text("10")
                for width in (320, 390, 768, 1280):
                    page.set_viewport_size({"width": width, "height": 860})
                    self.assertTrue(planner.evaluate(
                        "(el) => el.scrollWidth <= el.clientWidth && "
                        "[...el.querySelectorAll('input, button, a')].every(control => "
                        "control.getBoundingClientRect().right <= innerWidth)"
                    ), f"{locale} planner overflows at {width}px")
                scenario = planner.locator("aside.visit-case")
                expect(scenario).to_contain_text("FS-24")
                prefix = "/" + locale[:2]
                for i, slug in enumerate(("site-survey-brief", "spare-parts-matcher", "rma-tracker")):
                    expect(scenario.locator("a").nth(i)).to_have_attribute(
                        "href", f"{prefix}/zion-ai-{slug}/#task-example")
                stock = planner.locator("#depot-exercise")
                for i, slug in enumerate(("depot-stock-balancer", "warranty-lens", "zion-ai-warranty-tracker")):
                    expect(stock.locator("a").nth(i)).to_have_attribute(
                        "href", f"{prefix}/{slug}/#task-example")
                planner.locator("#visit-tests").fill("30")
                expect(result).to_have_attribute("data-state", "over")
                expect(result.locator("span")).to_contain_text("125")
                planner.get_by_role("button").press("Enter")
                expect(planner.locator("#visit-tests")).to_have_value("15")
                duration = planner.locator("#visit-duration")
                for value, state in (("110", "exact"), ("85", "over"), ("", "invalid")):
                    duration.fill(value)
                    expect(result).to_have_attribute("data-state", state)
                planner.get_by_role("button").press("Enter")
                expect(duration).to_have_value("120")
                expect(result).to_have_attribute("data-state", "spare")
                other = "pt-BR" if locale == "en" else "en"
                page.locator(f'header .languages a[hreflang="{other}"]').press("Enter")
                expect(page).to_have_url(ORIGIN + homes[other] + "#visit-window")
                expect(page.locator("html")).to_have_attribute("lang", other)
                expect(planner).to_be_in_viewport()

    def open_guide(self, locale):
        url = ORIGIN + GUIDES[locale]
        response = self.page.goto(url)
        self.assertEqual(response.status, 200)
        self.assertEqual(self.page.url, url)
        expect(self.page.locator("html")).to_have_attribute("lang", locale)

    def test_first_tab_reveals_skip_link_and_enter_focuses_main(self):
        page = self.page
        for locale, (_, label) in LOCALES.items():
            with self.subTest(locale=locale):
                self.open_guide(locale)
                skip = page.get_by_role("link", name=label, exact=True)
                page.keyboard.press("Tab")
                expect(skip).to_be_focused()
                rectangle = skip.bounding_box()
                self.assertIsNotNone(rectangle, "The focused skip link is not rendered")
                viewport = page.viewport_size
                self.assertGreaterEqual(rectangle["x"], 0)
                self.assertGreaterEqual(rectangle["y"], 0)
                self.assertLessEqual(rectangle["x"] + rectangle["width"], viewport["width"])
                self.assertLessEqual(rectangle["y"] + rectangle["height"], viewport["height"])
                page.keyboard.press("Enter")
                expect(page.get_by_role("main")).to_be_focused()
                expect(page).to_have_url(ORIGIN + GUIDES[locale] + "#main")

    def test_evidence_checklist_skip_bypasses_navigation(self):
        page = self.page
        for locale, (suffix, label) in LOCALES.items():
            with self.subTest(locale=locale):
                url = ORIGIN + GUIDE_ROOT + f"app-network-operations-evidence-checklist-2026{suffix}.html"
                response = page.goto(url)
                self.assertEqual(response.status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                page.keyboard.press("Tab")
                skip = page.get_by_role("link", name=label, exact=True)
                expect(skip).to_be_focused()
                expect(skip).to_have_attribute("href", "#main")
                expect(skip).to_be_in_viewport(ratio=1)
                page.keyboard.press("Enter")
                expect(page).to_have_url(url + "#main")
                main = page.get_by_role("main")
                expect(main).to_be_focused()
                # The next Tab reaches the checklist, not the repeated navigation.
                page.keyboard.press("Tab")
                expect(main.locator(f'a[href="field-visit-handoff-2026{suffix}.html#checklist-title"]')).to_be_focused()

    def test_language_selector_keeps_reader_on_the_guide(self):
        page = self.page
        for source in GUIDES:
            for destination, path in GUIDES.items():
                if source == destination:
                    continue
                with self.subTest(source=source, destination=destination):
                    self.open_guide(source)
                    link = page.locator(f'nav.lang a[hreflang="{destination}"]')
                    expect(link).to_have_attribute("href", path)
                    link.click()
                    expect(page).to_have_url(ORIGIN + path)
                    expect(page.locator("html")).to_have_attribute("lang", destination)
                    expect(page.locator("nav.lang a[aria-current=page]")).to_have_attribute(
                        "hreflang", destination
                    )

    def test_head_declares_exact_reciprocal_alternates(self):
        page = self.page
        alternates = {locale: ORIGIN + path for locale, path in GUIDES.items()}
        alternates["x-default"] = alternates["en"]
        for locale, path in GUIDES.items():
            with self.subTest(locale=locale):
                self.open_guide(locale)
                expect(page.locator('head link[rel="canonical"]')).to_have_attribute(
                    "href", ORIGIN + path
                )
                links = page.locator('head link[rel="alternate"][hreflang]')
                expect(links).to_have_count(len(alternates))
                for language, url in alternates.items():
                    expect(links.and_(page.locator(f'link[hreflang="{language}"]'))).to_have_attribute(
                        "href", url
                    )


    def check_language_switch_with_example(self, filename_stem, section, other):
        page = self.page
        fragment = "#" + section
        names = list(LOCALES)
        for origin, destination in zip(names, names[1:] + names[:1]):
            with self.subTest(origin=origin, destination=destination):
                source_suffix = LOCALES[origin][0]
                target_suffix = LOCALES[destination][0]
                source = f"{ORIGIN}{GUIDE_ROOT}{filename_stem}{source_suffix}.html"
                filename = f"{filename_stem}{target_suffix}.html"
                target = ORIGIN + GUIDE_ROOT + filename
                response = page.goto(source + fragment)
                self.assertEqual(response.status, 200)
                select_language = page.locator(f'nav.lang a[hreflang="{destination}"]')
                expect(select_language).to_have_attribute("href", filename + fragment)
                select_language.press("Enter")
                expect(page).to_have_url(target + fragment)
                expect(page.locator("html")).to_have_attribute("lang", destination)
                expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", target)
                expect(page.locator(f"#{section}")).to_be_focused()
                page.goto(source + "#" + other)
                expect(select_language).to_have_attribute("href", filename)

    def test_language_switch_keeps_the_local_discovery_example_in_focus(self):
        self.check_language_switch_with_example(
            "app-to-pilot-paths-2026", "discovery-scope-example", "pilot-acceptance-title"
        )

    def test_language_switch_keeps_each_pilot_section_in_focus(self):
        for section in (
            "pilot-acceptance-example",
            "pilot-unit-cost-example",
            "pilot-absolute-stop",
            "pilot-readiness-gap",
            "pilot-privacy-title",
        ):
            with self.subTest(section=section):
                self.check_language_switch_with_example(
                    "app-to-pilot-paths-2026", section, "pilot-acceptance-title"
                )

    def test_spare_label_exception_returns_to_local_part_identification_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            storage = f"storage-maintenance-briefing-2026{suffix}.html"
            quote = f"field-quote-readiness-2026{suffix}.html"
            equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            for file in (storage, quote, equipment):
                page.route(root + file, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = root + storage + "#spare-readiness"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    readiness = page.locator("#spare-readiness")
                    expect(readiness).to_be_focused()
                    expect(readiness.locator("tbody tr")).to_have_count(3)
                    expect(readiness.locator("tbody tr").last).to_contain_text("PART-B")
                    links = readiness.get_by_role("link")
                    expect(links).to_have_count(4)
                    expect(links.nth(0)).to_have_attribute("data-guide-section-return", "")
                    expect(links.nth(1)).to_have_attribute("data-guide-section-follow-up", "")
                    expect(links.nth(0)).to_have_attribute(
                        "href", GUIDE_ROOT + f"datacenter-service-request-guide-2026{suffix}.html#define-request")
                    collection_suffix = "-pt" if locale == "pt-BR" else suffix
                    expect(links.nth(1)).to_have_attribute(
                        "href", GUIDE_ROOT + f"app-network-batch73-oct03{collection_suffix}.html#calculator")
                    for index in (0, 1):
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                    target = "#quote-part-identification-example"
                    match = links.nth(2)
                    expect(match).to_have_attribute("href", GUIDE_ROOT + quote + target)
                    expect(match).to_have_attribute("hreflang", locale)
                    lot = links.nth(3)
                    expect(lot).to_have_attribute("href", GUIDE_ROOT + equipment + "#equipment-purchase-lot")
                    expect(lot).to_have_attribute("hreflang", locale)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(match).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + quote + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator(target)
                    expect(example).to_be_focused()
                    expect(example).to_contain_text("EX-024-B")
                    before_spare_check = example.locator("a[data-part-identification-next]")
                    expect(before_spare_check).to_have_attribute("href", storage + "#spare-readiness")
                    expect(before_spare_check).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(before_spare_check).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(readiness).to_be_focused()
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(lot).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#equipment-purchase-lot")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    purchase_lot = page.locator("#equipment-purchase-lot")
                    expect(purchase_lot).to_be_focused()
                    expect(purchase_lot.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_field_intake_opens_local_conflicting_quote_deadline_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            field = f"app/network-field-service-showcase{suffix}.html"
            quote = f"field-quote-readiness-2026{suffix}.html"
            primary = root + f"datacenter-service-request-guide-2026{suffix}.html#prepare-quote"
            anchor = "#quote-deadline-conflict-title"
            for filename in (field, quote):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + field + "#service-intake").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    intake = page.locator("#service-intake")
                    expect(intake).to_be_focused()
                    cards = intake.get_by_role("article")
                    expect(cards).to_have_count(7)
                    actions = cards.nth(1).get_by_role("link")
                    expect(actions).to_have_count(2)
                    expect(actions.first).to_have_attribute("href", primary)
                    new = actions.last
                    expect(new).to_have_attribute("hreflang", locale)
                    expect(new).to_have_attribute("href", GUIDE_ROOT + quote + anchor)
                    page.keyboard.press("Tab")
                    expect(cards.first.get_by_role("link")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(new).to_be_focused()
                    expect(new).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + quote + anchor)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(anchor)).to_be_focused()
                    expect(page.locator(anchor)).to_be_in_viewport()
                    example = page.locator('section[aria-labelledby="quote-deadline-conflict-title"]')
                    links = example.get_by_role("link")
                    expect(links).to_have_count(2)
                    expect(links.first).to_have_attribute("href", f"app-network-batch80-oct05{suffix}.html#documents")
                    expect(links.first).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(links.first).to_be_focused()
                    page.keyboard.press("Tab")
                    back = links.last
                    expect(back).to_have_attribute("data-deadline-intake-return", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + field + "#service-intake")
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + field + "#service-intake")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(intake).to_be_focused()
                    expect(intake.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_part_identification_example_preserves_locale_and_opens_spare_readiness(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        fragment = "#quote-part-identification-example"
        locales = list(LOCALES)
        for locale, (suffix, _) in LOCALES.items():
            for file in (f"field-quote-readiness-2026{suffix}.html",
                         f"storage-maintenance-briefing-2026{suffix}.html"):
                page.route(root + file, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
        for index, locale in enumerate(locales):
            source = f"field-quote-readiness-2026{LOCALES[locale][0]}.html"
            next_locale = locales[(index + 1) % len(locales)]
            suffix = LOCALES[next_locale][0]
            translated = f"field-quote-readiness-2026{suffix}.html"
            related = f"storage-maintenance-briefing-2026{suffix}.html#spare-readiness"
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + source + fragment).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    card = page.locator(fragment)
                    expect(card).to_have_count(1)
                    expect(card).to_be_focused()
                    expect(card.locator("h3")).to_have_count(2)
                    expect(card).to_contain_text("EX-024-B")
                    language = page.locator(f'nav.lang a[hreflang="{next_locale}"]')
                    expect(language).to_have_attribute("href", translated + fragment)
                    language.focus()
                    expect(language).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + translated + fragment)
                    expect(page.locator("html")).to_have_attribute("lang", next_locale)
                    expect(card).to_be_focused()
                    related_link = card.locator("a[data-part-identification-next]")
                    expect(related_link).to_have_attribute("href", related)
                    expect(related_link).to_have_attribute("hreflang", next_locale)
                    page.keyboard.press("Tab")
                    expect(related_link).to_be_focused()
                    expect(related_link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + related)
                    expect(page.locator("html")).to_have_attribute("lang", next_locale)
                    expect(page.locator("section#spare-readiness")).to_be_focused()

    def test_language_switch_keeps_the_local_quote_cost_example_in_focus(self):
        self.check_language_switch_with_example(
            "field-quote-readiness-2026", "quote-cost-evidence-example", "main"
        )

    def test_quote_deadline_example_keeps_context_when_switching_language(self):
        for width, height in ((390, 640), (1366, 768)):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": height})
                self.check_language_switch_with_example(
                    "field-quote-readiness-2026", "quote-deadline-conflict-title", "quote-written-release"
                )

    def test_missing_evidence_link_focuses_the_local_written_request_heading(self):
        page = self.page
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                source = ORIGIN + GUIDE_ROOT + f"app-network-operations-evidence-checklist-2026{suffix}.html"
                filename = f"field-documentation-readiness{suffix}.html"
                href = filename + "#pedido-titulo"
                self.assertEqual(page.goto(source + "#acceptance-pending-example").status, 200)
                link = page.locator(f'a[href="{href}"][hreflang="{locale}"]')
                expect(link).to_have_count(1)
                link.press("Enter")
                expect(page).to_have_url(ORIGIN + GUIDE_ROOT + href)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("h2#pedido-titulo")).to_be_focused()
                expect(page.locator("section#pedido .mail-example")).to_have_count(1)

    def test_support_tools_open_the_matching_preparation_and_review_catalog(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        index = "ticket-support.html"
        page.route(root + index, lambda route: route.fulfill(
            path=ROOT / index, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    code = locale[:2]
                    source_suffix = "-pt" if code == "pt" else suffix
                    support = f"app-network-ai-customer-support-2026{source_suffix}.html"
                    catalog = f"catalog-navigation{suffix}.html"
                    page.route(root + catalog, lambda route, *, path=ROOT / catalog:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + support).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    page.locator(f'a[href="{GUIDE_ROOT}{index}#{code}"]').press("Enter")
                    expect(page).to_have_url(root + index + "#" + code)
                    section = page.locator(f"section#{code}")
                    expect(section).to_be_focused()
                    expect(section).to_have_attribute("lang", locale)
                    home = GUIDE_ROOT if code == "en" else f"{GUIDE_ROOT}home-{code}.html"
                    section.locator(f'a[href="{home}"]').press("Tab")
                    dest = f"{catalog}#resource-path-{code}"
                    forward = section.locator(f'a[href="{GUIDE_ROOT}{dest}"]')
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("hreflang", locale)
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + dest)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    review = page.locator(f"#resource-path-{code}")
                    expect(review).to_be_focused()
                    expect(review.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(review.locator(".card-links a").first).to_be_focused()

    def test_support_guides_enter_the_named_ticket_tools_region_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        hub = root + "ticket-support.html"
        page.route(hub, lambda route: route.fulfill(path=ROOT / "ticket-support.html"))
        known = {"en": ("en", "Support tools"), "pt-BR": ("pt", "Ferramentas de suporte"),
                 "es": ("es", "Herramientas de asistencia"), "fr": ("fr", "Outils d’assistance"),
                 "de": ("de", "Supportwerkzeuge")}
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (code, name) in known.items():
                with self.subTest(width=width, locale=locale):
                    suffix = "" if code == "en" else f"-{code}"
                    filename = f"app-network-ai-customer-support-2026{suffix}.html"
                    source = root + filename
                    page.goto(source)
                    page.locator(f'a[href="{GUIDE_ROOT}ticket-support.html#{code}"]').press("Enter")
                    expect(page).to_have_url(hub + "#" + code)
                    section = page.locator(f"section#{code}")
                    expect(section).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    toolkit = section.get_by_role("navigation", name=name, exact=True)
                    expect(toolkit.get_by_role("link")).to_have_count(3)
                    page.keyboard.press("Tab")
                    first = section.locator("h2 a")
                    expect(first).to_be_focused()
                    expect(first).to_be_in_viewport()
                    expect(first).to_have_attribute("href", GUIDE_ROOT + filename)

                    # The three unchanged tool links precede the new in-language worked example.
                    target = GUIDE_ROOT + filename + "#support-handoff-worked-example"
                    worked = section.locator(f'a[href="{target}"]')
                    expect(worked).to_have_count(1)
                    expect(worked).to_have_attribute("hreflang", locale)
                    toolkit.get_by_role("link").last.press("Tab")
                    expect(worked).to_be_focused()
                    expect(worked).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#support-handoff-worked-example")
                    expect(example).to_be_focused()
                    expect(example).to_be_in_viewport()
                    page.locator(f'a[href="{GUIDE_ROOT}ticket-support.html#{code}"]').press("Enter")
                    expect(page).to_have_url(hub + "#" + code)
                    expect(section).to_be_focused()

                    next_code = "pt" if code == "en" else "en"
                    page.locator(f'header nav a[href="#{next_code}"]').press("Enter")
                    expect(page).to_have_url(hub + "#" + next_code)
                    expect(page.locator(f"section#{next_code}")).to_be_focused()
        page.goto(hub)
        page.locator('a.skip[href="#main"]').press("Enter")
        expect(page.locator("#main")).to_be_focused()

    def test_ticket_tools_open_local_holiday_substitute_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        index = "ticket-support.html"
        page.route(root + index, lambda route: route.fulfill(
            path=ROOT / index, content_type="text/html; charset=utf-8"))
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            support = f"app-network-ai-customer-support-2026{'-pt' if code == 'pt' else suffix}.html"
            page.route(root + support, lambda route, *, path=ROOT / support:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(width=width, locale=locale):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + index + "#" + code).status, 200)
                    section = page.locator(f"section#{code}")
                    expect(section).to_be_focused()
                    expect(section).to_have_attribute("lang", locale)
                    links = section.locator("a")
                    self.assertEqual(links.count(), 8)
                    for i in range(6):
                        page.keyboard.press("Tab")
                        expect(links.nth(i)).to_be_focused()
                    expect(links.nth(4)).to_have_attribute(
                        "href", GUIDE_ROOT + support + "#support-handoff-worked-example")
                    holiday = links.nth(5)
                    expect(holiday).to_have_attribute("href", GUIDE_ROOT + support + "#holiday-substitute-example")
                    expect(holiday).to_have_attribute("hreflang", locale)
                    expect(holiday).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + support + "#holiday-substitute-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#holiday-substitute-example")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("[data-holiday-substitute-intake]")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator('a[href$="/discovery/#dq"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    back = page.locator(f'a[href="{GUIDE_ROOT}{index}#{code}"]')
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + index + "#" + code)
                    expect(section).to_be_focused()

    def test_voice_guide_opens_the_example_instead_of_unavailable_apps(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale in LOCALES:
            with self.subTest(locale=locale):
                code = "pt" if locale == "pt-BR" else locale
                suffix = "" if code == "en" else f"-{code}"
                source = ORIGIN + GUIDE_ROOT + f"app-network-ai-voice-omnichannel-2026{suffix}.html"
                self.assertEqual(page.goto(source).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator('a[href="https://ziontechgroup.com/ai-voice-omnichannel/"]')).to_have_count(0)
                expect(page.locator('a[href="https://github.com/Zion-support/zion-ai-voice-omnichannel"]')).to_have_count(0)
                example = page.locator("a.transcript-demo-entry")
                expect(example).to_have_attribute("href", "#transcript-review")
                example.press("Enter")
                expect(page).to_have_url(source + "#transcript-review")
                expect(page.locator("#transcript-review")).to_be_focused()
                expect(page.locator("a.support-handoff-example-link")).to_have_attribute("hreflang", locale)

    def test_the_q4_property_collection_has_a_contextual_return_and_keyboard_focus(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale in LOCALES:
                with self.subTest(width=width, locale=locale):
                    suffix = "" if locale == "en" else "-" + locale[:2]
                    q4 = f"app/network-q4-2026-showcase{suffix}.html"
                    batch = f"app/network-batch96-showcase{suffix}.html"
                    for filename in (q4, batch):
                        page.route(root + filename, lambda route, *, path=ROOT / filename:
                                   route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + q4).status, 200)
                    page.locator('.guide-contents a[href="#property"]').press("Enter")
                    prop = page.locator("#property")
                    expect(prop).to_be_focused()
                    prop.locator('a[href$="#property-resources"]').press("Enter")
                    expect(page).to_have_url(root + batch + "#property-resources")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    dest = page.locator("#property-resources")
                    expect(dest).to_be_focused()
                    back = dest.locator(f'a[href="{root}{q4}#property"]')
                    dest.locator('a[href$="#planning-paths"]').press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + q4 + "#property")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(prop).to_be_focused()
                    expect(prop.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(prop.locator('.card-links a').first).to_be_focused()

    def test_property_industry_round_trip_focuses_the_local_planning_choices(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            property_suffix = "" if locale == "en" else "-" + locale[:2]
            property_file = f"app/network-batch96-showcase{property_suffix}.html"
            industry = f"app/network-industry-planning{suffix}.html"
            for filename in (property_file, industry):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    property_url = root + property_file + "#property-resources"
                    self.assertEqual(page.goto(property_url).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    resources = page.locator("#property-resources")
                    expect(resources).to_be_focused()
                    links = resources.get_by_role("link")
                    expect(links).to_have_count(18)
                    back = links.nth(16)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + industry + "#planning-paths")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(17):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + industry + "#planning-paths")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    paths = page.locator("#planning-paths")
                    expect(paths).to_be_focused()
                    expect(paths.get_by_role("heading", level=2)).to_be_in_viewport()
                    first = paths.get_by_role("link").first
                    expect(first).to_have_attribute("href", GUIDE_ROOT + property_file + "#property-resources")
                    expect(first).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(first).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(property_url)
                    expect(resources).to_be_focused()

    def test_property_guide_language_switch_keeps_the_focused_resources(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        section = "#property-resources"
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=property-resources", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        files = {lang: f"app/network-batch96-showcase{suffix.replace('-pt-br', '-pt')}.html"
                 for lang, (suffix, _) in LOCALES.items()}
        for name in files.values():
            page.route(root + name, lambda route, *, name=name: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))

        def switch_language(source, target, fragment, expected):
            page.goto("about:blank")
            self.assertEqual(page.goto(root + files[source] + fragment).status, 200)
            expect(page.locator("html")).to_have_attribute("lang", source)
            if fragment == section:
                expect(page.locator(section)).to_be_focused()
            for lang, filename in files.items():
                expect(page.locator(f'nav.languages a[hreflang="{lang}"]')).to_have_attribute(
                    "href", GUIDE_ROOT + filename + expected, timeout=1000)
            choice = page.locator(f'nav.languages a[hreflang="{target}"]')
            choice.press("Shift+Tab")
            page.keyboard.press("Tab")
            expect(choice).to_be_focused()
            page.keyboard.press("Enter")
            expect(page).to_have_url(root + files[target] + expected)
            expect(page.locator("html")).to_have_attribute("lang", target)
            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + files[target])
            if expected:
                expect(page.locator(section)).to_be_focused()
                expect(page.locator(section + " h2")).to_be_in_viewport()
            else:
                self.assertEqual(page.evaluate("document.activeElement.tagName"), "BODY")

        languages = list(files)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for source, target in zip(languages, languages[1:] + languages[:1]):
                for fragment in (section, "", "#practice", "#property-resources-unknown"):
                    with self.subTest(width=width, source=source, target=target, fragment=fragment):
                        switch_language(source, target, fragment, section if fragment == section else "")

    def test_q4_showcase_language_switch_keeps_the_focused_topic(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        sections = ("#property", "#education", "#energy", "#space", "#platform", "#governance")
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=q4-showcase-sections", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        files = {lang: f"app/network-q4-2026-showcase{suffix.replace('-pt-br', '-pt')}.html"
                 for lang, (suffix, _) in LOCALES.items()}
        for name in files.values():
            page.route(root + name, lambda route, *, name=name: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))

        def switch_language(source, target, fragment, expected):
            page.goto("about:blank")
            self.assertEqual(page.goto(root + files[source] + fragment).status, 200)
            expect(page.locator("html")).to_have_attribute("lang", source)
            if fragment in sections:
                expect(page.locator(fragment)).to_be_focused()
            for lang, filename in files.items():
                expect(page.locator(f'nav.languages a[hreflang="{lang}"]')).to_have_attribute(
                    "href", GUIDE_ROOT + filename + expected, timeout=1000)
            choice = page.locator(f'nav.languages a[hreflang="{target}"]')
            choice.press("Shift+Tab")
            page.keyboard.press("Tab")
            expect(choice).to_be_focused()
            page.keyboard.press("Enter")
            expect(page).to_have_url(root + files[target] + expected)
            expect(page.locator("html")).to_have_attribute("lang", target)
            expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + files[target])
            if expected:
                expect(page.locator(fragment)).to_be_focused()
                expect(page.locator(fragment + " h2")).to_be_in_viewport()
            else:
                self.assertEqual(page.evaluate("document.activeElement.tagName"), "BODY")

        languages = list(files)
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for source, target in zip(languages, languages[1:] + languages[:1]):
                for fragment in (*sections, "", "#practice", "#property-unknown"):
                    with self.subTest(width=width, source=source, target=target, fragment=fragment):
                        switch_language(source, target, fragment, fragment if fragment in sections else "")

    def test_case_list_return_targets_the_menu_and_preserves_it_across_languages(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        layout = Environment().from_string((ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8"))
        for asset, url, mime in (
            ("project-brief.css", "project-brief.css", "text/css"),
            ("case-links.js", "case-links.js?v=case-list", "text/javascript"),
        ):
            page.route(root + "assets/" + url, lambda route, *, asset=asset, mime=mime: route.fulfill(
                path=ROOT / "assets" / asset, content_type=mime))
        for lang in LOCALES:
            code = lang[:2]
            filename = f"cases-{code}.html"
            meta = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
            html = layout.render(page=meta, site={"data": data})
            page.route(root + filename, lambda route, *, html=html: route.fulfill(
                body=html, content_type="text/html; charset=utf-8"))

        languages = list(LOCALES)
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, next_lang in zip(languages, languages[1:] + languages[:1]):
                with self.subTest(lang=lang, next=next_lang, width=width):
                    code = lang[:2]
                    source = root + f"cases-{code}.html"
                    page.goto("about:blank")
                    page.goto(source)
                    menu = page.locator("#case-list")
                    case = menu.locator('a[href="#reports"]')
                    expect(case).to_have_count(1)
                    case.press("Enter")
                    expect(page).to_have_url(source + "#reports")
                    expect(page.locator("#reports")).to_be_focused()
                    back = page.locator("#reports").get_by_role("link",
                        name=data["project_briefs"]["ui"][code]["backToCases"], exact=True)
                    expect(back).to_have_attribute("href", "#case-list")
                    back.press("Enter")
                    expect(page).to_have_url(source + "#case-list")
                    expect(menu).to_be_focused()
                    expect(case).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(case).to_be_focused()
                    target = f"{GUIDE_ROOT}cases-{next_lang[:2]}.html"
                    locale = page.locator(f'.languages a[hreflang="{next_lang}"]')
                    expect(locale).to_have_attribute("href", ORIGIN + target + "#case-list")
                    locale.press("Enter")
                    expect(page).to_have_url(ORIGIN + target + "#case-list")
                    expect(page.locator("html")).to_have_attribute("lang", next_lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", ORIGIN + target)
                    expect(menu).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(case).to_be_focused()

    def test_education_guide_and_the_local_training_case_round_trip_by_keyboard(self):
        import json
        from liquid import Environment

        layout = Environment().from_string((ROOT / "_layouts/work_cases.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("guide-ui", "project_briefs", "work_cases", "finder_copy")}}
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    code = locale[:2]
                    cases = f"cases-{code}.html"
                    guide = f"app/network-green-energy-education-showcase{suffix}.html"
                    pilot = f"app-to-pilot-paths-2026{suffix}.html"
                    html = layout.render(page={"locale": code}, site=site)
                    page.route(root + cases, lambda route, *, body=html:
                               route.fulfill(body=body, content_type="text/html; charset=utf-8"))
                    page.route(root + guide, lambda route, *, path=ROOT / guide:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    page.route(root + pilot, lambda route, *, path=ROOT / pilot:
                               route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                    self.assertEqual(page.goto(root + guide).status, 200)
                    page.locator('.guide-contents a[href="#education"]').press("Enter")
                    education = page.locator("#education")
                    expect(education).to_be_focused()
                    forward = education.locator(f'a[href="{GUIDE_ROOT}{cases}#training"]')
                    tutoring = education.locator('a[href*="/tutoring-session-analyzer/"]')
                    comparable = education.locator(f'a[href="{GUIDE_ROOT}{pilot}#pilot-case-mix"]')
                    tutoring.press("Tab")
                    expect(comparable).to_be_focused()
                    expect(comparable).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + cases + "#training")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    training = page.locator("#training")
                    expect(training).to_be_focused()
                    back = training.locator(f'a[href="{GUIDE_ROOT}{guide}#education"]')
                    training.locator('a[href*="field-service-completion-pack-2026"][href$="#report"]').press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#education")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(education).to_be_focused()
                    expect(education.get_by_role("heading", level=2)).to_be_in_viewport()

                    tutoring.press("Tab")
                    expect(comparable).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + pilot + "#pilot-case-mix")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pilot-case-mix")).to_be_focused()

    def test_report_review_round_trips_to_the_representative_test_at_390px(self):
        import json
        from liquid import Environment

        layout = Environment().from_string((ROOT / "_layouts/work_cases.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("guide-ui", "project_briefs", "work_cases", "finder_copy")}}
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                code = locale[:2]
                cases = ORIGIN + GUIDE_ROOT + f"cases-{code}.html"
                filename = f"field-service-completion-pack-2026{suffix}.html"
                guide = ORIGIN + GUIDE_ROOT + filename
                html = layout.render(page={"locale": code}, site=site)
                page.route(cases, lambda route, *, body=html:
                           route.fulfill(body=body, content_type="text/html; charset=utf-8"))
                page.route(guide, lambda route, *, path=ROOT / filename:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(cases + "#reports").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#reports")).to_be_focused()
                link = page.locator('#reports a[href$="#representative-test"]')
                expect(link).to_have_attribute("hreflang", locale)
                link.press("Enter")
                expect(page).to_have_url(guide + "#representative-test")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#representative-test")).to_be_focused()
                back = page.locator("a.representative-test-report-case")
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(cases + "#reports")
                expect(page.locator("#reports")).to_be_focused()
                expect(page.locator("#reports")).to_be_in_viewport()

    def test_directory_and_completion_report_have_a_local_mobile_keyboard_round_trip(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                filename = f"directory-{locale[:2]}.html"
                data = yaml.safe_load((ROOT / filename).read_text().split("---")[1])
                directory_html = template.render(page=data, site=site)
                directory = ORIGIN + GUIDE_ROOT + filename
                report_name = f"field-service-completion-pack-2026{suffix}.html"
                report = ORIGIN + GUIDE_ROOT + report_name
                page.route(directory, lambda route, *, body=directory_html:
                           route.fulfill(body=body, content_type="text/html; charset=utf-8"))
                page.route(report, lambda route, *, path=ROOT / report_name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(directory + "#service-planning-title").status, 200)
                expect(page.locator("#service-planning-title")).to_be_focused()
                expect(page.locator("html")).to_have_attribute("lang", locale)
                planning = page.locator('section[aria-labelledby="service-planning-title"]')
                planning.locator(f'a[href="{GUIDE_ROOT + report_name}#report"]').press("Enter")
                expect(page).to_have_url(report + "#report")
                expect(page.locator("#report")).to_be_focused()
                expect(page.locator("html")).to_have_attribute("lang", locale)
                back = page.locator(f'#report a[href="{GUIDE_ROOT + filename}#service-planning-title"]')
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(directory + "#service-planning-title")
                expect(page.locator("#service-planning-title")).to_be_focused()
                expect(page.locator("#service-planning-title")).to_be_in_viewport()

                checklist_name = f"app-network-operations-evidence-checklist-2026{suffix}.html"
                checklist = ORIGIN + GUIDE_ROOT + checklist_name
                planning.locator(f'a[href="{GUIDE_ROOT + checklist_name}#before-work"]').press("Enter")
                expect(page).to_have_url(checklist + "#before-work")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#before-work")).to_be_focused()
                expect(page.locator("#before-work")).to_be_in_viewport()
                back = page.locator(f'.card:has(#before-work) a[href="{GUIDE_ROOT + filename}#service-planning-title"]')
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(directory + "#service-planning-title")
                expect(page.locator("#service-planning-title")).to_be_focused()

                primary = planning.locator(f'a[href="{GUIDE_ROOT + report_name}#report"]')
                rollback = planning.locator('.field-closeout-rollback-link')
                expect(rollback).to_have_attribute("href", GUIDE_ROOT + report_name + "#rollback-example")
                expect(rollback).to_have_attribute("hreflang", locale)
                primary.press("Tab")
                expect(rollback).to_be_focused()
                expect(rollback).to_be_in_viewport()
                page.keyboard.press("Enter")
                expect(page).to_have_url(report + "#rollback-example")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#rollback-example")).to_be_focused()
                expect(page.locator("#rollback-example-title")).to_be_in_viewport()
                expect(page.locator("#rollback-example")).to_contain_text("DEMO-27")

    def test_consolidation_and_vertical_suites_discovery_keeps_the_visitor_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        families = ("network-consolidation-2026-showcase", "network-vertical-suites-2026-showcase")
        for stem in families:
            for lang in LOCALES:
                code = lang[:2]
                suffix = "" if code == "en" else f"-{code}"
                guide = f"app/{stem}{suffix}.html"
                directory = f"directory-{code}.html"
                destination = root + directory + "#more-guides"
                metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
                html = template.render(page=metadata, site=site)
                page.route(root + directory, lambda route, *, body=html: route.fulfill(
                    body=body, content_type="text/html; charset=utf-8"))
                page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
                for width, height in ((390, 640), (1366, 768)):
                    with self.subTest(family=stem, locale=lang, width=width):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + guide).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                        discovery_url = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                        nav_discovery = page.locator('nav.top a[href*="/discovery/"]')
                        primary_discovery = page.locator('main a.cta[href*="/discovery/"]')
                        footer_discovery = page.locator('footer a[href*="/discovery/"]')
                        expect(page.locator('a[href*="/discovery/"]')).to_have_count(3)
                        for action in (nav_discovery, primary_discovery, footer_discovery):
                            expect(action).to_have_count(1)
                            expect(action).to_have_attribute("href", discovery_url)
                            expect(action).to_have_attribute("hreflang", lang)
                        copilot = page.locator('a[href="https://ziontechgroup.com/e-discovery-copilot/"]')
                        expect(copilot).to_have_count(1 if stem == families[1] else 0)
                        # Check the conversion link's keyboard order without opening the questionnaire.
                        previous = page.locator(f'footer a[href="{GUIDE_ROOT}{directory}#more-guides"]')
                        expect(previous).to_have_count(1)
                        expect(previous).to_have_attribute("href", destination.removeprefix(ORIGIN))
                        expect(previous).to_have_attribute("hreflang", lang)
                        previous.focus()
                        expect(previous).to_be_focused()
                        page.keyboard.press("Tab")
                        expect(footer_discovery).to_be_focused()
                        expect(footer_discovery).to_be_in_viewport()
                        page.keyboard.press("Shift+Tab")
                        expect(previous).to_be_focused()
                        expect(page).to_have_url(root + guide)
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(destination)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        section = page.locator("#more-guides")
                        expect(section).to_be_focused()
                        expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                        expect(section.locator(f'a[href="{GUIDE_ROOT}{guide}"]')).to_have_count(1)

    def test_growth_media_showcase_navigation_keeps_the_visitor_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app/network-growth-media-experience-2026-showcase{suffix}.html"
            master = f"app/network-master-directory-2026{suffix}.html"
            directory = f"directory-{code}.html"
            home = "" if code == "en" else f"home-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for url, file in ((root + guide, guide), (root + master, master), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    master_link = page.locator('main a[href*="network-master-directory-2026"]')
                    expect(master_link).to_have_count(1)
                    expect(master_link).to_have_attribute("href", root + master)
                    expect(master_link).to_have_attribute("hreflang", lang)
                    master_link.press("Enter")
                    expect(page).to_have_url(root + master)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + master)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide).status, 200)
                    nav = page.locator("nav.top a")
                    brand, hub, discovery = nav.nth(0), nav.nth(1), nav.nth(2)
                    institutional = ORIGIN + "/" + ("" if code == "en" else f"{code}/")
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(brand).to_have_attribute("href", institutional)
                    expect(hub).to_have_attribute("href", root + home)
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    main_discovery = page.locator('main a.cta[href*="/discovery/"]')
                    expect(page.locator('a[href*="/discovery/"]')).to_have_count(2)
                    expect(main_discovery).to_have_count(1)
                    expect(main_discovery).to_have_attribute("href", ORIGIN + route)
                    for link in (brand, hub, discovery, main_discovery):
                        expect(link).to_have_attribute("hreflang", lang)
                    # Inspect the brand and questionnaire targets without activating them.
                    brand.press("Tab")
                    expect(hub).to_be_focused()
                    expect(hub).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(hub).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_next_wave_conversion_and_directory_footer_parity(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app/network-next-wave-2026-showcase{suffix}.html"
            directory = f"directory-{code}.html"
            destination = root + directory + "#more-guides"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(destination).status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    discovery = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                    header = page.locator('nav.top a[href*="/discovery/"]')
                    primary = page.locator('main a.cta[href*="/discovery/"]')
                    footer_discovery = page.locator('footer a[href*="/discovery/"]')
                    expect(page.locator('a[href*="/discovery/"]')).to_have_count(3)
                    for action in (header, primary, footer_discovery):
                        expect(action).to_have_count(1)
                        expect(action).to_have_attribute("href", discovery)
                        expect(action).to_have_attribute("hreflang", lang)
                    expect(page.locator("footer a")).to_have_count(5)
                    back = page.locator(f'footer a[href="{GUIDE_ROOT}{directory}#more-guides"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("href", destination.removeprefix(ORIGIN))
                    expect(back).to_have_attribute("hreflang", lang)
                    page.locator("footer").get_by_role("link", name="GitHub hub", exact=True).press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    # Inspect keyboard order without opening Discovery.
                    page.keyboard.press("Tab")
                    expect(footer_discovery).to_be_focused()
                    expect(footer_discovery).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(destination)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#more-guides")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(section.locator(entry)).to_have_count(1)


    def test_master_directory_conversion_and_return_links_keep_the_visitor_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app/network-master-directory-2026{suffix}.html"
            directory = f"directory-{code}.html"
            destination = root + directory + "#more-guides"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(destination).status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    discovery = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                    header = page.locator('nav.top a[href*="/discovery/"]')
                    primary = page.locator('main a.cta[href*="/discovery/"]')
                    footer_discovery = page.locator('footer a[href*="/discovery/"]')
                    expect(page.locator('a[href*="/discovery/"]')).to_have_count(3)
                    for action in (header, primary, footer_discovery):
                        expect(action).to_have_count(1)
                        expect(action).to_have_attribute("href", discovery)
                        expect(action).to_have_attribute("hreflang", lang)
                    back = page.locator(f'footer a[href="{GUIDE_ROOT}{directory}#more-guides"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("href", destination.removeprefix(ORIGIN))
                    expect(back).to_have_attribute("hreflang", lang)
                    page.locator("footer").get_by_role("link", name="GitHub hub", exact=True).press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    # Inspect keyboard order without opening Discovery.
                    page.keyboard.press("Tab")
                    expect(footer_discovery).to_be_focused()
                    expect(footer_discovery).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(destination)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#more-guides")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(section.locator(entry)).to_have_count(1)

    def test_people_process_trust_showcase_discovery_keeps_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        stem = "network-people-process-trust-2026-showcase"
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app/{stem}{suffix}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    discovery_url = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                    nav_discovery = page.locator('nav.top a[href*="/discovery/"]')
                    primary_discovery = page.locator('main a.cta[href*="/discovery/"]')
                    expect(page.locator('a[href*="/discovery/"]')).to_have_count(2)
                    expect(page.locator('footer a[href*="/discovery/"]')).to_have_count(0)
                    for action, previous in (
                        (nav_discovery, page.locator(f'nav.top a[href="{root}"]')),
                        (primary_discovery, page.locator(f'main a[href="{ORIGIN}/"]')),
                    ):
                        expect(action).to_have_count(1)
                        expect(action).to_have_attribute("href", discovery_url)
                        expect(action).to_have_attribute("hreflang", lang)
                        expect(previous).to_have_count(1)
                        previous.focus()
                        expect(previous).to_be_focused()
                        page.keyboard.press("Tab")
                        expect(action).to_be_focused()
                        expect(action).to_be_in_viewport()
                        page.keyboard.press("Shift+Tab")
                        expect(previous).to_be_focused()
                    # Do not open or submit the external questionnaire.
                    expect(page).to_have_url(root + guide)

    def test_platform_operations_returns_to_the_local_directory_from_the_footer(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        labels = {"en": "App directory", "pt": "Diretório", "es": "Directorio",
                  "fr": "Répertoire", "de": "Verzeichnis"}
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else "-" + code
            guide = f"app/network-ops-platform-2026-showcase{suffix}.html"
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    destination = root + directory + "#more-guides"
                    self.assertEqual(page.goto(destination).status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    expect(page.locator(f'nav.top a[href="{root}"]')).to_have_count(1)
                    discovery_url = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
                    nav_discovery = page.locator('nav.top a[href*="/discovery/"]')
                    primary_discovery = page.locator('main a.cta[href*="/discovery/"]')
                    footer_discovery = page.locator('footer a[href*="/discovery/"]')
                    expect(page.locator('a[href*="/discovery/"]')).to_have_count(3)
                    for action in (nav_discovery, primary_discovery, footer_discovery):
                        expect(action).to_have_count(1)
                        expect(action).to_have_attribute("href", discovery_url)
                        expect(action).to_have_attribute("hreflang", lang)
                    footer = page.locator("footer")
                    back = footer.get_by_role("link", name=labels[code], exact=True)
                    expect(back).to_have_attribute("href", destination.removeprefix(ORIGIN))
                    expect(back).to_have_attribute("hreflang", lang)
                    footer.get_by_role("link", name="GitHub hub", exact=True).press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    # Check the conversion link without opening the questionnaire.
                    page.keyboard.press("Tab")
                    expect(footer_discovery).to_be_focused()
                    expect(footer_discovery).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(destination)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#more-guides")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_construction_guide_returns_to_the_same_language_network_directory(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        env = Environment()
        names = ("more_guides", "sectors", "practice_ui", "construction106", "guide-ui")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text())
        construction = env.from_string((ROOT / "_includes/construction106.html").read_text())
        page.route(root + "construction106.css", lambda route: route.fulfill(
            path=ROOT / "construction106.css", content_type="text/css"))
        for lang in LOCALES:
            code = lang[:2]
            directory = f"directory-{code}.html"
            guide_path = next(locale["hub"] for locale in data["construction106"]["locales"]
                              if locale["key"] == code)
            guide = guide_path.removeprefix(GUIDE_ROOT)
            for name, template in ((directory, directory_layout), (guide, construction)):
                meta = yaml.safe_load((ROOT / name).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=meta, site={"data": data})
                page.route(root + name, lambda route, *, rendered=rendered: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    target = f"{root}{directory}#more-guides"
                    self.assertEqual(page.goto(target).status, 200)
                    sections = page.locator("#more-guides")
                    expect(sections).to_be_focused()
                    entry = sections.locator(f'a[href="{guide_path}"]')
                    group = sections.locator("details").filter(
                        has=page.locator(f'a[href="{guide_path}"]'))
                    group.locator("summary").press("Enter")
                    expect(entry).to_be_visible()
                    entry.press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    expect(page.locator("header nav a[hreflang]")).to_have_count(5)
                    expect(page.locator("main .grid article")).to_have_count(6)
                    copy = data["construction106"]["pages"][code]
                    skip = page.get_by_role("link", name=data["guide-ui"][code]["skip"], exact=True)
                    expect(skip).to_have_attribute("href", "#construction-main")
                    page.keyboard.press("Tab")
                    expect(skip).to_be_focused()
                    expect(skip).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#construction-main")
                    main = page.get_by_role("main")
                    expect(main).to_be_focused()
                    expect(main.get_by_role("heading", level=1)).to_be_in_viewport()
                    expect(main.get_by_role("heading", name=copy["pilot"], exact=True)).to_have_count(1)
                    page.keyboard.press("Tab")
                    expect(main.locator(".grid article").first.get_by_role("link")).to_be_focused()

                    directory_link = page.get_by_role("link", name=copy["labels"][3], exact=True)
                    expect(directory_link).to_have_attribute("href", target.removeprefix(ORIGIN))
                    expect(directory_link).to_have_attribute("hreflang", lang)
                    page.get_by_role("link", name=copy["labels"][2], exact=True).press("Tab")
                    expect(directory_link).to_be_focused()
                    expect(directory_link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(sections).to_be_focused()
                    expect(sections.get_by_role("heading", level=2)).to_be_in_viewport()

    def test_directory_catalog_entry_keeps_starting_point_on_language_switch(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-catalog-resource-path.js"
        page.route(root + helper + "?v=translated-collections", lambda route: route.fulfill(
            path=ROOT / helper, content_type="text/javascript"))
        catalogs = {}
        for locale, (suffix, _) in LOCALES.items():
            directory = f"directory-{locale[:2]}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html:
                       route.fulfill(body=body, content_type="text/html; charset=utf-8"))
            catalog = f"catalog-navigation{suffix}.html"
            catalogs[locale] = catalog
            page.route(root + catalog, lambda route, *, file=ROOT / catalog:
                       route.fulfill(path=file, content_type="text/html; charset=utf-8"))

        cycle = ["pt-BR", "es", "fr", "de", "en"]
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, other in zip(cycle, cycle[1:] + cycle[:1]):
                with self.subTest(width=width, locale=locale, other=other):
                    source = locale[:2]
                    fragment = f"start-here-{source}"
                    dest_fragment = f"start-here-{other[:2]}"
                    self.assertEqual(page.goto(root + f"directory-{source}.html").status, 200)
                    page.locator(f'footer a[href="{GUIDE_ROOT}{catalogs[locale]}#{fragment}"]').press("Enter")
                    expect(page).to_have_url(root + catalogs[locale] + "#" + fragment)
                    section = page.locator("#" + fragment)
                    expect(section).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    page.keyboard.press("Tab")
                    expect(section.locator(".card-links a").first).to_be_focused()
                    chooser = page.locator(f'nav[data-preserve-catalog-resource-path] a[hreflang="{other}"]')
                    expect(chooser).to_have_attribute("href", GUIDE_ROOT + catalogs[other] + "#" + dest_fragment)
                    chooser.press("Enter")
                    expect(page).to_have_url(root + catalogs[other] + "#" + dest_fragment)
                    dest = page.locator("#" + dest_fragment)
                    expect(dest).to_be_focused()
                    expect(dest.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute(
                        "href", root + catalogs[other]
                    )

    def test_directory_more_guides_keeps_focus_through_locale_changes(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        target = page.locator("#more-guides")
        switcher = target.locator('details[data-directory-section="more-guides"]')
        summary = switcher.locator("summary")
        for lang in LOCALES:
            filename = f"directory-{lang[:2]}.html"
            metadata = yaml.safe_load((ROOT / filename).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + filename, lambda route, *, body=html:
                       route.fulfill(body=body, content_type="text/html; charset=utf-8"))
        cycle = ["pt-BR", "es", "fr", "de", "en"]
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, other in zip(cycle, cycle[1:] + cycle[:1]):
                with self.subTest(width=width, lang=lang, other=other):
                    source = f"directory-{lang[:2]}.html"
                    destination = f"directory-{other[:2]}.html"
                    self.assertEqual(page.goto(root + source).status, 200)
                    page.locator('.hero a[href="#more-guides"]').press("Enter")
                    expect(page).to_have_url(root + source + "#more-guides")
                    expect(target).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(summary).to_be_focused()
                    expect(summary).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(switcher).to_have_attribute("open", "")
                    link = switcher.locator(f'a[hreflang="{other}"]')
                    expect(link).to_have_attribute("href", GUIDE_ROOT + destination + "#more-guides")
                    link.press("Enter")
                    expect(page).to_have_url(root + destination + "#more-guides")
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    expect(target).to_be_focused()
                    expect(target.locator("h2")).to_be_in_viewport()
                    expect(target.locator(':scope > details:not(.section-languages)')).to_have_count(
                        len(site["data"]["more_guides"]["groups"])
                    )
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute(
                        "href", root + destination
                    )

    def test_supplier_evidence_directory_opens_the_local_unconfirmed_cost_example(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        hub_path = GUIDE_ROOT + "supplier-evidence.html"
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page.route(ORIGIN + hub_path, lambda route: route.fulfill(
            path=ROOT / "supplier-evidence.html", content_type="text/html; charset=utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            target_file = f"field-quote-readiness-2026{suffix}.html"
            page.route(root + target_file, lambda route, *, name=target_file: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{hub_path}#{code}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(ORIGIN + hub_path + "#" + code)
                    section = page.locator(f"section#{code}")
                    expect(section).to_have_attribute("lang", lang)
                    expect(section.locator("a")).to_have_count(5)
                    expect(section).to_be_focused()
                    links = section.get_by_role("link")
                    for position in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(position)).to_be_focused()
                    expect(links.nth(2)).to_have_attribute("href", f"{ORIGIN}/{code}/discovery/")
                    page.keyboard.press("Tab")
                    expect(section.locator(f'[data-supplier-guidance-hub-link="{code}"] a')).to_be_focused()
                    target = GUIDE_ROOT + target_file + "#quote-cost-evidence-example"
                    example = section.locator(f'a[href="{target}"]')
                    expect(example).to_have_count(1)
                    expect(example).to_have_attribute("hreflang", lang)
                    label = example.inner_text()
                    section.locator(f'[data-supplier-guidance-hub-link="{code}"] a').press("Tab")
                    expect(example).to_be_focused()
                    expect(example).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + target)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#quote-cost-evidence-example")).to_be_focused()
                    heading = page.locator("#quote-cost-evidence-title")
                    expect(heading).to_be_in_viewport()
                    expect(heading).to_have_text(label)

    def test_directory_hero_opens_the_existing_task_choices_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            filename = f"directory-{lang[:2]}.html"
            metadata = yaml.safe_load((ROOT / filename).read_text().split("---")[1])
            rendered = template.render(page=metadata, site=site)
            url = root + filename
            page.route(url, lambda route, *, body=rendered:
                       route.fulfill(body=body, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(url).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", url)
                    actions = page.locator(".hero .actions")
                    expect(actions.locator("a")).to_have_count(4)
                    expect(actions.locator('a[href="#more-guides"]')).to_have_count(1)
                    expect(actions.locator("a").last).to_have_attribute("href", metadata["entry"]["scorecard_route"])
                    label = metadata["entry"]["resources_heading"]
                    shortcut = actions.get_by_role("link", name=label, exact=True)
                    expect(shortcut).to_have_attribute("href", "#resource-paths-title")
                    actions.locator("a.button:not(.secondary)").press("Tab")
                    expect(shortcut).to_be_focused()
                    expect(shortcut).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#resource-paths-title")
                    title = page.get_by_role("heading", level=2, name=label, exact=True)
                    expect(title).to_be_focused()
                    expect(title).to_be_in_viewport()
                    section = page.locator('section[aria-labelledby="resource-paths-title"]')
                    expect(section.locator(".grid article")).to_have_count(4)
                    page.keyboard.press("Tab")
                    expect(section.locator("details.section-languages summary")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(section.locator(".grid article").first.get_by_role("link")).to_be_focused()

    def test_directory_section_language_links_keep_context_and_focus_at_390px(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        root = ORIGIN + GUIDE_ROOT
        for lang, (suffix, _) in LOCALES.items():
            filename = f"directory-{lang[:2]}.html"
            metadata = yaml.safe_load((ROOT / filename).read_text().split("---")[1])
            rendered = template.render(page=metadata, site=site)
            page.route(root + filename, lambda route, *, body=rendered:
                       route.fulfill(body=body, content_type="text/html; charset=utf-8"))
            report = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + report, lambda route, *, name=report:
                       route.fulfill(path=ROOT / name, content_type="text/html; charset=utf-8"))

        langs = ["pt-BR", "fr", "de", "en", "es"]
        for lang, target in zip(langs, langs[1:] + langs[:1]):
            with self.subTest(lang=lang, target=target):
                source = f"directory-{lang[:2]}.html"
                destination = f"directory-{target[:2]}.html"
                report = f"field-service-completion-pack-2026{LOCALES[lang][0]}.html"
                page.goto(root + report + "#report")
                page.locator(f'#report a[href="{GUIDE_ROOT}{source}#service-planning-title"]').press("Enter")
                expect(page.locator("#service-planning-title")).to_be_focused()
                for fragment in ("service-planning-title", "resource-paths-title", "field-documentation-card"):
                    if fragment != "service-planning-title":
                        page.goto(root + source + "#" + fragment)
                    group = page.locator(f'details[data-directory-section="{fragment}"]')
                    summary = group.locator("summary")
                    summary.press("Enter")
                    expect(group).to_have_attribute("open", "")
                    link = group.locator(f'a[hreflang="{target}"]')
                    expect(link).to_have_attribute("href", GUIDE_ROOT + destination + "#" + fragment)
                    link.press("Enter")
                    expect(page).to_have_url(root + destination + "#" + fragment)
                    expect(page.locator("#" + fragment)).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", target)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + destination)
                expect(page.locator(f'nav.langbar a[hreflang="{lang}"]')).to_have_attribute("href", GUIDE_ROOT + source)

    def test_directory_timestamp_example_is_the_next_link_after_the_original_guide(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            name = f"directory-{lang[:2]}.html"
            data = yaml.safe_load((ROOT / name).read_text().split("---")[1])
            html = template.render(page=data, site=site)
            page.route(root + name, lambda route, *, body=html:
                       route.fulfill(body=body, content_type="text/html; charset=utf-8"))
        for width in (390, 1366):
            page.set_viewport_size({"width": width, "height": 720})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    directory = f"directory-{lang[:2]}.html#field-documentation-card"
                    guide = f"field-documentation-readiness{suffix}.html"
                    target = "#timestamp-reconciliation-example"
                    page.goto(root + directory)
                    expect(page.locator("#field-documentation-card")).to_be_focused()
                    card = page.locator('article[aria-labelledby="field-documentation-card"]')
                    self.assertEqual(page.locator('section[aria-labelledby="service-planning-title"] article').count(), 5)
                    page.keyboard.press("Tab")
                    expect(card.locator("summary")).to_be_focused()
                    page.keyboard.press("Tab")
                    primary = card.locator(".field-documentation-card-link")
                    expect(primary).to_be_focused()
                    expect(primary).to_have_attribute("href", GUIDE_ROOT + guide + "#pedido-titulo")
                    page.keyboard.press("Tab")
                    shortcut = card.locator(".field-documentation-timestamp-link")
                    expect(shortcut).to_be_focused()
                    expect(shortcut).to_have_attribute("hreflang", lang)
                    expect(shortcut).to_have_attribute("href", GUIDE_ROOT + guide + target)
                    expect(shortcut).to_be_in_viewport()
                    self.assertGreaterEqual(shortcut.bounding_box()["height"], 44)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + target)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(target)).to_be_focused()
                    expect(page.locator(target + " h2")).to_be_in_viewport()

    def test_directory_field_documentation_round_trip_at_390px(self):
        import json
        from liquid import Environment
        import yaml

        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        for locale, (suffix, _) in LOCALES.items():
            with self.subTest(locale=locale):
                code = locale[:2]
                name = f"directory-{code}.html"
                data = yaml.safe_load((ROOT / name).read_text().split("---")[1])
                html = template.render(page=data, site=site)
                directory = ORIGIN + GUIDE_ROOT + name
                guide = ORIGIN + GUIDE_ROOT + f"field-documentation-readiness{suffix}.html"
                page.route(directory, lambda route, *, body=html:
                           route.fulfill(body=body, content_type="text/html; charset=utf-8"))
                self.assertEqual(page.goto(directory + "#field-documentation-card").status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#field-documentation-card")).to_be_focused()
                link = page.locator("a.field-documentation-card-link")
                expect(link).to_have_attribute("hreflang", locale)
                link.press("Enter")
                expect(page).to_have_url(guide + "#pedido-titulo")
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#pedido-titulo")).to_be_focused()
                back = page.locator("a.field-documentation-directory-return")
                expect(back).to_have_attribute("hreflang", locale)
                back.press("Enter")
                expect(page).to_have_url(directory + "#field-documentation-card")
                expect(page.locator("#field-documentation-card")).to_be_focused()
                expect(page.locator("#field-documentation-card")).to_be_in_viewport()

    def test_voice_language_switch_preserves_transcript_not_unknown_fragment_at_390px(self):
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        base = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(base + helper + "?v=voice-appointment-conflict", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        urls = {
            locale: base + "app-network-ai-voice-omnichannel-2026" + suffix + ".html"
            for locale, suffix in (("en", ""), ("pt-BR", "-pt"), ("es", "-es"), ("fr", "-fr"), ("de", "-de"))
        }
        locales = list(urls)
        fragment = "#transcript-review"
        for index, locale in enumerate(locales):
            other = locales[(index + 1) % len(locales)]
            with self.subTest(locale=locale, target=other):
                page.goto("about:blank")
                self.assertEqual(page.goto(urls[locale] + fragment).status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                nav = page.locator("nav.langbar")
                for choice, url in urls.items():
                    expect(nav.locator(f'a[lang="{choice}"]')).to_have_attribute("href", url + fragment)
                nav.locator(f'a[lang="{other}"]').press("Enter")
                expect(page).to_have_url(urls[other] + fragment)
                expect(page.locator("html")).to_have_attribute("lang", other)
                expect(page.locator(fragment)).to_be_focused()
                page.goto(urls[other] + "#unknown")
                expect(nav.locator(f'a[lang="{locale}"]')).to_have_attribute("href", urls[locale])

    def test_voice_appointment_conflict_preserves_keyboard_focus_across_languages(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(base + helper + "?v=voice-appointment-conflict", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        locales = list(LOCALES)
        routes = {}
        for locale, (suffix, _) in LOCALES.items():
            local_suffix = "-pt" if locale == "pt-BR" else suffix
            routes[locale] = base + f"app-network-ai-voice-omnichannel-2026{local_suffix}.html"
        appointments = "#voice-appointments"
        example = "#voice-appointment-conflict"
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for index, locale in enumerate(locales):
                other = locales[(index + 1) % len(locales)]
                with self.subTest(width=width, locale=locale, other=other):
                    page.goto("about:blank")
                    self.assertEqual(page.goto(routes[locale] + appointments).status, 200)
                    expect(page.locator(appointments)).to_be_focused()
                    page.keyboard.press("Tab")
                    entry = page.locator("[data-voice-appointment-example]")
                    expect(entry).to_be_focused()
                    expect(entry).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(routes[locale] + example)
                    expect(page.locator(example)).to_be_focused()
                    expect(page.locator("#voice-appointment-conflict-title")).to_be_in_viewport()
                    switch = page.locator(f'nav.langbar a[lang="{other}"]')
                    expect(switch).to_have_attribute("href", routes[other] + example)
                    switch.press("Enter")
                    expect(page).to_have_url(routes[other] + example)
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    expect(page.locator(example)).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("[data-voice-appointment-back]")).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(routes[other] + appointments)
                    expect(page.locator(appointments)).to_be_focused()
                    page.locator("[data-voice-appointment-example]").press("Enter")
                    handoff_link = page.locator("[data-voice-appointment-handoff]")
                    expect(handoff_link).to_have_attribute("hreflang", other)
                    handoff_link.press("Enter")
                    local_suffix = "-pt" if other == "pt-BR" else LOCALES[other][0]
                    expect(page).to_have_url(base + f"app-network-ai-customer-support-2026{local_suffix}.html#support-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", other)
                    expect(page.locator("#support-handoff")).to_be_focused()

    def test_voice_appointment_field_handoff_requires_local_review_by_keyboard(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-field-guide-fragments-v2.js"
        for query in ("voice-appointment-conflict", "service-request-po-site"):
            page.route(base + helper + "?v=" + query, lambda route:
                       route.fulfill(path=ROOT / helper, content_type="text/javascript"))
        for locale, (suffix, _) in LOCALES.items():
            local_suffix = "-pt" if locale == "pt-BR" else suffix
            voice = f"app-network-ai-voice-omnichannel-2026{local_suffix}.html"
            service = f"datacenter-service-request-guide-2026{suffix}.html"
            page.route(base + service, lambda route, *, path=ROOT / service: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(base + voice + "#voice-appointment-conflict").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#voice-appointment-conflict")
                    expect(example).to_be_focused()
                    expect(example.locator("h2")).to_be_in_viewport()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("data-voice-appointment-back", "")
                    expect(links.nth(0)).to_have_attribute("href", "#voice-appointments")
                    expect(links.nth(1)).to_have_attribute("data-voice-appointment-handoff", "")
                    expect(links.nth(1)).to_have_attribute(
                        "href", f"app-network-ai-customer-support-2026{local_suffix}.html#support-handoff")
                    field = links.nth(2)
                    expect(field).to_have_attribute("data-voice-appointment-field-handoff", "")
                    expect(field).to_have_attribute("href", service + "#review-handoff")
                    expect(field).to_have_attribute("hreflang", locale)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(field).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(base + service + "#review-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#review-handoff")
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def activate_focused_link_with_tab(self, link, *, max_tabs):
        """Use browser Tab order instead of locator.press(), which also moves focus."""
        expect(link).to_have_count(1)
        expect(link).to_be_visible()
        for _ in range(max_tabs):
            if link.evaluate("(el) => el === document.activeElement"):
                break
            self.page.keyboard.press("Tab")
        expect(link).to_be_focused()
        expect(link).to_be_in_viewport()
        self.page.keyboard.press("Enter")

    def test_support_deadlines_open_local_incident_evidence_and_return_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        index = "ticket-support.html"
        page.route(root + index, lambda route: route.fulfill(
            path=ROOT / index, content_type="text/html; charset=utf-8"))
        deadlines = "#support-deadlines"
        evidence = "#incident-evidence"
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            support = f"app-network-ai-customer-support-2026{'-pt' if code == 'pt' else suffix}.html"
            sre = f"app-network-batch57-sept27{suffix}.html"
            for filename in (support, sre):
                page.route(root + filename, lambda route, *, source=ROOT / filename:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    # A fragment-only navigation may have no response if the preceding case
                    # stopped here. Always load a fresh document to test HTTP and native focus.
                    page.goto("about:blank")
                    response = page.goto(root + index + "#" + code)
                    self.assertIsNotNone(response)
                    self.assertEqual(response.status, 200)
                    expect(page.locator(f"#{code}")).to_be_focused()
                    entry = page.locator(f'#{code} h2 a[href="{GUIDE_ROOT}{support}"]')
                    self.activate_focused_link_with_tab(entry, max_tabs=1)
                    expect(page).to_have_url(root + support)
                    forward = page.locator("#steps [data-support-incident-evidence]")
                    expect(forward).to_have_attribute("hreflang", locale)
                    self.activate_focused_link_with_tab(forward, max_tabs=48)
                    expect(page).to_have_url(root + sre + evidence)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(evidence)).to_be_focused()
                    expect(page.locator(evidence + "-title")).to_be_in_viewport()
                    back = page.locator(f'{evidence} a[href="{GUIDE_ROOT}{support}{deadlines}"]')
                    expect(back).to_have_attribute("hreflang", locale)
                    evidence_links = page.locator(f"{evidence} a[href]").count()
                    self.activate_focused_link_with_tab(back, max_tabs=evidence_links)
                    expect(page).to_have_url(root + support + deadlines)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(deadlines)).to_be_focused()
                    expect(page.locator(deadlines)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    monitor = "/agent-sla-monitor/" + ("" if code == "en" else code + "/")
                    expect(page.locator(f'#steps a[href="{monitor}"]')).to_be_focused()

    def test_support_handoff_opens_the_local_voice_example(self):
        page = self.page
        for locale in LOCALES:
            with self.subTest(locale=locale):
                code = "pt" if locale == "pt-BR" else locale
                suffix = "" if code == "en" else f"-{code}"
                source = ORIGIN + GUIDE_ROOT + f"app-network-ai-customer-support-2026{suffix}.html"
                target = f"app-network-ai-voice-omnichannel-2026{suffix}.html#transcript-review"
                self.assertEqual(page.goto(source).status, 200)
                link = page.locator("a.voice-handoff-example")
                expect(link).to_have_attribute("href", target)
                expect(link).to_have_attribute("hreflang", locale)
                link.press("Enter")
                expect(page).to_have_url(ORIGIN + GUIDE_ROOT + target)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                expect(page.locator("#transcript-review")).to_be_focused()

    def test_support_handoff_opens_and_returns_from_the_local_appointment_conflict(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    local_suffix = "-pt" if locale == "pt-BR" else suffix
                    support = base + f"app-network-ai-customer-support-2026{local_suffix}.html#support-handoff"
                    filename = f"app-network-ai-voice-omnichannel-2026{local_suffix}.html"
                    conflict = "#voice-appointment-conflict"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(support).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#support-handoff")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator('a[href$="#pilot-acceptance-example"]')).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("a.voice-handoff-example")).to_be_focused()
                    page.keyboard.press("Tab")
                    link = page.locator("[data-support-appointment-example]")
                    expect(link).to_have_attribute("href", filename + conflict)
                    expect(link).to_have_attribute("hreflang", locale)
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(base + filename + conflict)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator(conflict)).to_be_focused()
                    expect(page.locator("#voice-appointment-conflict-title")).to_be_in_viewport()
                    self.activate_focused_link_with_tab(page.locator("[data-voice-appointment-handoff]"), max_tabs=2)
                    expect(page).to_have_url(support)
                    expect(page.locator("#support-handoff")).to_be_focused()

    def test_holiday_substitute_example_opens_local_field_intake_by_keyboard(self):
        page = self.page
        base = ORIGIN + GUIDE_ROOT
        for suffix, _ in LOCALES.values():
            filename = f"app/network-field-service-showcase{suffix}.html"
            page.route(base + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                path=path, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    support_suffix = "-pt" if locale == "pt-BR" else suffix
                    source = base + f"app-network-ai-customer-support-2026{support_suffix}.html#holiday-substitute-example"
                    target = f"app/network-field-service-showcase{suffix}.html#service-intake"
                    page.goto("about:blank")
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#holiday-substitute-example")).to_be_focused()
                    page.keyboard.press("Tab")
                    link = page.locator("[data-holiday-substitute-intake]")
                    expect(link).to_be_focused()
                    expect(link).to_have_attribute("href", target)
                    expect(link).to_have_attribute("hreflang", locale)
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(base + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#service-intake")).to_be_focused()
                    choices = page.locator("#service-intake").get_by_role("link")
                    expect(choices).to_have_count(8)
                    expected_return = GUIDE_ROOT + f"app-network-ai-customer-support-2026{support_suffix}.html#holiday-substitute-example"
                    back = choices.last
                    expect(back).to_have_attribute("href", expected_return)
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(8):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#holiday-substitute-example")).to_be_focused()
                    expect(page.locator("#holiday-substitute-example")).to_be_in_viewport()

    def test_support_worked_example_language_links_keep_focus(self):
        page = self.page
        anchor = "#support-handoff-worked-example"
        for locale in LOCALES:
            for target_locale in LOCALES:
                if target_locale == locale:
                    continue
                with self.subTest(locale=locale, target_locale=target_locale):
                    source_code = "pt" if locale == "pt-BR" else locale
                    target_code = "pt" if target_locale == "pt-BR" else target_locale
                    source_suffix = "" if source_code == "en" else f"-{source_code}"
                    target_suffix = "" if target_code == "en" else f"-{target_code}"
                    source = f"app-network-ai-customer-support-2026{source_suffix}.html{anchor}"
                    target = f"app-network-ai-customer-support-2026{target_suffix}.html{anchor}"
                    # Start a document navigation even when the prior transition landed here.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(ORIGIN + GUIDE_ROOT + source).status, 200)
                    nav = page.locator("nav.support-example-language")
                    expect(nav.locator("a")).to_have_count(4)
                    link = nav.locator(f'a[hreflang="{target_locale}"]')
                    expect(link).to_have_attribute("href", target)
                    # Wait for native fragment focus before activating a language link.
                    expect(page.locator(anchor)).to_be_focused()
                    for language_link in nav.locator("a").all():
                        page.keyboard.press("Tab")
                        expect(language_link).to_be_focused()
                        if language_link.get_attribute("hreflang") == target_locale:
                            break
                    expect(link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + GUIDE_ROOT + target)
                    expect(page.locator("html")).to_have_attribute("lang", target_locale)
                    expect(page.locator(anchor)).to_be_focused()

    def test_featured_discovery_button_opens_the_local_questionnaire(self):
        page = self.page
        for family in ("ai-data-analytics", "ai-voice-omnichannel"):
            for locale in LOCALES:
                with self.subTest(locale=locale, family=family):
                    code = "pt" if locale == "pt-BR" else locale
                    suffix = "" if code == "en" else f"-{code}"
                    source = ORIGIN + GUIDE_ROOT + f"app-network-{family}-2026{suffix}.html"
                    href = "/discovery/#dq" if locale == "pt-BR" else f"/{locale}/discovery/#dq"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("main section .card")).to_have_count(6)
                    button = page.locator(".disc a.cta.green")
                    expect(button).to_have_count(1)
                    expect(button).to_have_attribute("href", href)
                    expect(button).to_have_attribute("hreflang", locale)
                    button.press("Enter")
                    expect(page).to_have_url(ORIGIN + href)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#dq")).to_be_visible()

    def test_localized_field_cost_card_and_quote_titles_are_visible(self):
        page = self.page
        copy = {
            "pt-BR": ("Prepare os custos do atendimento em campo", "Preparar a cotação de atendimento em campo",
                      "acréscimo mínimo de 40%", "Preparação de cotação para atendimento em campo"),
            "es": ("Prepare los costes del servicio en campo", "Preparar la cotización del servicio en campo",
                   "recargo mínimo del 40%", "Preparación de Cotizaciones de Servicio de Campo"),
            "fr": ("Évaluez les coûts de l’intervention sur site", "Préparer un devis d’intervention sur site",
                   "majoration minimale de 40%", "Préparation des Devis d’Intervention sur Site"),
            "de": ("Kosten für den Vor-Ort-Einsatz ermitteln", "Angebotsprüfung für Vor-Ort-IT-Service",
                   "Mindestaufschlag von 40%", "Angebotsprüfung für Vor-Ort-IT-Service"),
        }
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (heading, label, rate, quote_title) in copy.items():
                with self.subTest(width=width, locale=locale):
                    page.goto(ORIGIN + GUIDES[locale])
                    card = page.locator("article.card.step").filter(
                        has=page.get_by_role("heading", name=heading, exact=True)
                    )
                    expect(card).to_contain_text(rate)
                    cta = card.get_by_role("link", name=label + " →", exact=True)
                    cta.scroll_into_view_if_needed()
                    expect(cta).to_be_in_viewport()
                    cta.press("Enter")
                    target = f"field-quote-readiness-2026{LOCALES[locale][0]}.html"
                    expect(page).to_have_url(ORIGIN + GUIDE_ROOT + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.get_by_role("heading", level=1)).to_have_text(quote_title)

    def test_discovery_preview_continues_to_the_local_readiness_step(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    home = root if locale == "en" else root + f"home-{locale[:2]}.html"
                    page.goto(home + "#discovery-title")
                    page.locator(".discovery-banner a.discovery-home-example").press("Enter")
                    expect(page).to_have_url(root + f"app-to-pilot-paths-2026{suffix}.html#discovery-scope-example")
                    example = page.locator("#discovery-scope-example")
                    expect(example).to_be_focused()
                    next_step = example.locator('a[href$="#pilot-readiness-step"]')
                    expect(next_step).to_have_attribute("hreflang", locale)
                    next_step.press("Enter")
                    expect(page).to_have_url(root + f"app-network-start-here-2026{suffix}.html#pilot-readiness-step")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    heading = page.locator("h2#pilot-readiness-step")
                    expect(heading).to_have_count(1)
                    expect(heading).to_be_focused()
                    expect(heading).to_be_in_viewport()
                    card = page.locator("article").filter(has=heading)
                    expect(card.locator('a[href*="app-selection-evidence-scorecard-2026"]')).to_have_attribute(
                        "href", GUIDE_ROOT + f"app-selection-evidence-scorecard-2026{suffix}.html"
                    )

    def test_home_discovery_preview_focuses_the_local_example_at_both_viewports(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for width, height in ((390, 640), (1366, 768)):
            page.set_viewport_size({"width": width, "height": height})
            for locale, (suffix, _) in LOCALES.items():
                with self.subTest(width=width, locale=locale):
                    home = root if locale == "en" else root + f"home-{locale[:2]}.html"
                    page.goto(home + "#discovery-title")
                    banner = page.locator(".discovery-banner")
                    preview = banner.locator("a.discovery-home-example")
                    expect(preview).to_have_attribute("hreflang", locale)
                    questionnaire = "/discovery/#dq" if locale == "pt-BR" else f"/{locale}/discovery/#dq"
                    expect(banner.locator("a.button")).to_have_attribute("href", questionnaire)
                    preview.scroll_into_view_if_needed()
                    expect(preview).to_be_in_viewport()
                    self.assertTrue(preview.evaluate(
                        "(el) => { const rect = el.getBoundingClientRect(); "
                        "return rect.left >= 0 && rect.right <= innerWidth; }"
                    ))
                    preview.press("Enter")
                    expect(page).to_have_url(root + f"app-to-pilot-paths-2026{suffix}.html#discovery-scope-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#discovery-scope-example")
                    expect(section).to_be_focused()
                    expect(section.locator('a[href$="/discovery/#dq"]')).to_have_attribute(
                        "href", ORIGIN + questionnaire
                    )

    def test_discovery_links_focus_the_same_language_worked_example(self):
        page = self.page
        for locale, (suffix, _) in LOCALES.items():
            for source, (filename, selector) in DISCOVERY_SOURCES.items():
                with self.subTest(locale=locale, source=source):
                    url = ORIGIN + GUIDE_ROOT + f"{filename}{suffix}.html"
                    response = page.goto(url)
                    self.assertEqual(response.status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    link = page.locator(selector)
                    expect(link).to_have_count(1)
                    expect(link).to_be_visible()
                    expect(link).to_have_attribute("hreflang", locale)
                    target = ORIGIN + GUIDE_ROOT + f"app-to-pilot-paths-2026{suffix}.html#discovery-scope-example"
                    if source == "scorecard":
                        # The help link must be the next focus stop after the first criterion.
                        page.locator("#criterion-0").press("Tab")
                        expect(link).to_be_focused()
                        page.keyboard.press("Enter")
                    else:
                        link.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("section#discovery-scope-example")
                    expect(example).to_have_count(1)
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading", level=2)).to_be_visible()
                    questionnaire = "/discovery/#dq" if locale == "pt-BR" else f"/{locale}/discovery/#dq"
                    expect(example.locator('a[href$="/discovery/#dq"]')).to_have_attribute(
                        "href", ORIGIN + questionnaire
                    )


    def test_discovery_scope_round_trips_to_the_local_first_scorecard_criterion_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            scorecard = f"app-selection-evidence-scorecard-2026{suffix}.html"
            pilot = f"app-to-pilot-paths-2026{suffix}.html"
            for name in (scorecard, pilot):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = root + scorecard + "#criterion-0"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    criterion = page.locator("select#criterion-0")
                    expect(criterion).to_be_focused()
                    expect(criterion).to_have_value("0")
                    link = page.locator("#criterion-0-example a")
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + pilot + "#discovery-scope-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#discovery-scope-example")
                    expect(example).to_be_focused()
                    expect(example.locator("h2")).to_be_in_viewport()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(4)
                    back = example.locator(".pilot-scope-scorecard-return")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + scorecard + "#criterion-0")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(criterion).to_be_focused()
                    expect(criterion).to_be_in_viewport()
                    expect(criterion).to_have_value("0")
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()

    def test_translated_product_check_and_translation_case_round_trip_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        exercise = "batch66-sept27"
        slug = "ai-content-translator"
        names = ("guide-ui", "field_calculators", "collection_index", "practice_ui", "practice_topics",
                 "practice_cases", "practice_profiles", "project_topics", "reading_notes", "project_briefs",
                 "work_cases", "finder_copy", "project_map", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        layouts = {name: env.from_string((ROOT / f"_layouts/{name}.html").read_text(encoding="utf-8"))
                   for name in ("collection_reader", "practice", "project_brief")}
        for asset, url, mime in (
            ("collection-reader.css", "collection-reader.css", "text/css"),
            ("project-brief.css", "project-brief.css", "text/css"),
            ("practice.css", "practice.css", "text/css"),
            ("practice.js", "practice.js?v=topic-selector", "text/javascript"),
            ("case-links.js", "case-links.js", "text/javascript"),
        ):
            page.route(root + "assets/" + url, lambda route, *, asset=asset, mime=mime: route.fulfill(
                path=ROOT / "assets" / asset, content_type=mime))
        row = next(row for row in data["collection_index"] if row["id"] == exercise)
        for lang in LOCALES:
            code = lang[:2]
            collection = f"read/{code}/{exercise}.html"
            practice = f"practice/shop-{code}.html"
            brief = f"brief/{code}/{slug}.html"
            for path, name in ((collection, "collection_reader"), (practice, "practice"), (brief, "project_brief")):
                meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                rendered = layouts[name].render(page=meta, site={"data": data})
                page.route(root + path, lambda route, *, rendered=rendered: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))
            for width, height in ((1280, 800), (390, 640)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto(root + collection + "#example")
                    page.locator(f'#example a[href="{GUIDE_ROOT}{practice}#{exercise}"]').press("Enter")
                    expect(page).to_have_url(root + practice + f"#{exercise}")
                    question = page.locator(f"#{exercise}")
                    expect(question).to_be_focused()
                    expect(question.locator("h2")).to_have_text(row["practice"][code]["question"])
                    example = question.locator(f'.profiles a[href="{GUIDE_ROOT}{brief}#task-example"]')
                    expect(example).to_have_count(1)
                    expect(example).to_be_visible()
                    example.press("Enter")
                    expect(page).to_have_url(root + brief + "#task-example")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    case = page.locator("#task-example")
                    expect(case).to_be_focused()
                    expect(case.locator("h2")).to_be_in_viewport()
                    expect(case.locator(".result")).to_have_text(data["work_cases"]["voice"]["result"][code])
                    back = case.locator(f'a[href="{GUIDE_ROOT}{practice}#{exercise}"]')
                    expect(back).to_have_count(1)
                    expect(back).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Tab")
                    expect(case.locator("a.eyebrow")).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(back).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + practice + f"#{exercise}")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(question).to_be_focused()
                    expect(question.locator("h2")).to_be_in_viewport()

    def test_shop_practice_language_switch_keeps_the_topic_menu_in_focus(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        asset = "assets/practice.js"
        page.route(root + asset + "?v=topic-selector", lambda route: route.fulfill(
            path=ROOT / asset, content_type="text/javascript"))
        page.route(root + "assets/practice.css", lambda route: route.fulfill(
            path=ROOT / "assets/practice.css", content_type="text/css"))
        names = ("guide-ui", "field_calculators", "collection_index", "practice_ui",
                 "practice_topics", "practice_cases", "practice_profiles", "project_topics", "reading_notes")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        layout = Environment().from_string((ROOT / "_layouts/practice.html").read_text(encoding="utf-8"))
        for lang in LOCALES:
            path = f"practice/shop-{lang[:2]}.html"
            meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
            rendered = layout.render(page=meta, site={"data": data})
            page.route(root + path, lambda route, *, rendered=rendered: route.fulfill(
                body=rendered, content_type="text/html; charset=utf-8"))

        languages = list(LOCALES)
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, following in zip(languages, languages[1:] + languages[:1]):
                with self.subTest(lang=lang, following=following, width=width):
                    source = root + f"practice/shop-{lang[:2]}.html"
                    target = root + f"practice/shop-{following[:2]}.html"
                    page.goto("about:blank")
                    page.goto(source)
                    menu = page.locator("#topics")
                    expect(page.locator(".languages").locator(f'a[hreflang="{following}"]')).to_have_attribute(
                        "href", target)
                    page.locator('.shortcuts a[href="#topics"]').press("Enter")
                    expect(page).to_have_url(source + "#topics")
                    expect(menu).to_be_focused()
                    choice = page.locator(f'.languages a[hreflang="{following}"]')
                    expect(choice).to_have_attribute("href", target + "#topics")
                    choice.press("Enter")
                    expect(page).to_have_url(target + "#topics")
                    expect(page.locator("html")).to_have_attribute("lang", following)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", target)
                    expect(menu).to_be_focused()
                    expect(menu.locator("h2")).to_be_in_viewport()
                    expect(menu.locator("h2")).to_have_text(data["practice_ui"][following[:2]]["choose"])
                    expect(menu.locator("a")).to_have_count(10)
                    expect(page.locator("#answered")).to_have_text("0")
                    expect(page.locator("#points")).to_have_text("0")
                    page.keyboard.press("Tab")
                    expect(menu.locator("a").first).to_be_focused()
                    page.locator('.shortcuts a.button[href="#batch63-sept27"]').press("Enter")
                    expect(page.locator("#batch63-sept27")).to_be_focused()
                    expect(page.locator(f'.languages a[hreflang="{lang}"]')).to_have_attribute(
                        "href", source + "#batch63-sept27")

    def test_field_practice_opens_the_local_completion_report_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "field_calculators", "collection_index", "practice_ui",
                 "practice_topics", "practice_cases", "practice_profiles", "project_topics", "reading_notes")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        template = Environment().from_string((ROOT / "_layouts/practice.html").read_text(encoding="utf-8"))
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            for topic in ("field", "shop"):
                path = f"practice/{topic}-{code}.html"
                meta = yaml.safe_load((ROOT / path).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=meta, site={"data": data})
                page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                    body=body, content_type="text/html; charset=utf-8"))
            photo = f"field-documentation-readiness{suffix}.html"
            page.route(root + photo, lambda route, *, source=ROOT / photo: route.fulfill(
                path=source, content_type="text/html; charset=utf-8"))
            guide = f"field-service-completion-pack-2026{suffix}.html"
            page.route(root + guide, lambda route, *, source=ROOT / guide: route.fulfill(
                path=source, content_type="text/html; charset=utf-8"))
        for width, height in ((390, 640), (1280, 800)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, (suffix, _) in LOCALES.items():
                with self.subTest(lang=lang, width=width):
                    code = lang[:2]
                    guide = f"field-service-completion-pack-2026{suffix}.html"
                    selector = f'nav.shortcuts a[href="{GUIDE_ROOT}{guide}#report"]'
                    page.goto(root + f"practice/shop-{code}.html")
                    expect(page.locator('nav.shortcuts a[href*="field-service-completion-pack"]')).to_have_count(0)
                    expect(page.locator('nav.shortcuts a[href*="field-documentation-readiness"]')).to_have_count(0)
                    page.goto(root + f"practice/field-{code}.html")
                    link = page.locator(selector)
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_text(data["practice_ui"][code]["report"]["label"])
                    link.press("Enter")
                    expect(page).to_have_url(root + guide + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#report")).to_be_focused()
                    page.goto(root + f"practice/field-{code}.html")
                    photo = f"field-documentation-readiness{suffix}.html"
                    photo_link = page.locator(f'nav.shortcuts a[href="{GUIDE_ROOT}{photo}#photo-restriction"]')
                    expect(photo_link).to_have_count(1)
                    expect(photo_link).to_have_text(data["practice_ui"][code]["noPhoto"])
                    expect(photo_link).to_have_attribute("hreflang", lang)
                    photo_link.press("Enter")
                    expect(page).to_have_url(root + photo + "#photo-restriction")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#photo-restriction")).to_be_focused()

    def test_field_completion_links_to_same_language_practice_on_mobile(self):
        """Exercise the published URL contract without network or publishing."""
        context = self.browser.new_context(
            viewport={"width": 360, "height": 780},
            is_mobile=True,
            has_touch=True,
        )
        self.addCleanup(context.close)
        page = context.new_page()
        guides = {}
        practice = {}
        cases = []
        for locale, (suffix, _) in LOCALES.items():
            code = locale.split("-")[0]
            guide = f"field-service-completion-pack-2026{suffix}.html"
            path = f"practice/field-{code}.html"
            guide_url = ORIGIN + GUIDE_ROOT + guide
            practice_url = ORIGIN + GUIDE_ROOT + path
            guides[guide_url] = ROOT / guide
            practice[practice_url] = locale
            cases.append((locale, guide_url, practice_url))
            # These destinations are rendered by Jekyll in production. Check
            # the actual source metadata while keeping this browser test offline.
            source = (ROOT / path).read_text(encoding="utf-8")
            self.assertIn(f"\nlocale: {code}\n", source)
            self.assertIn("\ntopic: field\n", source)
            self.assertIn("\nlayout: practice\n", source)

        def serve(route):
            request = route.request
            url = request.url
            if request.method != "GET":
                return route.abort()
            if url in guides:
                return route.fulfill(
                    content_type="text/html; charset=utf-8",
                    body=guides[url].read_text(encoding="utf-8"),
                )
            if url in practice and request.is_navigation_request():
                return route.fulfill(
                    content_type="text/html; charset=utf-8",
                    body=f'<!doctype html><html lang="{practice[url]}"><body></body></html>',
                )
            return route.abort()

        context.route("**/*", serve)
        for locale, guide_url, target in cases:
            with self.subTest(locale=locale):
                response = page.goto(guide_url)
                self.assertEqual(response.status, 200)
                expect(page.locator("html")).to_have_attribute("lang", locale)
                field_path = target.removeprefix(ORIGIN + GUIDE_ROOT)
                link = page.locator(f'a[href="{field_path}"]')
                expect(link).to_have_count(1)
                expect(link).to_have_attribute("hreflang", locale)
                expect(link).to_be_visible()
                link.scroll_into_view_if_needed()
                box = link.bounding_box()
                self.assertIsNotNone(box)
                viewport_width = page.evaluate("document.documentElement.clientWidth")
                self.assertEqual(viewport_width, 360)
                self.assertGreaterEqual(box["height"], 44)
                self.assertGreaterEqual(box["x"], -1)
                self.assertLessEqual(box["x"] + box["width"], viewport_width + 1)
                link.click()
                expect(page).to_have_url(target)


    def test_campaign_concept_has_no_unavailable_launch_and_returns_to_local_directory(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        labels = {
            "en": ("📋 Campaign planning and content", "Return to the app directory"),
            "pt": ("📋 Planejamento de campanha e conteúdo", "Voltar ao diretório de apps"),
            "es": ("📋 Planificación de campaña y contenido", "Volver al directorio de apps"),
            "fr": ("📋 Planification de campagne et contenu", "Revenir au répertoire des applications"),
            "de": ("📋 Kampagnen- und Inhaltsplanung", "Zum App-Verzeichnis zurückkehren"),
        }
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else "-" + code
            guide = f"app-network-ai-marketing-campaign-2026{suffix}.html"
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    destination = root + directory + "#more-guides"
                    self.assertEqual(page.goto(destination).status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    expect(page.locator('link[rel="alternate"]')).to_have_count(5)
                    expect(page.locator("main [data-campaign-concept]")).to_be_visible()
                    expect(page.get_by_role("heading", name=labels[code][0], exact=True)).to_be_visible()
                    expect(page.locator("section .card h3")).to_have_count(6)
                    expect(page.locator("section .card a")).to_have_count(0)
                    expect(page.locator('a[href$="/SPOTLIGHT-ai-marketing-campaign-2026.md"]')).to_have_attribute("hreflang", "en")
                    expect(page.locator('a[href$="/APPS_INDEX-BATCH129-MARKETING.md"]')).to_have_attribute("hreflang", "en")
                    back = page.get_by_role("link", name=labels[code][1], exact=True)
                    expect(back).to_have_attribute("href", destination.removeprefix(ORIGIN))
                    expect(back).to_have_attribute("hreflang", lang)
                    page.locator(".disc a.cta.green").press("Tab")
                    expect(back).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(destination)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#more-guides")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()


    def test_roi_hub_opens_local_reporting_guide_without_old_institutional_links(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        hub = "roi-calculator-languages.html"
        guide = "reporting-resources.html"
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for filename in (hub, guide):
            page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        for locale in LOCALES:
            code = locale[:2]
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            calc_href = ORIGIN + "/roi-calculator/" + (code + "/" if code != "en" else "")
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{hub}#{code}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + hub + "#" + code)
                    source = page.locator(f"section#{code}")
                    expect(source).to_have_attribute("lang", locale)
                    expect(source).to_be_focused()
                    expect(source.locator("h2")).to_be_in_viewport()
                    expect(page.locator('a[href*="reporting-resource-guide.html"]')).to_have_count(0)
                    urls = source.locator("a").evaluate_all("(links) => links.map((link) => link.href)")
                    self.assertEqual(urls, [calc_href, root + guide + "#" + code,
                                            ORIGIN + ("/" if code == "en" else f"/{code}/") + "discovery/"])
                    page.keyboard.press("Tab")
                    expect(source.locator("a").nth(0)).to_be_focused()
                    page.keyboard.press("Tab")
                    adjacent = source.locator("a").nth(1)
                    expect(adjacent).to_be_focused()
                    expect(adjacent).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#" + code)
                    target = page.locator(f"section#{code}")
                    expect(target).to_have_attribute("lang", locale)
                    expect(target).to_be_focused()
                    expect(target.locator("h2")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    calculator = target.locator(f'a[href="{calc_href}"]')
                    expect(calculator).to_be_focused()
                    expect(calculator).to_have_attribute("hreflang", locale)


    def test_subscription_renewal_example_replaces_dead_launches_and_opens_local_finops(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        expected_titles = {
            "en": "Fictional example: four seats with no recorded use",
            "pt": "Exemplo fictício: quatro licenças sem uso registrado",
            "es": "Ejemplo ficticio: cuatro licencias sin uso registrado",
            "fr": "Exemple fictif : quatre licences sans utilisation enregistrée",
            "de": "Fiktives Beispiel: vier Lizenzen ohne erfasste Nutzung",
        }
        discovery = {"en":"https://ziontechgroup.com/en/discovery/","pt":"https://ziontechgroup.com/discovery/","es":"https://ziontechgroup.com/es/discovery/","fr":"https://ziontechgroup.com/fr/discovery/","de":"https://ziontechgroup.com/de/discovery/"}
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            guide = f"app-network-saas-optimization-2026{suffix}.html"
            pilot_suffix = "" if code == "en" else "." + ("pt-br" if code == "pt" else code)
            pilot = root + f"finops-pilot-path{pilot_suffix}.html"
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            # The actual downstream localized titles and URL are checked after Pages deploys.
            page.route(pilot, lambda route, *, lang=locale: route.fulfill(
                body=f'<html lang="{lang}"><main>FinOps</main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    destination = root + directory + "#more-guides"
                    self.assertEqual(page.goto(destination).status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    expect(page.locator('link[rel="alternate"]')).to_have_count(5)
                    expect(page.locator('a[href*="/saas-optimization/"], a[href$="/zion-saas-optimization"]')).to_have_count(0)
                    page.locator('header a[href="#saas-renewal-example"]').press("Enter")
                    expect(page).to_have_url(root + guide + "#saas-renewal-example")
                    example = page.locator("#saas-renewal-example")
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading", name=expected_titles[code], exact=True)).to_be_in_viewport()
                    expect(example.locator("ol li")).to_have_count(3)
                    expect(example.locator("li").nth(0)).to_contain_text("20")
                    expect(example.locator("li").nth(2)).to_contain_text("18")
                    expect(page.locator(".disc a.cta.alt")).to_have_attribute("href", destination.removeprefix(ORIGIN))
                    expect(page.locator(".disc a.cta.green")).to_have_attribute("href", discovery[code])
                    page.keyboard.press("Tab")
                    onward = page.locator("[data-finops-pilot-guide]")
                    expect(onward).to_be_focused()
                    expect(onward).to_have_attribute("href", pilot.removeprefix(ORIGIN))
                    expect(onward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(pilot)
                    # Reopen the same guide before testing its institutional exits.
                    # Inspect hrefs without navigating away from the offline fixture.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide + "#saas-renewal-example").status, 200)
                    expect(example).to_be_focused()
                    institutional = ORIGIN if code == "en" else f"{ORIGIN}/{code}/"
                    closing = page.locator("main > p:last-child > a:first-child")
                    footer = page.locator("footer a")
                    for link in (closing, footer):
                        expect(link).to_have_count(1)
                        expect(link).to_have_attribute("href", institutional)
                        expect(link).to_have_attribute("hreflang", locale)
                    if code == "de":
                        expect(page.locator(".disc h2")).to_contain_text("Kostenlose Entdeckung")
                        expect(page.locator(".disc a.cta.green")).to_have_text("Kostenlose Entdeckung starten")
                    for link in (onward, page.locator(".disc a.cta.green"),
                                 page.locator(".disc a.cta.alt"), closing,
                                 page.locator("main > p:last-child > a").nth(1),
                                 page.locator("main > p:last-child > a").nth(2), footer):
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                    expect(footer).to_be_in_viewport()


    def test_task_paths_open_the_supplier_section_in_the_same_language_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for filename in ("task-paths.html", "supplier-evidence.html"):
            page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
        for locale in LOCALES:
            code = locale[:2]
            directory = f"directory-{code}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}task-paths.html#{code}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + "task-paths.html#" + code)
                    article = page.locator(f"article#{code}")
                    expect(article).to_have_attribute("lang", locale)
                    # HTML's scroll-to-fragment algorithm runs the focusing steps for
                    # the indicated element, then sets the sequential-navigation start:
                    # https://html.spec.whatwg.org/multipage/browsing-the-web.html#scrolling-to-a-fragment
                    # The destination is natively focusable via tabindex="-1", without
                    # creating an extra tab stop. No force-focus call after navigation.
                    expect(article).to_have_attribute("tabindex", "-1")
                    expect(article).to_be_focused()
                    field_card = article.locator("ol li").nth(2)
                    expect(field_card.locator("a")).to_have_count(2)
                    previous = field_card.locator('a[href*="field-service-evidence-guide"]')
                    previous.press("Tab")
                    onward = field_card.locator(f'a[href="{GUIDE_ROOT}supplier-evidence.html#{code}"]')
                    expect(onward).to_be_focused()
                    expect(onward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + "supplier-evidence.html#" + code)
                    supplier = page.locator(f"section#{code}")
                    expect(supplier).to_have_attribute("lang", locale)
                    # This cross-document Enter must focus the actual fragment target;
                    # keep this separate from checking what the subsequent Tab selects.
                    expect(supplier).to_have_attribute("tabindex", "-1")
                    expect(supplier).to_be_focused()
                    expect(supplier.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(supplier.locator("a")).to_have_count(5)
                    expect(supplier.locator('a[href*="#quote-cost-evidence-example"]')).to_have_attribute("hreflang", locale)
                    # Use the page keyboard rather than a locator press: do not move
                    # focus before Tab, so it really starts from the new section.
                    page.keyboard.press("Tab")
                    expect(supplier.locator('a[href*="supplier-quote-evidence-workbench"]')).to_be_focused()


    def test_telecom_and_agriculture_q4_return_focuses_the_local_sector_by_keyboard(self):
        import json
        import re
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_includes/agriculture111.html").read_text())
        site = {"data": {"agriculture111": json.loads((ROOT / "_data/agriculture111.json").read_text())}}
        for locale, (index_suffix, _) in LOCALES.items():
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            index = f"app-network-q4-2026-recent-clusters{index_suffix}.html"
            telecom = f"app-network-batch112-oct07{suffix}.html"
            agriculture = f"app-network-batch111-oct07{suffix}.html"
            metadata = yaml.safe_load((ROOT / agriculture).read_text().split("---")[1])
            rendered = template.render(page=metadata, site=site)
            page.route(root + agriculture, lambda route, *, rendered=rendered:
                       route.fulfill(body=rendered, content_type="text/html; charset=utf-8"))
            for filename in (index, telecom):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                for sector, source in (("telecom", telecom), ("agriculture", agriculture)):
                    with self.subTest(locale=locale, width=width, sector=sector):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + source).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        fragment = "#" + sector + "-heading"
                        href = index + fragment if sector == "telecom" else GUIDE_ROOT + index + fragment
                        link = page.locator(f'a[href="{href}"]')
                        expect(link).to_have_count(1)
                        expect(link).to_have_attribute("hreflang", locale)
                        # Start on the existing neighboring control and use native Tab.
                        if sector == "telecom":
                            neighbors = page.locator("footer nav a")
                            expect(neighbors).to_have_count(5)
                            expect(neighbors.nth(3)).to_have_attribute("href", href)
                            previous = neighbors.nth(2)
                        else:
                            previous = link.locator("xpath=../preceding-sibling::li[1]/a")
                            expect(previous).to_have_count(1)
                        previous.focus()
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + index + fragment)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        heading = page.locator(fragment)
                        expect(heading).to_be_focused()
                        expect(heading).to_be_in_viewport()
                        actions = page.locator(f'section[aria-labelledby="{sector}-heading"]').get_by_role("link")
                        expect(actions).to_have_count(6 if sector == "telecom" else 2)
                        expect(actions.first).to_have_attribute("href", re.compile(r"https://github\.com/Zion-support/"))
                        for position in range(1, 6 if sector == "telecom" else 2, 2):
                            guide_link = actions.nth(position)
                            expect(guide_link).to_have_attribute("href", root + source)
                            expect(guide_link).to_have_attribute("hreflang", locale)
                        destination = actions.nth(1)
                        expect(destination).to_have_attribute("href", root + source)
                        expect(destination).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(actions.first).to_be_focused()
                        page.keyboard.press("Tab")
                        expect(destination).to_be_focused()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + source)
                        expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_insurance_related_sector_links_keep_the_directory_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        env = Environment()
        directory_template = env.from_string((ROOT / "_layouts/network_directory.html").read_text())
        agriculture_template = env.from_string((ROOT / "_includes/agriculture111.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors", "agriculture111")}}
        labels = {
            "en": ("Telecom concepts", "Agriculture and FoodTech"),
            "pt": ("Conceitos de telecomunicações", "Agricultura e FoodTech"),
            "es": ("Conceptos de telecomunicaciones", "Agricultura y FoodTech"),
            "fr": ("Concepts télécoms", "Agriculture et FoodTech"),
            "de": ("Telekommunikationskonzepte", "Landwirtschaft und FoodTech"),
        }
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            directory = f"directory-{code}.html"
            insurance = f"app-network-batch113-oct07{suffix}.html"
            telecom = f"app-network-batch112-oct07{suffix}.html"
            agriculture = f"app-network-batch111-oct07{suffix}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            directory_html = directory_template.render(page=metadata, site=site)
            farming_metadata = yaml.safe_load((ROOT / agriculture).read_text().split("---")[1])
            farming_html = agriculture_template.render(page=farming_metadata, site=site)
            for filename, body in ((directory, directory_html), (agriculture, farming_html)):
                page.route(root + filename, lambda route, *, rendered=body: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))
            for filename in (insurance, telecom):
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                for selected, target in enumerate((telecom, agriculture)):
                    with self.subTest(locale=locale, width=width, target=target):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                        entry = f'a[href="{GUIDE_ROOT}{insurance}"]'
                        group = page.locator("#more-guides details").filter(has=page.locator(entry))
                        group.locator("summary").press("Enter")
                        group.locator(entry).press("Enter")
                        expect(page).to_have_url(root + insurance)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        footer = page.locator("footer nav")
                        expected_links = (telecom, agriculture, "https://github.com/Zion-support/zion-app-network",
                                          "/apps/content-hub.html")
                        self.assertEqual(footer.locator("a").evaluate_all(
                            "(links) => links.map((link) => link.getAttribute('href'))"), list(expected_links))
                        page.locator('main a[href*="/discovery/"]').press("Tab")
                        expect(footer.get_by_role("link", name=labels[code][0], exact=True)).to_be_focused()
                        if selected:
                            page.keyboard.press("Tab")
                        link = footer.get_by_role("link", name=labels[code][selected], exact=True)
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        expect(link).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + target)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + target)
                        expect(page.get_by_role("heading", level=1)).to_be_visible()


    def test_agriculture_and_telecom_discovery_links_preserve_the_directory_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        env = Environment()
        directory_template = env.from_string((ROOT / "_layouts/network_directory.html").read_text())
        agriculture_template = env.from_string((ROOT / "_includes/agriculture111.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors", "agriculture111")}}
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            directory = f"directory-{code}.html"
            telecom = f"app-network-batch112-oct07{suffix}.html"
            agriculture = f"app-network-batch111-oct07{suffix}.html"
            discovery = f"/{code}/discovery/"
            directory_metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            farming_metadata = yaml.safe_load((ROOT / agriculture).read_text().split("---")[1])
            directory_html = directory_template.render(page=directory_metadata, site=site)
            farming_html = agriculture_template.render(page=farming_metadata, site=site)
            for filename, body in ((directory, directory_html), (agriculture, farming_html)):
                page.route(root + filename, lambda route, *, rendered=body: route.fulfill(
                    body=rendered, content_type="text/html; charset=utf-8"))
            page.route(root + telecom, lambda route, *, name=telecom: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            # Verify navigation only. The public destination language is checked after deploy.
            page.route(ORIGIN + discovery, lambda route, *, lang=locale: route.fulfill(
                body=f'<html lang="{lang}"><main><h1>Discovery fixture</h1></main></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                for guide, region in ((telecom, "header"), (telecom, "main"), (agriculture, "main")):
                    with self.subTest(locale=locale, width=width, guide=guide, region=region):
                        page.set_viewport_size({"width": width, "height": height})
                        page.goto("about:blank")
                        self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                        selector = f'a[href="{GUIDE_ROOT}{guide}"]'
                        group = page.locator("#more-guides details").filter(has=page.locator(selector))
                        group.locator("summary").press("Enter")
                        group.locator(selector).press("Enter")
                        expect(page).to_have_url(root + guide)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        link = page.locator(f'{region} a[href*="/discovery/"]')
                        expect(link).to_have_count(1)
                        expect(link).to_have_attribute("href", discovery)
                        link.press("Enter")
                        expect(page).to_have_url(ORIGIN + discovery)
                        expect(page.locator("html")).to_have_attribute("lang", locale)


    def test_restored_c_e_master_directory_link_keeps_the_reader_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT + "app/"
        labels = {
            "en": "Master Directory 2026",
            "pt-BR": "Diretório Master 2026",
            "es": "Directorio Maestro 2026",
            "fr": "Annuaire Principal 2026",
            "de": "Hauptverzeichnis 2026",
        }
        for locale, label in labels.items():
            suffix = "" if locale == "en" else "-" + locale[:2]
            collection = f"network-restored-c-e-2026-showcase{suffix}.html"
            directory = f"network-master-directory-2026{suffix}.html"
            for filename in (collection, directory):
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / "app" / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + collection).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    choices = page.locator('a[href*="/app/network-master-directory-2026"]')
                    expect(choices).to_have_count(1)
                    link = page.get_by_role("link", name=label, exact=True)
                    expect(link).to_have_attribute("href", root + directory)
                    if suffix:
                        expect(link).to_have_attribute("hreflang", locale)
                    link.focus()
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + directory)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("h1")).to_contain_text(label)

    def test_restored_d_e_related_collections_keep_the_reader_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT + "app/"
        stems = (
            "network-master-directory-2026",
            "network-restored-a-e-2026-showcase",
            "network-restored-c-e-2026-showcase",
        )
        labels = {
            "en": ("Master Directory 2026", "Restored A–E 2026", "Restored C–E 2026"),
            "pt-BR": ("Diretório Master 2026", "Restaurados A–E 2026", "Restaurados C–E 2026"),
            "es": ("Directorio Maestro 2026", "Restaurados A–E 2026", "Restaurados C–E 2026"),
            "fr": ("Annuaire Principal 2026", "Restaurées A–E 2026", "Restaurés C–E 2026"),
            "de": ("Hauptverzeichnis 2026", "Wiederhergestellt A–E 2026", "Wiederhergestellt C–E 2026"),
        }
        related_selector = ", ".join(f'main a[href*="/app/{stem}"]' for stem in stems)
        for locale, names in labels.items():
            suffix = "" if locale == "en" else "-" + locale[:2]
            source = f"network-restored-d-e-2026-showcase{suffix}.html"
            destinations = [f"{stem}{suffix}.html" for stem in stems]
            for filename in (source, *destinations):
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / "app" / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                page.set_viewport_size({"width": width, "height": height})
                for index, (label, destination) in enumerate(zip(names, destinations)):
                    with self.subTest(locale=locale, width=width, destination=destination):
                        self.assertEqual(page.goto(root + source).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        links = page.locator(related_selector)
                        expect(links).to_have_text(list(names))
                        link = links.nth(index)
                        expect(page.get_by_role("link", name=label, exact=True)).to_have_count(1)
                        expect(link).to_have_attribute("href", root + destination)
                        if suffix:
                            expect(link).to_have_attribute("hreflang", locale)
                        link.focus()
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + destination)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator("h1")).to_contain_text(label)

    def test_restored_a_e_showcase_navigation_keeps_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            source = f"app/network-merged-release-2026-showcase{suffix}.html"
            guide = f"app/network-restored-a-e-2026-showcase{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            site = ORIGIN + "/" + ("" if code == "en" else f"{code}/")
            discovery = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
            for url, file in ((root + source, source), (root + guide, guide), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + source).status, 200)
                    incoming = page.locator('main a[href="' + root + guide + '"]')
                    expect(incoming).to_have_count(1)
                    incoming.press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    nav = page.locator("nav.top a")
                    brand, hub, discovery_link = nav.nth(0), nav.nth(1), nav.nth(2)
                    for link, target in ((brand, site), (hub, root + home), (discovery_link, discovery)):
                        expect(link).to_have_attribute("href", target)
                        expect(link).to_have_attribute("hreflang", lang)
                    main_cta = page.locator("main a.cta")
                    expect(main_cta).to_have_count(1)
                    expect(main_cta).to_have_attribute("href", discovery)
                    expect(main_cta).to_have_attribute("hreflang", lang)
                    footer = page.locator("footer a")
                    expect(footer).to_have_count(2)
                    expect(footer.nth(0)).to_have_attribute("href", root + home)
                    expect(footer.nth(0)).to_have_attribute("hreflang", lang)
                    expect(footer.nth(1)).to_have_attribute("href", "mailto:commercial@ziontechgroup.com")
                    # Native navigation only within the local fixture; never activate mail or questionnaire.
                    brand.press("Tab")
                    expect(hub).to_be_focused()
                    expect(hub).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(discovery_link).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(hub).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_merged_release_showcase_navigation_keeps_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app/network-merged-release-2026-showcase{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            site = ORIGIN + f"/{code}/"
            discovery = site + "discovery/"
            for url, file in ((root + guide, guide), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + guide)
                    actions = page.locator("header a")
                    expect(actions).to_have_count(3)
                    for i, target in enumerate((discovery, root + home, site)):
                        expect(actions.nth(i)).to_have_attribute("href", target)
                        expect(actions.nth(i)).to_have_attribute("hreflang", lang)
                    main_discovery = page.locator("main a.btn.green")
                    expect(main_discovery).to_have_count(1)
                    expect(main_discovery).to_have_attribute("href", discovery)
                    expect(main_discovery).to_have_attribute("hreflang", lang)
                    main_home = page.locator('main a[href="' + site + '"]')
                    expect(main_home).to_have_count(1)
                    expect(main_home).to_have_attribute("hreflang", lang)
                    # Native keyboard order; do not activate institutional or questionnaire links.
                    actions.nth(0).press("Tab")
                    expect(actions.nth(1)).to_be_focused()
                    expect(actions.nth(1)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(actions.nth(2)).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(actions.nth(1)).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_october_showcase_home_and_hub_links_keep_the_visitor_language(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang in LOCALES:
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            source = f"app/network-october-2026-cross-showcase{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            site = ORIGIN + "/" + ("" if code == "en" else f"{code}/")
            footer = ORIGIN if code == "en" else site
            discovery = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
            for url, file in ((root + source, source), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    hub = page.locator("main a.cta:not(.alt):not(.green)")
                    expect(hub).to_have_count(1)
                    expect(hub).to_have_attribute("href", root + home)
                    expect(hub).to_have_attribute("hreflang", lang)
                    institutional = page.locator('main a.cta.alt[href="' + site + '"]')
                    expect(institutional).to_have_count(1)
                    expect(institutional).to_have_attribute("hreflang", lang)
                    expect(page.locator("footer a")).to_have_attribute("href", footer)
                    expect(page.locator("footer a")).to_have_attribute("hreflang", lang)
                    expect(page.locator('main a.cta.green[href="' + discovery + '"]')).to_have_attribute("hreflang", lang)
                    finder = page.locator("main a[data-october-project-finder]")
                    expect(finder).to_have_attribute("href", GUIDE_ROOT + f"projects-{code}.html#search")
                    expect(finder).to_have_attribute("hreflang", lang)
                    # Confirm native sequential focus without leaving the offline fixture.
                    hub.press("Tab")
                    expect(institutional).to_be_focused()
                    expect(institutional).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(hub).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_october_showcase_opens_the_local_hr_and_legal_batches(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            showcase = f"app/network-october-2026-cross-showcase{suffix}.html"
            batches = [f"app-network-batch{number}-oct04{suffix}.html" for number in (75, 74)]
            for filename in (showcase, *batches):
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                page.set_viewport_size({"width": width, "height": height})
                for index, filename in enumerate(batches):
                    with self.subTest(locale=locale, width=width, batch=filename):
                        self.assertEqual(page.goto(root + showcase).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        links = page.locator('main a[href*="app-network-batch75-oct04"], '
                                             'main a[href*="app-network-batch74-oct04"]')
                        expect(links).to_have_count(2)
                        link = links.nth(index)
                        expect(link).to_have_attribute("href", root + filename)
                        if suffix:
                            expect(link).to_have_attribute("hreflang", locale)
                        link.focus()
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + filename)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator("h1")).to_contain_text(str((75, 74)[index]))
                        return_link = page.locator("main a[data-october-showcase-return]")
                        expect(return_link).to_have_count(1)
                        expect(return_link).to_have_attribute("href", GUIDE_ROOT + showcase)
                        expect(return_link).to_have_attribute("hreflang", locale)
                        return_link.focus()
                        expect(return_link).to_be_focused()
                        expect(return_link).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + showcase)
                        expect(page.locator("html")).to_have_attribute("lang", locale)

    def test_october_showcase_opens_the_local_manufacturing_guides(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        template = Environment().from_string((ROOT / "_layouts/project_brief.html").read_text())
        names = ("guide-ui", "finder_copy", "project_briefs", "work_cases",
                 "project_map", "collection_index")
        data = {name: json.loads((ROOT / "_data" / f"{name}.json").read_text(encoding="utf-8")) for name in names}
        root = ORIGIN + GUIDE_ROOT
        topics = ("predictive-maintenance-ai", "quality-vision-inspector", "production-schedule-ai")
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            showcase = f"app/network-october-2026-cross-showcase{suffix}.html"
            guides = [f"brief/{code}/{topic}.html" for topic in topics]
            page.route(root + showcase, lambda route, *, name=showcase: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for path in guides:
                meta = yaml.safe_load((ROOT / path).read_text().split("---", 2)[1])
                rendered = template.render(page=meta, site={"data": data})
                page.route(root + path, lambda route, *, body=rendered: route.fulfill(
                    body=body, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                page.set_viewport_size({"width": width, "height": height})
                for path in guides:
                    with self.subTest(locale=locale, width=width, guide=path):
                        self.assertEqual(page.goto(root + showcase).status, 200)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        expect(page.locator('a[href*="october-2026-batch15.html"]')).to_have_count(0)
                        expect(page.locator('a[href$="APPS_INDEX-BATCH-95.md"]')).to_have_attribute(
                            "hreflang", "en")
                        link = page.locator(f'main .card a[href="{GUIDE_ROOT}{path}"]')
                        expect(link).to_have_count(1)
                        expect(link).to_have_attribute("hreflang", locale)
                        link.focus()
                        expect(link).to_be_focused()
                        expect(link).to_be_in_viewport()
                        with page.expect_navigation() as landed:
                            page.keyboard.press("Enter")
                        self.assertEqual(landed.value.status, 200)
                        expect(page).to_have_url(root + path)
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        title = data["project_briefs"]["items"][Path(path).stem]["titles"][code]
                        expect(page.locator("main h1")).to_have_text(title)
                        # Existing navigation remains available; this link returns to
                        # the specific collection and section someone came from.
                        expect(page.locator('main a[rel="prev"]')).to_have_count(1)
                        expect(page.locator('main a[rel="next"]')).to_have_count(1)
                        expect(page.locator('main .groups a')).to_have_count(1)
                        back = page.locator('main a[data-october-manufacturing-return]')
                        expect(back).to_have_count(1)
                        expect(back).to_have_attribute("href", GUIDE_ROOT + showcase + "#manufacturing")
                        expect(back).to_have_attribute("hreflang", locale)
                        expect(back).to_contain_text(data["project_briefs"]["ui"][code]["octoberManufacturingBack"])
                        back.focus()
                        expect(back).to_be_focused()
                        expect(back).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + showcase + "#manufacturing")
                        expect(page.locator("html")).to_have_attribute("lang", locale)
                        heading = page.locator("h2#manufacturing")
                        expect(heading).to_be_focused()
                        expect(heading).to_be_in_viewport()

            other = f"brief/{code}/ai-agent-fleet.html"
            meta = yaml.safe_load((ROOT / other).read_text().split("---", 2)[1])
            rendered = template.render(page=meta, site={"data": data})
            page.route(root + other, lambda route: route.fulfill(
                body=rendered, content_type="text/html; charset=utf-8"))
            self.assertEqual(page.goto(root + other).status, 200)
            expect(page.locator("main a[data-october-manufacturing-return]")).to_have_count(0)

    def test_october_showcase_govtech_links_distinguish_live_pages_and_repositories(self):
        import json
        from liquid import Environment

        root = ORIGIN + GUIDE_ROOT
        github = "https://github.com/Zion-support/"
        live = ("traffic-flow-optimizer", "utility-outage-predictor")
        repository_only = ("permit-processing-copilot", "citizen-request-triage")
        guide = "guide-govtech-sustainability-showcase"
        names = ("collection_index", "guide-ui", "field_calculators", "reading_notes",
                 "practice_cases", "practice_ui", "sectors", "project_topics")
        data = {name: json.loads((ROOT / "_data" / f"{name}.json").read_text(encoding="utf-8"))
                for name in names}
        template = Environment().from_string((ROOT / "_layouts/collection_reader.html").read_text())
        row = next(item for item in data["collection_index"] if item["id"] == guide)
        page = self.page
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            source = f"app/network-october-2026-cross-showcase{suffix}.html"
            target = f"read/{code}/{guide}.html"
            render = template.render(page={"entry_key": guide, "locale": code}, site={"data": data})
            page.route(root + source, lambda route, *, name=source: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            page.route(root + target, lambda route, *, body=render: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + source).status, 200)
                    section = page.locator("main section").filter(has=page.locator("h2#govtech"))
                    expect(section.locator(".card")).to_have_count(4)
                    for slug in (*live, *repository_only):
                        expect(section.locator(f'a[href="{github}{slug}"]')).to_have_count(1)
                        live_link = section.locator(f'a[href="{ORIGIN}/{slug}/"]')
                        if slug in live:
                            expect(live_link).to_have_count(1)
                            expect(live_link).to_have_attribute("hreflang", "en")
                        else:
                            expect(live_link).to_have_count(0)
                    localized = section.locator(f'a[href="{GUIDE_ROOT}{target}"]')
                    expect(localized).to_have_attribute("hreflang", locale)
                    localized.focus()
                    expect(localized).to_be_focused()
                    expect(localized).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("main h1")).to_have_text(row["titles"][code])

    def test_october_showcase_reaches_project_finder_and_english_discovery_guide(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        guide_url = ORIGIN + "/apps/discovery-showcase.html"
        names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                 "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in names}
        layout = Environment().from_string(
            (ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        asset = "assets/project-finder.js"
        page.route(root + asset + "?v=finder-standalone-navigation", lambda route:
                   route.fulfill(path=ROOT / asset, content_type="text/javascript; charset=utf-8"))
        # Production smoke independently checks the institutional guide's title and language.
        page.route(guide_url, lambda route: route.fulfill(
            body='<html lang="en"><main><h1>Free AI Discovery guide</h1></main></html>',
            content_type="text/html; charset=utf-8"))
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            source = f"app/network-october-2026-cross-showcase{suffix}.html"
            filename = f"projects-{code}.html"
            finder = root + filename + "#search"
            page.route(root + source, lambda route, *, name=source: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            meta = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
            rendered = layout.render(page=meta, site={"data": data})
            page.route(root + filename, lambda route, *, html=rendered: route.fulfill(
                body=html, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + source).status, 200)
                    expect(page.locator('main a[href*="/app-network-october-2026"]')).to_have_count(0)
                    link = page.locator('main a[data-october-project-finder]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("href", GUIDE_ROOT + filename + "#search")
                    expect(link).to_have_attribute("hreflang", locale)
                    link.focus()
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(finder)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    search = page.locator("#search")
                    expect(search).to_be_in_viewport()
                    expect(search).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("#find")).to_be_focused()
                    if code == "en":
                        self.assertEqual(page.goto(root + source).status, 200)
                        expect(page.locator('main a[href$="/app-network-discovery.html"]')).to_have_count(0)
                        expect(page.locator("main a.cta.green")).to_have_attribute(
                            "href", ORIGIN + "/en/discovery/")
                        guide = page.locator(f'main a[href="{guide_url}"]')
                        expect(guide).to_have_text("Read the Discovery guide →")
                        expect(guide).to_have_attribute("hreflang", "en")
                        guide.focus()
                        expect(guide).to_be_focused()
                        expect(guide).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(guide_url)
                        expect(page.locator("html")).to_have_attribute("lang", "en")

    def test_discovery_archive_describes_on_screen_results_and_opens_the_local_form(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        guarantees = (
            ("instantly", "guaranteed", "zero lead loss"),
            ("instantaneamente", "garantida", "zero perda"),
            ("al instante", "garantizada", "cero pérdida"),
            ("instantanément", "garantie", "zéro perte"),
            ("sofort", "garantierte", "null lead-verlust"),
        )
        for locale, unsupported in zip(LOCALES, guarantees):
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            source = f"app/network-discovery-showcase{suffix}.html"
            target = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
            page.route(root + source, lambda route, *, name=source: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator('nav a[href*="network-discovery-showcase"]')).to_have_count(5)
                    summary = page.locator("body").inner_text().lower()
                    meta = page.locator('meta[name="description"]').get_attribute("content").lower()
                    for stale in ("830+", "800+", *unsupported):
                        self.assertNotIn(stale, summary + " " + meta)
                    expect(page.locator('a[href*="/app-network-october-2026"]')).to_have_count(0)
                    expect(page.locator('a[href*="/apps/october-2026-batch5.html"], '
                                        'a[href*="/apps/october-2026-batch6.html"]')).to_have_count(0)
                    if code != "en":
                        finder = page.locator("a[data-archive-project-finder]")
                        expect(finder).to_have_attribute("href", GUIDE_ROOT + f"projects-{code}.html#search")
                        expect(finder).to_have_attribute("hreflang", locale)
                    primary = page.locator("a[data-archive-discovery-start]")
                    expect(primary).to_have_attribute("href", target)
                    expect(primary).to_have_attribute("hreflang", locale)
                    primary.focus()
                    expect(primary).to_be_focused()
                    expect(primary).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#dq")).to_be_visible()

    def test_october_showcase_opens_the_local_free_discovery(self):
        page = self.page
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            filename = f"app/network-october-2026-cross-showcase{suffix}.html"
            source = ORIGIN + GUIDE_ROOT + filename
            target = ORIGIN + ("/discovery/" if code == "pt" else f"/{code}/discovery/")
            page.route(source, lambda route, *, path=ROOT / filename:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    button = page.locator('main a.cta.green[href*="/discovery/"]')
                    expect(button).to_have_count(1)
                    expect(button).to_have_attribute("href", target)
                    expect(button).to_have_attribute("hreflang", locale)
                    button.focus()
                    expect(button).to_be_focused()
                    expect(button).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#dq")).to_be_visible()

    def test_claims_showcase_links_to_the_documented_concept_in_the_same_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        labels = {
            "en": ("Claims triage (documented concept)", "Read the original concept overview (English)"),
            "pt": ("Triagem de sinistros (conceito documentado)", "Ler a descrição original do conceito (em inglês)"),
            "es": ("Triaje de siniestros (concepto documentado)", "Leer la descripción original del concepto (en inglés)"),
            "fr": ("Tri des sinistres (concept documenté)", "Lire la présentation originale du concept (en anglais)"),
            "de": ("Schadentriage (dokumentiertes Konzept)", "Die ursprüngliche Konzeptbeschreibung lesen (Englisch)"),
        }
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            directory = f"directory-{code}.html"
            showcase = f"app/network-trusted-hiring-claims-2026-showcase{suffix}.html"
            insurance = f"app-network-batch113-oct07{suffix}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for filename in (showcase, insurance):
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{showcase}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + showcase)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator('a[href$="/zion-claims-triage-ai/"]')).to_have_count(0)
                    page.locator('a[href$="/technician-scheduler-ai/"]').press("Tab")
                    claim = page.get_by_role("link", name=labels[code][0], exact=True)
                    expect(claim).to_be_focused()
                    expect(claim).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + insurance + "#claims-triage-concept")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    notice = page.locator("p.notice#claims-triage-concept")
                    # A focusable fragment target gets native focus when the browser
                    # navigates to it; there is no programmatic focus in this test.
                    expect(notice).to_have_attribute("tabindex", "-1")
                    expect(notice).to_be_focused()
                    expect(notice).to_be_in_viewport()
                    source = page.locator('main a[href="https://github.com/Zion-support/zion-claims-triage-ai"]')
                    page.keyboard.press("Tab")
                    expect(source).to_be_focused()
                    page.keyboard.press("Tab")
                    optional = page.get_by_role("link", name=labels[code][1], exact=True)
                    expect(optional).to_be_focused()
                    expect(optional).to_have_attribute("href", ORIGIN + "/zion-claims-triage-ai/")
                    expect(optional).to_have_attribute("hreflang", "en")


    def test_legal_care_showcase_links_to_restored_collection_in_the_same_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        labels = {
            "en": "Browse the restored app collection",
          "pt": "Explorar a coleção de apps restaurados",
            "es": "Explorar la colección de aplicaciones restauradas",
          "fr": "Découvrir la collection d’applications restaurées",
            "de": "Die Sammlung wiederhergestellter Apps ansehen"
        }
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            directory = f"directory-{code}.html"
            showcase = f"app/network-legal-care-2026-showcase{suffix}.html"
            collection = f"app/network-restored-tail-2026-showcase{suffix}.html"
            metadata = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            render = template.render(page=metadata, site=site)
            page.route(root + directory, lambda route, *, body=render: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for filename in (showcase, collection):
                page.route(root + filename, lambda route, *, name=filename: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{showcase}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + showcase)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    related = page.locator('main a[href*="/network-restored-tail-2026-showcase"]')
                    expect(related).to_have_count(1)
                    expect(related).to_have_text(labels[code])
                    expect(related).to_have_attribute("href", root + collection)
                    expect(related).to_have_attribute("hreflang", locale)
                    page.locator("main ul li").last.get_by_role("link").last.press("Tab")
                    expect(related).to_be_focused()
                    expect(related).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + collection)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator('link[rel="canonical"]')).to_have_attribute("href", root + collection)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()


    def test_voice_field_guide_prioritizes_a_fictional_local_handoff_over_concepts(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        layout = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        data = {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                for name in ("more_guides", "practice_ui", "sectors")}
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            directory = f"directory-{code}.html"
            guide = f"app-network-voice-field-2026{suffix}.html"
            target_suffix = "-pt-br" if code == "pt" else suffix
            handoff = f"field-visit-handoff-2026{target_suffix}.html"
            meta = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            html = layout.render(page=meta, site={"data": data})
            page.route(root + directory, lambda route, *, body=html: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for file in (guide, handoff):
                page.route(root + file, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("main .guide-status")).to_be_visible()
                    expect(page.locator('main a[href*="voice-field-automation"]')).to_have_count(0)
                    expect(page.locator("main .cards h3")).to_have_count(6)
                    example = page.locator("main a[data-field-handoff-guide]")
                    expect(page.locator("main a").first).to_have_attribute("data-field-handoff-guide", "")
                    page.locator("nav.langbar a").last.press("Tab")
                    expect(example).to_be_focused()
                    expect(example).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#sample-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("h2#sample-handoff")).to_be_in_viewport()


    def test_localization_guide_browse_action_keeps_the_app_network_language(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-" + code
            directory = f"directory-{code}.html"
            guide = f"app-network-multilingual-localization-2026{suffix}.html"
            home = "" if code == "en" else f"home-{code}.html"
            meta = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            render = template.render(page=meta, site=site)
            page.route(root + directory, lambda route, *, body=render: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for url, file in ((root + guide, guide), (root + home, home or "index.html")):
                page.route(url, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{guide}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    directory_example = page.locator("[data-localization-directory]")
                    expect(directory_example).to_have_attribute("href", GUIDE_ROOT + directory)
                    discovery = page.locator("main .disc a.cta.green")
                    prefix = "" if locale == "pt-BR" else f"/{code}"
                    expect(discovery).to_have_attribute("href", ORIGIN + prefix + "/discovery/#dq")
                    expect(discovery).to_have_attribute("hreflang", locale)
                    cards = page.locator("main .cards .card")
                    expect(cards).to_have_count(6)
                    for card in cards.all():
                        expect(card.get_by_role("heading", level=3)).to_be_visible()
                        expect(card.locator("p")).to_be_visible()
                        expect(card.get_by_role("link")).to_have_count(0)
                    expect(page.locator("a[href*='/multilingual-localization/']")).to_have_count(0)
                    expect(page.locator("header [data-localization-scope]")).to_be_visible()
                    directory_example.press("Enter")
                    expect(page).to_have_url(root + directory)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    page.go_back()
                    expect(page).to_have_url(root + guide)
                    # Tab from the Discovery link without opening the questionnaire.
                    discovery.press("Tab")
                    hub = page.locator("main .disc a.cta.alt")
                    expect(hub).to_be_focused()
                    expect(hub).to_be_in_viewport()
                    expect(hub).to_have_attribute("href", root + home)
                    expect(hub).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + home)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()
                    # Reopen the guide without activating either institutional link.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    discovery.press("Tab")
                    expect(hub).to_be_focused()
                    institutional = ORIGIN if locale == "en" else f"{ORIGIN}/{code}/"
                    closing = page.locator("main > p:last-child > a").nth(0)
                    notes = page.locator("main > p:last-child > a")
                    footer = page.locator("footer a")
                    expect(notes).to_have_count(3)
                    expect(footer).to_have_count(1)
                    for link in (closing, footer):
                        expect(link).to_have_attribute("href", institutional)
                        expect(link).to_have_attribute("hreflang", locale)
                    docs = "https://github.com/Zion-support/zion-app-network/blob/main/"
                    expect(notes.nth(1)).to_have_attribute("href", docs + "SPOTLIGHT-multilingual-localization-2026.md")
                    expect(notes.nth(2)).to_have_attribute("href", docs + "APPS_INDEX-BATCH124-LOCALE.md")
                    for link in (notes.nth(1), notes.nth(2)):
                        expect(link).to_have_attribute("hreflang", "en")
                    for link in (closing, notes.nth(1), notes.nth(2), footer):
                        page.keyboard.press("Tab")
                        expect(link).to_be_focused()
                    expect(footer).to_be_in_viewport()


    def test_field_support_guide_opens_local_deadline_and_team_hour_tools(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-pt-br" if code == "pt" else "-" + code
            support = f"app-network-sept26-support{suffix}.html"
            field = f"app-network-sept26-support-field{suffix}.html"
            for file in (support, field):
                page.route(root + file, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for slug in ("service-sla-tracker", "field-workforce-analytics"):
                tool = ORIGIN + f"/{slug}/" + ("" if code == "en" else f"{code}/")
                # Only navigation is mocked here; the published tools are checked separately.
                page.route(tool, lambda route, *, lang=locale: route.fulfill(
                    body=f'<html lang="{lang}"><h1>Field tool fixture</h1></html>',
                    content_type="text/html; charset=utf-8"))
                for width, height in ((390, 640), (1366, 768)):
                    for link_index in (0, 1):
                        with self.subTest(locale=locale, slug=slug, width=width, link=link_index):
                            page.set_viewport_size({"width": width, "height": height})
                            page.goto("about:blank")
                            self.assertEqual(page.goto(root + support).status, 200)
                            entry = page.locator(f'a[href="{field}"]')
                            expect(entry).to_have_count(1)
                            entry.press("Enter")
                            expect(page).to_have_url(root + field)
                            expect(page.locator("html")).to_have_attribute("lang", locale)
                            card = page.locator("main article.card").filter(
                                has=page.locator(f'a[href="https://github.com/Zion-support/{slug}"]'))
                            links = card.locator(f'a[href^="{ORIGIN}/{slug}/"]')
                            expect(links).to_have_count(2)
                            for link in links.all():
                                expect(link).to_have_attribute("href", tool)
                                expect(link).to_have_attribute("hreflang", locale)
                            link = links.nth(link_index)
                            link.press("Enter")
                            expect(page).to_have_url(tool)
                            expect(page.locator("html")).to_have_attribute("lang", locale)


    def test_rented_equipment_site_change_keeps_local_release_and_report_links(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        helper = "assets/preserve-return-guide-v2.js"
        page.route(root + helper, lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        for locale, (suffix, _) in LOCALES.items():
            name = f"field-visit-handoff-2026{suffix}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            url = root + name
            sample = url + "#rented-equipment-site-change"
            custody = f"asset-return-verification-guide{suffix}.html"
            for path in (name, report, custody):
                page.route(root + path, lambda route, *, source=ROOT / path:
                           route.fulfill(path=source, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(sample).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#rented-equipment-site-change")
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(section.locator("p").first).to_contain_text("DEMO-R22")
                    expect(section.locator("ol li")).to_have_count(3)
                    expect(section.locator("ol li").first).to_contain_text("DEMO-R22")
                    expect(section.locator("ol li").nth(1)).to_contain_text("(PO)")
                    expect(section.locator("form,input,button")).to_have_count(0)
                    expect(page.locator('input[type="checkbox"]')).to_have_count(12)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    self.assertEqual(section.get_by_role("link").evaluate_all(
                        "(links) => links.map((link) => link.getAttribute('href'))"
                    ), ["#main", report + "#report", custody + "#split-custody",
                        GUIDE_ROOT + f"form-builder-planning-guide{suffix}.html#request-to-completion"])
                    find_checklist = section.locator('a[href="#main"]')
                    expect(find_checklist).to_have_count(1)
                    expect(find_checklist).to_have_attribute("href", "#main")
                    page.keyboard.press("Tab")
                    expect(find_checklist).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#main")
                    expect(page.locator("#main")).to_be_focused()
                    expect(page.locator("#checklist-title")).to_be_in_viewport()

                    page.goto("about:blank")
                    self.assertEqual(page.goto(sample).status, 200)
                    expect(section).to_be_focused()
                    page.keyboard.press("Tab")
                    page.keyboard.press("Tab")
                    find_report = section.locator(f'a[href="{report}#report"]')
                    expect(find_report).to_have_count(1)
                    expect(find_report).to_be_focused()
                    expect(find_report).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()

                    page.goto("about:blank")
                    self.assertEqual(page.goto(sample).status, 200)
                    expect(section).to_be_focused()
                    for _ in range(3):
                        page.keyboard.press("Tab")
                    find_custody = section.locator(f'a[href="{custody}#split-custody"]')
                    expect(find_custody).to_have_count(1)
                    expect(find_custody).to_have_attribute("hreflang", locale)
                    expect(find_custody).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + custody + "#split-custody")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#split-custody")).to_be_focused()
                    expect(page.locator("#split-custody-title")).to_be_in_viewport()

                    split = page.locator("#split-custody")
                    links = split.get_by_role("link")
                    expect(links).to_have_count(9)
                    expect(links.nth(7)).to_have_attribute(
                        "href", GUIDE_ROOT + f"app/network-industry-planning{suffix}.html#logistics-shift-handoff")
                    for index in range(9):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    back = links.nth(8)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + name + "#rented-equipment-site-change")
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(sample)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(find_checklist).to_be_focused()

    def test_incident_timing_and_pending_acceptance_round_trip_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            report = f"field-service-completion-pack-2026{suffix}.html"
            checklist = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            heading = "tempos-do-incidente" if locale == "pt-BR" else "incident-timing"
            for filename in (report, checklist):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + report + "#" + heading).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    timing = page.locator("#" + heading)
                    expect(timing).to_be_focused()
                    actions = page.locator(f'section[aria-labelledby="{heading}"] a')
                    expect(actions).to_have_count(3)
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()
                    page.keyboard.press("Tab")
                    forward = actions.nth(1)
                    expect(forward).to_be_focused()
                    expect(forward).to_have_attribute("href", checklist + "#acceptance-pending-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + checklist + "#acceptance-pending-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#acceptance-pending-example")).to_be_focused()
                    links = page.locator(".card:has(> #acceptance-pending-example) a[href]")
                    expect(links).to_have_count(9)
                    # The representative test is before the focused acceptance heading.
                    for index in range(1, 9):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    back = links.last
                    expect(back).to_have_attribute("data-acceptance-incident-timing", "")
                    expect(back).to_have_attribute("href", report + "#" + heading)
                    expect(back).to_have_attribute("hreflang", locale)
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#" + heading)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(timing).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(actions.first).to_be_focused()

    def test_field_completion_rollback_example_returns_to_local_report(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            name = f"field-service-completion-pack-2026{suffix}.html"
            url = root + name
            page.route(url, lambda route, *, path=ROOT / name:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            acceptance = f"app-network-operations-evidence-checklist-2026{suffix}.html"
            acceptance_url = root + acceptance
            page.route(acceptance_url, lambda route, *, path=ROOT / acceptance:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            handoff = f"field-visit-handoff-2026{suffix}.html"
            page.route(root + handoff, lambda route, *, path=ROOT / handoff:
                       route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(url + "#rollback-example").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    panel = page.get_by_role("region", name=page.locator("#rollback-example-title").inner_text())
                    expect(panel).to_be_focused()
                    expect(panel.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(panel.locator("p").first).to_contain_text("DEMO-27")
                    expect(panel.locator("p").first).to_contain_text("14:10 (UTC−03:00)")
                    expect(panel.locator("li")).to_have_count(3)
                    expect(panel.locator("li").nth(0)).to_contain_text("DEMO-27-A")
                    expect(panel.locator("li").nth(1)).to_contain_text("14:20 (UTC−03:00)")
                    expect(panel.locator("li").nth(1)).to_contain_text("DEMO-27-B")
                    expect(panel.locator("li").nth(2)).to_contain_text("15:00 (UTC−03:00)")
                    expect(panel.get_by_role("link")).to_have_count(3)
                    report_link = panel.locator('a[href="#report"]')
                    acceptance_link = panel.locator("a.rollback-acceptance-evidence")
                    expect(acceptance_link).to_have_attribute("href", acceptance + "#acceptance-pending-example")
                    expect(acceptance_link).to_have_attribute("hreflang", locale)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(acceptance_link).to_be_focused()
                    expect(acceptance_link).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#report")
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()
                    page.goto(url + "#rollback-example")
                    expect(panel).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(acceptance_link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(acceptance_url + "#acceptance-pending-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    target = page.locator("#acceptance-pending-example")
                    expect(target).to_be_focused()
                    expect(target).to_be_in_viewport()
                    expect(page.locator('dl[aria-labelledby="acceptance-pending-example"] dd')).to_have_count(3)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

                    # Start from a shared acceptance URL with no prior rollback page.
                    page.goto("about:blank")
                    self.assertEqual(page.goto(acceptance_url + "#acceptance-pending-example").status, 200)
                    expect(target).to_be_focused()
                    choices = page.locator(".card:has(> #acceptance-pending-example) a[href]")
                    document_name = f"field-documentation-readiness{suffix}.html"
                    customer_suffix = "-pt" if locale == "pt-BR" else suffix
                    ordered = (
                        name + "#representative-test",
                        name + "#departure-example-title",
                        f"app-network-start-here-2026{suffix}.html#operational-evidence-step",
                        f"app-network-customer-success-suite-2026{customer_suffix}.html#customer-case-acceptance-title",
                        name + "#report",
                        document_name + "#pedido-titulo",
                        document_name + "#report-handoff-example",
                        name + "#rollback-example",
                    )
                    expect(choices).to_have_count(len(ordered) + 1)
                    timing_anchor = 'tempos-do-incidente' if locale == 'pt-BR' else 'incident-timing'
                    expect(choices.last).to_have_attribute('href', name + '#' + timing_anchor)
                    expect(choices.last).to_have_attribute('hreflang', locale)
                    expect(choices.last).to_have_attribute('data-acceptance-incident-timing', '')
                    for index, href in enumerate(ordered):
                        choice = choices.nth(index)
                        expect(choice).to_have_attribute("href", href)
                        expect(choice).to_have_attribute("hreflang", locale)
                        if index > 0:  # The representative test link precedes the focused heading.
                            page.keyboard.press("Tab")
                            expect(choice).to_be_focused()
                    expect(choices.nth(len(ordered) - 1)).to_have_attribute("data-acceptance-rollback-example", "")
                    expect(choices.nth(len(ordered) - 1)).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(url + "#rollback-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(panel).to_be_focused()
                    expect(panel.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(panel).to_contain_text("DEMO-27")
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.keyboard.press("Tab")
                    expect(report_link).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(acceptance_link).to_be_focused()
                    page.keyboard.press("Tab")
                    scope = panel.locator("[data-rollback-scope-change]")
                    expect(scope).to_be_focused()
                    expect(scope).to_be_in_viewport()
                    expect(scope).to_have_attribute("href", handoff + "#scope-change-title")
                    expect(scope).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#scope-change-title")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#scope-change-title")).to_be_focused()
                    expect(page.locator("#scope-change-title")).to_be_in_viewport()

    def test_field_completion_report_links_to_shared_time_and_local_team_hours(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for locale in LOCALES:
            code = locale[:2]
            suffix = "" if code == "en" else "-pt-br" if code == "pt" else "-" + code
            directory = f"directory-{code}.html"
            report = f"field-service-completion-pack-2026{suffix}.html"
            tool_url = ORIGIN + "/field-workforce-analytics/" + ("" if code == "en" else f"{code}/")
            data = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=data, site=site)
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + report, lambda route, *, name=report: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            # The published app's UI language is checked separately without touching inputs.
            page.route(tool_url, lambda route, *, lang=locale: route.fulfill(
                body=f'<html lang="{lang}"><h1>Team hours fixture</h1></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#service-planning-title").status, 200)
                    entry = page.locator(f'a[href="{GUIDE_ROOT}{report}#report"]')
                    entry.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("#report")).to_be_focused()

                    def open_example():
                        example = page.locator("#report [data-shared-time-example]")
                        page.locator("#report a.report-photo-restriction").press("Tab")
                        expect(example).to_be_focused()
                        expect(example).to_be_in_viewport()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(root + report + "#shared-ticket-time")
                        worked = page.locator("section#shared-ticket-time")
                        expect(worked).to_be_focused()
                        expect(worked.get_by_role("heading")).to_be_in_viewport()
                        expect(worked.locator("ol li")).to_have_count(3)
                        return worked

                    worked = open_example()
                    tool = worked.locator("[data-shared-time-tool]")
                    expect(tool).to_have_attribute("hreflang", locale)
                    expect(tool).to_have_attribute("href", tool_url.removeprefix(ORIGIN))
                    page.keyboard.press("Tab")
                    expect(tool).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(worked.locator("[data-shared-time-report]")).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("#report")).to_be_focused()
                    worked = open_example()
                    page.keyboard.press("Tab")
                    expect(worked.locator("[data-shared-time-tool]")).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(tool_url)
                    expect(page.locator("html")).to_have_attribute("lang", locale)


    def test_pilot_baseline_worked_example_round_trips_to_local_evidence_without_submitting(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        directory_template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            directory = f"directory-{code}.html"
            guide = f"app-to-pilot-paths-2026{suffix}.html"
            scorecard = f"app-selection-evidence-scorecard-2026{suffix}.html"
            meta = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = directory_template.render(page=meta, site=site)
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            for file in (guide, scorecard):
                page.route(root + file, lambda route, *, name=file: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#service-planning-title").status, 200)
                    planning = page.locator('section[aria-labelledby="service-planning-title"]')
                    entry = planning.locator(f'a[href="{GUIDE_ROOT}{guide}"]')
                    entry.press("Enter")
                    expect(page).to_have_url(root + guide)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    page.locator('#pilot-contents a[href="#pilot-readiness-gap"]').press("Tab")
                    start = page.locator('#pilot-contents a[href="#pilot-case-mix"]')
                    expect(start).to_be_focused()
                    expect(start).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#pilot-case-mix")
                    sample = page.locator("#pilot-case-mix")
                    expect(sample).to_be_focused()
                    expect(sample.get_by_role("heading")).to_be_in_viewport()
                    expect(sample).to_contain_text("12")
                    expect(sample).to_contain_text("6")
                    score_link = sample.locator("[data-pilot-baseline-scorecard]")
                    page.keyboard.press("Tab")
                    expect(score_link).to_be_focused()
                    expect(score_link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + scorecard + "#criterion-1-baseline-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    note = page.locator("#criterion-1-baseline-example")
                    expect(note).to_be_focused()
                    expect(note).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    back = note.locator("[data-scorecard-baseline-example]")
                    expect(back).to_be_focused()
                    expect(back).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + guide + "#pilot-case-mix")
                    expect(sample).to_be_focused()
                    expect(sample.get_by_role("heading")).to_be_in_viewport()


    def test_comparable_pilot_case_returns_to_local_planning_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            planning = f"app-network-batch40-sept25{suffix}.html"
            pilot = f"app-to-pilot-paths-2026{suffix}.html"
            for name in (planning, pilot):
                page.route(root + name, lambda route, *, name=name: route.fulfill(
                    path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    source = root + planning + "#more-planning"
                    self.assertEqual(page.goto(source).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#more-planning")
                    expect(section).to_be_focused()
                    planning_links = section.get_by_role("link")
                    expect(planning_links).to_have_count(8)
                    forward = planning_links.nth(5)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + pilot + "#pilot-case-mix")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(6):
                        page.keyboard.press("Tab")
                        expect(planning_links.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + pilot + "#pilot-case-mix")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    sample = page.locator("#pilot-case-mix")
                    expect(sample).to_be_focused()
                    expect(sample.locator("h2")).to_be_in_viewport()
                    links = sample.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("data-pilot-baseline-scorecard", "")
                    expect(links.nth(1)).to_have_attribute("href", "#pilot-contents")
                    back = links.nth(2)
                    expect(back).to_have_attribute("data-pilot-case-mix-planning-return", "")
                    expect(back).to_have_attribute("href", planning + "#more-planning")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(3):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.locator("h2")).to_be_in_viewport()

    def test_thirty_day_planner_opens_local_comparable_pilot_example_with_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        planner = "pilot-planner-languages.html"
        template = Environment().from_string((ROOT / "_layouts/network_directory.html").read_text())
        site = {"data": {name: json.loads((ROOT / "_data" / f"{name}.json").read_text())
                         for name in ("more_guides", "practice_ui", "sectors")}}
        page.route(root + planner, lambda route: route.fulfill(
            path=ROOT / planner, content_type="text/html; charset=utf-8"))
        for locale, (suffix, _) in LOCALES.items():
            code = locale[:2]
            directory = f"directory-{code}.html"
            target = f"app-to-pilot-paths-2026{suffix}.html"
            meta = yaml.safe_load((ROOT / directory).read_text().split("---")[1])
            rendered = template.render(page=meta, site=site)
            page.route(root + directory, lambda route, *, body=rendered: route.fulfill(
                body=body, content_type="text/html; charset=utf-8"))
            page.route(root + target, lambda route, *, filename=target: route.fulfill(
                path=ROOT / filename, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + directory + "#more-guides").status, 200)
                    entry = f'a[href="{GUIDE_ROOT}{planner}#{code}"]'
                    group = page.locator("#more-guides details").filter(has=page.locator(entry))
                    group.locator("summary").press("Enter")
                    group.locator(entry).press("Enter")
                    expect(page).to_have_url(root + planner + "#" + code)
                    lane = page.locator("section#" + code)
                    expect(lane).to_be_focused()
                    expect(lane).to_have_attribute("lang", locale)
                    expect(lane.get_by_role("heading")).to_be_in_viewport()
                    links = lane.get_by_role("link")
                    expect(links).to_have_count(6)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    link = lane.locator("[data-planner-pilot-baseline]")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    expect(link).to_have_attribute("href", GUIDE_ROOT + target + "#pilot-case-mix")
                    expect(link).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + target + "#pilot-case-mix")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    sample = page.locator("#pilot-case-mix")
                    expect(sample).to_be_focused()
                    expect(sample.get_by_role("heading")).to_be_in_viewport()
                    expect(sample).to_contain_text("12")
                    expect(sample).to_contain_text("6")



    def test_dispatch_archive_opens_the_local_overlap_example_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        repo = "https://github.com/Zion-support/dispatch-window-optimizer"
        original = ORIGIN + "/dispatch-window-optimizer/"
        names = ("archive_tables", "more_guides")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        layout = Environment().from_string((ROOT / "_layouts/archived_app_table.html").read_text(encoding="utf-8"))
        for locale, (suffix, _) in LOCALES.items():
            source_suffix = "-pt" if locale == "pt-BR" else suffix
            source = f"app-network-batch33-sept25{source_suffix}.html"
            meta = yaml.safe_load((ROOT / source).read_text(encoding="utf-8").split("---")[1])
            rendered = layout.render(page=meta, site={"data": data})
            page.route(root + source, lambda route, *, html=rendered: route.fulfill(
                body=html, content_type="text/html; charset=utf-8"))
            filename = "" if locale == "en" else f"index-{locale.lower()}.html"
            target = original + filename
            # The separately published page uses this focusable heading in each locale.
            page.route(target, lambda route, *, locale=locale: route.fulfill(
                body=f'<html lang="{locale}"><h2 id="window-overlap-example" tabindex="-1">Example</h2></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + source + "#apps").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    main = page.locator("#apps")
                    expect(main).to_be_focused()
                    expect(main.locator("tbody tr")).to_have_count(12)
                    link = main.locator(f'a[href="{target.removeprefix(ORIGIN)}#window-overlap-example"]')
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", locale)
                    expect(link).to_have_text(data["archive_tables"]["tables"]["batch33"]["copy"]
                                         [locale[:2]]["exampleLink"]["label"])
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()
                    existing = main.locator(f'tbody a[href="{original}"]')
                    source_link = main.locator(f'tbody a[href="{repo}"]')
                    for action in (existing, source_link):
                        page.keyboard.press("Tab")
                        expect(action).to_be_focused()
                    for action in (existing, link):
                        page.keyboard.press("Shift+Tab")
                        expect(action).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target + "#window-overlap-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#window-overlap-example")).to_be_focused()

    def test_directory_and_finder_open_the_published_native_workload_estimator(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        data_names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                      "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                      "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8"))
                for name in data_names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, content_type in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version,
                       lambda route, *, path=ROOT / "assets" / asset, mime=content_type:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        field_group = next(g for g in data["more_guides"]["groups"] if g["title"]["en"] == "Field services and suppliers")
        for lang in LOCALES:
            code = lang[:2]
            directory_file, finder_file = (f"directory-{code}.html", f"projects-{code}.html")
            directory, finder = root + directory_file, root + finder_file
            estimator_path = "/dispatch-window-optimizer/" + ("" if code == "en" else f"index-{lang.lower()}.html")
            estimator = ORIGIN + estimator_path
            for filename, template in ((directory_file, directory_layout), (finder_file, finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=rendered: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            page.route(estimator, lambda route, *, lang=lang: route.fulfill(
                body=f'<html lang="{lang}"><h1>Workload estimator fixture</h1></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory + "#more-guides").status, 200)
                    category = page.locator("#more-guides > details:not(.section-languages)").filter(
                        has_text=field_group["title"][code])
                    summary = category.locator("summary")
                    link = category.locator(f'a[href="{estimator_path}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    summary.press("Enter")
                    for entry in field_group["links"]:
                        page.keyboard.press("Tab")
                        entry_path = entry["href"][code]
                        expect(category.locator(f'a[href="{entry_path}"]')).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(estimator)
                    expect(page.locator("html")).to_have_attribute("lang", lang)

                    anchor = "#p-dispatch-window-optimizer"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    locator = result.locator("h2 a")
                    expect(locator).to_be_focused()
                    expect(locator).to_have_attribute("href", estimator_path)
                    expect(locator).to_have_attribute("hreflang", lang)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(estimator)
                    expect(page.locator("html")).to_have_attribute("lang", lang)


    def test_directory_and_finder_open_localized_depot_transfer_preserving_overview_and_example(self):
        self._check_localized_secondary_guide(
            "depot-stock-balancer", "transfer-readiness", "transfer-example", "Field services and suppliers",
            localized_overview=True, collection_ids=())

    def test_directory_and_finder_open_localized_report_freshness_preserving_brief_and_example(self):
        self._check_localized_secondary_guide(
            "report-scheduler-ai", "report-freshness", "freshness-example", "Pilots, costs and reporting",
            localized_brief=True, collection_ids=("guide-data-quantum-devops-showcase", "batch67-sept27"))

    def test_directory_and_finder_open_the_localized_kubernetes_guide_preserving_english_app(self):
        self._check_localized_secondary_guide(
            "k8s-rightsizer-ai", "cpu-requests", "cpu-request-example", "AI and technology")

    def test_directory_and_finder_open_the_localized_terraform_guide_preserving_english_app(self):
        self._check_localized_secondary_guide(
            "terraform-cost-guard", "cost-review", "cost-example", "Pilots, costs and reporting")

    def _check_localized_secondary_guide(
            self, slug, guide_stem, fragment, group_title, *, localized_brief=False, localized_overview=False,
            collection_ids=("guide-blog-october-2026-app-network", "guide-data-quantum-devops-showcase",
                            "batch64-sept27", "spotlight")):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                 "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        page.route(root + "assets/project-finder.js?v=finder-standalone-navigation", lambda route: route.fulfill(
            path=ROOT / "assets/project-finder.js", content_type="text/javascript; charset=utf-8"))
        page.route(root + "assets/project-finder.css?v=search-focus-1", lambda route: route.fulfill(
            path=ROOT / "assets/project-finder.css", content_type="text/css; charset=utf-8"))
        group = next(g for g in data["more_guides"]["groups"] if g["title"]["en"] == group_title)
        total = len(data["project_map"])
        localized_primary = localized_brief or localized_overview
        for lang, (suffix, _) in LOCALES.items():
            code = lang[:2]
            directory_file, finder_file = f"directory-{code}.html", f"projects-{code}.html"
            directory, finder = root + directory_file, root + finder_file
            target_path = f"/{slug}/{guide_stem}{suffix}.html"
            target = f"{target_path}#{fragment}"
            primary_path = GUIDE_ROOT + f"brief/{code}/{slug}.html" if localized_brief else f"/{slug}/"
            if localized_overview:
                primary_path = f"/{code}/{slug}/"
            primary_language = lang if localized_primary else "en"
            for filename, template in ((directory_file, directory_layout), (finder_file, finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=rendered: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
                if filename == finder_file:
                    page.route(finder + "?local=1", lambda route, *, html=rendered: route.fulfill(
                        body=html, content_type="text/html; charset=utf-8"))
            # The native guide deploys independently. Its live language and fragment are checked after Pages.
            page.route(ORIGIN + target_path, lambda route, *, lang=lang, fragment=fragment: route.fulfill(
                body=f'<html lang="{lang}"><h2 id="{fragment}" tabindex="-1">Fictional example</h2></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1280, 800)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(directory + "#more-guides").status, 200)
                    category = page.locator("#more-guides > details:not(.section-languages)").filter(
                        has_text=group["title"][code])
                    link = category.locator(f'a[href="{target}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    category.locator("summary").press("Enter")
                    for entry in group["links"]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                        if entry["href"][code] == target:
                            break
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + target)
                    expect(page.locator("#" + fragment)).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)

                    anchor = "#p-" + slug
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_have_count(1)
                    expect(result).to_be_focused()
                    primary = result.locator("h2 a")
                    expect(primary).to_have_attribute("href", primary_path)
                    expect(primary).to_have_attribute("hreflang", primary_language)
                    expect(result.locator(".tag")).to_have_text(primary_language.split("-")[0].upper())
                    expect(result.locator(".tag")).to_have_attribute("lang", primary_language)
                    sample = result.locator(".sample")
                    expect(sample).to_have_count(1 if localized_primary else 0)
                    expect(result.locator("a.scenario")).to_have_count(0)
                    if localized_primary:
                        expect(sample).to_have_attribute("href", primary_path + "#task-example")
                    expect(page.locator("#search output")).to_contain_text(f"{total} / {total}")
                    page.keyboard.press("Tab")
                    expect(primary).to_be_focused()
                    if localized_primary:
                        page.keyboard.press("Tab")
                        expect(sample).to_be_focused()
                    existing = result.locator(".context a:not(.standalone-guide):not(.sample)")
                    expect(existing).to_have_count(len(collection_ids))
                    for index, section in enumerate(collection_ids):
                        page.keyboard.press("Tab")
                        expect(existing.nth(index)).to_be_focused()
                        expect(existing.nth(index)).to_have_attribute("href", GUIDE_ROOT + f"collections-{code}.html#{section}")
                    guide = result.locator(".standalone-guide")
                    expect(guide).to_have_count(1)
                    page.keyboard.press("Tab")
                    expect(guide).to_be_focused()
                    expect(guide).to_be_in_viewport()
                    expect(guide).to_have_attribute("hreflang", lang)
                    expect(guide).to_have_attribute("href", target)
                    expect(guide).to_have_text(data["project_map"][slug]["standalone"][code]["name"])
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + target)
                    expect(page.locator("#" + fragment)).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)

                    self.assertEqual(page.goto(finder + "?local=1#search").status, 200)
                    expect(page.locator("#local")).to_be_checked()
                    if localized_primary or lang == "en":
                        expect(result).to_be_visible()
                    else:
                        expect(result).to_be_hidden()
                    page.locator("#samples").check()
                    if localized_primary:
                        expect(result).to_be_visible()
                    else:
                        expect(result).to_be_hidden()


    def test_directory_and_finder_open_the_localized_cloud_cost_estimator_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                 "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        directory_layout = env.from_string((ROOT / "_layouts/network_directory.html").read_text(encoding="utf-8"))
        finder_layout = env.from_string((ROOT / "_layouts/project_finder.html").read_text(encoding="utf-8"))
        for asset, version, mime in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version, lambda route, *, path=ROOT / "assets" / asset, mime=mime:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        pilot_group = next(group for group in data["more_guides"]["groups"]
                           if group["title"]["en"] == "Pilots, costs and reporting")
        for lang in LOCALES:
            code = lang[:2]
            directory_file, finder_file = f"directory-{code}.html", f"projects-{code}.html"
            directory, finder = root + directory_file, root + finder_file
            suffix = "" if code == "en" else f"index-{lang.lower()}.html"
            target_path = "/cloud-cost-estimator/" + suffix
            target_url = ORIGIN + target_path
            target_fragment = "#estimator-title"
            for filename, template in ((directory_file, directory_layout), (finder_file, finder_layout)):
                metadata = yaml.safe_load((ROOT / filename).read_text(encoding="utf-8").split("---")[1])
                rendered = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=rendered: route.fulfill(
                    body=html, content_type="text/html; charset=utf-8"))
            # Published calculator lives in another repository. Only its language and
            # focusable heading are stubbed; the browser dispatches native navigation.
            page.route(target_url, lambda route, *, lang=lang: route.fulfill(
                body=f'<html lang="{lang}"><h1 id="estimator-title" tabindex="-1">Calculator fixture</h1></html>',
                content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(directory + "#more-guides").status, 200)
                    category = page.locator("#more-guides > details:not(.section-languages)").filter(
                        has_text=pilot_group["title"][code])
                    link = category.locator(f'a[href="{target_path + target_fragment}"]')
                    expect(link).to_have_count(1)
                    expect(link).not_to_be_visible()
                    category.locator("summary").press("Enter")
                    for entry in pilot_group["links"]:
                        page.keyboard.press("Tab")
                        expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target_url + target_fragment)
                    expect(page.locator("#estimator-title")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)

                    anchor = "#p-cloud-cost-estimator"
                    self.assertEqual(page.goto(finder + anchor).status, 200)
                    result = page.locator(anchor)
                    expect(result).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(result.locator("h2 a")).to_be_focused()
                    expect(result.locator("h2 a")).to_have_attribute("href", f"/{code}/cloud-cost-estimator/")
                    for existing in result.locator(".context a:not(.standalone-guide)").all():
                        page.keyboard.press("Tab")
                        expect(existing).to_be_focused()
                    direct = result.locator("a.standalone-guide")
                    page.keyboard.press("Tab")
                    expect(direct).to_be_focused()
                    expect(direct).to_have_attribute("hreflang", lang)
                    expect(direct).to_have_attribute("href", target_path + target_fragment)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target_url + target_fragment)
                    expect(page.locator("#estimator-title")).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", lang)



    def test_directory_and_finder_open_standalone_recovery_and_energy_tools_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "finder_copy", "field_calculators", "project_map", "collection_index",
                 "project_topics", "project_search_labels", "project_briefs", "guide-catalog-navigation",
                 "more_guides", "practice_ui", "sectors")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        env = Environment()
        templates = {"directory": env.from_string((ROOT / "_layouts/network_directory.html").read_text()),
                     "projects": env.from_string((ROOT / "_layouts/project_finder.html").read_text())}
        for asset, version, mime in (
            ("project-finder.js", "?v=finder-standalone-navigation", "text/javascript"),
            ("project-finder.css", "?v=search-focus-1", "text/css"),
        ):
            page.route(root + "assets/" + asset + version, lambda route, *, path=ROOT / "assets" / asset, mime=mime:
                       route.fulfill(path=path, content_type=mime + "; charset=utf-8"))
        group = next(item for item in data["more_guides"]["groups"] if item["title"]["en"] == "AI and technology")
        for lang in LOCALES:
            code = lang[:2]
            for surface, template in templates.items():
                filename = f"{surface}-{code}.html"
                metadata = yaml.safe_load((ROOT / filename).read_text().split("---")[1])
                rendered = template.render(page=metadata, site={"data": data})
                page.route(root + filename, lambda route, *, html=rendered:
                           route.fulfill(body=html, content_type="text/html; charset=utf-8"))
            suffix = "" if code == "en" else f"index-{lang.lower()}.html"
            tools = (("rto-rpo-planner", "planner-title"), ("green-cloud-picker", ""),
                     ("energy-usage-optimizer", "energy-title"))
            for slug, fragment in tools:
                page.route(ORIGIN + f"/{slug}/" + suffix,
                           lambda route, *, lang=lang, fragment=fragment: route.fulfill(
                               body=f'<html lang="{lang}"><h1 id="{fragment}" tabindex="-1">Tool fixture</h1></html>',
                               content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                for slug, fragment in tools:
                    with self.subTest(locale=lang, width=width, tool=slug):
                        target = f"/{slug}/" + suffix + (f"#{fragment}" if fragment else "")
                        page.set_viewport_size({"width": width, "height": height})
                        self.assertEqual(page.goto(root + f"directory-{code}.html#more-guides").status, 200)
                        category = page.locator("#more-guides > details:not(.section-languages)").filter(
                            has_text=group["title"][code])
                        link = category.locator(f'a[href="{target}"]')
                        expect(link).to_have_count(1)
                        expect(link).not_to_be_visible()
                        category.locator("summary").press("Enter")
                        for entry in group["links"]:
                            page.keyboard.press("Tab")
                            expect(category.locator(f'a[href="{entry["href"][code]}"]')).to_be_focused()
                            if entry["href"][code] == target:
                                break
                        expect(link).to_be_focused()
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(ORIGIN + target)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        if fragment:
                            expect(page.locator("#" + fragment)).to_be_focused()

                        finder = root + f"projects-{code}.html"
                        anchor = "#p-" + slug
                        self.assertEqual(page.goto(finder + anchor).status, 200)
                        result = page.locator(anchor)
                        expect(result).to_be_focused()
                        page.keyboard.press("Tab")
                        primary = result.locator("h2 a")
                        expect(primary).to_be_focused()
                        expect(primary).to_have_attribute("href", target)
                        expect(primary).to_have_attribute("hreflang", lang)
                        expect(result.locator("a.sample")).to_have_count(0)
                        page.keyboard.press("Enter")
                        expect(page).to_have_url(ORIGIN + target)
                        expect(page.locator("html")).to_have_attribute("lang", lang)
                        if fragment:
                            expect(page.locator("#" + fragment)).to_be_focused()


                        if slug == "energy-usage-optimizer":
                            # Exercise the real JS with an isolated result and no navigation anchors.
                            self.assertEqual(page.goto(finder).status, 200)
                            status = page.locator("#search output")
                            expect(status).to_contain_text("482 / 482")
                            legacy_first = page.locator("#p-cloud-cost-estimator .previous")
                            legacy_last = page.locator("#p-green-cloud-picker .next")
                            self.assertEqual(legacy_first.evaluate("(link) => link.hash"), "#p-green-cloud-picker")
                            self.assertEqual(legacy_last.evaluate("(link) => link.hash"), "#p-cloud-cost-estimator")
                            energy = page.locator(anchor)
                            expect(energy.locator(".previous, .next")).to_have_count(0)
                            query = page.locator("#find")
                            query.fill(energy.locator("h2 a").inner_text())
                            expect(page.locator("#projects article:not([hidden])")).to_have_count(1)
                            expect(energy).to_be_visible()
                            expect(status).to_contain_text("1 / 482")
                            query.fill("")
                            expect(status).to_contain_text("482 / 482")
                            self.assertEqual(legacy_first.evaluate("(link) => link.hash"), "#p-green-cloud-picker")
                            self.assertEqual(legacy_last.evaluate("(link) => link.hash"), "#p-cloud-cost-estimator")


    def test_visit_window_representative_test_handoff_uses_native_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for asset in ("assets/network-guides.css", "assets/operations-cases.css"):
            page.route(root + asset, lambda route, *, path=ROOT / asset:
                       route.fulfill(path=path, content_type="text/css; charset=utf-8"))
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=completion-departure", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        for locale, (report_suffix, _) in LOCALES.items():
            case_suffix = "-pt" if locale == "pt-BR" else report_suffix
            case = f"app-network-batch91-oct05{case_suffix}.html"
            report = f"field-service-completion-pack-2026{report_suffix}.html"
            for name in (case, report):
                page.route(root + name, lambda route, *, path=ROOT / name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width in (390, 1366):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": 800})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + case + "#main").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#main")).to_be_focused()
                    answer = page.locator("details.answer")
                    summary = answer.locator("summary")
                    links = answer.get_by_role("link", include_hidden=True)
                    expect(links).to_have_count(2)
                    expect(answer).to_have_js_property("open", False)
                    expect(links.nth(0)).to_be_hidden()
                    expect(links.nth(1)).to_be_hidden()
                    page.keyboard.press("Tab")
                    expect(summary).to_be_focused()
                    page.keyboard.press("Space")
                    expect(answer).to_have_js_property("open", True)
                    first = links.nth(0)
                    second = links.nth(1)
                    expect(first).to_have_attribute("data-visit-report-handoff", "")
                    expect(first).to_have_attribute("href", GUIDE_ROOT + report + "#report")
                    expect(first).to_have_attribute("hreflang", locale)
                    expect(second).to_have_attribute("data-visit-representative-test", "")
                    expect(second).to_have_attribute("href", GUIDE_ROOT + report + "#representative-test")
                    expect(second).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(second).to_be_focused()
                    expect(second).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#representative-test")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#representative-test")).to_be_focused()
                    expect(page.locator("#representative-test-title")).to_be_in_viewport()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))

    def test_visit_window_pending_report_handoff_uses_native_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for asset in ("assets/network-guides.css", "assets/operations-cases.css"):
            page.route(root + asset, lambda route, *, path=ROOT / asset:
                       route.fulfill(path=path, content_type="text/css; charset=utf-8"))
        helper = "assets/preserve-field-guide-fragments-v2.js"
        page.route(root + helper + "?v=completion-departure", lambda route:
                   route.fulfill(path=ROOT / helper, content_type="text/javascript; charset=utf-8"))
        for locale, (report_suffix, _) in LOCALES.items():
            case_suffix = "-pt" if locale == "pt-BR" else report_suffix
            case = f"app-network-batch91-oct05{case_suffix}.html"
            report = f"field-service-completion-pack-2026{report_suffix}.html"
            for name in (case, report):
                page.route(root + name, lambda route, *, path=ROOT / name:
                           route.fulfill(path=path, content_type="text/html; charset=utf-8"))
            for width in (390, 1366):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": 800})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + case + "#main").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#main")).to_be_focused()
                    answer = page.locator("details.answer")
                    summary = answer.locator("summary")
                    link = answer.locator("[data-visit-report-handoff]")
                    expect(link).to_have_count(1)
                    expect(link).to_be_hidden()
                    expect(answer).to_have_js_property("open", False)
                    page.keyboard.press("Tab")
                    expect(summary).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("#tools a").first).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(summary).to_be_focused()
                    page.keyboard.press("Space")
                    expect(answer).to_have_js_property("open", True)
                    expect(link).to_be_visible()
                    expect(link).to_have_attribute("href", GUIDE_ROOT + report + "#report")
                    expect(link).to_have_attribute("hreflang", locale)
                    self.assertEqual(page.evaluate("window.innerWidth"), width)
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= innerWidth"))
                    page.keyboard.press("Tab")
                    expect(link).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + report + "#report")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#report")).to_be_focused()
                    expect(page.locator("#report-title")).to_be_in_viewport()


    def test_crew_case_reaches_same_language_native_staffing_link_by_keyboard(self):
        import json
        from liquid import Environment
        import yaml

        page = self.page
        root = ORIGIN + GUIDE_ROOT
        names = ("guide-ui", "project_briefs", "work_cases", "finder_copy")
        data = {name: json.loads((ROOT / f"_data/{name}.json").read_text(encoding="utf-8")) for name in names}
        source = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        layout = Environment().from_string(source)
        routes = {"en": "", "pt-BR": "index-pt-br.html", "es": "index-es.html",
                  "fr": "index-fr.html", "de": "index-de.html"}
        for width, height in ((1280, 800), (390, 640)):
            page.set_viewport_size({"width": width, "height": height})
            for lang, filename in routes.items():
                with self.subTest(lang=lang, width=width):
                    case = f"cases-{lang[:2]}.html"
                    meta = yaml.safe_load((ROOT / case).read_text(encoding="utf-8").split("---")[1])
                    html = layout.render(page=meta, site={"data": data})
                    page.unroute(root + case)
                    page.route(root + case, lambda route, *, html=html: route.fulfill(
                        body=html, content_type="text/html; charset=utf-8"))
                    page.goto("about:blank")
                    page.goto(root + case + "#crew")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    prior = page.locator('#crew a[href*="app-network-batch55-sept27"]')
                    link = page.locator("#crew [data-staffing-example]")
                    expect(prior).to_have_count(1)
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_attribute("href",
                        f"{ORIGIN}/it-staffing-calculator/{filename}#staffing-example")
                    prior.press("Tab")
                    expect(link).to_be_focused()
                    expect(link).to_be_in_viewport()

    def test_implementation_vault_manual_cards_and_local_routes_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for lang, status, notes_text, rollup_text in (
            ("en", "Planning concept — standalone app availability not verified", "Historical concept notes (EN)", "Historical batch rollup (EN)"),
            ("pt-BR", "Conceito de planejamento — disponibilidade do aplicativo independente não verificada", "Notas históricas do conceito (EN)", "Resumo histórico do lote (EN)"),
            ("es", "Concepto de planificación — disponibilidad de la aplicación independiente sin verificar", "Notas históricas del concepto (EN)", "Resumen histórico del lote (EN)"),
            ("fr", "Concept de planification — disponibilité de l’application autonome non vérifiée", "Notes historiques du concept (EN)", "Récapitulatif historique du lot (EN)"),
            ("de", "Planungskonzept – Verfügbarkeit der eigenständigen App nicht bestätigt", "Historische Konzeptnotizen (EN)", "Historische Chargenübersicht (EN)"),
        ):
            code = lang[:2]
            suffix = "" if code == "en" else f"-{code}"
            guide = f"app-network-implementation-vault-2026{suffix}.html"
            page.route(root + guide, lambda route, *, name=guide: route.fulfill(
                path=ROOT / name, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(lang=lang, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    self.assertEqual(page.goto(root + guide).status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator(".card")).to_have_count(6)
                    expect(page.locator(".card :is(a,button,input,textarea,select,[tabindex])")).to_have_count(0)
                    expect(page.locator(".app-availability")).to_have_count(6)
                    for label in page.locator(".app-availability").all():
                        expect(label).to_have_text(status)
                        expect(label).to_be_visible()
                    self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
                    discovery = page.locator(".disc a.cta.green")
                    browse = page.locator(".disc a.cta.alt")
                    route = "/discovery/" if code == "pt" else f"/{code}/discovery/"
                    expect(discovery).to_have_attribute("href", ORIGIN + route)
                    expect(discovery).to_have_attribute("hreflang", lang)
                    expect(browse).to_have_attribute("href", root + ("" if code == "en" else f"home-{code}.html"))
                    expect(browse).to_have_attribute("hreflang", lang)
                    notes = page.get_by_role("link", name=notes_text, exact=True)
                    rollup = page.get_by_role("link", name=rollup_text, exact=True)
                    expect(notes).to_have_attribute("hreflang", "en")
                    expect(rollup).to_have_attribute("hreflang", "en")
                    page.locator(".langbar a").last.press("Tab")
                    expect(discovery).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(page.locator("main > p a").first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(notes).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(rollup).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(notes).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(page.locator("main > p a").first).to_be_focused()
                    page.keyboard.press("Shift+Tab")
                    expect(browse).to_be_focused()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + ("" if code == "en" else f"home-{code}.html"))
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.get_by_role("heading", level=1)).to_be_visible()

    def test_scope_change_returns_to_the_local_written_approval_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            review = f"datacenter-service-request-guide-2026{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            for filename in (review, handoff):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + review + "#review-handoff").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#review-handoff")
                    expect(section).to_be_focused()
                    expect(section.locator("tbody tr")).to_have_count(2)
                    expect(section.locator("tbody tr").nth(0)).to_contain_text("V2")
                    expect(section.locator("tbody tr").nth(1)).to_contain_text("V3")
                    forward = section.locator("[data-guide-section-follow-up]")
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + handoff + "#scope-change-title")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#scope-change-title")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#scope-change-title")).to_be_focused()
                    links = page.locator("#scope-change-example a[href]")
                    expect(links).to_have_count(5)
                    expect(links.nth(0)).to_have_attribute("href", f"field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example")
                    expect(links.nth(1)).to_have_attribute("href", f"field-service-completion-pack-2026{suffix}.html#report")
                    expect(links.nth(2)).to_have_attribute("data-confirmed-quote-example", "")
                    back = links.nth(3)
                    expect(back).to_have_attribute("data-scope-change-review-return", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + review + "#review-handoff")
                    expect(back).to_have_attribute("hreflang", locale)
                    request = links.nth(4)
                    expect(request).to_have_attribute("data-scope-change-request-return", "")
                    expect(request).to_have_attribute("href", GUIDE_ROOT + f"form-builder-planning-guide{suffix}.html#request-to-completion")
                    expect(request).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + review + "#review-handoff")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()

    def test_equipment_availability_returns_to_local_field_intake_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            intake = f"app/network-field-service-showcase{suffix}.html"
            equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            for filename in (intake, equipment):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + intake + "#service-intake").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#service-intake")
                    expect(section).to_be_focused()
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(8)
                    forward = choices.nth(4)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + equipment + "#equipment-availability-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#equipment-availability-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#equipment-availability-example")
                    expect(example).to_be_focused()
                    expect(example.locator("#equipment-availability-title")).to_be_in_viewport()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(4)
                    expect(links.nth(0)).to_have_attribute("href", f"field-quote-readiness-2026{suffix}.html#quote-cost-evidence-example")
                    expect(links.nth(1)).to_have_attribute("href", f"asset-return-verification-guide{suffix}.html#rental-kit")
                    expect(links.nth(2)).to_have_attribute("href", f"datacenter-service-request-guide-2026{suffix}.html#define-request")
                    back = links.nth(3)
                    expect(back).to_have_attribute("data-equipment-intake-return", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + intake + "#service-intake")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + intake + "#service-intake")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()

    def test_field_report_example_returns_to_local_workflow_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            workflow = f"app/network-field-service-showcase{suffix}.html"
            field = f"field-documentation-readiness{suffix}.html"
            for filename in (workflow, field):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + workflow + "#service-workflow").status, 200)
                    section = page.locator("#service-workflow")
                    expect(section).to_be_focused()
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(9)
                    forward = choices.nth(5)
                    expect(forward).to_have_attribute("href", root + field + "#report-handoff-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(6):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + field + "#report-handoff-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#report-handoff-example")
                    expect(example).to_be_focused()
                    expect(example).to_be_in_viewport()
                    expect(example).to_contain_text("EX01")
                    expect(example).to_contain_text("R-02")
                    links = example.locator("..").get_by_role("link")
                    expect(links).to_have_count(2)
                    expect(links.first).to_have_attribute("href", f"app-network-operations-evidence-checklist-2026{suffix}.html#acceptance-pending-example")
                    back = links.last
                    expect(back).to_have_attribute("class", "report-handoff-workflow")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + workflow + "#service-workflow")
                    for index in range(2):
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + workflow + "#service-workflow")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()

    def test_photo_restriction_returns_to_local_field_workflow_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            workflow = f"app/network-field-service-showcase{suffix}.html"
            field = f"field-documentation-readiness{suffix}.html"
            for filename in (workflow, field):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + workflow + "#service-workflow").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#service-workflow")
                    expect(section).to_be_focused()
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(9)
                    forward = choices.nth(6)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + field + "#photo-restriction")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(7):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + field + "#photo-restriction")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    photo = page.locator("#photo-restriction")
                    expect(photo).to_be_focused()
                    expect(photo.locator("#photo-restriction-title")).to_be_in_viewport()
                    expect(photo).to_contain_text("P-04")
                    links = photo.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("class", "photo-restriction-report")
                    expect(links.nth(0)).to_have_attribute("href", f"field-service-completion-pack-2026{suffix}.html#report")
                    expect(links.nth(1)).to_have_attribute("class", "photo-restriction-storage")
                    expect(links.nth(1)).to_have_attribute("href", f"storage-maintenance-briefing-2026{suffix}.html#execution-evidence")
                    back = links.nth(2)
                    expect(back).to_have_attribute("class", "photo-restriction-workflow")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + workflow + "#service-workflow")
                    for index in range(3):
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + workflow + "#service-workflow")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()

    def test_warranty_cost_returns_to_local_storage_maintenance_brief_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            storage = f"storage-maintenance-briefing-2026{suffix}.html"
            equipment = f"equipment-lifecycle-decision-guide-2026{suffix}.html"
            for filename in (storage, equipment):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + storage + "#maintenance-brief").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#maintenance-brief")
                    expect(section).to_be_focused()
                    expect(section.locator("#maintenance-brief-title")).to_be_in_viewport()
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(4)
                    forward = choices.nth(1)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + equipment + "#warranty-repair-cost-example")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + equipment + "#warranty-repair-cost-example")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#warranty-repair-cost-example")
                    expect(example).to_be_focused()
                    expect(example.locator("#warranty-repair-cost-title")).to_be_in_viewport()
                    links = example.get_by_role("link")
                    expect(links).to_have_count(3)
                    expect(links.nth(0)).to_have_attribute("data-warranty-cost-example", "")
                    expect(links.nth(1)).to_have_attribute("data-warranty-provisional-quote", "")
                    back = links.nth(2)
                    expect(back).to_have_attribute("data-warranty-maintenance-return", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + storage + "#maintenance-brief")
                    for index in range(3):
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + storage + "#maintenance-brief")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.locator("#maintenance-brief-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()

    def test_rented_site_change_returns_to_local_request_example_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            form = f"form-builder-planning-guide{suffix}.html"
            handoff = f"field-visit-handoff-2026{suffix}.html"
            for filename in (form, handoff):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + form + "#request-to-completion").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#request-to-completion")
                    expect(section).to_be_focused()
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(7)
                    forward = choices.last
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + handoff + "#rented-equipment-site-change")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(7):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + handoff + "#rented-equipment-site-change")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    example = page.locator("#rented-equipment-site-change")
                    expect(example).to_be_focused()
                    expect(example.get_by_role("heading", level=2)).to_be_in_viewport()
                    expect(example).to_contain_text("DEMO-R22")
                    expect(example.locator("ol li").nth(1)).to_contain_text("(PO)")
                    links = example.get_by_role("link")
                    expect(links).to_have_count(4)
                    expect(links.nth(0)).to_have_attribute("href", "#main")
                    expect(links.nth(1)).to_have_attribute("href", f"field-service-completion-pack-2026{suffix}.html#report")
                    expect(links.nth(2)).to_have_attribute("href", f"asset-return-verification-guide{suffix}.html#split-custody")
                    back = links.nth(3)
                    expect(back).to_have_attribute("data-rented-site-request-return", "")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + form + "#request-to-completion")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(4):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + form + "#request-to-completion")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()

    def test_datacenter_intake_returns_to_local_request_validation_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            form = f"form-builder-planning-guide{suffix}.html"
            intake = f"datacenter-service-request-guide-2026{suffix}.html"
            for filename in (form, intake):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + form + "#request-to-completion").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#request-to-completion")
                    expect(section).to_be_focused()
                    expect(section).to_contain_text("SW-014")
                    expect(section).to_contain_text("SW-015")
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(7)
                    forward = choices.nth(1)
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + intake + "#define-request")
                    expect(forward).to_have_attribute("hreflang", locale)
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()
                    page.keyboard.press("Tab")
                    expect(forward).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + intake + "#define-request")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    definition = page.locator("#define-request")
                    expect(definition).to_be_focused()
                    expect(definition.get_by_role("heading", level=2)).to_be_in_viewport()
                    links = definition.get_by_role("link")
                    expect(links).to_have_count(6)
                    expect(links.nth(3)).to_have_attribute("href", GUIDE_ROOT + form + "#practice")
                    expect(links.last).to_have_attribute("href", GUIDE_ROOT + f"storage-maintenance-briefing-2026{suffix}.html#spare-readiness")
                    back = links.nth(4)
                    expect(back).to_have_attribute("href", GUIDE_ROOT + form + "#request-to-completion")
                    expect(back).to_have_attribute("hreflang", locale)
                    for index in range(5):
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + form + "#request-to-completion")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.get_by_role("heading", level=2)).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()

    def test_written_evidence_request_returns_to_local_serial_mismatch_by_keyboard(self):
        page = self.page
        root = ORIGIN + GUIDE_ROOT
        for locale, (suffix, _) in LOCALES.items():
            asset = f"asset-return-verification-guide{suffix}.html"
            request = f"field-documentation-readiness{suffix}.html"
            for filename in (asset, request):
                page.route(root + filename, lambda route, *, path=ROOT / filename: route.fulfill(
                    path=path, content_type="text/html; charset=utf-8"))
            for width, height in ((390, 640), (1366, 768)):
                with self.subTest(locale=locale, width=width):
                    page.set_viewport_size({"width": width, "height": height})
                    page.goto("about:blank")
                    self.assertEqual(page.goto(root + asset + "#verify-return").status, 200)
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    section = page.locator("#verify-return")
                    expect(section).to_be_focused()
                    expect(section.locator("#verify-return-title")).to_be_in_viewport()
                    expect(section).to_contain_text("TESTE-042")
                    expect(section).to_contain_text("TESTE-024")
                    choices = section.get_by_role("link")
                    expect(choices).to_have_count(6)
                    forward = choices.last
                    expect(forward).to_have_attribute("href", GUIDE_ROOT + request + "#pedido-titulo")
                    expect(forward).to_have_attribute("hreflang", locale)
                    for index in range(6):
                        page.keyboard.press("Tab")
                        expect(choices.nth(index)).to_be_focused()
                    expect(forward).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + request + "#pedido-titulo")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(page.locator("#pedido-titulo")).to_be_focused()
                    expect(page.locator("#pedido-titulo")).to_be_in_viewport()
                    links = page.locator("#pedido a")
                    expect(links).to_have_count(8)
                    expect(links.nth(7)).to_have_attribute("href", GUIDE_ROOT +
                        f"storage-maintenance-briefing-2026{suffix}.html#maintenance-brief")
                    expect(links.nth(7)).to_have_attribute("hreflang", locale)
                    back = links.nth(6)
                    expect(back).to_have_attribute("class", "field-documentation-serial-return")
                    expect(back).to_have_attribute("href", GUIDE_ROOT + asset + "#verify-return")
                    for index in range(7):
                        expect(links.nth(index)).to_have_attribute("hreflang", locale)
                        page.keyboard.press("Tab")
                        expect(links.nth(index)).to_be_focused()
                    expect(back).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(root + asset + "#verify-return")
                    expect(page.locator("html")).to_have_attribute("lang", locale)
                    expect(section).to_be_focused()
                    expect(section.locator("#verify-return-title")).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(choices.first).to_be_focused()


if __name__ == "__main__":
    unittest.main(verbosity=2)
