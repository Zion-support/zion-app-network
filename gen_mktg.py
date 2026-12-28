import os

WORK = '/Users/miami2/.hermes/profiles/agent-finops-ops/cache/apphub'
os.makedirs(WORK, exist_ok=True)

BASE = 'https://ziontechgroup.com/zion-app-network/app'
CANON = f'{BASE}/app-network-ai-marketing-campaign-2026.html'
L = {
    'pt': f'{BASE}/app-network-ai-marketing-campaign-2026-pt.html',
    'es': f'{BASE}/app-network-ai-marketing-campaign-2026-es.html',
    'fr': f'{BASE}/app-network-ai-marketing-campaign-2026-fr.html',
    'de': f'{BASE}/app-network-ai-marketing-campaign-2026-de.html',
}
LANGS = [('en', CANON), ('pt-BR', L['pt']), ('es', L['es']), ('fr', L['fr']), ('de', L['de'])]

BODY = {
    'en': {
        'langbar': '<nav class="langbar">🌐 <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026.html">English</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-de.html">Deutsch</a></nav>',
        'title': 'AI Marketing Campaign Agent — Content, Social & Campaign Automation — Zion Tech Group',
        'description': "Concept guide to planning an AI-assisted campaign: choose a goal, assign review roles and decide which drafts a human must approve.",
        'h1': '🤖 AI Marketing Campaign Agent',
        'pitch': "Use this guide to map a campaign from brief to review. Choose a goal, assign a reviewer, and decide which drafts require human approval before publication.",
        'cards': [
            ('📋 Campaign Lead Agent', 'Takes a goal (product launch, lead gen, brand awareness) and plans the campaign across channels with a human approval gate.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('✍️ Content Generation Agent', 'Drafts blog posts, landing pages, social posts, and email copy in Zion\'s brand voice across the 5-language network.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔄 Repurposing Agent', 'Turns one asset into 8+ channel formats — blog → social post, email, LinkedIn, ad variants.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔍 SEO & Metadata Agent', 'Keyword research, briefs, optimisation for Google and AI search (GEO), metadata suggestions.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📱 Social Media Agent', 'Planning, copy generation, scheduling across LinkedIn, X, Instagram, with performance monitoring.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📊 Competitive Monitoring Agent', 'Tracks rival launches, pricing, content; flags patterns in a weekly brief.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
        ],
        'discovery_h2': '🧭 Free Discovery — always online, always free',
        'discovery_p': "Use Free Discovery to discuss an AI or IT need. This guide does not create, schedule, or publish a campaign.",
        'discovery_cta1': 'Start Free Discovery',
        'discovery_cta2': 'Browse the App Network',
    },
    'pt': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026.html">English</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-de.html">Deutsch</a></nav>',
        'title': 'Agente Multi-Agente de Marketing com IA — conteúdo, redes sociais e campanhas — Zion Tech Group',
        'description': "Guia de conceito para planejar uma campanha com apoio de IA: defina um objetivo, distribua papéis e decida quais rascunhos precisam de aprovação humana.",
        'h1': '🤖 Agente Multi-Agente de Marketing com IA',
        'pitch': "Use este guia para planejar uma campanha do briefing à revisão. Defina um objetivo, indique quem vai revisar e decida quais rascunhos precisam de aprovação humana antes de publicar.",
        'cards': [
            ('📋 Agente Líder de Campanha', 'Toma um objetivo (lançamento de produto, geração de leads, consciência de marca) e planifica a campanha por canais com uma porta de aprovação humana.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('✍️ Agente de Geração de Conteúdo', 'Redige artigos de blog, páginas de aterrissagem, posts de redes sociais e e-mails em voz de marca da Zion em todos os 5 idiomas.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔄 Agente de Repaginação', 'Transforma um ativo em 8+ formatos de canal — blog → post de rede social, e-mail, LinkedIn, variantes de anúncio.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔍 Agente SEO & Metadados', 'Pesquisa de palavras-chave, briefings, otimização para Google e busca AI (GEO), sugestões de metadados.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📱 Agente de Redes Sociais', 'Planejamento, geração de cópia, agendamento em LinkedIn, X, Instagram, com monitoramento de desempenho.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📊 Agente de Monitoramento de Concorrência', 'Rastreia lançamentos, preços e conteúdo de concorrentes; sinaliza padrões em um briefing semanal.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
        ],
        'discovery_h2': '🧭 Descoberta Gratuita — sempre online, sempre gratuita',
        'discovery_p': "Use o Discovery gratuito para conversar sobre uma necessidade de IA ou TI. Este guia não cria, agenda nem publica campanhas.",
        'discovery_cta1': 'Iniciar Descoberta Gratuita',
        'discovery_cta2': 'Navegar pela Rede de Aplicativos',
    },
    'es': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026.html">English</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-fr.html">Français</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-de.html">Deutsch</a></nav>',
        'title': 'Agente Multi-Agence de Marketing con IA — contenido, redes sociales y campañas — Zion Tech Group',
        'description': "Guía conceptual para planificar una campaña con apoyo de IA: define un objetivo, asigna funciones de revisión y decide qué borradores requieren aprobación humana.",
        'h1': '🤖 Agente Multi-Agence de Marketing con IA',
        'pitch': "Usa esta guía para planificar una campaña desde el encargo hasta la revisión. Define un objetivo, asigna a una persona responsable y decide qué borradores necesitan su aprobación antes de publicarse.",
        'cards': [
            ('📋 Agente Líder de Campaña', 'Toma un objetivo (lanzamiento de producto, generación de Leads, notoriedad de marca) y planifica la campaña por canales con una puerta de aprobación humana.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('✍️ Agente de Generación de Contenido', 'Redacta artículos de blog, páginas de aterrizaje, publicaciones de redes sociales y correos en la voz de marca de Zion en los 5 idiomas.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔄 Agente de Repaginación', 'Convierte un activo en 8+ formatos de canal — blog → publicación de redes sociales, correo, LinkedIn, variantes de anuncio.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔍 Agente SEO & Metadatos', 'Investigación de palabras clave, briefings, optimización para Google y búsqueda AI (GEO), sugerencias de metadatos.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📱 Agente de Redes Sociales', 'Planificación, generación de copia, programación en LinkedIn, X, Instagram, con monitoreo de desempeño.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📊 Agente de Monitoreo de Competidores', 'Rastrea lanzamientos, precios y contenido de concursantes; señala patrones en un briefing semanal.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
        ],
        'discovery_h2': '🧭 Descubrimiento Gratuito — siempre en línea, siempre gratuito',
        'discovery_p': "Usa el Discovery gratuito para hablar sobre una necesidad de IA o TI. Esta guía no crea, programa ni publica campañas.",
        'discovery_cta1': 'Comenzar Descubrimiento Gratuito',
        'discovery_cta2': 'Explorar la Red de Aplicaciones',
    },
    'fr': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026.html">English</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-fr.html">Français</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-de.html">Deutsch</a></nav>',
        'title': 'Agent Multi-Agents de Marketing IA — contenu, réseaux sociaux et campagnes — Zion Tech Group',
        'description': "Guide de conception pour planifier une campagne assistée par IA : définir un objectif, attribuer les rôles de révision et décider quels brouillons doivent être validés.",
        'h1': '🤖 Agent Multi-Agents de Marketing IA',
        'pitch': "Utilisez ce guide pour préparer une campagne, du brief à la révision. Fixez un objectif, nommez une personne chargée de la révision et précisez quels brouillons doivent être validés avant publication.",
        'cards': [
            ('📋 Chef de Campagne', 'Prend un objectif (lancement produit, génération de Leads, visibilité de marque) et planifie la campagne par canaux avec une porte d\'approbation humaine.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('✍️ Agent de Génération de Contenu', 'Rédige articles de blog, pages de destination, publications de réseaux sociaux et e-mails dans la voix de marque de Zion dans les 5 langues.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔄 Agent de Reprise', 'Transforme un seul actif en 8+ formats de canaux — blog → publication réseau, e-mail, LinkedIn, variantes publicitaires.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔍 Agent SEO & Méta-données', 'Recherche de mots-clés, briefings, optimisation pour Google et recherche IA (GEO), suggestions de métadonnées.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📱 Agent Réseaux Sociaux', 'Planification, génération de copie, programmation sur LinkedIn, X, Instagram, avec surveillance de performance.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📊 Agent de Surveillance Concurrent', 'Suit les lancements, prix et contenus des concurrents ; signale des tendances dans un briefing hebdomadaire.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
        ],
        'discovery_h2': '🧭 Découverte Gratuite — toujours en ligne, toujours gratuite',
        'discovery_p': "Utilisez le Discovery gratuit pour discuter d’un besoin en IA ou en informatique. Ce guide ne crée, ne planifie ni ne publie de campagne.",
        'discovery_cta1': 'Commencer la Découverte Gratuite',
        'discovery_cta2': 'Parcourir le Réseau d\'Applications',
    },
    'de': {
        'langbar': '<nav class="langbar">🌐 <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026.html">English</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-de.html">Deutsch</a> · <a class="active" href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-pt.html">Português</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-es.html">Español</a> · <a href="https://ziontechgroup.com/zion-app-network/app/app-network-ai-marketing-campaign-2026-fr.html">Français</a></nav>',
        'title': 'KI-Marketing-Kampagne-Agent & Multi-Agenten — Inhalt, Social Media & Kampagne-Automatisierung — Zion Tech Group',
        'description': "Konzeptleitfaden für KI-gestützte Kampagnen: Ziel festlegen, Prüfrollen verteilen und Entwürfe für die menschliche Freigabe bestimmen.",
        'h1': '🤖 KI-Marketing-Kampagne-Agent & Multi-Agenten',
        'pitch': "Planen Sie mit diesem Leitfaden eine Kampagne vom Briefing bis zur Prüfung. Legen Sie ein Ziel und eine zuständige Person fest und entscheiden Sie, welche Entwürfe vor Veröffentlichung freigegeben werden müssen.",
        'cards': [
            ('📋 Kampagnenleiter-Agent', 'Nimmt ein Ziel (Produktlaunch, Leadgenerierung, Markenbekanntheit) und plant die Kampagne auf Kanälen mit einem menschlichen Freigabeportal.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('✍️ Inhaltsgenerierungs-Agent', 'Verfasst Blogposts, Landingpages, Social-Media-Posts und E-Mail-Sätze in Zion\'s Markenstimme in den 5 Sprachen.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔄 Repurposing-Agent', 'Verwandelt ein Asset in 8+ Kanalformate — Blog → Social-Media-Post, E-Mail, LinkedIn, Werbeanzeigen.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('🔍 SEO & Metadaten-Agent', 'Stichwortrecherche, Briefings, Optimierung für Google und KI-Suche (GEO), Metadaten-Vorschläge.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📱 Social-Media-Agent', 'Planung, Copy-Generierung, Terminierung auf LinkedIn, X, Instagram mit Leistungsmonitoring.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
            ('📊 Wettbewerbsüberwachungs-Agent', 'Verfolgt Konkurrenten-Lancer, Preise, Inhalte; signalisiert Muster in einem wöchentlichen Briefing.', 'https://ziontechgroup.com/ai-marketing-campaign/', 'https://github.com/Zion-support/zion-ai-marketing-campaign'),
        ],
        'discovery_h2': '🧭 Kostenloser Entdeckung — immer online, immer kostenlos',
        'discovery_p': "Nutzen Sie das kostenlose Discovery-Angebot für ein Gespräch über Ihren KI- oder IT-Bedarf. Dieser Leitfaden erstellt, plant oder veröffentlicht keine Kampagnen.",
        'discovery_cta1': 'Kostenlosen Entdeckung starten',
        'discovery_cta2': 'App-Netzwerk durchsuchen',
    },
}

def alternate_links():
    out = []
    for l2, u in LANGS:
        out.append(f'<link rel="alternate" hreflang="{l2}" href="{u}" />')
    return ''.join(out)

CSS = "body{font-family:system-ui,sans-serif;margin:0;color:#0f172a;background:#f8fafc}header,footer{background:#0b1220;color:#fff;padding:1rem}main{max-width:1100px;margin:0 auto;padding:1.5rem}.langbar{margin-bottom:1rem}.langbar a.active{color:#2563eb;font-weight:600}.cards{display:grid;gap:1rem}.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1rem;box-shadow:0 1px 3px rgba(15,23,42,.06)}.card h3{margin:.4rem 0 .3rem;color:#0f172a}.card p{color:#475569;font-size:.92rem}.card a{color:#2563eb;font-weight:600;text-decoration:none}.disc{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem;margin-top:1.25rem}.disc h2{margin-top:0}.disc .cta{display:inline-block;margin-top:.75rem;padding:.7rem 1.1rem;border-radius:8px;text-decoration:none;font-weight:650}.disc .cta.green{background:#059669;color:#fff}.disc .cta.alt{background:#0f1720;color:#fff}footer{background:#0b1220;color:#94a3b8;padding:1rem}footer a{color:#64748b}\n"

# Published pages have additional locale metadata; keep this concept block in sync.
GUIDE_UI = {
    'en': ["Campaign planning and content","Channel preparation and review","Concept guide. The six cards describe proposed roles, not six live tools. Review drafts and verify capabilities before using the workflow.","Return to the app directory","Read the concept on GitHub (English)","Batch notes (English)"],
    'pt': ["Planejamento de campanha e conteúdo","Preparação e revisão por canal","Guia de conceito. Os seis cartões descrevem papéis propostos, não seis ferramentas disponíveis. Revise os rascunhos e confirme os recursos antes de usar este fluxo.","Voltar ao diretório de apps","Ler o conceito no GitHub (em inglês)","Notas da coleção (em inglês)"],
    'es': ["Planificación de campaña y contenido","Preparación y revisión por canal","Guía conceptual. Las seis tarjetas describen funciones propuestas, no seis herramientas disponibles. Revisa los borradores y comprueba las capacidades antes de usar el flujo.","Volver al directorio de apps","Leer el concepto en GitHub (en inglés)","Notas de la colección (en inglés)"],
    'fr': ["Planification de campagne et contenu","Préparation et révision par canal","Guide de conception. Les six fiches décrivent des rôles proposés, et non six outils disponibles. Relisez les brouillons et vérifiez les capacités avant d’utiliser ce parcours.","Revenir au répertoire des applications","Lire le concept sur GitHub (en anglais)","Notes de la collection (en anglais)"],
    'de': ["Kampagnen- und Inhaltsplanung","Vorbereitung und Prüfung je Kanal","Konzeptleitfaden. Die sechs Karten beschreiben vorgeschlagene Rollen statt sechs verfügbarer Werkzeuge. Prüfen Sie Entwürfe und Funktionen, bevor Sie den Ablauf nutzen.","Zum App-Verzeichnis zurückkehren","Konzept auf GitHub lesen (Englisch)","Sammlungsnotizen (Englisch)"],
}

def assemble(lang):
    url_map = {'en': CANON, 'pt': L['pt'], 'es': L['es'], 'fr': L['fr'], 'de': L['de']}
    body = BODY[lang]
    urls = dict(LANGS); urls['en'] = CANON
    al = alternate_links()
    cards_groups = [g for g in (body['cards'][:3], body['cards'][3:6], body['cards'][6:9]) if g]
    first, second, note, directory, spotlight, batch = GUIDE_UI[lang]
    labels = ['📋 ' + first, '✍️ ' + second]
    language = 'pt-BR' if lang == 'pt' else lang
    section_html = ''
    for grp, label in zip(cards_groups, labels):
        gh = ''.join(f'<div class="card"><h3>{h}</h3><p>{d}</p></div>' for h, d, _, _ in grp)
        section_html += f'<section><h2>{label}</h2><div class="cards">{gh}</div></section>'
    discovery = "https://ziontechgroup.com" + ("/discovery/" if lang == "pt" else f"/{lang}/discovery/")
    disc = f'<div class="disc"><h2>{body["discovery_h2"]}</h2><p>{body["discovery_p"]}</p><a class="cta green" href="{discovery}" hreflang="{language}">{body["discovery_cta1"]}</a><a class="cta alt" href="/zion-app-network/directory-{lang}.html#more-guides" hreflang="{language}">{directory}</a></div>'
    closing = f'<p style="margin-top:24px"><a href="https://ziontechgroup.com">← ziontechgroup.com</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/SPOTLIGHT-ai-marketing-campaign-2026.md" hreflang="en">{spotlight}</a> · <a href="https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH129-MARKETING.md" hreflang="en">{batch}</a></p>'
    footer = '<footer>© 2026 Zion Tech Group — <a href="https://ziontechgroup.com">ziontechgroup.com</a> · Part of the Zion AI App Network</footer>'
    t = f'''<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{body['title']}</title>
  <meta name="description" content="{body['description']} — Zion Tech Group · Part of the Zion AI App Network" />
  <link rel="canonical" href="{url_map[lang]}" />
  <meta property="og:title" content="[{body['title']}]" />
  <meta property="og:description" content="{body['description']}" />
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
    <p data-campaign-concept>{note}</p>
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
    path = os.path.join(WORK, f'app-network-ai-marketing-campaign-2026{"-"+ext if ext else ""}.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("wrote", path, "len", len(content))
