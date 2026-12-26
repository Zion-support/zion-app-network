"""Offline browser contracts for localized Legal/HR, Field Services and infrastructure examples.

Routes fulfill tracked page bytes; the separate workforce, SLA and capacity apps are
represented only by navigation receipts, not by substitute app UIs.
"""
import os
from pathlib import Path
import unittest
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[2]
ORIGIN = "https://ziontechgroup.com"
PREFIX = "/zion-app-network/"
CASES = {
    "en": ("", "", "", "Explore the HR and workforce collection", "Team hours",
           "90 minutes", "110 person-minutes", "20 minutes of overlap", "not automatically billable time", "in writing"),
    "pt-BR": ("-pt-br", "-pt", "pt/", "Explore a coleção de RH e força de trabalho", "Horas da equipe",
              "90 minutos", "110 minutos-pessoa", "20 minutos simultâneos", "não define o tempo faturável", "por escrito"),
    "es": ("-es", "-es", "es/", "Explore la colección de RR. HH. y plantilla", "Horas del equipo",
           "90 minutos", "110 minutos-persona", "20 minutos simultáneos", "no determina el tiempo facturable", "por escrito"),
    "fr": ("-fr", "-fr", "fr/", "Explorer la collection RH et gestion du personnel", "Temps de l’équipe",
           "90 minutes", "110 minutes-personnes", "20 minutes simultanées", "ne définit pas le temps facturable", "par écrit"),
    "de": ("-de", "-de", "de/", "Die Sammlung zu HR und Personalplanung ansehen", "Teamstunden prüfen",
           "90 Minuten", "110 Personenminuten", "20 Minuten zeitgleich", "keine abrechenbare Zeit", "schriftlich"),
}
LEGAL_VERSION_CLAUSES = {
    "en": ("Keep the checklist item pending", "in writing"),
    "pt-BR": ("Mantenha o item da lista pendente", "por escrito"),
    "es": ("Mantenga pendiente el elemento de la lista", "por escrito"),
    "fr": ("Laissez l’élément de la liste en attente", "par écrit"),
    "de": ("Lassen Sie den Checklistenpunkt offen", "schriftlich"),
}
FIELD_SLA_CASES = {
    "en": ("Service deadlines", "not proof of SLA compliance"),
    "pt-BR": ("Prazos de atendimento", "não prova de cumprimento do SLA"),
    "es": ("Plazos de servicio", "no una prueba de cumplimiento del SLA"),
    "fr": ("Délais de service", "pas une preuve de respect du SLA"),
    "de": ("Servicefristen prüfen", "kein Nachweis der SLA-Einhaltung"),
}
FIELD_ARCHIVE_CASES = {
    "en": ("Historical article URL (unavailable at last check)", "Open the current pilot acceptance example", "unavailable when checked"),
    "pt-BR": ("Endereço do artigo histórico (indisponível na última verificação)", "Abra o exemplo atual de aceitação do piloto", "estava indisponível na verificação"),
    "es": ("Dirección del artículo histórico (no disponible en la última comprobación)", "Abra el ejemplo actual de aceptación del piloto", "no estaba disponible en la comprobación"),
    "fr": ("Adresse de l’article historique (indisponible lors de la dernière vérification)", "Ouvrir l’exemple actuel d’acceptation du pilote", "était indisponible lors de la vérification"),
    "de": ("Adresse des historischen Artikels (bei letzter Prüfung nicht verfügbar)", "Aktuelles Beispiel für die Pilotabnahme öffnen", "war bei der Prüfung"),
}
FIELD_REPORT_RETURN = {
    "en": ("Open the copyable report template", "Return to the field service workflow", "To revisit the workflow, use the return link just above this report."),
    "pt-BR": ("Abrir o modelo copiável do relatório", "Voltar ao fluxo de serviços de campo", "Para retomar o fluxo, use o link de retorno logo acima deste relatório."),
    "es": ("Abrir la plantilla de informe para copiar", "Volver al flujo de servicios de campo", "Para retomar el flujo, utilice el enlace de retorno justo encima de este informe."),
    "fr": ("Ouvrir le modèle de compte rendu à copier", "Revenir au parcours des services sur site", "Pour reprendre le parcours, utilisez le lien de retour juste au-dessus de ce compte rendu."),
    "de": ("Kopierbare Berichtsvorlage öffnen", "Zum Ablauf der Vor-Ort-Services zurückkehren", "Um zum Ablauf zurückzukehren, nutzen Sie den Rücklink direkt oberhalb dieses Berichts."),
}
INFRASTRUCTURE_CAPACITY_CASES = {
    "en": (
        "Plan infrastructure growth", "Open resource: Plan infrastructure growth",
        "Fictional example: start with 50 VMs, 20 TB of storage and 10 Gbit/s of bandwidth.",
        "25% annual VM growth", "storage at 30%", "bandwidth at 20%",
        "After three years: about 98 VMs, 44 TB and 17 Gbit/s.",
        "estimated demand figures, not measured utilization",
    ),
    "pt-BR": (
        "Planeje o crescimento da infraestrutura", "Abrir recurso: Planeje o crescimento da infraestrutura",
        "Exemplo fictício: comece com 50 máquinas virtuais, 20 TB de armazenamento e 10 Gbit/s de banda.",
        "crescimento anual de 25% das máquinas virtuais", "taxas compostas de 30% ao armazenamento",
        "20% à banda", "Após três anos: cerca de 98 máquinas, 44 TB e 17 Gbit/s.",
        "estimativas de demanda, não medições de utilização",
    ),
    "es": (
        "Planifica el crecimiento de la infraestructura", "Abrir recurso: Planifica el crecimiento de la infraestructura",
        "Ejemplo ficticio: parte de 50 máquinas virtuales, 20 TB de almacenamiento y 10 Gbit/s de ancho de banda.",
        "crecimiento anual del 25 % para las máquinas virtuales", "tasas compuestas del 30 % al almacenamiento",
        "20 % al ancho de banda", "Tras tres años: unas 98 máquinas, 44 TB y 17 Gbit/s.",
        "estimaciones de demanda, no mediciones de utilización",
    ),
    "fr": (
        "Planifier la capacité informatique", "Ouvrir la ressource: Planifier la capacité informatique",
        "Exemple fictif : partez de 50 machines virtuelles, 20 To de stockage et 10 Gbit/s de bande passante.",
        "croissance annuelle des machines virtuelles de 25 %", "croissance composée de 30 % au stockage",
        "20 % à la bande passante", "Après trois ans : environ 98 machines, 44 To et 17 Gbit/s.",
        "estimations de la demande, pas des mesures d’utilisation",
    ),
    "de": (
        "IT-Kapazität planen", "Ressource öffnen: IT-Kapazität planen",
        "Fiktives Beispiel: Ausgangswerte sind 50 virtuelle Maschinen, 20 TB Speicher und 10 Gbit/s Bandbreite.",
        "25 % jährliches VM-Wachstum", "Speicher mit 30 %", "Bandbreite mit 20 % jährlich",
        "jeweils auf Basis des Vorjahres", "Nach drei Jahren: rund 98 Maschinen, 44 TB und 17 Gbit/s.",
        "Bedarfsschätzungen, keine Messwerte der Auslastung",
    ),
}
URGENT_RACK_ACCESS_CASES = {
    "en": (
        "Review the fictional example of pending rack access",
        "building entry does not prove permission to access the specific rack",
        "written approval, a matching purchase order and operational release",
        "Fictional example: a remote check is not rack access",
    ),
    "pt-BR": (
        "Veja o exemplo fictício de acesso ao rack pendente",
        "a entrada no prédio não comprova autorização de acesso ao rack específico",
        "aprovação por escrito, ordem de compra correspondente e liberação operacional",
        "Exemplo fictício: teste remoto não confirma acesso ao rack",
    ),
    "es": (
        "Revise el ejemplo ficticio de acceso al rack pendiente",
        "la entrada al edificio no demuestra la autorización de acceso al rack concreto",
        "aprobación por escrito, la orden de compra correspondiente y la autorización operativa",
        "Ejemplo ficticio: una prueba remota no confirma el acceso al rack",
    ),
    "fr": (
        "Voir l’exemple fictif d’accès à la baie en attente",
        "l’entrée dans le bâtiment ne prouve pas l’autorisation d’accès à la baie concernée",
        "accord écrit, bon de commande correspondant et feu vert opérationnel",
        "Exemple fictif : le contrôle à distance ne confirme pas l’accès à la baie",
    ),
    "de": (
        "Fiktives Beispiel eines noch offenen Rackzugangs ansehen",
        "der Gebäudezutritt nicht die Freigabe für den Zugang zum konkreten Rack",
        "schriftlicher Zustimmung, passender Bestellung und betrieblicher Freigabe",
        "Fiktives Beispiel: Eine Fernprüfung bestätigt keinen Rackzugang",
    ),
}
VIEWPORTS = ((390, 640), (1366, 768))


class LocalizedContentBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        playwright = cls.enterClassContext(sync_playwright())
        cls.browser = playwright.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"))
        cls.addClassCleanup(cls.browser.close)

    def open_page(self, lang, viewport, source, hr=None, external_url=None):
        context = self.browser.new_context(viewport={"width": viewport[0], "height": viewport[1]})
        self.addCleanup(context.close)
        files = {ORIGIN + PREFIX + source: ROOT / source,
                 ORIGIN + PREFIX + "assets/network-guides.css": ROOT / "assets/network-guides.css",
                 ORIGIN + PREFIX + "assets/preserve-field-guide-fragments-v2.js?v=completion-departure":
                     ROOT / "assets/preserve-field-guide-fragments-v2.js",
                 ORIGIN + PREFIX + "assets/preserve-field-guide-fragments-v2.js?v=service-request-rescheduled":
                     ROOT / "assets/preserve-field-guide-fragments-v2.js",
                 ORIGIN + PREFIX + "assets/preserve-field-guide-fragments-v2.js?v=handoff-worked-examples":
                     ROOT / "assets/preserve-field-guide-fragments-v2.js"}
        if hr:
            files[ORIGIN + PREFIX + hr] = ROOT / hr
        receipts = []
        def serve(route):
            url = route.request.url
            if url in files:
                path = files[url]
                content_type = {".css": "text/css", ".js": "text/javascript"}.get(path.suffix, "text/html")
                route.fulfill(path=path, content_type=content_type + "; charset=utf-8")
            elif external_url and url == external_url and route.request.is_navigation_request():
                receipts.append(url)
                route.fulfill(status=200, content_type="text/plain", body="Offline navigation receipt")
            else:
                route.abort()
        context.route("**/*", serve)
        page = context.new_page()
        page.set_default_timeout(3000)
        return page, receipts

    def focus_through_section(self, page, anchor, target):
        section = page.locator(anchor)
        section.focus()
        links = section.locator("a[href]")
        # Verify each preceding native link in DOM order; no fixed count.
        # Fails if the target is skipped or focus escapes before reaching it.
        for index in range(links.count()):
            page.keyboard.press("Tab")
            expect(links.nth(index)).to_be_focused()
            if target.evaluate("el => document.activeElement === el"):
                break
        else:
            self.fail("Target not reached using native keyboard navigation")
        expect(target).to_be_focused()
        expect(target).to_be_visible()
        self.assertTrue(target.evaluate("el => el.matches(':focus-visible')"))
        self.assertEqual(target.evaluate("el => getComputedStyle(el).outlineStyle"), "solid")
        self.assertGreaterEqual(float(target.evaluate("el => parseFloat(getComputedStyle(el).outlineWidth)")), 3)

    def test_legal_hr_approved_version_interlink(self):
        for lang, (suffix, hr_suffix, _, label, *_rest) in CASES.items():
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"app-network-batch80-oct05{suffix}.html"
                    destination = f"app-network-batch75-oct04{hr_suffix}.html"
                    page, _ = self.open_page(lang, viewport, source, hr=destination)
                    source_url = ORIGIN + PREFIX + source + "#review-status"
                    page.goto(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    link = page.locator("#review-status").get_by_role("link", name=label, exact=True)
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("hreflang", lang)
                    expect(link).to_have_attribute("href", PREFIX + destination)
                    card = page.locator("#review-status article").filter(has=page.get_by_role("link", name=label, exact=True))
                    expect(card).to_have_count(1)
                    for clause in ("ONB-07 v3", "ONB-07 v2", *LEGAL_VERSION_CLAUSES[lang]):
                        expect(card.locator("p")).to_contain_text(clause)
                    self.focus_through_section(page, "#review-status", link)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + PREFIX + destination)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("h1").first).to_be_visible()
                    page.go_back()
                    expect(page).to_have_url(source_url)
                    expect(link).to_be_visible()



    def test_infrastructure_capacity_growth_distinguishes_assumptions_and_demand(self):
        for lang, (suffix, _, external_suffix, *_rest) in CASES.items():
            title, link_label, *clauses = INFRASTRUCTURE_CAPACITY_CASES[lang]
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"app-network-batch77-oct04{suffix}.html"
                    target_url = ORIGIN + "/ai-capacity-planner/" + external_suffix
                    page, receipts = self.open_page(lang, viewport, source, external_url=target_url)
                    source_url = ORIGIN + PREFIX + source + "#reliability"
                    page.goto(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#reliability")
                    expect(section).to_have_attribute("tabindex", "-1")
                    card = section.locator("article").filter(
                        has=page.get_by_role("heading", name=title, exact=True)
                    )
                    expect(card).to_have_count(1)
                    for clause in clauses:
                        expect(card.locator("p")).to_contain_text(clause)
                    link = card.get_by_role("link", name=link_label, exact=True)
                    expect(card.locator("a")).to_have_count(2)
                    expect(card.locator("a").nth(0)).to_have_attribute("href", target_url)
                    expect(card.locator("a").nth(1)).to_have_attribute(
                        "href", "https://github.com/Zion-support/ai-capacity-planner"
                    )
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("href", target_url)
                    expect(link).to_have_attribute("hreflang", lang)
                    # Diagnostic-only: preserve the original native focus loop and assertions.
                    diagnose = lang == "en" and viewport == (390, 640)
                    if diagnose:
                        try:
                            page.evaluate("""() => {
                                const section = document.querySelector('#reliability');
                                const links = Array.from(section.querySelectorAll('a[href]'));
                                const describe = el => el instanceof Element ? {
                                    tag: el.tagName, id: el.id,
                                    index: links.indexOf(el),
                                    label: el.getAttribute('aria-label') || null
                                } : null;
                                const events = [];
                                const record = event => {
                                    if (events.length >= 96) events.shift();
                                    events.push({
                                        type: event.type, time: performance.now(),
                                        key: event.type === 'keydown' || event.type === 'keyup' ? event.key : null,
                                        shift: !!event.shiftKey, trusted: event.isTrusted,
                                        target: describe(event.target), related: describe(event.relatedTarget),
                                        active: describe(document.activeElement),
                                        focused: document.hasFocus(), visibility: document.visibilityState,
                                        scroll: [scrollX, scrollY]
                                    });
                                };
                                for (const type of ['keydown', 'keyup', 'focusin', 'focusout', 'visibilitychange'])
                                    document.addEventListener(type, record, {capture: true, passive: true});
                                for (const type of ['focus', 'blur', 'hashchange', 'pagehide', 'pageshow'])
                                    window.addEventListener(type, record, {passive: true});
                                const geometry = () => ({
                                    time: performance.now(), url: location.href,
                                    focused: document.hasFocus(), visibility: document.visibilityState,
                                    ready: document.readyState, active: describe(document.activeElement),
                                    viewport: [innerWidth, innerHeight], scroll: [scrollX, scrollY],
                                    visualViewport: visualViewport ? [
                                        visualViewport.width, visualViewport.height,
                                        visualViewport.offsetLeft, visualViewport.offsetTop
                                    ] : null,
                                    styleSheets: Array.from(document.styleSheets, sheet => sheet.href),
                                    links: [section, ...links].map(el => {
                                        const rect = el.getBoundingClientRect();
                                        const style = getComputedStyle(el);
                                        return {
                                            ...describe(el), tabIndex: el.tabIndex,
                                            rect: [rect.x, rect.y, rect.width, rect.height],
                                            display: style.display, visibility: style.visibility,
                                            outline: [style.outlineStyle, style.outlineWidth],
                                            focusVisible: el.matches(':focus-visible')
                                        };
                                    })
                                });
                                const before = geometry();
                                window.__batch77FocusDiagnostic = () => ({before, events, after: geometry()});
                            }""")
                        except Exception as diagnostic_error:
                            print("BATCH77_EN390_FOCUS_DIAGNOSTIC setup unavailable",
                                  type(diagnostic_error).__name__, flush=True)
                    try:
                        self.focus_through_section(page, "#reliability", link)
                    except Exception:
                        if diagnose:
                            try:
                                print("BATCH77_EN390_FOCUS_DIAGNOSTIC",
                                      page.evaluate("() => window.__batch77FocusDiagnostic()"),
                                      flush=True)
                            except Exception as diagnostic_error:
                                print("BATCH77_EN390_FOCUS_DIAGNOSTIC unavailable",
                                      type(diagnostic_error).__name__, flush=True)
                        raise
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target_url)
                    self.assertEqual(receipts, [target_url])
                    page.go_back()
                    expect(page).to_have_url(source_url)
                    expect(card).to_be_visible()

    def test_field_workflow_report_returns_to_local_workflow_by_keyboard(self):
        for lang, (suffix, *_rest) in CASES.items():
            incoming, back, note = FIELD_REPORT_RETURN[lang]
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"app/network-field-service-showcase{suffix}.html"
                    destination = f"field-service-completion-pack-2026{suffix}.html"
                    page, _ = self.open_page(lang, viewport, source, hr=destination)
                    source_url = ORIGIN + PREFIX + source + "#service-workflow"
                    report_url = ORIGIN + PREFIX + destination + "#report"
                    page.goto(source_url)
                    expect(page.locator("#service-workflow")).to_be_focused()
                    action = page.locator("#service-workflow").get_by_role("link", name=incoming, exact=True)
                    expect(action).to_have_attribute("href", report_url)
                    expect(action).to_have_attribute("hreflang", lang)
                    self.focus_through_section(page, "#service-workflow", action)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(report_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    report = page.locator("#report")
                    expect(report).to_be_focused()
                    expect(report).to_contain_text(note)
                    report_links = report.locator("a")
                    expect(report_links).to_have_count(15)
                    timestamp_return = report.locator("[data-report-timestamp-return]")
                    expect(timestamp_return).to_have_count(1)
                    expect(report_links.nth(11)).to_have_attribute("data-report-timestamp-return", "")
                    expect(timestamp_return).to_have_attribute(
                        "href", f"field-documentation-readiness{suffix}.html#timestamp-reconciliation-example"
                    )
                    expect(timestamp_return).to_have_attribute("hreflang", lang)
                    expect(report_links.nth(12)).to_have_attribute("class", "report-photo-restriction")
                    expect(report_links.nth(13)).to_have_attribute("data-shared-time-example", "")
                    return_link = page.get_by_role("link", name=back, exact=True)
                    expect(return_link).to_have_count(1)
                    expect(return_link).to_have_attribute("href", PREFIX + source + "#service-workflow")
                    expect(return_link).to_have_attribute("hreflang", lang)
                    self.assertTrue(return_link.evaluate("el => el.closest('p')?.nextElementSibling?.id === 'report'"))
                    expect(return_link).to_be_in_viewport()
                    page.keyboard.press("Shift+Tab")
                    expect(return_link).to_be_focused()
                    self.assertTrue(return_link.evaluate("el => el.matches(':focus-visible')"))
                    self.assertEqual(return_link.evaluate("el => getComputedStyle(el).outlineStyle"), "solid")
                    self.assertGreaterEqual(float(return_link.evaluate("el => parseFloat(getComputedStyle(el).outlineWidth)")), 3)
                    expect(return_link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#service-workflow")).to_be_focused()
                    expect(action).to_be_visible()

                    # Check the timestamp keyboard order on a separate report visit,
                    # without disturbing the original fragment-entry viewport contract.
                    page.goto(report_url)
                    expect(report).to_be_focused()
                    report_links.nth(12).press("Shift+Tab")
                    expect(timestamp_return).to_be_focused()
                    expect(timestamp_return).to_be_in_viewport()
                    page.keyboard.press("Tab")
                    expect(report_links.nth(12)).to_be_focused()

    def test_urgent_request_address_does_not_confirm_rack_access(self):
        for lang, (suffix, *_rest) in CASES.items():
            label, access_clause, approval_clause, heading = URGENT_RACK_ACCESS_CASES[lang]
            case_lang = "pt" if lang == "pt-BR" else lang
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"datacenter-service-request-guide-2026{suffix}.html"
                    destination = f"field-visit-handoff-2026{suffix}.html"
                    page, _ = self.open_page(lang, viewport, source, hr=destination)
                    source_url = ORIGIN + PREFIX + source + "#review-handoff"
                    target_href = PREFIX + destination + "#rack-access-evidence"
                    page.goto(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    section = page.locator("#review-handoff")
                    expect(section).to_be_focused()
                    link = section.get_by_role("link", name=label, exact=True)
                    card = section.locator("article").filter(has=page.get_by_role("link", name=label, exact=True))
                    expect(card).to_have_count(1)
                    expect(card.locator("p")).to_contain_text(access_clause)
                    expect(card.locator("p")).to_contain_text(approval_clause)
                    links = card.get_by_role("link")
                    expect(links).to_have_count(2)
                    expect(links.nth(0)).to_have_attribute("href", ORIGIN + PREFIX + f"cases-{case_lang}.html#dispatch")
                    expect(links.nth(0)).to_have_attribute("hreflang", lang)
                    expect(links.nth(1)).to_have_attribute("href", target_href)
                    expect(links.nth(1)).to_have_attribute("hreflang", lang)
                    self.focus_through_section(page, "#review-handoff", link)
                    expect(link).to_be_in_viewport()
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + target_href)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    target = page.locator("#rack-access-evidence")
                    expect(target).to_be_focused()
                    expect(target.get_by_role("heading", name=heading, exact=True)).to_be_in_viewport()
                    expect(page.get_by_role("checkbox")).to_have_count(12)
                    expect(page.locator("input[type=checkbox]:checked")).to_have_count(0)
                    page.go_back()
                    expect(page).to_have_url(source_url)
                    expect(link).to_be_visible()

    def test_field_historical_article_has_working_local_pilot_fallback(self):
        for lang, (suffix, *_rest) in CASES.items():
            archived_label, current_label, unavailable = FIELD_ARCHIVE_CASES[lang]
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"app/network-field-service-showcase{suffix}.html"
                    destination = f"app-to-pilot-paths-2026{suffix}.html"
                    page, _ = self.open_page(lang, viewport, source, hr=destination)
                    source_url = ORIGIN + PREFIX + source + "#field-network-current-planning"
                    page.goto(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    card = page.locator("#field-network-current-planning")
                    expect(card).to_have_count(1)
                    expect(card).to_have_attribute("tabindex", "-1")
                    historical = page.locator("#field-network-historical-article")
                    expect(historical).to_have_count(1)
                    expect(historical.locator("p")).to_contain_text(unavailable)
                    archived = historical.get_by_role("link", name=archived_label, exact=True)
                    expect(archived).to_have_attribute("href", ORIGIN + "/blog/zion-ai-app-network-770-apps/")
                    expect(archived).to_have_attribute("hreflang", "en")
                    current = card.get_by_role("link", name=current_label, exact=True)
                    expect(current).to_have_attribute("href", PREFIX + destination + "#pilot-acceptance-example")
                    expect(current).to_have_attribute("hreflang", lang)
                    expect(card.locator("a")).to_have_count(1)
                    self.assertTrue(card.evaluate("el => el.nextElementSibling.id === 'field-network-historical-article'"))
                    self.focus_through_section(page, "#field-network-current-planning", current)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(ORIGIN + PREFIX + destination + "#pilot-acceptance-example")
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    expect(page.locator("#pilot-acceptance-example")).to_be_visible()
                    page.go_back()
                    expect(page).to_have_url(source_url)

    def test_field_sla_timing_is_not_compliance_evidence(self):
        for lang, (suffix, _, external_suffix, *_rest) in CASES.items():
            title, disclaimer = FIELD_SLA_CASES[lang]
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"app/network-field-service-showcase{suffix}.html"
                    target_url = ORIGIN + "/service-sla-tracker/" + external_suffix
                    page, receipts = self.open_page(lang, viewport, source, external_url=target_url)
                    source_url = ORIGIN + PREFIX + source + "#field-resources"
                    page.goto(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    card = page.locator("#field-resources article").filter(has=page.get_by_role("heading", name=title, exact=True))
                    expect(card).to_have_count(1)
                    unit = "Minuten" if lang == "de" else "minutos" if lang in ("pt-BR", "es") else "minutes"
                    for clause in (f"12 {unit}", f"110 {unit}", disclaimer):
                        expect(card.locator("p")).to_contain_text(clause)
                    link = card.get_by_role("link")
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("href", target_url)
                    expect(link).to_have_attribute("hreflang", lang)
                    self.focus_through_section(page, "#field-resources", link)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target_url)
                    self.assertEqual(receipts, [target_url])
                    page.go_back()
                    expect(page).to_have_url(source_url)

    def test_field_hours_localized_non_billable_example(self):
        for lang, (suffix, _, workforce_suffix, _, title, *clauses) in CASES.items():
            for viewport in VIEWPORTS:
                with self.subTest(lang=lang, viewport=viewport):
                    source = f"app/network-field-service-showcase{suffix}.html"
                    target_url = ORIGIN + "/field-workforce-analytics/" + workforce_suffix
                    page, receipts = self.open_page(lang, viewport, source, external_url=target_url)
                    source_url = ORIGIN + PREFIX + source + "#field-resources"
                    page.goto(source_url)
                    expect(page.locator("html")).to_have_attribute("lang", lang)
                    card = page.locator("#field-resources article").filter(has=page.get_by_role("heading", name=title, exact=True))
                    expect(card).to_have_count(1)
                    for clause in clauses:
                        expect(card.locator("p")).to_contain_text(clause)
                    link = card.get_by_role("link")
                    expect(link).to_have_count(1)
                    expect(link).to_have_attribute("href", target_url)
                    expect(link).to_have_attribute("hreflang", lang)
                    self.focus_through_section(page, "#field-resources", link)
                    page.keyboard.press("Enter")
                    expect(page).to_have_url(target_url)
                    self.assertEqual(receipts, [target_url])
                    page.go_back()
                    expect(page).to_have_url(source_url)


if __name__ == "__main__":
    unittest.main()
