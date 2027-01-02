"""Temporary paired offline diagnostic; do not merge or substitute for release QA.

Run directly with the same Playwright/Chromium as localized guide content QA.
The existing test and production fixtures are unchanged.
"""
import json
import os
from playwright.sync_api import expect, sync_playwright

INIT = r"""
(() => {
    if (location.origin !== 'https://ziontechgroup.com' ||
        location.pathname !== '/zion-app-network/app-network-batch77-oct04.html') return;
    const events = [];
    let dropped = 0;
    const describe = el => {
        if (!(el instanceof Element)) return null;
        const section = document.querySelector('#reliability');
        return {tag: el.tagName, id: el.id, index: section ?
            Array.prototype.indexOf.call(section.querySelectorAll('a[href]'), el) : -1,
            label: el.getAttribute('aria-label') || null};
    };
    const record = event => {
        if (events.length === 128) { events.shift(); dropped++; }
        events.push({
            type: event ? event.type : 'init', time: performance.now(),
            ready: document.readyState, hash: location.hash,
            key: event?.key || null, shift: !!event?.shiftKey,
            trusted: event?.isTrusted ?? null,
            target: describe(event?.target), related: describe(event?.relatedTarget),
            active: describe(document.activeElement), focused: document.hasFocus(),
            visibility: document.visibilityState, scroll: [scrollX, scrollY],
            persisted: event?.persisted ?? null
        });
    };
    for (const type of ['keydown', 'keyup', 'focusin', 'focusout',
                         'visibilitychange', 'readystatechange', 'DOMContentLoaded'])
        document.addEventListener(type, record, {capture: true, passive: true});
    for (const type of ['focus', 'blur', 'hashchange', 'pagehide', 'pageshow', 'load'])
        window.addEventListener(type, record, {passive: true});
    record(null);
    const geometry = () => {
        const section = document.querySelector('#reliability');
        if (!section) return null;
        return {
            time: performance.now(), url: location.href, ready: document.readyState,
            active: describe(document.activeElement), focused: document.hasFocus(),
            visibility: document.visibilityState, viewport: [innerWidth, innerHeight],
            scroll: [scrollX, scrollY],
            visualViewport: visualViewport ? [visualViewport.width, visualViewport.height,
                visualViewport.offsetLeft, visualViewport.offsetTop] : null,
            sheets: Array.from(document.styleSheets, sheet => sheet.href),
            elements: [section, ...section.querySelectorAll('a[href]')].map(el => {
                const rect = el.getBoundingClientRect(), style = getComputedStyle(el);
                return {...describe(el), tabIndex: el.tabIndex,
                    rect: [rect.x, rect.y, rect.width, rect.height],
                    display: style.display, visibility: style.visibility,
                    outline: [style.outlineStyle, style.outlineWidth],
                    focusVisible: el.matches(':focus-visible')};
            })
        };
    };
    window.__batch77PairDiagnostic = () => ({events, dropped, geometry: geometry()});
})();
"""


def section_resets(trace):
    """Report section reactivation directly after a completed native Tab."""
    pending = None
    resets = []
    for event in trace.get("events", []):
        if event["type"] == "keydown":
            pending = None
        elif event["type"] == "keyup" and event["key"] == "Tab":
            active = event.get("active") or {}
            pending = event if active.get("index", -1) >= 0 else None
        elif event["type"] == "focusin" and pending is not None:
            active = event.get("active") or {}
            if active.get("id") == "reliability":
                resets.append({"after_tab_index": pending["active"]["index"],
                               "keyup_ms": pending["time"], "reset_ms": event["time"]})
            pending = None
    return resets


def trial(browser, label, use_hash, case_type, cases, origin, prefix):
    case = case_type(
        "test_infrastructure_capacity_growth_distinguishes_assumptions_and_demand")
    case.browser = browser
    title, link_label, *clauses = cases["en"]
    source = "app-network-batch77-oct04.html"
    target_url = origin + "/ai-capacity-planner/"
    source_url = origin + prefix + source + ("#reliability" if use_hash else "")
    page = None
    result = {"trial": label, "initial_hash": use_hash, "passed": False}
    try:
        page, receipts = case.open_page("en", (390, 640), source, external_url=target_url)
        page.add_init_script(INIT)
        page.goto(source_url)
        expect(page.locator("html")).to_have_attribute("lang", "en")
        section = page.locator("#reliability")
        expect(section).to_have_attribute("tabindex", "-1")
        card = section.locator("article").filter(
            has=page.get_by_role("heading", name=title, exact=True))
        expect(card).to_have_count(1)
        for clause in clauses:
            expect(card.locator("p")).to_contain_text(clause)
        link = card.get_by_role("link", name=link_label, exact=True)
        expect(card.locator("a")).to_have_count(2)
        expect(card.locator("a").nth(0)).to_have_attribute("href", target_url)
        expect(card.locator("a").nth(1)).to_have_attribute(
            "href", "https://github.com/Zion-support/ai-capacity-planner")
        expect(link).to_have_count(1)
        expect(link).to_have_attribute("href", target_url)
        expect(link).to_have_attribute("hreflang", "en")
        result["before"] = page.evaluate("() => window.__batch77PairDiagnostic()")
        try:
            case.focus_through_section(page, "#reliability", link)
            expect(link).to_be_in_viewport()
        finally:
            try:
                result["focus_trace"] = page.evaluate("() => window.__batch77PairDiagnostic()")
            except Exception as diagnostic_error:
                result["trace_error"] = type(diagnostic_error).__name__
        page.keyboard.press("Enter")
        expect(page).to_have_url(target_url)
        case.assertEqual(receipts, [target_url])
        page.go_back()
        expect(page).to_have_url(source_url)
        expect(card).to_be_visible()
        result["passed"] = True
    except Exception as exc:
        result["error"] = type(exc).__name__ + ": " + str(exc)
        # Capture a failure-only post-Enter trace if still on the public source fixture.
        # Do not evaluate the separate offline navigation receipt or any other document.
        if page is not None and page.url.split("#", 1)[0] == origin + prefix + source:
            try:
                result["failure_trace"] = page.evaluate("() => window.__batch77PairDiagnostic()")
            except Exception as diagnostic_error:
                result["failure_trace_error"] = type(diagnostic_error).__name__
    finally:
        result["resets"] = section_resets(result.get("failure_trace") or result.get("focus_trace") or {})
        result["cleanup_ok"] = case.doCleanups()
        print("BATCH77_PAIR " + json.dumps(result, ensure_ascii=False), flush=True)
    return result


def run_pairs(browser, case_type, cases, origin, prefix):
    results = []
    for index in range(4):
        for hashed in ((True, False) if index % 2 == 0 else (False, True)):
            label = f"pair-{index + 1}-{'hash' if hashed else 'no-hash'}"
            results.append(trial(browser, label, hashed, case_type, cases, origin, prefix))
    for hashed in (True, False):
        group = [r for r in results if r["initial_hash"] == hashed]
        print("BATCH77_SUMMARY " + json.dumps({
            "initial_hash": hashed, "trials": len(group),
            "passed": sum(r["passed"] for r in group),
            "traces_available": sum(bool(r.get("failure_trace") or r.get("focus_trace")) for r in group),
            "with_reset": sum(bool(r["resets"]) for r in group),
            "cleanup_ok": sum(bool(r["cleanup_ok"]) for r in group)
        }), flush=True)
    return 0 if all(r["passed"] and r.get("focus_trace") and r["cleanup_ok"]
                    and not r.get("trace_error") for r in results) else 1


def main():
    from localized_content_interlinks import (
        INFRASTRUCTURE_CAPACITY_CASES, LocalizedContentBrowserTests, ORIGIN, PREFIX,
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
        try:
            return run_pairs(browser, LocalizedContentBrowserTests,
                             INFRASTRUCTURE_CAPACITY_CASES, ORIGIN, PREFIX)
        finally:
            browser.close()


if __name__ == "__main__":
    raise SystemExit(main())
