from html import escape
from pathlib import Path

BASE = 'https://ziontechgroup.com/zion-app-network'
CANON = f'{BASE}/app-network-sales-leadgen-2026.html'
L = {
    'pt': f'{BASE}/app-network-sales-leadgen-2026-pt.html',
    'es': f'{BASE}/app-network-sales-leadgen-2026-es.html',
    'fr': f'{BASE}/app-network-sales-leadgen-2026-fr.html',
    'de': f'{BASE}/app-network-sales-leadgen-2026-de.html',
}
LANGS = [('en', CANON), ('pt-BR', L['pt']), ('es', L['es']), ('fr', L['fr']), ('de', L['de'])]

BODY = {
    'en': {
        'title': "Triage field-service leads by hand | Zion Tech Group",
        'description': "Practice triaging fictional field-service requests. Spot duplicate emails, record missing details, and use Lead Score Copilot’s manual review guide.",
        'h1': "Triage field-service leads by hand",
        'pitch': "Use a fictional email thread to practice what to review first. This guide does not read your inbox, send messages, or write to a CRM.",
        'cards': [
            ("📧 Review the thread", "Check whether two messages describe the same request before counting them as separate leads."),
            ("📍 Confirm the site", "Record the address and service window if known. Leave missing details pending."),
            ("🧾 Write a review note", "Record the original thread, what is confirmed, and who should check what is missing."),
            ("💬 Plan a follow-up", "Write a specific question for the original thread. This page does not send it."),
            ("📊 Review fit and interest by hand", "Use the manual guide to review fit and interest separately. It has no scoring form."),
            ("🔁 Keep approvals separate", "A priority score is not a booking. Confirm the scope and obtain written approval, the applicable purchase order, and separate operational authorization before arranging a visit."),
        ],
        'discovery_h2': '🧭 Free Discovery — always online, always free',
        'discovery_p': "Use the separate, free Discovery questionnaire to describe what you need.",
        'discovery_cta1': 'Start Free Discovery',
        'discovery_cta2': 'Browse the App Network',
    },
    'pt': {
        'title': "Triagem manual de leads de serviços de campo | Zion Tech Group",
        'description': "Pratique a triagem de chamados fictícios: identifique e-mails duplicados, registre dados pendentes e consulte o guia de avaliação manual do Lead Score Copilot.",
        'h1': "Triagem manual de leads de serviços de campo",
        'pitch': "Use uma conversa fictícia por e-mail para praticar o que revisar primeiro. Este guia não acessa sua caixa de entrada, não envia mensagens e não grava dados no CRM.",
        'cards': [
            ("📧 Revise a conversa", "Confira se duas mensagens descrevem o mesmo chamado antes de contar duas oportunidades."),
            ("📍 Confirme o local", "Registre o endereço e a janela de atendimento, se conhecidos. Deixe as informações que faltam como pendentes."),
            ("🧾 Faça uma nota de triagem", "Anote a conversa original, o que foi confirmado e quem deve verificar o que falta."),
            ("💬 Prepare uma pergunta de retorno", "Escreva uma pergunta objetiva para o fio original. Esta página não a envia."),
            ("📊 Avalie adequação e interesse manualmente", "Consulte o guia manual para avaliar adequação e interesse separadamente. Ele não tem formulário de pontuação."),
            ("🔁 Separe triagem e aprovação", "Uma pontuação não agenda visita. Confirme o escopo e obtenha aprovação por escrito o pedido de compra aplicável e a liberação operacional separada antes de organizar o atendimento."),
        ],
        'discovery_h2': '🧭 Descoberta Gratuita — sempre online, sempre gratuita',
        'discovery_p': "Use o questionário gratuito e separado do Discovery para descrever sua necessidade.",
        'discovery_cta1': 'Iniciar Descoberta Gratuita',
        'discovery_cta2': 'Navegar pela Rede de Aplicativos',
    },
    'es': {
        'title': "Clasificación manual de oportunidades de servicio en campo | Zion Tech Group",
        'description': "Practique con solicitudes de servicio ficticias: detecte correos duplicados, registre datos pendientes y consulte la guía de evaluación manual de Lead Score Copilot.",
        'h1': "Clasificación manual de oportunidades de servicio en campo",
        'pitch': "Use un hilo de correo ficticio para practicar qué revisar primero. Esta guía no lee su bandeja de entrada, no envía mensajes ni registra datos en el CRM.",
        'cards': [
            ("📧 Revise el hilo", "Compruebe si dos mensajes describen la misma solicitud antes de contar dos oportunidades."),
            ("📍 Confirme el lugar", "Anote la dirección y el horario de atención si se conocen. Deje los datos que faltan como pendientes."),
            ("🧾 Prepare una nota de revisión", "Anote el hilo original, lo que se ha confirmado y quién debe verificar los datos pendientes."),
            ("💬 Prepare una pregunta de seguimiento", "Escriba una pregunta concreta para el hilo original. Esta página no la envía."),
            ("📊 Evalúe la adecuación y el interés de forma manual", "Use la guía para revisar la adecuación y el interés por separado. No tiene un formulario de puntuación."),
            ("🔁 Separe la revisión de la aprobación", "Una puntuación no programa una visita. Confirme el alcance y obtenga la aprobación por escrito, la orden de compra aplicable y una autorización operativa independiente antes de organizarla."),
        ],
        'discovery_h2': '🧭 Descubrimiento Gratuito — siempre en línea, siempre gratuito',
        'discovery_p': "Use el cuestionario gratuito e independiente de Discovery para describir lo que necesita.",
        'discovery_cta1': 'Comenzar Descubrimiento Gratuito',
        'discovery_cta2': 'Explorar la Red de Aplicaciones',
    },
    'fr': {
        'title': "Tri manuel des demandes d’intervention sur site | Zion Tech Group",
        'description': "Entraînez-vous sur des demandes fictives : repérez les courriels en double, notez les informations manquantes et consultez le guide d’évaluation manuelle de Lead Score Copilot.",
        'h1': "Tri manuel des demandes d’intervention sur site",
        'pitch': "Utilisez un fil de courriels fictif pour décider quoi examiner en premier. Ce guide n’accède pas à votre messagerie, n’envoie aucun message et n’écrit rien dans un CRM.",
        'cards': [
            ("📧 Examinez le fil", "Vérifiez si deux messages décrivent la même demande avant de compter deux opportunités."),
            ("📍 Confirmez le lieu", "Notez l’adresse et le créneau d’intervention s’ils sont connus. Indiquez les informations qui restent à confirmer."),
            ("🧾 Rédigez une note de tri", "Indiquez le fil d’origine, les faits confirmés et la personne chargée de vérifier les informations manquantes."),
            ("💬 Préparez une question de suivi", "Rédigez une question précise pour le fil d’origine. Cette page ne l’envoie pas."),
            ("📊 Évaluez manuellement la pertinence et l’intérêt", "Consultez le guide pour examiner séparément la pertinence et l’intérêt. Il ne comporte pas de formulaire de notation."),
            ("🔁 Distinguez le tri de l’autorisation", "Un score ne réserve pas de visite. Confirmez le périmètre et obtenez l’accord écrit , le bon de commande applicable et une autorisation opérationnelle distincte avant d’organiser l’intervention."),
        ],
        'discovery_h2': '🧭 Découverte Gratuite — toujours en ligne, toujours gratuite',
        'discovery_p': "Le questionnaire Discovery, distinct et gratuit, vous permet de décrire votre besoin.",
        'discovery_cta1': 'Commencer la Découverte Gratuite',
        'discovery_cta2': 'Parcourir le Réseau d\'Applications',
    },
    'de': {
        'title': "Vor-Ort-Serviceanfragen manuell priorisieren | Zion Tech Group",
        'description': "Üben Sie mit fiktiven Serviceanfragen: doppelte E-Mails erkennen, offene Angaben erfassen und den Leitfaden zur manuellen Prüfung in Lead Score Copilot nutzen.",
        'h1': "Vor-Ort-Serviceanfragen manuell priorisieren",
        'pitch': "Nutzen Sie einen fiktiven E-Mail-Verlauf, um die Reihenfolge der Prüfung zu üben. Dieser Leitfaden liest keine E-Mails, versendet keine Nachrichten und schreibt nichts ins CRM.",
        'cards': [
            ("📧 E-Mail-Verlauf prüfen", "Prüfen Sie, ob zwei Nachrichten dieselbe Anfrage betreffen, bevor Sie zwei Verkaufschancen erfassen."),
            ("📍 Einsatzort bestätigen", "Erfassen Sie Adresse und Einsatzfenster, sofern sie bekannt sind. Kennzeichnen Sie fehlende Angaben als offen."),
            ("🧾 Prüfnote erstellen", "Halten Sie den ursprünglichen Verlauf, die bestätigten Angaben und die Zuständigkeit für offene Punkte fest."),
            ("💬 Rückfrage vorbereiten", "Formulieren Sie eine konkrete Frage für den ursprünglichen Verlauf. Die Seite sendet sie nicht."),
            ("📊 Eignung und Interesse manuell prüfen", "Nutzen Sie den Leitfaden, um Eignung und Interesse getrennt zu prüfen. Er enthält kein Bewertungsformular."),
            ("🔁 Prüfung und Freigabe trennen", "Eine Bewertung bucht keinen Einsatz. Klären Sie den Umfang und holen Sie die schriftliche Zustimmung sowie die erforderliche Bestellung und eine separate operative Freigabe ein, bevor Sie den Einsatz organisieren."),
        ],
        'discovery_h2': '🧭 Kostenloser Entdeckung — immer online, immer kostenlos',
        'discovery_p': "Beschreiben Sie Ihren Bedarf im separaten, kostenlosen Discovery-Fragebogen.",
        'discovery_cta1': 'Kostenlosen Entdeckung starten',
        'discovery_cta2': 'App-Netzwerk durchsuchen',
    },
}

TRIAGE = {
    "en": (
        "en",
        "Language",
        "Email-thread lead review",
        "Priorities, follow-up and approvals",
        "Review the fictional triage example",
        "Fictional example: one urgent request, not two leads",
        "The same urgent request for an on-site technician appears in two emails in the same thread. The site address is missing. An older inquiry has no new request.",
        "Record one opportunity, not two. Prioritize it for review, keep the address pending, and ask for it in the original thread. Keep the old inquiry separate; do not treat it as active demand. No visit is booked.",
        "Open the Lead Score Copilot manual review guide",
    ),
    "pt": (
        "pt-BR",
        "Idioma",
        "Análise de leads em conversas por e-mail",
        "Prioridade, retorno e aprovações",
        "Ver o exemplo fictício de triagem",
        "Exemplo fictício: um chamado urgente, não dois leads",
        "O mesmo pedido urgente de um técnico presencial aparece em dois e-mails da mesma conversa. Falta o endereço do local. Uma consulta antiga não tem novo pedido.",
        "Registre uma única oportunidade e priorize sua análise. Marque o endereço como pendente e peça a informação no fio original. Mantenha a consulta antiga separada, sem tratá-la como demanda ativa. Nenhuma visita foi agendada.",
        "Abrir o guia de avaliação manual do Lead Score Copilot",
    ),
    "es": (
        "es",
        "Idioma",
        "Revisión de oportunidades en hilos de correo",
        "Prioridad, seguimiento y aprobaciones",
        "Ver el ejemplo ficticio de clasificación",
        "Ejemplo ficticio: una solicitud urgente, no dos oportunidades",
        "La misma solicitud urgente de un técnico presencial aparece en dos correos del mismo hilo. Falta la dirección del lugar de intervención. Una consulta anterior no incluye una solicitud nueva.",
        "Registre una sola oportunidad y dele prioridad en la revisión. Deje la dirección pendiente y solicítela en el hilo original. Mantenga la consulta anterior separada, sin tratarla como demanda activa. No se ha programado ninguna visita.",
        "Abrir la guía de evaluación manual de Lead Score Copilot",
    ),
    "fr": (
        "fr",
        "Langue",
        "Examen des pistes dans les fils de courriels",
        "Priorité, suivi et autorisations",
        "Voir l’exemple fictif de tri",
        "Exemple fictif : une demande urgente, pas deux pistes",
        "La même demande urgente de technicien sur site figure dans deux courriels du même fil. L’adresse du site manque. Une ancienne prise de contact ne comporte pas de nouvelle demande.",
        "Enregistrez une seule opportunité et examinez-la en priorité. Indiquez que l’adresse reste à confirmer et demandez-la dans le fil d’origine. Gardez l’ancienne prise de contact à part, sans la considérer comme une demande active. Aucune visite n’est programmée.",
        "Ouvrir le guide d’évaluation manuelle de Lead Score Copilot",
    ),
    "de": (
        "de",
        "Sprache",
        "Verkaufschancen in E-Mail-Verläufen prüfen",
        "Prioritäten, Rückfragen und Freigaben",
        "Fiktives Beispiel zur Ersteinstufung ansehen",
        "Fiktives Beispiel: eine dringende Anfrage, nicht zwei Verkaufschancen",
        "Dieselbe dringende Anfrage für einen Vor-Ort-Techniker steht in zwei E-Mails desselben Verlaufs. Die Einsatzadresse fehlt. Aus einer älteren Anfrage ist kein neuer Bedarf hervorgegangen.",
        "Erfassen Sie eine einzige Verkaufschance und prüfen Sie sie zuerst. Kennzeichnen Sie die Adresse als offen und fragen Sie im ursprünglichen E-Mail-Verlauf nach. Behandeln Sie die ältere Anfrage separat und werten Sie sie nicht als aktuellen Bedarf. Es wurde kein Besuch gebucht.",
        "Leitfaden zur manuellen Prüfung in Lead Score Copilot öffnen",
    ),
}


FIELD_REQUEST = {
    "en": ("In the fictional case below, consolidate messages about the same request into one opportunity. Once the client supplies the site and a proposed window, keep one service request: record the task, location, local time and time zone, and leave missing details pending. This information is not written acceptance of the scope or dispatch authorization; purchase or dispatch requires written client acceptance, the matching purchase order and Zion’s separate operational release.",
           "Prepare the service request for review"),
    "pt": ("No exemplo fictício abaixo, reúna as mensagens referentes à mesma solicitação em uma única oportunidade. Quando o cliente informar o local e uma janela proposta, mantenha uma única solicitação de serviço: registre a tarefa, o local, o horário local e o fuso, deixando pendentes os dados que faltam. Essas informações não representam aceite escrito do escopo nem autorização para mobilizar; compra ou mobilização exige o aceite escrito do cliente, a ordem de compra correspondente e a liberação operacional separada da Zion.",
           "Prepare a solicitação de serviço para revisão"),
    "es": ("En el ejemplo ficticio siguiente, agrupe los mensajes sobre la misma solicitud en una sola oportunidad. Cuando el cliente facilite el lugar y una franja propuesta, mantenga una sola solicitud de servicio: registre la tarea, el lugar, la hora local y la zona horaria, dejando pendientes los datos que falten. Esta información no equivale a la aceptación escrita del alcance ni a la autorización de desplazamiento; la compra o movilización exige la aceptación escrita del cliente, la orden de compra correspondiente y la autorización operativa independiente de Zion.",
           "Prepare la solicitud de servicio para su revisión"),
    "fr": ("Dans l’exemple fictif ci-dessous, regroupez les messages portant sur la même demande en une seule opportunité. Lorsque le client fournit le site et un créneau proposé, conservez une seule demande de service : consignez la tâche, le lieu, l’heure locale et le fuseau horaire, en laissant les données manquantes en attente. Ces informations ne valent ni accord écrit sur le périmètre ni autorisation de déplacement ; tout achat ou déplacement exige l’accord écrit du client, le bon de commande correspondant et l’autorisation opérationnelle distincte de Zion.",
           "Préparer la demande de service pour la revue"),
    "de": ("Fassen Sie im fiktiven Beispiel unten Nachrichten zur selben Anfrage zu einer einzigen Verkaufschance zusammen. Nennt der Kunde den Standort und ein vorgeschlagenes Zeitfenster, führen Sie nur eine Serviceanfrage: Erfassen Sie Aufgabe, Ort, Ortszeit und Zeitzone und lassen Sie fehlende Angaben offen. Diese Informationen sind keine schriftliche Freigabe des Leistungsumfangs und keine Einsatzfreigabe; Kauf oder Entsendung erfordern die schriftliche Kundenzusage, die passende Bestellung und die gesonderte operative Freigabe von Zion.",
           "Die Serviceanfrage zur Prüfung vorbereiten"),
}


def switch_link(tag, url, name, current):
    active = ' class="active" aria-current="page"' if current == tag else ''
    return f'<a{active} href="{url}" lang="{tag}" hreflang="{tag}">{name}</a>'


def alternate_links():
    out = []
    for l2, u in LANGS:
        out.append(f'<link rel="alternate" hreflang="{l2}" href="{u}" />')
    return ''.join(out)

CSS = "body{font-family:system-ui,sans-serif;margin:0;color:#0f172a;background:#f8fafc}header,footer{background:#0b1220;color:#fff;padding:1rem}main{max-width:1100px;margin:0 auto;padding:1.5rem}.langbar{margin-bottom:1rem}.langbar a.active{color:#2563eb;font-weight:600}.cards{display:grid;gap:1rem}.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1rem;box-shadow:0 1px 3px rgba(15,23,42,.06)}.card h3{margin:.4rem 0 .3rem;color:#0f172a}.card p{color:#475569;font-size:.92rem}.card a{color:#2563eb;font-weight:600;text-decoration:none}.disc{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem;margin-top:1.25rem}.disc h2{margin-top:0}.disc .cta{display:inline-block;margin-top:.75rem;padding:.7rem 1.1rem;border-radius:8px;text-decoration:none;font-weight:650}.disc .cta.green{background:#059669;color:#fff}.disc .cta.alt{background:#0f1720;color:#fff}footer{background:#0b1220;color:#94a3b8;padding:1rem}footer a{color:#64748b}\n"

def assemble(lang):
    url_map = {'en': CANON, 'pt': L['pt'], 'es': L['es'], 'fr': L['fr'], 'de': L['de']}
    body = BODY[lang]
    description = escape(body['description'], quote=True)
    page_title = escape(body['title'], quote=True)
    locale, nav_label, first, second, jump, title, story, decision, cta = TRIAGE[lang]
    names = ('English', 'Português', 'Español', 'Français', 'Deutsch')
    language_links = ' · '.join(switch_link(tag, url, name, locale) for (tag, url), name in zip(LANGS, names))
    langbar = f'<nav class="langbar" aria-label="{nav_label}">🌐 {language_links}</nav>'
    score_url = 'https://ziontechgroup.com/lead-score-copilot/' + ('' if lang == 'en' else lang + '/')
    example = f'<section class="card" id="lead-triage-example" tabindex="-1" aria-labelledby="lead-triage-title"><h2 id="lead-triage-title">{title}</h2><p>{story}</p><p>{decision}</p><p><a href="{score_url}" hreflang="{locale}">{cta}</a></p></section>'
    field_description, field_label = FIELD_REQUEST[lang]
    field_suffix = '' if lang == 'en' else '-pt-br' if lang == 'pt' else '-' + lang
    field_href = '/zion-app-network/datacenter-service-request-guide-2026' + field_suffix + '.html#define-request'
    field_request = f'<p id="lead-field-request" tabindex="-1">{escape(field_description)} <a href="{field_href}" hreflang="{locale}" data-lead-field-request>{escape(field_label)}</a>.</p>'
    al = alternate_links()
    cards_groups = [g for g in (body['cards'][:3], body['cards'][3:6], body['cards'][6:9]) if g]
    labels = [f'📧 {first}', f'📦 {second}']
    section_html = ''
    for grp, label in zip(cards_groups, labels):
        gh = ''.join(f'<div class="card"><h3>{h}</h3><p>{d}</p></div>' for h, d in grp)
        section_html += f'<section><h2>{label}</h2><div class="cards">{gh}</div></section>'
    home = 'https://ziontechgroup.com' if lang == 'en' else f'https://ziontechgroup.com/{lang}/'
    network = BASE + ('/' if lang == 'en' else f'/home-{lang}.html')
    disc = f'<div class="disc"><h2>{body["discovery_h2"]}</h2><p>{body["discovery_p"]}</p><a class="cta green" href="https://ziontechgroup.com/{lang}/discovery/">{body["discovery_cta1"]}</a><a class="cta alt" href="{network}" hreflang="{locale}">{body["discovery_cta2"]}</a></div>'
    closing = f'<p style="margin-top:24px"><a href="{home}" hreflang="{locale}">← ziontechgroup.com</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/SPOTLIGHT-sales-leadgen-2026.md">Spotlight doc</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH123-LEADGEN.md">Batch rollup</a></p>'
    footer = f'<footer>© 2026 Zion Tech Group — <a href="{home}" hreflang="{locale}">ziontechgroup.com</a> · Part of the Zion AI App Network</footer>'
    t = f'''<!DOCTYPE html>
<html lang="{locale}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{page_title}</title>
  <meta name="description" content="{description}" />
  <link rel="canonical" href="{url_map[lang]}" />
  <meta property="og:title" content="{page_title}" />
  <meta property="og:description" content="{description}" />
  <meta property="og:url" content="{url_map[lang]}" />
  {al}
  <style>__CSS__</style>
</head>
<body>
  {langbar}
  <header>
    <h1>{body['h1']}</h1>
    <p id="manual-triage-scope">{body['pitch']}</p>
  </header>
  <main>
    <p><a href="#lead-triage-example">{jump}</a></p>
    {section_html}
    {field_request}
    {example}
    {disc}
    {closing}
  </main>
  {footer}
</body>
</html>'''
    return t.replace('__CSS__', CSS)

if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    for lang in ('en', 'pt', 'es', 'fr', 'de'):
        suffix = '' if lang == 'en' else '-' + lang
        (root / f'app-network-sales-leadgen-2026{suffix}.html').write_text(assemble(lang), encoding='utf-8')
