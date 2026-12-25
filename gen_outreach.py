"""Render the five-language static sales outreach planning guide."""
from html import escape
from pathlib import Path

BASE = 'https://ziontechgroup.com/zion-app-network'
NAMES = ('English', 'Português', 'Español', 'Français', 'Deutsch')
BODY = {
    "en": {
        "lang": "en",
        "nav": "Language",
        "title": "Plan sales outreach with human review",
        "desc": "A manual guide for planning field-service outreach, checking contact channels, drafting messages and avoiding duplicate follow-ups.",
        "scope": "This static planning guide uses fictional examples. It does not research accounts automatically, enrich contacts, send messages, book meetings or write to a CRM.",
        "groups": [
            "Research and prepare",
            "Review and follow up"
        ],
        "cards": [
            [
                "Research the company",
                "Use verified public company information and record why the service may be relevant. A public signal does not establish an active request."
            ],
            [
                "Verify the contact channel",
                "Check the official business channel, existing contact history and the assigned owner before preparing outreach. Leave unverified details pending."
            ],
            [
                "Prepare a tailored draft",
                "Use a relevant service and one concrete question. Keep the draft in review; use only information appropriate to the recipient."
            ],
            [
                "Plan the next contact",
                "Review the last contact and any response or opt-out. In this example, wait at least seven days without a reply before another follow-up."
            ],
            [
                "Review replies",
                "Have the responsible person classify the reply, clarify missing requirements and decide whether to respond in the same thread."
            ],
            [
                "Record the review status",
                "Keep a private record of the source, owner, last contact and decision. This guide does not connect to or update a CRM."
            ]
        ],
        "example": [
            "Fictional example: avoid a duplicate follow-up",
            "One fictional company was contacted six days ago without a reply. A second has a public business channel, but the outreach owner is unconfirmed.",
            "Leave the first pending until the agreed interval has elapsed; verify the second channel and owner before preparing a draft. No message is sent. If a field visit is requested, obtain written scope and price acceptance, the matching PO and separate operational release before any reservation, purchase or dispatch.",
            "Review the fictional lead triage guide"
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
        "title": "Planeje a prospecção com revisão humana",
        "desc": "Guia manual para planejar a prospecção de serviços de campo, verificar canais de contato, preparar mensagens e evitar duplicidade de follow-ups.",
        "scope": "Este guia estático de planejamento utiliza exemplos fictícios. Não pesquisa empresas automaticamente, enriquece contatos, envia mensagens, agenda reuniões nem atualiza CRM.",
        "groups": [
            "Pesquisa e preparação",
            "Revisão e acompanhamento"
        ],
        "cards": [
            [
                "Pesquise a empresa",
                "Use informações públicas verificadas da empresa e registre por que o serviço pode ser relevante. Um sinal público não comprova uma demanda ativa."
            ],
            [
                "Verifique o canal de contato",
                "Confira o canal empresarial oficial, o histórico de contato e o responsável designado antes de preparar a abordagem. Deixe dados não verificados como pendentes."
            ],
            [
                "Prepare uma mensagem personalizada",
                "Use um serviço relevante e uma pergunta concreta. Mantenha a minuta em revisão e use apenas informações adequadas ao destinatário."
            ],
            [
                "Planeje o próximo contato",
                "Confira o último contato, eventual resposta ou pedido de não receber mensagens. Neste exemplo, aguarde pelo menos sete dias sem resposta antes de outro follow-up."
            ],
            [
                "Revise as respostas",
                "Peça à pessoa responsável que classifique a resposta, esclareça requisitos pendentes e decida se deve responder no mesmo fio."
            ],
            [
                "Registre o status da revisão",
                "Mantenha um registro privado da fonte, responsável, último contato e decisão. Este guia não se conecta nem atualiza CRM."
            ]
        ],
        "example": [
            "Exemplo fictício: evite um follow-up duplicado",
            "Uma empresa fictícia foi contatada há seis dias sem resposta. Outra tem um canal empresarial público, mas o responsável pela prospecção não está confirmado.",
            "Mantenha a primeira pendente até que o intervalo acordado tenha passado; confirme o canal e o responsável da segunda antes de preparar uma minuta. Nenhuma mensagem é enviada. Se for solicitada uma visita, obtenha aceite por escrito do escopo e preço, PO correspondente e liberação operacional separada antes de qualquer reserva, compra ou deslocamento.",
            "Abra o guia de triagem de leads fictícios"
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
        "title": "Planifica la prospección con revisión humana",
        "desc": "Guía manual para planificar la prospección de servicios en campo, verificar canales de contacto, preparar mensajes y evitar seguimientos duplicados.",
        "scope": "Esta guía estática de planificación utiliza ejemplos ficticios. No investiga empresas automáticamente, enriquece contactos, envía mensajes, agenda reuniones ni actualiza un CRM.",
        "groups": [
            "Investigación y preparación",
            "Revisión y seguimiento"
        ],
        "cards": [
            [
                "Investiga la empresa",
                "Utiliza información pública verificada de la empresa y registra por qué el servicio puede ser pertinente. Una señal pública no demuestra una demanda activa."
            ],
            [
                "Verifica el canal de contacto",
                "Comprueba el canal empresarial oficial, el historial de contacto y la persona responsable antes de preparar la comunicación. Deja pendientes los datos no verificados."
            ],
            [
                "Prepara un borrador personalizado",
                "Elige un servicio pertinente y una pregunta concreta. Mantén el borrador en revisión y utiliza solo información adecuada para el destinatario."
            ],
            [
                "Planifica el siguiente contacto",
                "Comprueba el último contacto, cualquier respuesta o petición de no recibir mensajes. En este ejemplo, espera al menos siete días sin respuesta antes de otro seguimiento."
            ],
            [
                "Revisa las respuestas",
                "Pide a la persona responsable que clasifique la respuesta, aclare los requisitos pendientes y decida si debe responder en el mismo hilo."
            ],
            [
                "Registra el estado de revisión",
                "Mantén un registro privado de la fuente, la persona responsable, el último contacto y la decisión. Esta guía no se conecta a un CRM ni lo actualiza."
            ]
        ],
        "example": [
            "Ejemplo ficticio: evita duplicar un seguimiento",
            "Se contactó a una empresa ficticia hace seis días y no ha respondido. Otra tiene un canal empresarial público, pero falta confirmar quién se encarga de la prospección.",
            "Deja la primera pendiente hasta que transcurra el intervalo acordado; confirma el canal y la persona responsable de la segunda antes de preparar un borrador. No se envía ningún mensaje. Si se solicita una visita, obtén la aceptación escrita del alcance y precio, el PO correspondiente y la autorización operativa independiente antes de cualquier reserva, compra o desplazamiento.",
            "Abre la guía de clasificación de oportunidades ficticias"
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
        "title": "Planifier la prospection avec une validation humaine",
        "desc": "Guide manuel pour préparer la prospection de services sur site, vérifier les canaux de contact, rédiger des messages et éviter les relances en double.",
        "scope": "Ce guide statique de planification utilise des exemples fictifs. Il ne recherche pas automatiquement des entreprises, n’enrichit pas les contacts, n’envoie pas de messages, ne fixe pas de rendez-vous et ne met pas à jour de CRM.",
        "groups": [
            "Recherche et préparation",
            "Validation et suivi"
        ],
        "cards": [
            [
                "Étudier l’entreprise",
                "Utilisez des informations publiques vérifiées sur l’entreprise et notez pourquoi le service peut être pertinent. Un signal public ne prouve pas une demande active."
            ],
            [
                "Vérifier le canal de contact",
                "Contrôlez le canal professionnel officiel, l’historique des contacts et la personne responsable avant de préparer le message. Laissez les informations non vérifiées en attente."
            ],
            [
                "Préparer un brouillon personnalisé",
                "Choisissez un service pertinent et une question précise. Maintenez le brouillon en cours de validation et utilisez uniquement des informations adaptées au destinataire."
            ],
            [
                "Planifier le prochain contact",
                "Vérifiez la date du dernier contact, toute réponse ou demande de ne plus recevoir de messages. Dans cet exemple, attendez au moins sept jours sans réponse avant une nouvelle relance."
            ],
            [
                "Examiner les réponses",
                "Demandez à la personne responsable de classer la réponse, de clarifier les exigences en suspens et de décider s’il faut répondre dans le même fil."
            ],
            [
                "Consigner l’état de la validation",
                "Conservez un registre privé de la source, de la personne responsable, du dernier contact et de la décision. Ce guide ne se connecte pas à un CRM et ne le met pas à jour."
            ]
        ],
        "example": [
            "Exemple fictif : éviter une relance en double",
            "Une entreprise fictive a été contactée il y a six jours sans réponse. Une autre possède un canal professionnel public, mais la personne responsable de la prospection n’est pas confirmée.",
            "Laissez la première en attente jusqu’à la fin de l’intervalle convenu ; confirmez le canal et la personne responsable de la seconde avant de préparer un brouillon. Aucun message n’est envoyé. Si une intervention est demandée, obtenez l’acceptation écrite du périmètre et du prix, le bon de commande (PO) correspondant et l’autorisation opérationnelle distincte avant toute réservation, tout achat ou déplacement.",
            "Ouvrir le guide de tri des demandes fictives"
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
        "title": "Vertriebsansprache mit menschlicher Prüfung planen",
        "desc": "Manueller Leitfaden zur Planung der Ansprache für Vor-Ort-Dienste, zur Prüfung von Kontaktkanälen, zur Vorbereitung von Nachrichten und zur Vermeidung doppelter Nachfassaktionen.",
        "scope": "Dieser statische Planungsleitfaden verwendet fiktive Beispiele. Er recherchiert Unternehmen nicht automatisch, reichert keine Kontakte an, versendet keine Nachrichten, vereinbart keine Termine und aktualisiert kein CRM.",
        "groups": [
            "Recherche und Vorbereitung",
            "Prüfung und Nachverfolgung"
        ],
        "cards": [
            [
                "Unternehmen recherchieren",
                "Verwenden Sie geprüfte öffentliche Unternehmensinformationen und dokumentieren Sie, warum der Dienst relevant sein könnte. Ein öffentliches Signal belegt keine aktive Anfrage."
            ],
            [
                "Kontaktkanal prüfen",
                "Prüfen Sie den offiziellen Geschäftskanal, den bisherigen Kontaktverlauf und die zuständige Person, bevor Sie eine Ansprache vorbereiten. Lassen Sie ungeprüfte Angaben offen."
            ],
            [
                "Personalisierte Nachricht vorbereiten",
                "Wählen Sie einen passenden Dienst und eine konkrete Frage. Lassen Sie den Entwurf prüfen und verwenden Sie nur Informationen, die für den Empfänger angemessen sind."
            ],
            [
                "Nächsten Kontakt planen",
                "Prüfen Sie den letzten Kontakt, eine etwaige Antwort oder einen Wunsch nach keinen weiteren Nachrichten. Warten Sie in diesem Beispiel mindestens sieben Tage ohne Antwort, bevor Sie erneut nachfassen."
            ],
            [
                "Antworten prüfen",
                "Die zuständige Person soll die Antwort einordnen, offene Anforderungen klären und entscheiden, ob sie im selben Nachrichtenverlauf antwortet."
            ],
            [
                "Prüfstatus dokumentieren",
                "Führen Sie einen privaten Nachweis über Quelle, zuständige Person, letzten Kontakt und Entscheidung. Dieser Leitfaden verbindet sich nicht mit einem CRM und aktualisiert es nicht."
            ]
        ],
        "example": [
            "Fiktives Beispiel: doppelte Nachfassaktionen vermeiden",
            "Ein fiktives Unternehmen wurde vor sechs Tagen kontaktiert und hat noch nicht geantwortet. Ein anderes hat einen öffentlichen Geschäftskanal, aber die für die Ansprache zuständige Person ist noch nicht bestätigt.",
            "Lassen Sie das erste Unternehmen bis zum Ablauf des vereinbarten Intervalls offen. Bestätigen Sie den Kanal und die zuständige Person des zweiten, bevor Sie einen Entwurf vorbereiten. Es wird keine Nachricht versendet. Wird ein Vor-Ort-Einsatz angefragt, holen Sie die schriftliche Freigabe von Leistungsumfang und Preis, die passende Bestellnummer (PO) und die separate operative Freigabe ein, bevor Sie reservieren, kaufen oder eine Fachkraft entsenden.",
            "Leitfaden zur Prüfung fiktiver Anfragen öffnen"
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
    return f'{BASE}/app-network-ai-sales-outreach-2026{suffix(code)}.html'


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
    heading, story, decision, link_label = map(e, b['example'])
    triage = f'{BASE}/app-network-sales-leadgen-2026{suffix(code)}.html#lead-triage-example'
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
    <p id="manual-outreach-scope">{e(b['scope'])}</p>
  </header>
  <main>
    <p><a href="#outreach-review-example">{heading}</a></p>
    {''.join(sections)}
    <section class="card" id="outreach-review-example" tabindex="-1" aria-labelledby="outreach-review-title"><h2 id="outreach-review-title">{heading}</h2><p>{story}</p><p>{decision}</p><p><a href="{triage}" hreflang="{lang}">{link_label}</a></p></section>
    <div class="disc"><h2>{disc_heading}</h2><p>{disc_text}</p><a class="cta green" href="{discovery}" hreflang="{lang}">{disc_cta}</a> <a class="cta alt" href="{network}" hreflang="{lang}">{network_cta}</a></div>
  </main>
  <footer>© 2026 Zion Tech Group · <a href="https://ziontechgroup.com/{code}/" hreflang="{lang}">ziontechgroup.com</a></footer>
</body>
</html>'''


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    for code in BODY:
        (root / f'app-network-ai-sales-outreach-2026{suffix(code)}.html').write_text(assemble(code), encoding='utf-8')
