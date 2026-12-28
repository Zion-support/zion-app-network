import os

WORK = '/Users/miami2/.hermes/profiles/agent-finops-ops/cache/apphub'
os.makedirs(WORK, exist_ok=True)

BASE = 'https://ziontechgroup.com/zion-app-network/app'
CANON = f'{BASE}/app-network-content-intelligence-geo-agent-2026.html'
L = {
    'pt': f'{BASE}/app-network-content-intelligence-geo-agent-2026-pt.html',
    'es': f'{BASE}/app-network-content-intelligence-geo-agent-2026-es.html',
    'fr': f'{BASE}/app-network-content-intelligence-geo-agent-2026-fr.html',
    'de': f'{BASE}/app-network-content-intelligence-geo-agent-2026-de.html',
}
LANGS = [('en', CANON), ('pt-BR', L['pt']), ('es', L['es']), ('fr', L['fr']), ('de', L['de'])]

BODY = {
    'en': {
        'langbar': '<nav class="langbar">🌐 <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026.html">English</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-de.html">Deutsch</a></nav>',
        'title': "Content Intelligence &amp; GEO Agent — Manual Planning Guide — Zion Tech Group",
        'description': "A manual guide to reviewing content and AI-answer visibility. App availability is not verified.",
        'h1': "🌐 Content Intelligence &amp; GEO Agent — Manual Planning Guide",
        'pitch': "Plan a manual evidence-based review of published content, AI-answer mentions and briefs for human review. App availability is not verified.",
        'cards': [
            ("Content review", "Compare published topics and keyword coverage using evidence you collect."),
            ("GEO evidence review", "Record observed AI-answer mentions and citations manually with source, date and uncertainty."),
            ("Competitor comparison", "Compare documented public examples without claiming comprehensive share of voice."),
            ("Content brief", "Write a proposed brief with questions, sources and topics for human review."),
            ("Language and region", "Adapt the brief to the intended language and audience with human review."),
            ("Discovery next step", "Use the free questionnaire to explore resources; discuss detailed scope separately."),
        ],
        'group_labels': ["🔍 Content and GEO evidence review", "📝 Brief and next steps"],
        'app_availability': "Concept only — app availability not verified",
        'discovery_h2': "🧭 Free Discovery",
        'discovery_p': "Use this guide to plan a manual review of content and AI-answer visibility. Free Discovery offers up to four suggested resources and lets you request an email summary; delivery, a GEO playbook, and citations or rankings in third-party AI answers are not guaranteed.",
        'discovery_cta1': 'Start Free Discovery',
        'discovery_cta2': 'Browse the App Network',
        'historical_notes': "Historical concept notes (EN)",
        'historical_rollup': "Historical batch rollup (EN)",
    },
    'pt': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026.html">English</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-de.html">Deutsch</a></nav>',
        'title': "Inteligência de Conteúdo e Agente GEO — Guia de planejamento manual — Zion Tech Group",
        'description': "Guia manual para revisar conteúdo e visibilidade nas respostas de IA. Disponibilidade do app não verificada.",
        'h1': "🌐 Inteligência de Conteúdo e Agente GEO — Guia de planejamento manual",
        'pitch': "Planeje uma revisão manual, baseada em evidências, de conteúdo publicado, menções em respostas de IA e briefings para revisão humana. A disponibilidade do app não foi verificada.",
        'cards': [
            ("Revisão de conteúdo", "Compare temas publicados e cobertura de palavras-chave com evidências coletadas."),
            ("Revisão de evidências GEO", "Registre manualmente menções e citações observadas em respostas de IA, com fonte, data e incerteza."),
            ("Comparação de concorrentes", "Compare exemplos públicos documentados sem afirmar participação de voz abrangente."),
            ("Briefing de conteúdo", "Prepare um briefing proposto com perguntas, fontes e temas para revisão humana."),
            ("Idioma e região", "Adapte o briefing ao idioma e público pretendidos com revisão humana."),
            ("Próximo passo no Discovery", "Use o questionário gratuito para explorar recursos; discuta o escopo detalhado separadamente."),
        ],
        'group_labels': ["🔍 Revisão de conteúdo e evidências GEO", "📝 Briefing e próximos passos"],
        'app_availability': "Apenas conceito — disponibilidade do app não verificada",
        'discovery_h2': "🧭 Discovery gratuito",
        'discovery_p': "Use este guia para planejar uma revisão manual do conteúdo e da visibilidade nas respostas de IA. O Discovery gratuito oferece até quatro recursos sugeridos e permite solicitar um resumo por e-mail; a entrega, um plano GEO e citações ou posições em respostas de IA de terceiros não são garantidos.",
        'discovery_cta1': 'Iniciar Descoberta Gratuita',
        'discovery_cta2': 'Navegar pela Rede de Aplicativos',
        'historical_notes': "Notas históricas do conceito (EN)",
        'historical_rollup': "Resumo histórico do lote (EN)",
    },
    'es': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026.html">English</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-de.html">Deutsch</a></nav>',
        'title': "Inteligencia de Contenido y Agente GEO — Guía de planificación manual — Zion Tech Group",
        'description': "Guía manual para revisar contenido y visibilidad en respuestas de IA. Disponibilidad de la aplicación sin verificar.",
        'h1': "🌐 Inteligencia de Contenido y Agente GEO — Guía de planificación manual",
        'pitch': "Planifique una revisión manual basada en evidencias del contenido publicado, las menciones en respuestas de IA y las propuestas para revisión humana. La disponibilidad de la aplicación no está verificada.",
        'cards': [
            ("Revisión de contenido", "Compare temas publicados y cobertura de palabras clave con evidencias recopiladas."),
            ("Revisión de evidencias GEO", "Registre manualmente menciones y citas observadas en respuestas de IA, con fuente, fecha e incertidumbre."),
            ("Comparación de competidores", "Compare ejemplos públicos documentados sin afirmar una cuota de voz exhaustiva."),
            ("Brief de contenido", "Prepare una propuesta con preguntas, fuentes y temas para revisión humana."),
            ("Idioma y región", "Adapte la propuesta al idioma y público previstos con revisión humana."),
            ("Siguiente paso en Discovery", "Use el cuestionario gratuito para explorar recursos; trate el alcance detallado por separado."),
        ],
        'group_labels': ["🔍 Revisión de contenido y evidencias GEO", "📝 Propuesta y próximos pasos"],
        'app_availability': "Solo concepto — disponibilidad de la aplicación sin verificar",
        'discovery_h2': "🧭 Discovery gratuito",
        'discovery_p': "Use esta guía para planificar una revisión manual del contenido y de la visibilidad en respuestas de IA. El Discovery gratuito ofrece hasta cuatro recursos sugeridos y permite solicitar un resumen por correo; no garantiza la entrega, un plan GEO ni citas o posiciones en respuestas de IA de terceros.",
        'discovery_cta1': 'Comenzar Descubrimiento Gratuito',
        'discovery_cta2': 'Explorar la Red de Aplicaciones',
        'historical_notes': "Notas históricas del concepto (EN)",
        'historical_rollup': "Resumen histórico del lote (EN)",
    },
    'fr': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026.html">English</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-de.html">Deutsch</a></nav>',
        'title': "Intelligence de Contenu et Agent GEO — Guide de planification manuelle — Zion Tech Group",
        'description': "Guide manuel pour examiner le contenu et sa visibilité dans les réponses de l’IA. Disponibilité de l’application non vérifiée.",
        'h1': "🌐 Intelligence de Contenu et Agent GEO — Guide de planification manuelle",
        'pitch': "Planifiez une analyse manuelle fondée sur des preuves du contenu publié, des mentions dans les réponses de l’IA et des propositions à faire relire. La disponibilité de l’application n’est pas vérifiée.",
        'cards': [
            ("Analyse de contenu", "Comparez les thèmes publiés et la couverture des mots-clés à partir de preuves recueillies."),
            ("Analyse des preuves GEO", "Relevez manuellement les mentions et citations observées dans les réponses de l’IA, avec source, date et incertitude."),
            ("Comparaison des concurrents", "Comparez des exemples publics documentés sans prétendre mesurer toute la part de voix."),
            ("Brief de contenu", "Préparez une proposition avec questions, sources et thèmes à faire relire."),
            ("Langue et région", "Adaptez la proposition à la langue et au public visés, avec une relecture humaine."),
            ("Suite avec Discovery", "Utilisez le questionnaire gratuit pour explorer les ressources ; définissez le périmètre détaillé séparément."),
        ],
        'group_labels': ["🔍 Analyse du contenu et des preuves GEO", "📝 Brief et prochaines étapes"],
        'app_availability': "Concept uniquement — disponibilité de l’application non vérifiée",
        'discovery_h2': "🧭 Discovery gratuit",
        'discovery_p': "Utilisez ce guide pour planifier une analyse manuelle du contenu et de sa visibilité dans les réponses de l’IA. Le Discovery gratuit propose jusqu’à quatre ressources et permet de demander un récapitulatif par courriel ; ni sa réception, ni un plan GEO, ni les citations ou classements dans les réponses d’IA tierces ne sont garantis.",
        'discovery_cta1': 'Commencer la Découverte Gratuite',
        'discovery_cta2': 'Parcourir le Réseau d\'Applications',
        'historical_notes': "Notes historiques du concept (EN)",
        'historical_rollup': "Récapitulatif historique du lot (EN)",
    },
    'de': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026.html">English</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-de.html">Deutsch</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-content-intelligence-geo-agent-2026-fr.html">Français</a></nav>',
        'title': "Inhalts-Intelligenz &amp; GEO-Agent — Leitfaden zur manuellen Planung — Zion Tech Group",
        'description': "Manueller Leitfaden zur Prüfung von Inhalten und Sichtbarkeit in KI-Antworten. App-Verfügbarkeit nicht bestätigt.",
        'h1': "🌐 Inhalts-Intelligenz &amp; GEO-Agent — Leitfaden zur manuellen Planung",
        'pitch': "Planen Sie eine manuelle, beleggestützte Prüfung veröffentlichter Inhalte, Erwähnungen in KI-Antworten und Briefings zur menschlichen Prüfung. Die App-Verfügbarkeit ist nicht bestätigt.",
        'cards': [
            ("Inhaltsprüfung", "Vergleichen Sie veröffentlichte Themen und Stichwortabdeckung anhand gesammelter Belege."),
            ("GEO-Belegprüfung", "Erfassen Sie beobachtete Nennungen und Zitate in KI-Antworten manuell mit Quelle, Datum und Unsicherheit."),
            ("Wettbewerbsvergleich", "Vergleichen Sie dokumentierte öffentliche Beispiele, ohne einen umfassenden Share of Voice zu behaupten."),
            ("Inhaltsbriefing", "Erstellen Sie einen Vorschlag mit Fragen, Quellen und Themen zur menschlichen Prüfung."),
            ("Sprache und Region", "Passen Sie den Vorschlag mit menschlicher Prüfung an Sprache und Zielgruppe an."),
            ("Nächster Schritt mit Discovery", "Nutzen Sie den kostenlosen Fragebogen zur Orientierung; besprechen Sie den genauen Umfang separat."),
        ],
        'group_labels': ["🔍 Inhalts- und GEO-Belegprüfung", "📝 Briefing und nächste Schritte"],
        'app_availability': "Nur Konzept – App-Verfügbarkeit nicht bestätigt",
        'discovery_h2': "🧭 Kostenloses Discovery",
        'discovery_p': "Nutzen Sie diesen Leitfaden zur Planung einer manuellen Prüfung von Inhalten und ihrer Sichtbarkeit in KI-Antworten. Das kostenlose Discovery bietet bis zu vier vorgeschlagene Ressourcen und ermöglicht die Anforderung einer Zusammenfassung per E-Mail. Die Zustellung, ein GEO-Plan sowie Zitate oder Platzierungen in KI-Antworten Dritter sind nicht garantiert.",
        'discovery_cta1': 'Kostenlosen Entdeckung starten',
        'discovery_cta2': 'App-Netzwerk durchsuchen',
        'historical_notes': "Historische Konzeptnotizen (EN)",
        'historical_rollup': "Historische Chargenübersicht (EN)",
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
    labels = body['group_labels']
    section_html = ''
    for grp, label in zip(cards_groups, labels):
        gh = ''.join(f'<div class="card"><h3>{h}</h3><p>{d}</p><span class="app-availability">{body["app_availability"]}</span></div>' for h, d in grp)
        section_html += f'<section><h2>{label}</h2><div class="cards">{gh}</div></section>'
    locale = 'pt-BR' if lang == 'pt' else lang
    discovery = 'https://ziontechgroup.com' + ('/discovery/' if lang == 'pt' else f'/{lang}/discovery/')
    hub = 'https://ziontechgroup.com/zion-app-network/' + ('' if lang == 'en' else f'home-{lang}.html')
    disc = f'<div class="disc"><h2>{body["discovery_h2"]}</h2><p>{body["discovery_p"]}</p><a class="cta green" href="{discovery}" hreflang="{locale}">{body["discovery_cta1"]}</a><a class="cta alt" href="{hub}" hreflang="{locale}">{body["discovery_cta2"]}</a></div>'
    closing = f'<p style="margin-top:24px"><a href="https://ziontechgroup.com">← ziontechgroup.com</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/SPOTLIGHT-content-intelligence-geo-agent-2026.md">{body["historical_notes"]}</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH126-GEOAGENT.md">{body["historical_rollup"]}</a></p>'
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
    path = os.path.join(WORK, f'app-network-content-intelligence-geo-agent-2026{"-"+ext if ext else ""}.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("wrote", path, "len", len(content))
