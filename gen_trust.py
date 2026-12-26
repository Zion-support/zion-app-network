import os

WORK = '/Users/miami2/.hermes/profiles/agent-finops-ops/cache/apphub'
os.makedirs(WORK, exist_ok=True)

BASE = 'https://ziontechgroup.com/zion-app-network/app'
CANON = f'{BASE}/app-network-vertical-trust-2026.html'
L = {
    'pt': f'{BASE}/app-network-vertical-trust-2026-pt.html',
    'es': f'{BASE}/app-network-vertical-trust-2026-es.html',
    'fr': f'{BASE}/app-network-vertical-trust-2026-fr.html',
    'de': f'{BASE}/app-network-vertical-trust-2026-de.html',
}
LANGS = [('en', CANON), ('pt-BR', L['pt']), ('es', L['es']), ('fr', L['fr']), ('de', L['de'])]

BODY = {
    'en': {
        'langbar': "<nav class=\"langbar\">🌐 <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026.html\">English</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-de.html\">Deutsch</a></nav>",
        'title': "Vertical Trust — Manual Governance Planning Guide — Zion Tech Group",
        'description': "A manual guide to discussing governance and evidence requirements for AI projects. App availability is not verified; this is not legal advice or a compliance assessment.",
        'h1': "🛡️ Vertical Trust — Manual Governance Planning Guide",
        'pitch': "Plan questions for qualified security, privacy and legal reviewers. This guide does not assess compliance, certify a system or access real client data. App availability is not verified.",
        'sections': ("📋 Requirements and approval planning", "📝 Evidence and next steps"),
        'status': "Concept only — app availability not verified",
        'cards': [
            ("Requirements discussion", "List applicable requirements as questions for qualified reviewers; do not assume rules apply or have been satisfied."),
            ("Audit evidence planning", "Define what evidence and retention questions reviewers need, using fictional examples without real records."),
            ("Human approval planning", "Identify proposed review roles, escalation paths and decisions requiring written approval before any action."),
            ("Data-location questions", "Ask where information would be stored, processed and transferred; do not assume residency or hosting options are available."),
            ("Evidence requests", "List the independent evidence or attestations to request; a checklist is not a certification or proof of compliance."),
            ("Discovery next step", "Use the free questionnaire to explore resources; discuss scope with qualified reviewers before any implementation."),
        ],
        'discovery_h2': "🧭 Free Discovery",
        'discovery_p': "Free Discovery offers up to four suggested resources and lets you request an email summary. Delivery, a compliance-readiness report, certification or compliance outcomes are not guaranteed. Do not submit regulated or confidential data.",
        'discovery_cta1': "Start Free Discovery",
        'discovery_cta2': "Browse the App Network",
        'notes_label': "Historical concept notes (EN)",
        'rollup_label': "Historical batch rollup (EN)",
    },
    'pt': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-de.html\">Deutsch</a></nav>",
        'title': "Vertical Trust — Guia de planejamento manual de governança — Zion Tech Group",
        'description': "Guia manual para discutir requisitos de governança e evidências em projetos de IA. Disponibilidade do app não verificada; não é assessoria jurídica nem avaliação de conformidade.",
        'h1': "🛡️ Vertical Trust — Guia de planejamento manual de governança",
        'pitch': "Planeje perguntas para profissionais qualificados de segurança, privacidade e direito. Este guia não avalia conformidade, certifica sistemas nem acessa dados reais de clientes. A disponibilidade do app não foi verificada.",
        'sections': ("📋 Planejamento de requisitos e aprovações", "📝 Evidências e próximos passos"),
        'status': "Apenas conceito — disponibilidade do app não verificada",
        'cards': [
            ("Discussão de requisitos", "Liste os requisitos aplicáveis como perguntas para profissionais qualificados; não presuma que se aplicam ou foram atendidos."),
            ("Planejamento de evidências de auditoria", "Defina quais evidências e questões de retenção precisam ser avaliadas, usando exemplos fictícios sem registros reais."),
            ("Planejamento de aprovação humana", "Identifique funções de revisão propostas, caminhos de escalonamento e decisões que exigem aprovação por escrito antes de qualquer ação."),
            ("Questões sobre localização de dados", "Pergunte onde as informações seriam armazenadas, processadas e transferidas; não presuma opções de residência ou hospedagem disponíveis."),
            ("Solicitação de evidências", "Liste evidências independentes ou atestados a solicitar; uma lista de verificação não é certificação nem prova de conformidade."),
            ("Próximo passo no Discovery", "Use o questionário gratuito para explorar recursos; discuta o escopo com profissionais qualificados antes de qualquer implementação."),
        ],
        'discovery_h2': "🧭 Discovery gratuito",
        'discovery_p': "O Discovery gratuito oferece até quatro recursos sugeridos e permite solicitar um resumo por e-mail. A entrega, um relatório de preparação para conformidade, certificações ou resultados de conformidade não são garantidos. Não envie dados regulados ou confidenciais.",
        'discovery_cta1': "Iniciar Descoberta Gratuita",
        'discovery_cta2': "Navegar pela Rede de Aplicativos",
        'notes_label': "Notas históricas do conceito (EN)",
        'rollup_label': "Resumo histórico do lote (EN)",
    },
    'es': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-de.html\">Deutsch</a></nav>",
        'title': "Vertical Trust — Guía de planificación manual de gobernanza — Zion Tech Group",
        'description': "Guía manual para discutir requisitos de gobernanza y evidencias en proyectos de IA. Disponibilidad de la aplicación sin verificar; no es asesoramiento jurídico ni evaluación de cumplimiento.",
        'h1': "🛡️ Vertical Trust — Guía de planificación manual de gobernanza",
        'pitch': "Planifique preguntas para profesionales cualificados de seguridad, privacidad y derecho. Esta guía no evalúa el cumplimiento, certifica sistemas ni accede a datos reales de clientes. La disponibilidad de la aplicación no está verificada.",
        'sections': ("📋 Planificación de requisitos y aprobaciones", "📝 Evidencias y próximos pasos"),
        'status': "Solo concepto — disponibilidad de la aplicación sin verificar",
        'cards': [
            ("Discusión de requisitos", "Enumere los requisitos como preguntas para profesionales cualificados; no dé por hecho que se apliquen o se hayan satisfecho."),
            ("Planificación de evidencias de auditoría", "Defina qué evidencias y cuestiones de conservación requieren revisión, utilizando ejemplos ficticios sin registros reales."),
            ("Planificación de aprobación humana", "Identifique las funciones de revisión propuestas, vías de escalado y decisiones que requieren aprobación por escrito antes de actuar."),
            ("Preguntas sobre localización de datos", "Pregunte dónde se almacenarían, procesarían y transferirían los datos; no presuponga que haya opciones de residencia o alojamiento disponibles."),
            ("Solicitud de evidencias", "Enumere las evidencias independientes o atestaciones que solicitar; una lista de verificación no constituye certificación ni prueba de cumplimiento."),
            ("Siguiente paso en Discovery", "Use el cuestionario gratuito para explorar recursos; trate el alcance con profesionales cualificados antes de cualquier implementación."),
        ],
        'discovery_h2': "🧭 Discovery gratuito",
        'discovery_p': "El Discovery gratuito ofrece hasta cuatro recursos sugeridos y permite solicitar un resumen por correo. No se garantizan la entrega, un informe de preparación para el cumplimiento, una certificación ni los resultados de cumplimiento. No envíe datos regulados o confidenciales.",
        'discovery_cta1': "Comenzar Descubrimiento Gratuito",
        'discovery_cta2': "Explorar la Red de Aplicaciones",
        'notes_label': "Notas históricas del concepto (EN)",
        'rollup_label': "Resumen histórico del lote (EN)",
    },
    'fr': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-de.html\">Deutsch</a></nav>",
        'title': "Vertical Trust — Guide de planification manuelle de la gouvernance — Zion Tech Group",
        'description': "Guide manuel pour examiner les exigences de gouvernance et les preuves relatives aux projets d’IA. Disponibilité de l’application non vérifiée ; ni conseil juridique ni évaluation de conformité.",
        'h1': "🛡️ Vertical Trust — Guide de planification manuelle de la gouvernance",
        'pitch': "Préparez des questions à adresser aux professionnels qualifiés en sécurité, protection des données et droit. Ce guide n’évalue pas la conformité, ne certifie aucun système et n’accède pas aux données réelles des clients. La disponibilité de l’application n’est pas vérifiée.",
        'sections': ("📋 Planification des exigences et des validations", "📝 Preuves et prochaines étapes"),
        'status': "Concept uniquement — disponibilité de l’application non vérifiée",
        'cards': [
            ("Examen des exigences", "Recensez les exigences sous forme de questions à soumettre aux professionnels qualifiés ; ne présumez ni de leur applicabilité ni de leur respect."),
            ("Planification des preuves d’audit", "Définissez les besoins en preuves et les questions de conservation à examiner, à partir d’exemples fictifs sans données réelles."),
            ("Planification de la validation humaine", "Identifiez les rôles de relecture proposés, les voies d’escalade et les décisions exigeant un accord écrit avant toute action."),
            ("Questions sur la localisation des données", "Demandez où les informations seraient stockées, traitées et transférées ; ne présumez pas de la disponibilité des options de résidence ou d’hébergement."),
            ("Demandes de preuves", "Recensez les preuves indépendantes ou attestations à demander ; une liste de contrôle ne constitue ni certification ni preuve de conformité."),
            ("Suite avec Discovery", "Utilisez le questionnaire gratuit pour explorer les ressources ; discutez du périmètre avec les professionnels qualifiés avant toute mise en œuvre."),
        ],
        'discovery_h2': "🧭 Discovery gratuit",
        'discovery_p': "Le Discovery gratuit propose jusqu’à quatre ressources et permet de demander un récapitulatif par courriel. Ni sa réception, ni un rapport de préparation à la conformité, ni une certification ou un résultat de conformité ne sont garantis. Ne transmettez pas de données réglementées ou confidentielles.",
        'discovery_cta1': "Commencer la Découverte Gratuite",
        'discovery_cta2': "Parcourir le Réseau d'Applications",
        'notes_label': "Notes historiques du concept (EN)",
        'rollup_label': "Récapitulatif historique du lot (EN)",
    },
    'de': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-de.html\">Deutsch</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-vertical-trust-2026-fr.html\">Français</a></nav>",
        'title': "Vertical Trust — Leitfaden zur manuellen Governance-Planung — Zion Tech Group",
        'description': "Manueller Leitfaden zur Erörterung von Governance- und Nachweisanforderungen bei KI-Projekten. App-Verfügbarkeit nicht bestätigt; keine Rechtsberatung oder Konformitätsprüfung.",
        'h1': "🛡️ Vertical Trust — Leitfaden zur manuellen Governance-Planung",
        'pitch': "Planen Sie Fragen an qualifizierte Fachleute für Sicherheit, Datenschutz und Recht. Dieser Leitfaden prüft keine Konformität, zertifiziert keine Systeme und greift nicht auf reale Kundendaten zu. Die App-Verfügbarkeit ist nicht bestätigt.",
        'sections': ("📋 Planung von Anforderungen und Freigaben", "📝 Nachweise und nächste Schritte"),
        'status': "Nur Konzept – App-Verfügbarkeit nicht bestätigt",
        'cards': [
            ("Erörterung der Anforderungen", "Formulieren Sie Anforderungen als Fragen an qualifizierte Fachleute; setzen Sie deren Anwendbarkeit oder Erfüllung nicht voraus."),
            ("Planung von Auditnachweisen", "Definieren Sie zu prüfende Nachweise und Aufbewahrungsfragen anhand fiktiver Beispiele ohne reale Datensätze."),
            ("Planung menschlicher Freigaben", "Benennen Sie vorgeschlagene Prüfrollen, Eskalationswege und Entscheidungen, die vor jeder Handlung eine schriftliche Freigabe erfordern."),
            ("Fragen zum Datenstandort", "Fragen Sie, wo Informationen gespeichert, verarbeitet und übertragen würden; setzen Sie verfügbare Standort- oder Hostingoptionen nicht voraus."),
            ("Anforderung von Nachweisen", "Listen Sie unabhängige Nachweise oder Bescheinigungen auf, die anzufordern sind; eine Checkliste ist weder Zertifizierung noch Konformitätsnachweis."),
            ("Nächster Schritt mit Discovery", "Nutzen Sie den kostenlosen Fragebogen zur Orientierung anhand von Ressourcen; besprechen Sie den Umfang vor jeder Umsetzung mit qualifizierten Fachleuten."),
        ],
        'discovery_h2': "🧭 Kostenloses Discovery",
        'discovery_p': "Das kostenlose Discovery bietet bis zu vier vorgeschlagene Ressourcen und ermöglicht die Anforderung einer Zusammenfassung per E-Mail. Die Zustellung, ein Bericht zur Konformitätsbereitschaft, eine Zertifizierung oder Konformitätsergebnisse sind nicht garantiert. Übermitteln Sie keine regulierten oder vertraulichen Daten.",
        'discovery_cta1': "Kostenloses Discovery starten",
        'discovery_cta2': "App-Netzwerk durchsuchen",
        'notes_label': "Historische Konzeptnotizen (EN)",
        'rollup_label': "Historische Chargenübersicht (EN)",
    },
}

def alternate_links():
    out = []
    for l2, u in LANGS:
        out.append(f'<link rel="alternate" hreflang="{l2}" href="{u}" />')
    return ''.join(out)

CSS = "body{font-family:system-ui,sans-serif;margin:0;color:#0f172a;background:#f8fafc}header,footer{background:#0b1220;color:#fff;padding:1rem}main{max-width:1100px;margin:0 auto;padding:1.5rem}.langbar{margin-bottom:1rem}.langbar a.active{color:#2563eb;font-weight:600}.cards{display:grid;gap:1rem}.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1rem;box-shadow:0 1px 3px rgba(15,23,42,.06)}.card h3{margin:.4rem 0 .3rem;color:#0f172a}.card p{color:#475569;font-size:.92rem}.app-availability{color:#475569;font-weight:600;font-size:.85rem}.disc{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem;margin-top:1.25rem}.disc h2{margin-top:0}.disc .cta{display:inline-block;margin-top:.75rem;padding:.7rem 1.1rem;border-radius:8px;text-decoration:none;font-weight:650}.disc .cta.green{background:#059669;color:#fff}.disc .cta.alt{background:#0f1720;color:#fff}footer{background:#0b1220;color:#94a3b8;padding:1rem}footer a{color:#64748b}\n"

def assemble(lang):
    url_map = {'en': CANON, 'pt': L['pt'], 'es': L['es'], 'fr': L['fr'], 'de': L['de']}
    body = BODY[lang]
    urls = dict(LANGS); urls['en'] = CANON
    al = alternate_links()
    cards_groups = [g for g in (body['cards'][:3], body['cards'][3:6], body['cards'][6:9]) if g]
    labels = body['sections']
    section_html = ''
    for grp, label in zip(cards_groups, labels):
        gh = ''.join(f'<div class="card"><h3>{h}</h3><p>{d}</p><span class="app-availability">{body["status"]}</span></div>' for h, d in grp)
        section_html += f'<section><h2>{label}</h2><div class="cards">{gh}</div></section>'
    locale = 'pt-BR' if lang == 'pt' else lang
    discovery = 'https://ziontechgroup.com' + ('/discovery/' if lang == 'pt' else f'/{lang}/discovery/')
    hub = 'https://ziontechgroup.com/zion-app-network/' + ('' if lang == 'en' else f'home-{lang}.html')
    disc = f'<div class="disc"><h2>{body["discovery_h2"]}</h2><p>{body["discovery_p"]}</p><a class="cta green" href="{discovery}" hreflang="{locale}">{body["discovery_cta1"]}</a><a class="cta alt" href="{hub}" hreflang="{locale}">{body["discovery_cta2"]}</a></div>'
    closing = f'<p style="margin-top:24px"><a href="https://ziontechgroup.com">← ziontechgroup.com</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/SPOTLIGHT-vertical-trust-2026.md">{body["notes_label"]}</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH122-TRUST.md">{body["rollup_label"]}</a></p>'
    footer = '<footer>© 2026 Zion Tech Group — <a href="https://ziontechgroup.com">ziontechgroup.com</a> · Part of the Zion AI App Network</footer>'
    t = f'''<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{body['title']}</title>
  <meta name="description" content="[{body['description']}] — Zion Tech Group · Part of the Zion AI App Network" />
  <link rel="canonical" href="{url_map[lang]}" />
  <meta property="og:title" content="[{body['title']}]" />
  <meta property="og:description" content="[{body['description']}]" />
  <meta property="og:url" content="{url_map[lang]}" />
  {al}
  <style>__CSS__</style>
</head>
<body>
  {body['langbar']}
  <header>
    <h1>{body['h1']}</h1>
    <p>{body['pitch']}</p>
  </header>
  <main>
    {section_html}
    {disc}
    {closing}
  </main>
  {footer}
</body>
</html>'''
    return t.replace('__CSS__', CSS)

for lang, ext in [('en',''), ('pt','pt'), ('es','es'), ('fr','fr'), ('de','de')]:
    content = assemble(lang)
    path = os.path.join(WORK, f'app-network-vertical-trust-2026{"-"+ext if ext else ""}.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("wrote", path, "len", len(content))
