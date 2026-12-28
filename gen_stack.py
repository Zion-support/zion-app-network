"""Render the five-language static AI stack planning guide."""
from html import escape
from pathlib import Path

BASE = 'https://ziontechgroup.com/zion-app-network'
NAMES = ('English', 'Português', 'Español', 'Français', 'Deutsch')
BODY = {
    "en": {
        "lang": "en",
        "nav": "Language",
        "title": "Plan AI stack choices with evidence",
        "desc": "A manual planning guide for build, blend or buy options, comparing cost assumptions, integration, portability and pilot evidence.",
        "scope": "This static guide uses fictional examples. It does not collect a workforce questionnaire, calculate a score or three-year cost, select a stack, or send recommendations. A human reviewer makes the decision.",
        "groups": [
            "Define the need and compare options",
            "Costs, integration and next steps"
        ],
        "cards": [
            [
                "Workforce and workflow",
                "Describe the task, responsible owner, expected volume, data boundaries and current process. Keep unknown requirements open."
            ],
            [
                "Build, blend or buy",
                "Compare a custom solution, a combination of services and an existing product against the same requirements. Record evidence and gaps rather than assigning an automatic verdict."
            ],
            [
                "Three-year cost assumptions",
                "List setup, licenses, usage, hosting, integration, operation, support, migration and exit costs on the same basis. Record taxes and currency where relevant; leave unconfirmed costs pending."
            ],
            [
                "Orchestration and integration",
                "Compare supported integrations, review responsibilities, failure handling and maintenance. Test with fictional or expressly approved non-sensitive data before connecting systems."
            ],
            [
                "Portability and exit",
                "Document how to export approved data, replace components and end a service. Verify contractual and technical constraints with the responsible reviewer."
            ],
            [
                "Plan the decision and next step",
                "Agree a measurable pilot, an accountable reviewer and stop conditions. Keep the choice pending until the required evidence and approvals are recorded."
            ]
        ],
        "example": [
            "Fictional example: a known price is not a complete cost",
            "Option A has a documented license quote, but its integration and exit costs are missing. Option B has a documented setup estimate, but its operating cost is still unknown.",
            "Neither option has a confirmed comparable three-year total. Keep those costs pending, verify the same requirements and ask a human reviewer to assess evidence and readiness separately before any decision.",
            "Review the evidence scorecard example",
            "Define the pilot scope and owner"
        ],
        "discovery": [
            "Free online Discovery",
            "Use the separate questionnaire to describe your needs. This guide does not submit it or guarantee email delivery.",
            "Open free Discovery",
            "Browse the App Network"
        ]
    },
    "pt": {
        "lang": "pt-BR",
        "nav": "Idioma",
        "title": "Planeje a escolha da stack de IA com evidências",
        "desc": "Guia de planejamento manual para desenvolver, combinar ou adquirir soluções, comparando premissas de custo, integração, portabilidade e evidências do piloto.",
        "scope": "Este guia estático usa exemplos fictícios. Não coleta um questionário sobre a equipe, calcula pontuação ou custo de três anos, escolhe uma stack nem envia recomendações. A decisão é de uma pessoa responsável pela revisão.",
        "groups": [
            "Definição da necessidade e comparação",
            "Custos, integração e próximos passos"
        ],
        "cards": [
            [
                "Equipe e fluxo de trabalho",
                "Descreva a tarefa, o responsável, o volume esperado, os limites de dados e o processo atual. Mantenha os requisitos não confirmados em aberto."
            ],
            [
                "Desenvolver, combinar ou adquirir",
                "Compare uma solução própria, uma combinação de serviços e um produto existente com os mesmos requisitos. Registre evidências e lacunas, sem atribuir um veredito automático."
            ],
            [
                "Premissas de custo de três anos",
                "Liste implantação, licenças, uso, hospedagem, integração, operação, suporte, migração e saída na mesma base. Registre tributos e moeda quando aplicável; deixe custos não confirmados pendentes."
            ],
            [
                "Orquestração e integração",
                "Compare integrações compatíveis, responsabilidades de revisão, tratamento de falhas e manutenção. Teste com dados fictícios ou não sensíveis expressamente autorizados antes de conectar sistemas."
            ],
            [
                "Portabilidade e saída",
                "Documente como exportar dados autorizados, substituir componentes e encerrar um serviço. Confira as restrições contratuais e técnicas com a pessoa responsável pela revisão."
            ],
            [
                "Planeje a decisão e o próximo passo",
                "Combine um piloto mensurável, uma pessoa responsável pela revisão e critérios de interrupção. Mantenha a escolha pendente até registrar as evidências e aprovações necessárias."
            ]
        ],
        "example": [
            "Exemplo fictício: preço conhecido não é custo completo",
            "A opção A tem uma cotação documentada de licença, mas faltam os custos de integração e saída. A opção B tem uma estimativa documentada de implantação, mas o custo operacional continua desconhecido.",
            "Nenhuma opção tem um total comparável de três anos confirmado. Mantenha esses custos pendentes, verifique os mesmos requisitos e peça à pessoa responsável que avalie separadamente as evidências e a prontidão antes de decidir.",
            "Revise o exemplo do quadro de evidências",
            "Defina o escopo e o responsável pelo piloto"
        ],
        "discovery": [
            "Discovery gratuita online",
            "Use o questionário separado para descrever sua necessidade. Este guia não o envia nem garante a entrega por e-mail.",
            "Abrir Discovery gratuita",
            "Navegar pela Rede de Aplicativos"
        ]
    },
    "es": {
        "lang": "es",
        "nav": "Idioma",
        "title": "Planifica la elección de soluciones de IA con evidencias",
        "desc": "Guía de planificación manual para desarrollar, combinar o adquirir soluciones, comparando supuestos de coste, integración, portabilidad y evidencias del piloto.",
        "scope": "Esta guía estática utiliza ejemplos ficticios. No recoge un cuestionario sobre el equipo, calcula una puntuación o un coste a tres años, elige una solución ni envía recomendaciones. Una persona responsable de la revisión toma la decisión.",
        "groups": [
            "Definición de necesidades y comparación",
            "Costes, integración y próximos pasos"
        ],
        "cards": [
            [
                "Equipo y flujo de trabajo",
                "Describe la tarea, la persona responsable, el volumen previsto, los límites de los datos y el proceso actual. Deja abiertos los requisitos no confirmados."
            ],
            [
                "Desarrollar, combinar o adquirir",
                "Compara una solución propia, una combinación de servicios y un producto existente con los mismos requisitos. Registra evidencias y carencias, sin asignar un veredicto automático."
            ],
            [
                "Supuestos de coste a tres años",
                "Enumera la implantación, licencias, uso, alojamiento, integración, operación, soporte, migración y salida sobre la misma base. Registra impuestos y moneda cuando corresponda; deja pendientes los costes no confirmados."
            ],
            [
                "Orquestación e integración",
                "Compara integraciones compatibles, responsabilidades de revisión, gestión de fallos y mantenimiento. Prueba con datos ficticios o datos no sensibles expresamente autorizados antes de conectar sistemas."
            ],
            [
                "Portabilidad y salida",
                "Documenta cómo exportar datos autorizados, sustituir componentes y finalizar un servicio. Verifica las restricciones contractuales y técnicas con la persona responsable de la revisión."
            ],
            [
                "Planifica la decisión y el próximo paso",
                "Acuerda un piloto medible, una persona responsable de la revisión y criterios de interrupción. Mantén la elección pendiente hasta registrar las evidencias y aprobaciones necesarias."
            ]
        ],
        "example": [
            "Ejemplo ficticio: un precio conocido no es un coste completo",
            "La opción A tiene una cotización documentada de licencia, pero faltan los costes de integración y salida. La opción B tiene una estimación documentada de implantación, pero el coste operativo sigue siendo desconocido.",
            "Ninguna opción tiene un total comparable a tres años confirmado. Mantén esos costes pendientes, verifica los mismos requisitos y pide a la persona responsable que evalúe las evidencias y la preparación por separado antes de decidir.",
            "Revisa el ejemplo del cuadro de evidencias",
            "Define el alcance y la persona responsable del piloto"
        ],
        "discovery": [
            "Discovery gratuita en línea",
            "Utiliza el cuestionario independiente para describir tus necesidades. Esta guía no lo envía ni garantiza la entrega por correo electrónico.",
            "Abrir Discovery gratuita",
            "Explorar la red de aplicaciones"
        ]
    },
    "fr": {
        "lang": "fr",
        "nav": "Langue",
        "title": "Planifier le choix de solutions d’IA à partir de preuves",
        "desc": "Guide de planification manuelle pour développer, combiner ou acquérir des solutions, en comparant les hypothèses de coût, l’intégration, la portabilité et les preuves du pilote.",
        "scope": "Ce guide statique utilise des exemples fictifs. Il ne recueille pas de questionnaire sur l’équipe, ne calcule ni score ni coût sur trois ans, ne choisit pas de solution et n’envoie pas de recommandations. Une personne responsable de la validation prend la décision.",
        "groups": [
            "Définir le besoin et comparer",
            "Coûts, intégration et prochaines étapes"
        ],
        "cards": [
            [
                "Équipe et processus",
                "Décrivez la tâche, la personne responsable, le volume prévu, les limites des données et le processus actuel. Laissez ouvertes les exigences non confirmées."
            ],
            [
                "Développer, combiner ou acquérir",
                "Comparez une solution sur mesure, une combinaison de services et un produit existant selon les mêmes exigences. Consignez les preuves et les lacunes sans attribuer de verdict automatique."
            ],
            [
                "Hypothèses de coût sur trois ans",
                "Listez la mise en place, les licences, l’usage, l’hébergement, l’intégration, l’exploitation, l’assistance, la migration et la sortie sur une même base. Notez les taxes et la devise si nécessaire ; laissez les coûts non confirmés en attente."
            ],
            [
                "Orchestration et intégration",
                "Comparez les intégrations compatibles, les responsabilités de validation, la gestion des échecs et la maintenance. Testez avec des données fictives ou des données non sensibles expressément autorisées avant de connecter des systèmes."
            ],
            [
                "Portabilité et sortie",
                "Documentez comment exporter les données autorisées, remplacer des composants et mettre fin à un service. Vérifiez les contraintes contractuelles et techniques avec la personne responsable de la validation."
            ],
            [
                "Planifier la décision et la suite",
                "Convenez d’un pilote mesurable, d’une personne responsable de la validation et de critères d’arrêt. Laissez le choix en attente jusqu’à ce que les preuves et autorisations nécessaires soient consignées."
            ]
        ],
        "example": [
            "Exemple fictif : un prix connu n’est pas un coût complet",
            "L’option A dispose d’un devis de licence documenté, mais les coûts d’intégration et de sortie manquent. L’option B dispose d’une estimation de mise en place documentée, mais le coût d’exploitation reste inconnu.",
            "Aucune option n’a un total comparable sur trois ans confirmé. Laissez ces coûts en attente, vérifiez les mêmes exigences et demandez à la personne responsable d’évaluer séparément les preuves et l’état de préparation avant toute décision.",
            "Consultez l’exemple de grille d’évaluation des preuves",
            "Définissez le périmètre et la personne responsable du pilote"
        ],
        "discovery": [
            "Discovery gratuite en ligne",
            "Utilisez le questionnaire distinct pour décrire vos besoins. Ce guide ne le transmet pas et ne garantit pas la livraison par e-mail.",
            "Ouvrir Discovery gratuite",
            "Parcourir le réseau d’applications"
        ]
    },
    "de": {
        "lang": "de",
        "nav": "Sprache",
        "title": "KI-Lösungen anhand von Nachweisen planen",
        "desc": "Manueller Planungsleitfaden für Eigenentwicklung, Kombination oder Kauf: Kostenannahmen, Integration, Portabilität und Pilotnachweise vergleichen.",
        "scope": "Dieser statische Leitfaden verwendet fiktive Beispiele. Er erfasst keinen Fragebogen zum Team, berechnet keine Bewertung oder Dreijahreskosten, wählt keine Lösung aus und versendet keine Empfehlungen. Eine zuständige Person trifft die Entscheidung nach Prüfung.",
        "groups": [
            "Bedarf definieren und Optionen vergleichen",
            "Kosten, Integration und nächste Schritte"
        ],
        "cards": [
            [
                "Team und Arbeitsablauf",
                "Beschreiben Sie die Aufgabe, die zuständige Person, die erwartete Menge, Datengrenzen und den aktuellen Ablauf. Lassen Sie unbestätigte Anforderungen offen."
            ],
            [
                "Entwickeln, kombinieren oder kaufen",
                "Vergleichen Sie eine Eigenentwicklung, eine Kombination von Diensten und ein bestehendes Produkt anhand derselben Anforderungen. Dokumentieren Sie Nachweise und Lücken, statt ein automatisches Urteil abzugeben."
            ],
            [
                "Kostenannahmen über drei Jahre",
                "Erfassen Sie Einrichtung, Lizenzen, Nutzung, Hosting, Integration, Betrieb, Support, Migration und Ausstieg auf derselben Grundlage. Berücksichtigen Sie gegebenenfalls Steuern und Währung; lassen Sie unbestätigte Kosten offen."
            ],
            [
                "Orchestrierung und Integration",
                "Vergleichen Sie unterstützte Integrationen, Prüfverantwortung, Fehlerbehandlung und Wartung. Testen Sie vor der Systemanbindung mit fiktiven oder ausdrücklich freigegebenen nicht sensiblen Daten."
            ],
            [
                "Portabilität und Ausstieg",
                "Dokumentieren Sie, wie freigegebene Daten exportiert, Komponenten ersetzt und Dienste beendet werden können. Prüfen Sie vertragliche und technische Einschränkungen mit der zuständigen Person."
            ],
            [
                "Entscheidung und nächsten Schritt planen",
                "Vereinbaren Sie einen messbaren Pilotversuch, eine zuständige prüfende Person und Abbruchkriterien. Lassen Sie die Entscheidung offen, bis die erforderlichen Nachweise und Freigaben dokumentiert sind."
            ]
        ],
        "example": [
            "Fiktives Beispiel: ein bekannter Preis ist keine vollständige Kostenauskunft",
            "Für Option A liegt ein dokumentiertes Lizenzangebot vor, aber Integrations- und Ausstiegskosten fehlen. Für Option B liegt eine dokumentierte Einrichtungsschätzung vor, aber die Betriebskosten sind noch unbekannt.",
            "Für keine Option liegt ein bestätigter vergleichbarer Dreijahresgesamtwert vor. Lassen Sie diese Kosten offen, prüfen Sie dieselben Anforderungen und lassen Sie Nachweise und Einsatzbereitschaft vor der Entscheidung getrennt von einer zuständigen Person bewerten.",
            "Beispiel zur Nachweisbewertung prüfen",
            "Umfang und verantwortliche Person des Pilotversuchs festlegen"
        ],
        "discovery": [
            "Kostenlose Online-Discovery",
            "Nutzen Sie den separaten Fragebogen, um Ihren Bedarf zu beschreiben. Dieser Leitfaden übermittelt ihn nicht und garantiert keine E-Mail-Zustellung.",
            "Kostenlose Discovery öffnen",
            "App-Netzwerk durchsuchen"
        ]
    }
}

CSS = "body{font-family:system-ui,sans-serif;margin:0;color:#0f172a;background:#f8fafc}header,footer{background:#0b1220;color:#fff;padding:1rem}main{max-width:1100px;margin:0 auto;padding:1.5rem}.langbar{margin-bottom:1rem}.langbar a.active{color:#2563eb;font-weight:600}.cards{display:grid;gap:1rem}.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1rem;box-shadow:0 1px 3px rgba(15,23,42,.06)}.card h3{margin:.4rem 0 .3rem;color:#0f172a}.card p{color:#475569;font-size:.92rem}.card a{color:#2563eb;font-weight:600;text-decoration:none}.disc{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem;margin-top:1.25rem}.disc h2{margin-top:0}.disc .cta{display:inline-block;margin-top:.75rem;padding:.7rem 1.1rem;border-radius:8px;text-decoration:none;font-weight:650}.disc .cta.green{background:#059669;color:#fff}.disc .cta.alt{background:#0f1720;color:#fff}footer{background:#0b1220;color:#94a3b8;padding:1rem}footer a{color:#64748b}\n"

def suffix(code):
    return '' if code == 'en' else '-' + code


def page_url(code):
    return f'{BASE}/app-network-ai-stack-matcher-2026{suffix(code)}.html'


def assemble(code):
    b = BODY[code]
    lang = b['lang']
    e = escape
    title = e(b['title'] + ' | Zion Tech Group')
    description = e(b['desc'])
    canonical = page_url(code)
    alternates = ''.join(f'<link rel="alternate" hreflang="{BODY[c]["lang"]}" href="{page_url(c)}" />'
                         for c in BODY)
    languages = []
    for c, name in zip(BODY, NAMES):
        tag = BODY[c]['lang']
        active = ' class="active" aria-current="page"' if c == code else ''
        languages.append(f'<a{active} href="{page_url(c)}" lang="{tag}" hreflang="{tag}">{name}</a>')
    langbar = ' · '.join(languages)
    sections = []
    for label, cards in zip(b['groups'], (b['cards'][:3], b['cards'][3:])):
        content = ''.join(f'<div class="card"><h3>{e(h)}</h3><p>{e(d)}</p></div>' for h, d in cards)
        sections.append(f'<section><h2>{e(label)}</h2><div class="cards">{content}</div></section>')
    heading, story, decision, score_label, pilot_label = map(e, b['example'])
    guide_suffix = '-pt-br' if code == 'pt' else suffix(code)
    score = f'{BASE}/app-selection-evidence-scorecard-2026{guide_suffix}.html#scorecard-pilot-example'
    pilot = f'{BASE}/app-to-pilot-paths-2026{guide_suffix}.html#discovery-scope-example'
    discovery = f'https://ziontechgroup.com/{code}/discovery/'
    network = BASE + ('/' if code == 'en' else f'/home-{code}.html')
    disc_heading, disc_text, disc_cta, network_cta = map(e, b['discovery'])
    style = CSS + 'a:focus-visible,[tabindex="-1"]:focus{outline:3px solid #b45309;outline-offset:3px}'
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{description}" />
  <link rel="canonical" href="{canonical}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:url" content="{canonical}" />
  {alternates}
  <style>{style}</style>
</head>
<body>
  <nav class="langbar" aria-label="{e(b['nav'])}">🌐 {langbar}</nav>
  <header>
    <h1>{e(b['title'])}</h1>
    <p id="manual-stack-scope">{e(b['scope'])}</p>
  </header>
  <main>
    <p><a href="#stack-review-example">{heading}</a></p>
    {''.join(sections)}
    <section class="card" id="stack-review-example" tabindex="-1" aria-labelledby="stack-review-title"><h2 id="stack-review-title">{heading}</h2><p>{story}</p><p>{decision}</p><p><a href="{score}" hreflang="{lang}">{score_label}</a> · <a href="{pilot}" hreflang="{lang}">{pilot_label}</a></p></section>
    <div class="disc"><h2>{disc_heading}</h2><p>{disc_text}</p><a class="cta green" href="{discovery}" hreflang="{lang}">{disc_cta}</a> <a class="cta alt" href="{network}" hreflang="{lang}">{network_cta}</a></div>
  </main>
  <footer>© 2026 Zion Tech Group · <a href="https://ziontechgroup.com/{code}/" hreflang="{lang}">ziontechgroup.com</a></footer>
</body>
</html>'''


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    for code in BODY:
        (root / f'app-network-ai-stack-matcher-2026{suffix(code)}.html').write_text(assemble(code), encoding='utf-8')
