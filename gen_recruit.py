"""Render the five-language static field-service coverage planning guide."""
from html import escape
from pathlib import Path

BASE = 'https://ziontechgroup.com/zion-app-network'
NAMES = ('English', 'Português', 'Español', 'Français', 'Deutsch')
BODY = {
    "en": {
        "lang": "en",
        "nav": "Language",
        "title": "Plan field-service coverage with human review",
        "desc": "A manual planning guide for field-service coverage, service windows, documented prerequisites and written operational approvals.",
        "scope": "This static guide uses fictional service requests, not candidate records. It does not recruit, rank or screen people, make employment decisions, schedule visits or update an ATS or CRM.",
        "groups": [
            "Define the service requirement",
            "Coordinate and document coverage"
        ],
        "cards": [
            [
                "Define the coverage need",
                "Record the approved task, site area, number of service slots, time zone, duration and required technical scope. Keep unknown prerequisites open."
            ],
            [
                "Check the service prerequisites",
                "Ask the authorized coordinator to document the required technical qualifications, access, tools and remote support for the task. This is a review of service requirements, not an assessment of people."
            ],
            [
                "Compare proposed windows",
                "Keep the requested window separate from an offered window. Confirm which service slots are covered in writing before treating a proposed window as available."
            ],
            [
                "Prepare the service communication",
                "Record the open questions, responsible coordinator and next update in the existing service thread. This guide does not send messages or arrange visits."
            ],
            [
                "Maintain the approval record",
                "Keep the approved scope, written customer acceptance and matching PO in the authorized service record. Obtain separate Zion operational release before any reservation, purchase or dispatch."
            ],
            [
                "Review coverage gaps",
                "Compare required service slots with confirmed service slots. Keep gaps open; do not infer availability from an estimate or an unanswered request."
            ]
        ],
        "example": [
            "Fictional example: a proposed window is not confirmed coverage",
            "A fictional service request needs two service slots during the same local window. One slot is confirmed in writing; the second is only proposed. No real people or customer details are used.",
            "Record one confirmed slot and one pending slot. Ask the authorized coordinator to reconfirm coverage and prerequisites; do not reserve, purchase or dispatch until the client accepts the scope and price in writing, the matching PO is received and Zion issues separate operational release.",
            "Review the illustrative shift coverage example",
            "Open the field visit intake checklist"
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
        "title": "Planeje a cobertura de serviços de campo com revisão humana",
        "desc": "Guia de planejamento manual de cobertura de serviços de campo, janelas de atendimento, pré-requisitos documentados e autorizações operacionais por escrito.",
        "scope": "Este guia estático usa solicitações de serviço fictícias, não registros de candidatos. Não recruta, classifica ou tria pessoas, não toma decisões de contratação, não agenda visitas nem atualiza ATS ou CRM.",
        "groups": [
            "Definição dos requisitos do serviço",
            "Coordenação e registro da cobertura"
        ],
        "cards": [
            [
                "Defina a necessidade de cobertura",
                "Registre a tarefa aprovada, a área do local, o número de postos de atendimento, o fuso horário, a duração e o escopo técnico exigido. Mantenha os pré-requisitos desconhecidos em aberto."
            ],
            [
                "Confira os pré-requisitos do serviço",
                "Peça à coordenação autorizada que documente as qualificações técnicas exigidas, acesso, ferramentas e suporte remoto para a tarefa. Esta é uma revisão dos requisitos do serviço, não uma avaliação de pessoas."
            ],
            [
                "Compare as janelas propostas",
                "Mantenha a janela solicitada separada da janela oferecida. Confirme por escrito quais postos de atendimento estão cobertos antes de tratar uma janela proposta como disponível."
            ],
            [
                "Prepare a comunicação do serviço",
                "Registre as perguntas em aberto, a coordenação responsável e a próxima atualização no fio de serviço existente. Este guia não envia mensagens nem organiza visitas."
            ],
            [
                "Mantenha o registro de aprovações",
                "Mantenha o escopo aprovado, o aceite escrito do cliente e o PO correspondente no registro autorizado do serviço. Obtenha liberação operacional separada da Zion antes de qualquer reserva, compra ou deslocamento."
            ],
            [
                "Revise as lacunas de cobertura",
                "Compare os postos de atendimento necessários com os postos confirmados. Mantenha as lacunas em aberto; não presuma disponibilidade a partir de uma estimativa ou solicitação sem resposta."
            ]
        ],
        "example": [
            "Exemplo fictício: janela proposta não é cobertura confirmada",
            "Uma solicitação fictícia precisa de dois postos de atendimento na mesma janela local. Um posto está confirmado por escrito; o segundo está apenas proposto. Nenhuma pessoa real ou dado de cliente é utilizado.",
            "Registre um posto confirmado e um pendente. Peça à coordenação autorizada que reconfirme a cobertura e os pré-requisitos; não reserve, compre nem mobilize até o aceite escrito do cliente quanto ao escopo e preço, recebimento do PO correspondente e liberação operacional separada da Zion.",
            "Revise o exemplo ilustrativo de cobertura de turno",
            "Abra o checklist de preparação da visita técnica"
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
        "title": "Planifica la cobertura de servicios en campo con revisión humana",
        "desc": "Guía de planificación manual de cobertura de servicios en campo, ventanas de atención, requisitos previos documentados y autorizaciones operativas por escrito.",
        "scope": "Esta guía estática utiliza solicitudes de servicio ficticias, no registros de candidatos. No recluta, clasifica ni filtra personas, no toma decisiones de contratación, no programa visitas ni actualiza un ATS o CRM.",
        "groups": [
            "Definición de los requisitos del servicio",
            "Coordinación y registro de la cobertura"
        ],
        "cards": [
            [
                "Define la necesidad de cobertura",
                "Registra la tarea aprobada, la zona del sitio, el número de puestos de servicio, la zona horaria, la duración y el alcance técnico exigido. Deja abiertos los requisitos previos desconocidos."
            ],
            [
                "Comprueba los requisitos previos del servicio",
                "Pide a la coordinación autorizada que documente las cualificaciones técnicas exigidas, el acceso, las herramientas y el soporte remoto para la tarea. Es una revisión de requisitos del servicio, no una evaluación de personas."
            ],
            [
                "Compara las ventanas propuestas",
                "Mantén separadas la ventana solicitada y la ofrecida. Confirma por escrito qué puestos de servicio están cubiertos antes de tratar una ventana propuesta como disponible."
            ],
            [
                "Prepara la comunicación del servicio",
                "Registra las preguntas pendientes, la coordinación responsable y la próxima actualización en el hilo de servicio existente. Esta guía no envía mensajes ni organiza visitas."
            ],
            [
                "Mantén el registro de aprobaciones",
                "Conserva el alcance aprobado, la aceptación escrita del cliente y el PO correspondiente en el registro autorizado del servicio. Obtén la autorización operativa independiente de Zion antes de cualquier reserva, compra o desplazamiento."
            ],
            [
                "Revisa las carencias de cobertura",
                "Compara los puestos de servicio requeridos con los confirmados. Deja las carencias abiertas; no deduzcas disponibilidad de una estimación o una solicitud sin respuesta."
            ]
        ],
        "example": [
            "Ejemplo ficticio: una ventana propuesta no es cobertura confirmada",
            "Una solicitud ficticia necesita dos puestos de servicio en la misma ventana local. Un puesto está confirmado por escrito; el segundo solo está propuesto. No se utilizan personas reales ni datos de clientes.",
            "Registra un puesto confirmado y otro pendiente. Pide a la coordinación autorizada que reconfirme la cobertura y los requisitos previos; no reserves, compres ni movilices hasta que el cliente acepte por escrito el alcance y precio, se reciba el PO correspondiente y Zion emita su autorización operativa independiente.",
            "Revisa el ejemplo ilustrativo de cobertura de turnos",
            "Abre la lista de preparación de la visita técnica"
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
        "title": "Planifier la couverture des services sur site avec une validation humaine",
        "desc": "Guide de planification manuelle de la couverture des services sur site, des créneaux, des prérequis documentés et des autorisations opérationnelles écrites.",
        "scope": "Ce guide statique utilise des demandes de service fictives, pas de dossiers de candidats. Il ne recrute, ne classe ni ne filtre de personnes, ne prend pas de décisions d’embauche, ne planifie pas d’interventions et ne met pas à jour d’ATS ou de CRM.",
        "groups": [
            "Définir les exigences du service",
            "Coordonner et documenter la couverture"
        ],
        "cards": [
            [
                "Définir le besoin de couverture",
                "Consignez la tâche approuvée, la zone du site, le nombre de postes de service, le fuseau horaire, la durée et le périmètre technique requis. Laissez ouverts les prérequis inconnus."
            ],
            [
                "Vérifier les prérequis du service",
                "Demandez à la coordination autorisée de documenter les qualifications techniques requises, l’accès, les outils et l’assistance à distance pour la tâche. Il s’agit d’examiner les exigences du service, pas d’évaluer des personnes."
            ],
            [
                "Comparer les créneaux proposés",
                "Distinguez le créneau demandé du créneau proposé. Confirmez par écrit quels postes de service sont couverts avant de considérer un créneau proposé comme disponible."
            ],
            [
                "Préparer la communication du service",
                "Consignez les questions en suspens, la coordination responsable et la prochaine mise à jour dans le fil de service existant. Ce guide n’envoie pas de messages et n’organise pas d’interventions."
            ],
            [
                "Tenir le registre des autorisations",
                "Conservez le périmètre approuvé, l’acceptation écrite du client et le bon de commande (PO) correspondant dans le registre de service autorisé. Obtenez l’autorisation opérationnelle distincte de Zion avant toute réservation, tout achat ou déplacement."
            ],
            [
                "Examiner les écarts de couverture",
                "Comparez les postes de service requis aux postes confirmés. Laissez les écarts en attente ; ne déduisez pas une disponibilité d’une estimation ou d’une demande sans réponse."
            ]
        ],
        "example": [
            "Exemple fictif : un créneau proposé ne confirme pas la couverture",
            "Une demande fictive nécessite deux postes de service dans le même créneau local. Un poste est confirmé par écrit ; le second est seulement proposé. Aucune personne réelle ni donnée de client n’est utilisée.",
            "Consignez un poste confirmé et un poste en attente. Demandez à la coordination autorisée de reconfirmer la couverture et les prérequis ; ne réservez, n’achetez ni ne mobilisez avant l’acceptation écrite du client du périmètre et du prix, la réception du PO correspondant et l’autorisation opérationnelle distincte de Zion.",
            "Consultez l’exemple illustratif de couverture d’un créneau",
            "Ouvrez la liste de préparation de l’intervention sur site"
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
        "title": "Abdeckung von Vor-Ort-Diensten mit menschlicher Prüfung planen",
        "desc": "Manueller Planungsleitfaden für die Abdeckung von Vor-Ort-Diensten, Zeitfenster, dokumentierte Voraussetzungen und schriftliche operative Freigaben.",
        "scope": "Dieser statische Leitfaden verwendet fiktive Serviceanfragen, keine Bewerberdaten. Er rekrutiert, bewertet oder filtert keine Personen, trifft keine Einstellungsentscheidungen, plant keine Einsätze und aktualisiert kein ATS oder CRM.",
        "groups": [
            "Serviceanforderungen definieren",
            "Abdeckung koordinieren und dokumentieren"
        ],
        "cards": [
            [
                "Abdeckungsbedarf definieren",
                "Erfassen Sie die freigegebene Aufgabe, den Standortbereich, die Anzahl der benötigten Serviceplätze, die Zeitzone, die Dauer und den technischen Umfang. Lassen Sie unbekannte Voraussetzungen offen."
            ],
            [
                "Servicevoraussetzungen prüfen",
                "Bitten Sie die autorisierte Koordination, die erforderlichen technischen Qualifikationen, den Zugang, die Werkzeuge und den Fernsupport für die Aufgabe zu dokumentieren. Dabei werden Serviceanforderungen geprüft, nicht Personen bewertet."
            ],
            [
                "Vorgeschlagene Zeitfenster vergleichen",
                "Halten Sie das angefragte und das angebotene Zeitfenster getrennt. Bestätigen Sie schriftlich, welche Serviceplätze abgedeckt sind, bevor Sie ein vorgeschlagenes Zeitfenster als verfügbar behandeln."
            ],
            [
                "Servicekommunikation vorbereiten",
                "Dokumentieren Sie offene Fragen, die zuständige Koordination und die nächste Rückmeldung im bestehenden Serviceverlauf. Dieser Leitfaden versendet keine Nachrichten und organisiert keine Einsätze."
            ],
            [
                "Freigabestand dokumentieren",
                "Bewahren Sie den freigegebenen Leistungsumfang, die schriftliche Kundenfreigabe und die passende Bestellnummer (PO) im autorisierten Servicenachweis auf. Holen Sie vor Reservierung, Kauf oder Entsendung die separate operative Freigabe von Zion ein."
            ],
            [
                "Abdeckungslücken prüfen",
                "Vergleichen Sie erforderliche Serviceplätze mit bestätigten Serviceplätzen. Lassen Sie Lücken offen und leiten Sie keine Verfügbarkeit aus einer Schätzung oder unbeantworteten Anfrage ab."
            ]
        ],
        "example": [
            "Fiktives Beispiel: ein vorgeschlagenes Zeitfenster ist keine bestätigte Abdeckung",
            "Eine fiktive Serviceanfrage erfordert zwei Serviceplätze im gleichen lokalen Zeitfenster. Ein Platz ist schriftlich bestätigt; der zweite ist nur vorgeschlagen. Es werden keine echten Personen oder Kundendaten verwendet.",
            "Dokumentieren Sie einen bestätigten und einen offenen Platz. Bitten Sie die autorisierte Koordination, die Abdeckung und Voraussetzungen erneut zu bestätigen. Erst nach schriftlicher Kundenfreigabe von Leistungsumfang und Preis, Eingang der passenden Bestellnummer (PO) und separater operativer Freigabe von Zion darf reserviert, gekauft oder entsendet werden.",
            "Fiktives Beispiel zur Schichtabdeckung prüfen",
            "Checkliste zur Vorbereitung des Vor-Ort-Einsatzes öffnen"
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
    return f'{BASE}/app-network-ai-recruiting-pipeline-2026{suffix(code)}.html'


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
    heading, story, decision, shift_label, intake_label = map(e, b['example'])
    guide_suffix = '-pt-br' if code == 'pt' else suffix(code)
    shift = f'{BASE}/app-network-batch78-oct04{guide_suffix}.html#shift-qualification-example'
    intake = f'{BASE}/app/network-field-service-showcase{guide_suffix}.html#service-intake'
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
    <p id="manual-coverage-scope">{e(b['scope'])}</p>
  </header>
  <main>
    <p><a href="#coverage-review-example">{heading}</a></p>
    {''.join(sections)}
    <section class="card" id="coverage-review-example" tabindex="-1" aria-labelledby="coverage-review-title"><h2 id="coverage-review-title">{heading}</h2><p>{story}</p><p>{decision}</p><p><a href="{shift}" hreflang="{lang}">{shift_label}</a> · <a href="{intake}" hreflang="{lang}">{intake_label}</a></p></section>
    <div class="disc"><h2>{disc_heading}</h2><p>{disc_text}</p><a class="cta green" href="{discovery}" hreflang="{lang}">{disc_cta}</a> <a class="cta alt" href="{network}" hreflang="{lang}">{network_cta}</a></div>
  </main>
  <footer>© 2026 Zion Tech Group · <a href="https://ziontechgroup.com/{code}/" hreflang="{lang}">ziontechgroup.com</a></footer>
</body>
</html>'''


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    for code in BODY:
        (root / f'app-network-ai-recruiting-pipeline-2026{suffix(code)}.html').write_text(assemble(code), encoding='utf-8')
