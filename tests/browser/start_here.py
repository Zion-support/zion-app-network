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
                *(name for name, _ in DISCOVERY_SOURCES.values()),
            ):
                name = f"{filename}{suffix}.html"
                tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name
        for name in ("app-selection-evidence-scorecard-2026.js", "assets/preserve-field-guide-fragments.js"):
            tracked[ORIGIN + GUIDE_ROOT + name] = ROOT / name

        def serve(route):
            path = tracked.get(route.request.url)
            if path is not None:
                content_type = "text/javascript" if path.suffix == ".js" else "text/html"
                route.fulfill(path=path, content_type=content_type + "; charset=utf-8")
            else:
                route.abort()

        context.route("**/*", serve)
        self.page = context.new_page()
        self.page.set_default_timeout(3000)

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

    def test_portuguese_home_simulator_shortcuts_reach_controls_in_a_small_viewport(self):
        # Use the real tracked pages and assets, not a stub or a live submission.
        page = self.page
        page.set_viewport_size({"width": 390, "height": 640})
        home = ORIGIN + GUIDE_ROOT + "home-pt.html"
        files = (
            ("app-network-batch67-sept27-pt.html", "delay", "125"),
            ("app-network-batch55-sept27-pt.html", "team", "2"),
            ("app-network-batch73-oct03-pt.html", "stock", "19"),
            ("app-network-batch59-sept27-pt.html", "line", "90%"),
        )
        for name in ("home-pt.html", *(entry[0] for entry in files)):
            file = ROOT / name
            page.route(ORIGIN + GUIDE_ROOT + name,
                       lambda route, *, file=file: route.fulfill(path=file))
        for name in ("network-home.css", "network-guides.css", "visit-window.js",
                     "operations-cases.css", "field-calculators.css", "field-calculators.js"):
            file = ROOT / "assets" / name
            page.route(ORIGIN + GUIDE_ROOT + "assets/" + name,
                       lambda route, *, file=file: route.fulfill(path=file))

        for filename, model, initial in files:
            with self.subTest(model=model):
                page.goto(home + "#field-calculators")
                viewport = page.evaluate("({width: innerWidth, height: innerHeight})")
                self.assertEqual(viewport, {"width": 390, "height": 640})
                link = page.locator(f'#field-calculators a[href="{GUIDE_ROOT}{filename}#calculator"]')
                expect(link).to_have_count(1)
                link.press("Enter")
                expect(page).to_have_url(ORIGIN + GUIDE_ROOT + filename + "#calculator")
                expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
                control = page.locator(f'#calculator [data-calculator="{model}"]')
                first = control.locator("input").first
                expect(first).to_be_in_viewport(ratio=1)
                expect(control.locator("output strong")).to_contain_text(initial)
                page.keyboard.press("Tab")
                if model == "line":
                    # The worked example deliberately puts incident evidence before the inputs.
                    evidence = page.locator('#calculator .sample a[href$="#incident-evidence"]')
                    expect(evidence).to_be_focused()
                    page.keyboard.press("Tab")
                expect(first).to_be_focused()
                if model == "delay":
                    control.locator("#v1").fill("40")
                    expect(control.locator("output strong")).to_contain_text("120")
                    control.get_by_role("button").press("Enter")
                    expect(control.locator("output strong")).to_contain_text(initial)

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
                expect(page.locator(f"section#{section}")).to_be_focused()
                page.goto(source + "#" + other)
                expect(select_language).to_have_attribute("href", filename)

    def test_language_switch_keeps_the_local_discovery_example_in_focus(self):
        self.check_language_switch_with_example(
            "app-to-pilot-paths-2026", "discovery-scope-example", "pilot-acceptance-example"
        )

    def test_language_switch_keeps_the_local_quote_cost_example_in_focus(self):
        self.check_language_switch_with_example(
            "field-quote-readiness-2026", "quote-cost-evidence-example", "main"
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
