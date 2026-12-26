"""Render the five public Implementation Vault planning guides."""
from html import escape
from pathlib import Path

BASE = "https://ziontechgroup.com/zion-app-network"
STEM = "app-network-implementation-vault-2026"
LANGS = (("en", "en", "English"), ("pt", "pt-BR", "Português"),
         ("es", "es", "Español"), ("fr", "fr", "Français"), ("de", "de", "Deutsch"))


def filename(code):
    return STEM + ("" if code == "en" else "-" + code) + ".html"


BODY = {
    "en": {
        "title": "Implementation Vault — Manual deployment planning guide — Zion Tech Group",
        "description": "Manual guide to planning implementation phases, evidence and acceptance. Standalone app availability is not verified.",
        "h1": "📦 Implementation Vault — Manual planning guide",
        "pitch": "Use this guide to plan an implementation with named owners and recorded evidence. This page is not a live deployment app or an audited runbook library.",
        "sections": [
            "📋 Plan and prepare implementation",
            "👤 Review evidence and acceptance"
        ],
        "status": "Planning concept — standalone app availability not verified",
        "cards": [
            [
                "📋 Five implementation phases",
                "Plan requirements, design, user acceptance testing, deployment and close-out. Record the scope and obtain written approval before configuration."
            ],
            [
                "👤 Named-owner checklist",
                "Assign an owner, due date and expected evidence for each phase. Mark missing evidence as pending rather than assuming completion."
            ],
            [
                "🚀 Launch checklist",
                "Agree on acceptance checks, who validates each result and the rollback decision. Do not infer go-live approval from a completed test."
            ],
            [
                "🎯 Adoption metrics",
                "Agree on a baseline, measurement period and acceptance target; monitor the actual result. One metric does not automatically end support."
            ],
            [
                "📝 Manual runbook template",
                "Draft the steps, prerequisites, owner, version and evidence in a document. Have the responsible reviewer approve it before use."
            ],
            [
                "🔁 Implementation review",
                "Record changes, unresolved items and written client acceptance separately. Dispatch or purchase requires written confirmation, a matching PO and Zion operational release."
            ]
        ],
        "discovery_h2": "🧭 Free online Discovery",
        "discovery_p": "Use the free Discovery questionnaire to organize your needs, see suggested resources and request a summary by email. Delivery, a rollout plan and implementation approval are not guaranteed.",
        "discovery_cta1": "Start Free Discovery",
        "discovery_cta2": "Browse the App Network",
        "notes": "Historical concept notes (EN)",
        "rollup": "Historical batch rollup (EN)",
        "nav": "Language",
        "footer": "Part of the Zion AI App Network"
    },
    "pt": {
        "title": "Vault de Implantação — Guia de planejamento manual — Zion Tech Group",
        "description": "Guia manual para planejar etapas de implantação, evidências e aceite. Disponibilidade de um aplicativo independente não verificada.",
        "h1": "📦 Vault de Implantação — Guia de planejamento manual",
        "pitch": "Use este guia para planejar uma implantação com responsáveis definidos e evidências registradas. Esta página não é um aplicativo de implantação em funcionamento nem uma biblioteca de roteiros auditados.",
        "sections": [
            "📋 Planeje e prepare a implantação",
            "👤 Revise as evidências e o aceite"
        ],
        "status": "Conceito de planejamento — disponibilidade do aplicativo independente não verificada",
        "cards": [
            [
                "📋 Cinco etapas de implantação",
                "Planeje requisitos, desenho, testes de aceitação pelo usuário, implantação e encerramento. Registre o escopo e obtenha aprovação por escrito antes da configuração."
            ],
            [
                "👤 Lista de responsáveis",
                "Defina responsável, prazo e evidência esperada para cada etapa. Marque evidências ausentes como pendentes, sem presumir conclusão."
            ],
            [
                "🚀 Lista de verificação para entrada em produção",
                "Combine os testes de aceitação, quem valida cada resultado e a decisão de reversão. Um teste concluído não implica autorização de entrada em produção."
            ],
            [
                "🎯 Métricas de adoção",
                "Combine a linha de base, o período de medição e a meta de aceite; acompanhe o resultado real. Uma única métrica não encerra automaticamente o suporte."
            ],
            [
                "📝 Modelo manual de roteiro",
                "Registre etapas, pré-requisitos, responsável, versão e evidências em um documento. Solicite aprovação do responsável pela revisão antes do uso."
            ],
            [
                "🔁 Revisão da implantação",
                "Registre separadamente alterações, pendências e aceite formal por escrito do cliente. Envio de técnico ou compra exige confirmação por escrito, PO correspondente e liberação operacional da Zion."
            ]
        ],
        "discovery_h2": "🧭 Descoberta online gratuita",
        "discovery_p": "Use o questionário gratuito de Discovery para organizar suas necessidades, ver recursos sugeridos e solicitar um resumo por e-mail. A entrega, um plano de implantação e a aprovação da implantação não são garantidos.",
        "discovery_cta1": "Iniciar Descoberta Gratuita",
        "discovery_cta2": "Navegar pela Rede de Aplicativos",
        "notes": "Notas históricas do conceito (EN)",
        "rollup": "Resumo histórico do lote (EN)",
        "nav": "Idioma",
        "footer": "Parte da Rede de Aplicativos de IA da Zion"
    },
    "es": {
        "title": "Bóveda de implementación — Guía de planificación manual — Zion Tech Group",
        "description": "Guía manual para planificar fases de implementación, evidencias y aceptación. Disponibilidad de una aplicación independiente no verificada.",
        "h1": "📦 Bóveda de implementación — Guía de planificación manual",
        "pitch": "Utilice esta guía para planificar una implementación con responsables definidos y evidencias registradas. Esta página no es una aplicación de despliegue operativa ni una biblioteca de procedimientos auditados.",
        "sections": [
            "📋 Planifique y prepare la implementación",
            "👤 Revise las evidencias y la aceptación"
        ],
        "status": "Concepto de planificación — disponibilidad de la aplicación independiente sin verificar",
        "cards": [
            [
                "📋 Cinco fases de implementación",
                "Planifique requisitos, diseño, pruebas de aceptación del usuario, despliegue y cierre. Documente el alcance y obtenga aprobación por escrito antes de configurar."
            ],
            [
                "👤 Lista de responsables",
                "Asigne un responsable, un plazo y la evidencia esperada para cada fase. Marque las evidencias ausentes como pendientes sin dar por concluido el trabajo."
            ],
            [
                "🚀 Lista de comprobación para la puesta en producción",
                "Acuerde las pruebas de aceptación, quién valida cada resultado y la decisión de reversión. Una prueba completada no implica autorización de puesta en producción."
            ],
            [
                "🎯 Métricas de adopción",
                "Acuerde la línea de base, el periodo de medición y el objetivo de aceptación; observe el resultado real. Una única métrica no pone fin al soporte automáticamente."
            ],
            [
                "📝 Plantilla manual de procedimiento",
                "Documente los pasos, requisitos previos, responsable, versión y evidencias. Solicite la aprobación de la persona responsable de revisar antes de usarla."
            ],
            [
                "🔁 Revisión de la implementación",
                "Registre por separado cambios, asuntos pendientes y aceptación escrita del cliente. Enviar un técnico o comprar requiere confirmación escrita, una orden de compra correspondiente y autorización operativa de Zion."
            ]
        ],
        "discovery_h2": "🧭 Descubrimiento gratuito en línea",
        "discovery_p": "Utilice el cuestionario gratuito de Discovery para organizar sus necesidades, ver recursos sugeridos y solicitar un resumen por correo electrónico. No se garantizan la entrega, un plan de despliegue ni la aprobación de la implementación.",
        "discovery_cta1": "Comenzar Descubrimiento Gratuito",
        "discovery_cta2": "Explorar la Red de Aplicaciones",
        "notes": "Notas históricas del concepto (EN)",
        "rollup": "Resumen histórico del lote (EN)",
        "nav": "Idioma",
        "footer": "Parte de la Red de Aplicaciones de IA de Zion"
    },
    "fr": {
        "title": "Coffre à outils d’implémentation — Guide de planification manuelle — Zion Tech Group",
        "description": "Guide manuel pour planifier les phases de mise en œuvre, les preuves et la réception. Disponibilité d’une application autonome non vérifiée.",
        "h1": "📦 Coffre à outils d’implémentation — Guide de planification manuelle",
        "pitch": "Utilisez ce guide pour planifier une mise en œuvre avec des responsables désignés et des preuves consignées. Cette page n’est ni une application de déploiement opérationnelle ni une bibliothèque de procédures auditées.",
        "sections": [
            "📋 Planifier et préparer la mise en œuvre",
            "👤 Examiner les preuves et la réception"
        ],
        "status": "Concept de planification — disponibilité de l’application autonome non vérifiée",
        "cards": [
            [
                "📋 Cinq phases de mise en œuvre",
                "Planifiez les exigences, la conception, les tests d’acceptation utilisateur, le déploiement et la clôture. Documentez le périmètre et obtenez un accord écrit avant la configuration."
            ],
            [
                "👤 Liste des responsables",
                "Désignez un responsable, une échéance et la preuve attendue pour chaque phase. Laissez les preuves manquantes en attente sans présumer que le travail est terminé."
            ],
            [
                "🚀 Liste de contrôle de mise en production",
                "Convenez des tests d’acceptation, du valideur de chaque résultat et de la décision de retour arrière. Un test terminé ne vaut pas autorisation de mise en production."
            ],
            [
                "🎯 Indicateurs d’adoption",
                "Convenez d’une situation de référence, d’une période de mesure et d’un objectif d’acceptation ; suivez le résultat réel. Un seul indicateur ne met pas automatiquement fin à l’assistance."
            ],
            [
                "📝 Modèle manuel de procédure",
                "Consignez les étapes, les prérequis, le responsable, la version et les preuves dans un document. Demandez au responsable de la revue de l’approuver avant utilisation."
            ],
            [
                "🔁 Revue de la mise en œuvre",
                "Consignez séparément les modifications, les points en attente et l’accord écrit du client. Tout déplacement d’un technicien ou achat exige une confirmation écrite, un bon de commande correspondant et le feu vert opérationnel de Zion."
            ]
        ],
        "discovery_h2": "🧭 Découverte gratuite en ligne",
        "discovery_p": "Utilisez le questionnaire Discovery gratuit pour organiser vos besoins, consulter des ressources suggérées et demander un résumé par e-mail. La livraison, un plan de déploiement et l’approbation de la mise en œuvre ne sont pas garantis.",
        "discovery_cta1": "Commencer la Découverte Gratuite",
        "discovery_cta2": "Parcourir le Réseau d’Applications",
        "notes": "Notes historiques du concept (EN)",
        "rollup": "Récapitulatif historique du lot (EN)",
        "nav": "Langue",
        "footer": "Réseau d’applications IA de Zion"
    },
    "de": {
        "title": "Implementierungs-Tresor — Leitfaden zur manuellen Planung — Zion Tech Group",
        "description": "Manueller Leitfaden zur Planung von Implementierungsphasen, Nachweisen und Abnahme. Verfügbarkeit einer eigenständigen App nicht bestätigt.",
        "h1": "📦 Implementierungs-Tresor — Leitfaden zur manuellen Planung",
        "pitch": "Nutzen Sie diesen Leitfaden zur Planung einer Implementierung mit benannten Verantwortlichen und dokumentierten Nachweisen. Diese Seite ist weder eine funktionsfähige Bereitstellungs-App noch eine Bibliothek auditierter Ablaufpläne.",
        "sections": [
            "📋 Implementierung planen und vorbereiten",
            "👤 Nachweise und Abnahme prüfen"
        ],
        "status": "Planungskonzept – Verfügbarkeit der eigenständigen App nicht bestätigt",
        "cards": [
            [
                "📋 Fünf Implementierungsphasen",
                "Planen Sie Anforderungen, Entwurf, Benutzerabnahmetests, Bereitstellung und Abschluss. Dokumentieren Sie den Umfang und holen Sie vor der Konfiguration eine schriftliche Freigabe ein."
            ],
            [
                "👤 Checkliste der Verantwortlichen",
                "Legen Sie für jede Phase einen Verantwortlichen, einen Termin und den erwarteten Nachweis fest. Kennzeichnen Sie fehlende Nachweise als offen, ohne einen Abschluss anzunehmen."
            ],
            [
                "🚀 Checkliste für den Produktivstart",
                "Vereinbaren Sie die Abnahmetests, wer jedes Ergebnis bestätigt und wer über eine Rücknahme entscheidet. Ein abgeschlossener Test ist keine Freigabe für den Produktivstart."
            ],
            [
                "🎯 Kennzahlen zur Einführung",
                "Vereinbaren Sie Ausgangswert, Messzeitraum und Abnahmeziel; verfolgen Sie das tatsächliche Ergebnis. Eine einzelne Kennzahl beendet die Unterstützung nicht automatisch."
            ],
            [
                "📝 Manuelle Vorlage für einen Ablaufplan",
                "Dokumentieren Sie Schritte, Voraussetzungen, Verantwortliche, Version und Nachweise. Lassen Sie das Dokument vor der Nutzung von der zuständigen Person freigeben."
            ],
            [
                "🔁 Implementierung überprüfen",
                "Erfassen Sie Änderungen, offene Punkte und die schriftliche Kundenabnahme getrennt. Ein Techniker-Einsatz oder Einkauf erfordert eine schriftliche Bestätigung, eine passende Bestellung und die betriebliche Freigabe durch Zion."
            ]
        ],
        "discovery_h2": "🧭 Kostenlose Online-Discovery",
        "discovery_p": "Nutzen Sie den kostenlosen Discovery-Fragebogen, um Ihren Bedarf zu strukturieren, vorgeschlagene Ressourcen anzusehen und eine Zusammenfassung per E-Mail anzufordern. Zustellung, ein Bereitstellungsplan und die Implementierungsfreigabe sind nicht garantiert.",
        "discovery_cta1": "Kostenlose Discovery starten",
        "discovery_cta2": "App-Netzwerk durchsuchen",
        "notes": "Historische Konzeptnotizen (EN)",
        "rollup": "Historische Chargenübersicht (EN)",
        "nav": "Sprache",
        "footer": "Teil des Zion KI-App-Netzwerks"
    }
}

CSS = "body{font-family:system-ui,sans-serif;margin:0;color:#0f172a;background:#f8fafc}header,footer{background:#0b1220;color:#fff;padding:1rem}main{max-width:1100px;margin:0 auto;padding:1.5rem}.langbar{margin-bottom:1rem}.langbar a.active{color:#2563eb;font-weight:600}.cards{display:grid;gap:1rem}.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:1rem;box-shadow:0 1px 3px rgba(15,23,42,.06)}.card h3{margin:.4rem 0 .3rem;color:#0f172a}.card p{color:#475569;font-size:.92rem}.app-availability{color:#475569;font-weight:600;font-size:.85rem}.disc{background:#f1f5f9;border:1px solid #e2e8f0;border-radius:12px;padding:1.25rem;margin-top:1.25rem}.disc h2{margin-top:0}.disc .cta{display:inline-block;margin-top:.75rem;padding:.7rem 1.1rem;border-radius:8px;text-decoration:none;font-weight:650}.disc .cta.green{background:#059669;color:#fff}.disc .cta.alt{background:#0f1720;color:#fff}footer{background:#0b1220;color:#94a3b8;padding:1rem}footer a{color:#64748b}\n"

def assemble(code):
    lang = next(tag for key, tag, _ in LANGS if key == code)
    body = BODY[code]
    url = BASE + "/" + filename(code)
    alternatives = "".join(f'<link rel="alternate" hreflang="{tag}" href="{BASE}/{filename(key)}" />'
                           for key, tag, _ in LANGS)
    switches = []
    for key, tag, name in LANGS:
        active = ' class="active" aria-current="page"' if key == code else ""
        switches.append(f'<a{active} href="{BASE}/{filename(key)}" lang="{tag}" hreflang="{tag}">{name}</a>')
    langbar = f'<nav class="langbar" aria-label="{escape(body["nav"])}">🌐 ' + " · ".join(switches) + "</nav>"
    sections = []
    for i, heading in enumerate(body["sections"]):
        cards = "".join(f'<div class="card"><h3>{escape(h)}</h3><p>{escape(d)}</p>'
                        f'<span class="app-availability">{escape(body["status"])}</span></div>'
                        for h, d in body["cards"][i * 3:i * 3 + 3])
        sections.append(f'<section><h2>{escape(heading)}</h2><div class="cards">{cards}</div></section>')
    route = "https://ziontechgroup.com/" + ("" if code == "pt" else code + "/") + "discovery/"
    home = BASE + "/" + ("" if code == "en" else f"home-{code}.html")
    institution = f"https://ziontechgroup.com/{code}/"
    disc = (f'<div class="disc"><h2>{escape(body["discovery_h2"])}</h2><p>{escape(body["discovery_p"])}</p>'
            f'<a class="cta green" href="{route}" hreflang="{lang}">{escape(body["discovery_cta1"])}</a>'
            f'<a class="cta alt" href="{home}" hreflang="{lang}">{escape(body["discovery_cta2"])}</a></div>')
    closing = (f'<p style="margin-top:24px"><a href="{institution}" hreflang="{lang}">← ziontechgroup.com</a> · '
               f'<a href="https://github.com/Zion-support/zion-app-network/blob/main/SPOTLIGHT-implementation-vault-2026.md" hreflang="en">{escape(body["notes"])}</a> · '
               f'<a href="https://github.com/Zion-support/zion-app-network/blob/main/APPS_INDEX-BATCH121-VAULT.md" hreflang="en">{escape(body["rollup"])}</a></p>')
    footer = (f'<footer>© 2026 Zion Tech Group — <a href="{institution}" hreflang="{lang}">ziontechgroup.com</a>'
              f' · {escape(body["footer"])}</footer>')
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{escape(body["title"])}</title>
  <meta name="description" content="[{escape(body["description"])}] — Zion Tech Group" />
  <link rel="canonical" href="{url}" />
  <meta property="og:title" content="[{escape(body["title"])}]" />
  <meta property="og:description" content="[{escape(body["description"])}]" />
  <meta property="og:url" content="{url}" />
  {alternatives}
  <style>{CSS}</style>
</head>
<body>
  {langbar}
  <header>
    <h1>{escape(body["h1"])}</h1>
    <p>{escape(body["pitch"])}</p>
  </header>
  <main>
    {"".join(sections)}
    {disc}
    {closing}
  </main>
  {footer}
</body>
</html>'''


if __name__ == "__main__":
    for code, _, _ in LANGS:
        (Path(__file__).resolve().parent / filename(code)).write_text(assemble(code), encoding="utf-8")
