import os

WORK = '/Users/miami2/.hermes/profiles/agent-finops-ops/cache/apphub'
os.makedirs(WORK, exist_ok=True)

BASE = 'https://ziontechgroup.com/zion-app-network/app'
CANON = f'{BASE}/app-network-geotopics-2026.html'
L = {
    'pt': f'{BASE}/app-network-geotopics-2026-pt.html',
    'es': f'{BASE}/app-network-geotopics-2026-es.html',
    'fr': f'{BASE}/app-network-geotopics-2026-fr.html',
    'de': f'{BASE}/app-network-geotopics-2026-de.html',
}
LANGS = [('en', CANON), ('pt-BR', L['pt']), ('es', L['es']), ('fr', L['fr']), ('de', L['de'])]

BODY = {
    'en': {
        'langbar': "<nav class=\"langbar\">🌐 <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026.html\">English</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-de.html\">Deutsch</a></nav>",
        'title': "GEO Topic Clusters — Manual Planning Guide — Zion Tech Group",
        'description': "A manual guide to organizing GEO topics and reviewing content evidence. App availability is not verified.",
        'h1': "🌐 GEO Topic Clusters — Manual Planning Guide",
        'pitch': "Plan topic clusters, direct answers and evidence-based comparisons for human review. App availability is not verified.",
        'sections': ("📘 Topic structure and evidence", "📝 Manual review and next steps"),
        'status': "Concept only — app availability not verified",
        'cards': [
            ("Pillar and supporting topics", "Choose a core topic and list related questions and supporting pages by audience need."),
            ("FAQ and direct answers", "Draft concise answers supported by sources; separate verified facts from open questions."),
            ("Comparison criteria", "Compare options using documented criteria and sources, without promising AI citations."),
            ("Manual GEO review", "Inspect published content, links and structured data manually; record evidence, date and uncertainty."),
            ("Content planning template", "Outline a proposed page and relevant supporting links for human review before publication."),
            ("Discovery next step", "Use the free questionnaire to explore suggested resources; discuss detailed scope separately."),
        ],
        'discovery_h2': "🧭 Free Discovery",
        'discovery_p': "Free Discovery offers up to four suggested resources and lets you request an email summary. Delivery, a GEO audit or report, and citations or rankings in third-party AI answers are not guaranteed.",
        'discovery_cta1': "Start Free Discovery",
        'discovery_cta2': "Browse the App Network",
        'notes_label': "Historical concept notes (EN)",
        'rollup_label': "Historical batch rollup (EN)",
    },
    'pt': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-de.html\">Deutsch</a></nav>",
        'title': "Clusters de tópicos GEO — Guia de planejamento manual — Zion Tech Group",
        'description': "Guia manual para organizar tópicos GEO e revisar evidências de conteúdo. Disponibilidade do app não verificada.",
        'h1': "🌐 Clusters de tópicos GEO — Guia de planejamento manual",
        'pitch': "Planeje clusters de tópicos, respostas diretas e comparações baseadas em evidências para revisão humana. A disponibilidade do app não foi verificada.",
        'sections': ("📘 Estrutura de tópicos e evidências", "📝 Revisão manual e próximos passos"),
        'status': "Apenas conceito — disponibilidade do app não verificada",
        'cards': [
            ("Tópico principal e tópicos de apoio", "Escolha um tópico central e liste perguntas relacionadas e páginas de apoio conforme a necessidade do público."),
            ("Perguntas frequentes e respostas diretas", "Redija respostas concisas apoiadas por fontes; diferencie fatos verificados de questões em aberto."),
            ("Critérios de comparação", "Compare opções usando critérios e fontes documentados, sem prometer citações de IA."),
            ("Revisão GEO manual", "Examine manualmente conteúdo publicado, links e dados estruturados; registre evidências, data e incerteza."),
            ("Modelo de planejamento de conteúdo", "Delineie uma página proposta e links de apoio relevantes para revisão humana antes da publicação."),
            ("Próximo passo no Discovery", "Use o questionário gratuito para explorar os recursos sugeridos; discuta o escopo detalhado separadamente."),
        ],
        'discovery_h2': "🧭 Discovery gratuito",
        'discovery_p': "O Discovery gratuito oferece até quatro recursos sugeridos e permite solicitar um resumo por e-mail. A entrega, uma auditoria ou relatório GEO e citações ou posições em respostas de IA de terceiros não são garantidos.",
        'discovery_cta1': "Iniciar Descoberta Gratuita",
        'discovery_cta2': "Navegar pela Rede de Aplicativos",
        'notes_label': "Notas históricas do conceito (EN)",
        'rollup_label': "Resumo histórico do lote (EN)",
    },
    'es': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-de.html\">Deutsch</a></nav>",
        'title': "Clústeres de temas GEO — Guía de planificación manual — Zion Tech Group",
        'description': "Guía manual para organizar temas GEO y revisar evidencias de contenido. Disponibilidad de la aplicación sin verificar.",
        'h1': "🌐 Clústeres de temas GEO — Guía de planificación manual",
        'pitch': "Planifique clústeres de temas, respuestas directas y comparaciones basadas en evidencias para revisión humana. La disponibilidad de la aplicación no está verificada.",
        'sections': ("📘 Estructura temática y evidencias", "📝 Revisión manual y próximos pasos"),
        'status': "Solo concepto — disponibilidad de la aplicación sin verificar",
        'cards': [
            ("Tema principal y temas de apoyo", "Elija un tema central y enumere preguntas relacionadas y páginas de apoyo según las necesidades del público."),
            ("Preguntas frecuentes y respuestas directas", "Redacte respuestas concisas apoyadas en fuentes; distinga los hechos verificados de las preguntas abiertas."),
            ("Criterios de comparación", "Compare opciones con criterios y fuentes documentados, sin prometer citas de IA."),
            ("Revisión GEO manual", "Examine manualmente el contenido publicado, los enlaces y los datos estructurados; registre evidencias, fecha e incertidumbre."),
            ("Plantilla de planificación de contenido", "Esboce una página propuesta y enlaces de apoyo relevantes para revisión humana antes de publicarla."),
            ("Siguiente paso en Discovery", "Use el cuestionario gratuito para explorar los recursos sugeridos; trate el alcance detallado por separado."),
        ],
        'discovery_h2': "🧭 Discovery gratuito",
        'discovery_p': "El Discovery gratuito ofrece hasta cuatro recursos sugeridos y permite solicitar un resumen por correo. No se garantizan la entrega, una auditoría o informe GEO ni citas o posiciones en respuestas de IA de terceros.",
        'discovery_cta1': "Comenzar Descubrimiento Gratuito",
        'discovery_cta2': "Explorar la Red de Aplicaciones",
        'notes_label': "Notas históricas del concepto (EN)",
        'rollup_label': "Resumen histórico del lote (EN)",
    },
    'fr': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-fr.html\">Français</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-de.html\">Deutsch</a></nav>",
        'title': "Groupes thématiques GEO — Guide de planification manuelle — Zion Tech Group",
        'description': "Guide manuel pour organiser les sujets GEO et examiner les preuves relatives au contenu. Disponibilité de l’application non vérifiée.",
        'h1': "🌐 Groupes thématiques GEO — Guide de planification manuelle",
        'pitch': "Planifiez des groupes thématiques, des réponses directes et des comparaisons fondées sur des preuves, à faire relire. La disponibilité de l’application n’est pas vérifiée.",
        'sections': ("📘 Structure thématique et preuves", "📝 Analyse manuelle et prochaines étapes"),
        'status': "Concept uniquement — disponibilité de l’application non vérifiée",
        'cards': [
            ("Sujet principal et sujets complémentaires", "Choisissez un sujet central et recensez les questions liées et les pages complémentaires selon les besoins du public."),
            ("FAQ et réponses directes", "Rédigez des réponses concises étayées par des sources ; distinguez les faits vérifiés des questions ouvertes."),
            ("Critères de comparaison", "Comparez les options selon des critères et des sources documentés, sans promettre de citations par l’IA."),
            ("Analyse GEO manuelle", "Examinez manuellement le contenu publié, les liens et les données structurées ; consignez les preuves, la date et les incertitudes."),
            ("Modèle de planification du contenu", "Esquissez une page et des liens complémentaires pertinents à faire relire avant publication."),
            ("Suite avec Discovery", "Utilisez le questionnaire gratuit pour explorer les ressources proposées ; définissez le périmètre détaillé séparément."),
        ],
        'discovery_h2': "🧭 Discovery gratuit",
        'discovery_p': "Le Discovery gratuit propose jusqu’à quatre ressources et permet de demander un récapitulatif par courriel. Ni sa réception, ni un audit ou rapport GEO, ni les citations ou classements dans les réponses d’IA tierces ne sont garantis.",
        'discovery_cta1': "Commencer la Découverte Gratuite",
        'discovery_cta2': "Parcourir le Réseau d'Applications",
        'notes_label': "Notes historiques du concept (EN)",
        'rollup_label': "Récapitulatif historique du lot (EN)",
    },
    'de': {
        'langbar': "<nav class=\"langbar\">🌐 <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026.html\">English</a> · <a class=\"active\" href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-de.html\">Deutsch</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-pt.html\">Português</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-es.html\">Español</a> · <a href=\"https://ziontechgroup.com/zion-app-network/app/app-network-geotopics-2026-fr.html\">Français</a></nav>",
        'title': "GEO-Themencluster — Leitfaden zur manuellen Planung — Zion Tech Group",
        'description': "Manueller Leitfaden zur Gliederung von GEO-Themen und Prüfung von Inhaltsbelegen. App-Verfügbarkeit nicht bestätigt.",
        'h1': "🌐 GEO-Themencluster — Leitfaden zur manuellen Planung",
        'pitch': "Planen Sie Themencluster, direkte Antworten und beleggestützte Vergleiche zur menschlichen Prüfung. Die App-Verfügbarkeit ist nicht bestätigt.",
        'sections': ("📘 Themenstruktur und Belege", "📝 Manuelle Prüfung und nächste Schritte"),
        'status': "Nur Konzept – App-Verfügbarkeit nicht bestätigt",
        'cards': [
            ("Hauptthema und ergänzende Themen", "Wählen Sie ein Hauptthema und erfassen Sie dazugehörige Fragen und ergänzende Seiten nach dem Bedarf der Zielgruppe."),
            ("Häufige Fragen und direkte Antworten", "Formulieren Sie kurze, durch Quellen gestützte Antworten; unterscheiden Sie bestätigte Fakten von offenen Fragen."),
            ("Vergleichskriterien", "Vergleichen Sie Optionen anhand dokumentierter Kriterien und Quellen, ohne KI-Zitate zu versprechen."),
            ("Manuelle GEO-Prüfung", "Prüfen Sie veröffentlichte Inhalte, Links und strukturierte Daten manuell; halten Sie Belege, Datum und Unsicherheiten fest."),
            ("Vorlage zur Inhaltsplanung", "Entwerfen Sie eine Seite und relevante ergänzende Links zur menschlichen Prüfung vor der Veröffentlichung."),
            ("Nächster Schritt mit Discovery", "Nutzen Sie den kostenlosen Fragebogen zur Orientierung anhand vorgeschlagener Ressourcen; besprechen Sie den genauen Umfang separat."),
        ],
        'discovery_h2': "🧭 Kostenloses Discovery",
        'discovery_p': "Das kostenlose Discovery bietet bis zu vier vorgeschlagene Ressourcen und ermöglicht die Anforderung einer Zusammenfassung per E-Mail. Die Zustellung, ein GEO-Audit oder -Bericht sowie Zitate oder Platzierungen in KI-Antworten Dritter sind nicht garantiert.",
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
    closing = f'<p style="margin-top:24px"><a href="https://ziontechgroup.com">← ziontechgroup.com</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/SPOTLIGHT-geotopics-2026.md">{body["notes_label"]}</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH120-GEO.md">{body["rollup_label"]}</a></p>'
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
    path = os.path.join(WORK, f'app-network-geotopics-2026{"-"+ext if ext else ""}.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("wrote", path, "len", len(content))
