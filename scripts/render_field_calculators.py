"""Build the field calculators on the original collection URLs."""
import argparse
from html import escape
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = '/zion-app-network/'
ORIGIN = 'https://ziontechgroup.com'
GITHUB = 'https://github.com/Zion-support/'
# Each field has a default, a minimum and a maximum.
FIELDS = {
    'delay': [(120, 1, 1440), (45, 0, 1440), (60, 1, 1440), (20, 0, 1440)],
    'team': [(3, 1, 9999), (4, 0, 9999), (2, 0, 9999)],
    'stock': [(3, 0, 99999), (5, 0, 365), (4, 0, 99999), (17, 0, 99999)],
    'line': [(500, 1, 1440), (450, 0, 1440)],
}

PRACTICE_TOPICS = {"delay":"field","team":"field","stock":"costs","line":"operations"}
PRACTICE_BACK = {
    'en': 'Return to the practice question',
    'pt': 'Voltar à pergunta do exercício',
    'es': 'Volver a la pregunta del ejercicio',
    'fr': 'Revenir à la question de l’exercice',
    'de': 'Zurück zur Übungsfrage',
}


def load(name):
    return json.loads((ROOT / '_data' / (name + '.json')).read_text())


RETURNS = load('return_check')
GUIDE = load('guide-ui')
COPY = load('field_calculators')
INDEX = load('collection_index')
PROJECT_MAP = load('project_map')
ROWS = {r['calculator']: r for r in INDEX if 'calculator' in r}


def path(model, code):
    suffix = '' if code == 'en' else '-' + code
    return BASE + ROWS[model]['file'].removesuffix('.html') + suffix + '.html'


def anchor(url, name, attrs=''):
    return f'<a href="{escape(url)}"{attrs}>{escape(name)}</a>'


def return_check(code):
    case = RETURNS[code]
    labels = case['fields'].split(' / ')
    inputs = ''.join(f'<label>{escape(label)}<input type="number" id="r{i}" inputmode="numeric" '
                     f'required min="0" max="99999" step="1" value="{value}"></label>'
                     for i, (label, value) in enumerate(zip(labels, (10, 8, 2), strict=True)))
    attrs = ' '.join(f'data-{k}="{escape(case[k])}"' for k in ('metric','zero','positive','negative','error'))
    ui = COPY[code]['ui']
    suffix = {'en': '', 'pt': '-pt-br'}.get(code, '-' + code)
    guide = BASE + 'asset-return-verification-guide' + suffix + '.html'
    lang_attr = f' hreflang="{GUIDE[code]["lang"]}"'
    return f"""<section class="workbench" id="returns" tabindex="-1" aria-labelledby="returns-title">
<div class="sample"><h2 id="returns-title">{escape(case['title'])}</h2><p>{escape(case['example'])}</p>
<p>{anchor(guide + '#rental-kit',case['verify'],lang_attr)}</p>
<p>{escape(case['reuseNote'])}</p>
<p id="return-serial-example"><strong>{escape(case['serialExampleTitle'])}.</strong> {escape(case['serialExample'])} {anchor(guide + '#verify-return', case['serialEvidence'], lang_attr)}</p>
<p id="return-receipt-evidence">{escape(case['receiptNote'])} {anchor(guide + '#split-custody', case['receiptEvidence'], lang_attr)}</p></div>
<div class="controls" hidden data-calculator="returns">
<h2>{escape(ui['try'])}</h2><div class="values">{inputs}</div>
<div class="reading"><output for="r0 r1 r2" aria-label="{escape(ui['result'])}" {attrs} aria-live="polite" aria-atomic="true"><strong></strong><span></span></output>
<button type="button">{escape(ui['reset'])}</button></div></div></section>"""


LINE_EVIDENCE = {
    "en": ("", "If two tickets describe the same 50-minute stoppage, count those minutes only once. This exercise measures line availability, not compliance with an SLA.", "Review how to document incident times."),
    "pt": ("-pt-br", "Se dois chamados registrarem a mesma parada de 50 minutos, conte esses minutos uma única vez. Este exercício mede a disponibilidade da linha, não o cumprimento de um SLA.", "Veja como documentar os horários de um incidente."),
    "es": ("-es", "Si dos tickets registran la misma parada de 50 minutos, cuenta esos minutos una sola vez. Este ejercicio mide la disponibilidad de la línea, no el cumplimiento de un SLA.", "Consulta cómo documentar los tiempos de un incidente."),
    "fr": ("-fr", "Si deux tickets décrivent le même arrêt de 50 minutes, ne comptez ces minutes qu’une seule fois. Cet exercice mesure la disponibilité de la ligne, pas le respect d’un SLA.", "Voyez comment consigner les horaires d’un incident."),
    "de": ("-de", "Wenn zwei Tickets denselben 50-minütigen Stillstand erfassen, zählen Sie diese Minuten nur einmal. Die Übung misst die Anlagenverfügbarkeit, nicht die Einhaltung eines SLA.", "Lesen Sie, wie Sie die Zeiten eines Vorfalls dokumentieren."),
}


def line_evidence(code):
    suffix, note, label = LINE_EVIDENCE[code]
    url = f"{BASE}app-network-batch57-sept27{suffix}.html#incident-evidence"
    metadata = f' hreflang="{GUIDE[code]["lang"]}"'
    return f"<p>{escape(note)} {anchor(url, label, metadata)}</p>"


LINE_CASE_LABELS = {
    "en": "See how downtime changes planned units in the production-stop case",
    "pt": "Veja quantas unidades deixam de ser produzidas no exemplo de parada",
    "es": "Consulta cuántas unidades deja de producir la línea durante una parada",
    "fr": "Voir combien d’unités la ligne ne produit pas pendant un arrêt",
    "de": "Im Praxisfall prüfen, wie sich der Stillstand auf die geplante Stückzahl auswirkt",
}


def line_case_return(code):
    target = f"{BASE}cases-{code}.html#line"
    metadata = f' hreflang="{GUIDE[code]["lang"]}"'
    return f"<p>{anchor(target, LINE_CASE_LABELS[code], metadata)}</p>"


DELAY_HANDOFF = {
    "en": ("", "Review how to confirm receipt and the maintenance window"),
    "pt": ("-pt-br", "Veja como confirmar o recebimento e a janela de manutenção"),
    "es": ("-es", "Vea cómo confirmar la recepción y la ventana de mantenimiento"),
    "fr": ("-fr", "Vérifier la réception et le créneau de maintenance"),
    "de": ("-de", "Prüfen, wie Anlieferung und Wartungsfenster bestätigt werden"),
}


def delay_handoff(code):
    suffix, label = DELAY_HANDOFF[code]
    url = f"{BASE}field-visit-handoff-2026{suffix}.html#sample-handoff"
    return anchor(url, label, f' hreflang="{GUIDE[code]["lang"]}"')


TEAM_COVERAGE_CONTEXT = {
    "en": ("A shift total does not prove that both sites are covered. Check which technicians have access to each site and can cover it at the required time.", "Review the two-site assignment case"),
    "pt": ("O total do turno não comprova cobertura nos dois locais. Confira quais técnicos têm acesso a cada local e podem atendê-lo no horário exigido.", "Ver o caso de alocação em dois locais"),
    "es": ("El total del turno no demuestra cobertura en ambas sedes. Compruebe qué técnicos tienen acceso a cada sede y pueden atenderla a la hora requerida.", "Ver el caso de asignación en dos sedes"),
    "fr": ("L’effectif total ne prouve pas que les deux sites sont couverts. Vérifiez quels techniciens ont accès à chaque site et y sont disponibles au moment voulu.", "Voir le cas d’affectation sur deux sites"),
    "de": ("Die Gesamtzahl der Schicht reicht als Nachweis für beide Standorte nicht aus. Prüfen Sie, welche Fachkräfte Zugang zum jeweiligen Standort haben und zur nötigen Zeit verfügbar sind.", "Fallbeispiel zur Einteilung an zwei Standorten ansehen"),
}


def team_coverage_context(code):
    note, label = TEAM_COVERAGE_CONTEXT[code]
    url = f"{BASE}cases-{code}.html#crew"
    metadata = f' hreflang="{GUIDE[code]["lang"]}"'
    return f"<p>{escape(note)} {anchor(url, label, metadata)}</p>"



TEAM_VISIT_RETURN = {
    "en": ("", "Back to the visit example with a second technician"),
    "pt": ("-pt-br", "Voltar ao exemplo de visita com um segundo técnico"),
    "es": ("-es", "Volver al ejemplo de visita con un segundo técnico"),
    "fr": ("-fr", "Revenir à l’exemple de visite avec un deuxième technicien"),
    "de": ("-de", "Zurück zum Beispiel mit einer zweiten Fachkraft"),
}


def team_visit_return(code):
    suffix, label = TEAM_VISIT_RETURN[code]
    url = f"{BASE}field-visit-handoff-2026{suffix}.html#assisted-installation"
    metadata = f' hreflang="{GUIDE[code]["lang"]}"'
    return f'\n<p class="scope">{anchor(url, label, metadata)}</p>'


STOCK_SPARE_READINESS = {
    "en": ("", "A supplier reservation is not usable stock. Check the received part against the approved reference before counting it.", "See how to verify the received spare"),
    "pt": ("-pt-br", "Uma peça reservada pelo fornecedor ainda não é estoque utilizável. Antes de contá-la, compare a peça recebida com a referência aprovada.", "Veja como conferir a peça recebida"),
    "es": ("-es", "Una pieza reservada por el proveedor aún no forma parte del stock utilizable. Antes de contarla, compruebe que la pieza recibida coincide con la referencia aprobada.", "Vea cómo verificar la pieza recibida"),
    "fr": ("-fr", "Une pièce réservée par le fournisseur ne fait pas encore partie du stock utilisable. Avant de la compter, comparez la pièce reçue à la référence approuvée.", "Voir comment vérifier la pièce reçue"),
    "de": ("-de", "Eine beim Lieferanten reservierte Komponente zählt noch nicht zum nutzbaren Bestand. Gleichen Sie das gelieferte Teil vor der Bestandsaufnahme mit der freigegebenen Referenz ab.", "Lesen, wie Sie das gelieferte Ersatzteil prüfen"),
}


def stock_spare_readiness(code):
    suffix, note, label = STOCK_SPARE_READINESS[code]
    url = f"{BASE}storage-maintenance-briefing-2026{suffix}.html#spare-readiness"
    metadata = f' hreflang="{GUIDE[code]["lang"]}"'
    return f'\n<p class="scope">{escape(note)} {anchor(url, label, metadata)}</p>'


STOCK_REQUEST = {
    "en": ("Record the confirmed quantity, evidence reference and who will verify the remainder. Do not order without written client approval and a purchase order.", "See how to ask about a partially confirmed batch"),
    "pt": ("Registre a quantidade confirmada, a referência da evidência e quem vai verificar o saldo. Não encomende sem aprovação do cliente por escrito e ordem de compra.", "Veja como consultar o fornecedor quando só parte do lote está confirmada"),
    "es": ("Registra la cantidad confirmada, la referencia de la evidencia y quién comprobará lo que falta. No hagas el pedido sin la aprobación escrita del cliente y la orden de compra.", "Consulta cómo pedir información sobre un lote confirmado solo en parte"),
    "fr": ("Consignez la quantité confirmée, la référence du justificatif et la personne chargée de vérifier le reste. Ne commandez rien sans l’accord écrit du client et un bon de commande.", "Voyez comment demander des précisions sur un lot partiellement confirmé"),
    "de": ("Dokumentieren Sie die bestätigte Menge, den Nachweis und die zuständige Person für die Prüfung der Restmenge. Bestellen Sie erst nach schriftlicher Kundenfreigabe und Vorliegen einer Bestellung des Kunden.", "Lesen Sie, wie Sie eine nur teilweise bestätigte Menge beim Lieferanten klären"),
}


def stock_request(code):
    note, label = STOCK_REQUEST[code]
    suffix = {"en": "", "pt": "-pt-br"}.get(code, f"-{code}")
    url = f"{BASE}equipment-lifecycle-decision-guide-2026{suffix}.html#equipment-purchase-lot"
    metadata = f' hreflang="{GUIDE[code]["lang"]}" data-stock-request-example'
    return f'\n<p class="scope">{escape(note)} {anchor(url, label, metadata)}</p>'


def delay_reader(code):
    url = f"{BASE}read/{code}/batch67-sept27.html#example"
    label = COPY[code]["ui"]["read"]
    attrs = f' hreflang="{GUIDE[code]["lang"]}"'
    return f'\n<p class="scope">{anchor(url, label, attrs)}</p>'


def render(model, code):
    line_example_attrs = ' id="line-worked-example" tabindex="-1" role="group" aria-label="' + escape(GUIDE[code]['example']) + '"' if model == 'line' else ''
    row, lang = ROWS[model], GUIDE[code]['lang']
    text = COPY[code]
    case, ui, guide = text[model], text['ui'], GUIDE[code]
    title, intro = escape(case['title']), escape(case['intro'])
    canonical = ORIGIN + path(model, code)
    alternates, languages, indices, tools, inputs = [], [], [], [], []
    for key, locale in GUIDE.items():
        url, tag = path(model, key), locale['lang']
        alternates.append(f'<link rel="alternate" hreflang="{tag}" href="{ORIGIN}{url}">')
        attrs = f' lang="{tag}" hreflang="{tag}"'
        current = ' aria-current="page"' if key == code else ''
        languages.append(anchor(url, locale['name'], attrs + current))
        indices.append(anchor(f'{BASE}collections-{key}.html#{row["id"]}', locale['name'], attrs))
    for project in row['projects']:
        dest = project.get(code, project.get('base'))
        # Copy and source repository use the stable canonical project slug.
        canonical_project = project.get('en', project.get('base'))
        slug = canonical_project['url'].rstrip('/').split('/')[-1].removesuffix('.html')
        # The delay checklist asks for supplier documents; open that verified
        # native example without changing the collection's general fallback.
        if model == 'delay' and slug == 'vendor-onboarding-copilot':
            dest = PROJECT_MAP[slug]['standalone'][code]
        # The stock checklist asks for quotes; open the same-scope example.
        elif model == 'stock' and slug == 'ai-procurement-copilot':
            dest = PROJECT_MAP[slug]['standalone'][code]
        prompt = escape(text['projects'][slug])
        tool = anchor(dest['url'], dest['name'], f' hreflang="{dest["lang"]}"')
        source = ''
        if model != 'delay':
            source = anchor(GITHUB + slug, guide['source'], ' hreflang="en"')
        badge = dest['lang'].split('-')[0].upper()
        tools.append(f'<li><p>{prompt}</p><div class="card-links">{tool}<small>{badge}</small>{source}</div></li>')
    for i, (name, limits) in enumerate(zip(case['fields'].split(' / '), FIELDS[model], strict=True)):
        value, low, high = limits
        inputs.append(f'<label>{escape(name)}<input type="number" id="v{i}" inputmode="numeric" '
                      f'required min="{low}" max="{high}" step="1" value="{value}"></label>')
    controls = ' '.join('v' + str(i) for i in range(len(inputs)))
    messages = ' '.join(f'data-{k}="{escape(case[k])}"' for k in ('metric','zero','positive','negative','error') if k in case)
    links = ''.join(anchor(path(m, code), text[m]['label'], ' aria-current="page"' if m == model else '') for m in FIELDS)
    catalog = ('' if code == 'en' else '/' + code) + '/apps-network/'
    discovery = ('' if code == 'pt' else '/' + code) + '/discovery/#dq'
    home = BASE + ('' if code == 'en' else 'home-' + code + '.html')
    index = f'{BASE}collections-{code}.html#{row["id"]}'
    exercise = row['practice'][code]
    exercise_url = f'{BASE}practice/{PRACTICE_TOPICS[model]}-{code}.html#{row["id"]}'
    more = 'batch50-sept26' if model == 'line' else 'batch91-oct05'
    other = next(r for r in INDEX if r['id'] == more)
    related = BASE + other['guide'] + ('' if code == 'en' else '-' + code) + '.html'
    returns = return_check(code) + '\n' if model == 'stock' else ''
    shortcut = anchor(path('stock',code)+'#returns', RETURNS[code]['title'])
    calculator_focus = ' tabindex="-1"' if model in ('stock', 'delay', 'team', 'line') else ''
    return f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} | Zion Tech Group</title>
<meta name="description" content="{intro}">
<link rel="canonical" href="{canonical}">
{chr(10).join(alternates)}
<link rel="alternate" hreflang="x-default" href="{ORIGIN}{path(model, 'en')}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{intro}"><meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="{BASE}assets/network-guides.css">
<link rel="stylesheet" href="{BASE}assets/operations-cases.css">
<link rel="stylesheet" href="{BASE}assets/field-calculators.css">
<script defer src="{BASE}assets/field-calculators.js"></script>
</head><body>
<a class="skip" href="#main">{escape(guide['skip'])}</a>
<header><div class="wrap top"><a class="brand" href="/{code}/">Zion Tech Group</a>
<nav aria-label="{escape(guide['directory'])}">{anchor(index,ui['back'])}{anchor(catalog,guide['catalog'])}{anchor(discovery,guide['discovery'])}</nav></div>
<nav class="wrap languages" aria-label="{escape(guide['languages'])}">{''.join(languages)}</nav></header>
<main class="wrap" id="main" tabindex="-1">
<nav class="modes" aria-label="{escape(ui['title'])}">{links}</nav>
<section class="hero"><p class="eyebrow">{escape(row['titles'][code])}</p>
<h1>{title}</h1><p class="lead">{intro}</p></section>
<section class="workbench" id="calculator"{calculator_focus} aria-label="{escape(ui['title'])}">
<div class="sample"{line_example_attrs}><h2>{escape(guide['example'])}</h2><p>{escape(case['example'])}</p>{line_evidence(code) + line_case_return(code) if model == 'line' else team_coverage_context(code) if model == 'team' else ''}</div>
<div class="controls" hidden data-calculator="{model}">
<h2>{escape(ui['try'])}</h2>
<div class="values">{''.join(inputs)}</div>
<div class="reading"><output for="{controls}" aria-label="{escape(ui['result'])}" {messages} aria-live="polite" aria-atomic="true"><strong></strong><span></span></output>
<button type="button">{escape(ui['reset'])}</button></div></div></section>
<p class="scope">{escape(ui['scope'])}</p>{team_visit_return(code) if model == 'team' else ''}{stock_spare_readiness(code) + stock_request(code) if model == 'stock' else ''}
<p class="scope">{anchor(exercise_url, PRACTICE_BACK[code], f' hreflang="{lang}"')}</p>{delay_reader(code) if model == "delay" else ""}
<details class="answer"><summary>{escape(exercise['question'])}</summary><p>{escape(exercise['answer'])}</p></details>
{returns}<section class="section" id="tools"><h2>{escape(ui['tools'])}</h2><p class="section-intro">{escape(ui['note'])}</p>
<ul class="grid resources">{chr(10).join(tools)}</ul></section>
<section class="section"><h2>{escape(guide['related'])}</h2><nav class="related">{delay_handoff(code) if model == 'delay' else ''}{shortcut}{anchor(related,other['titles'][code])}{anchor(home+'#field-calculators',ui['title'])}{anchor(index,ui['back'])}</nav></section>
</main><footer><div class="wrap"><p>{escape(ui['back'])}</p>
<nav data-collection-index aria-label="{escape(ui['back'])}">{''.join(indices)}</nav>
<nav>{anchor(BASE+'directory-'+code+'.html',guide['directory'])}{anchor(GITHUB+'zion-app-network',guide['source'])}</nav></div></footer>
</body></html>
"""


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    for model in FIELDS:
        for code in GUIDE:
            file = ROOT / path(model, code).removeprefix(BASE)
            html = render(model, code)
            if args.check:
                if not file.exists() or html != file.read_text():
                    raise SystemExit('Out of date: ' + file.name)
            else:
                file.write_text(html)
    print(f'{len(FIELDS) * len(GUIDE)} field calculators', 'verified' if args.check else 'rendered')
