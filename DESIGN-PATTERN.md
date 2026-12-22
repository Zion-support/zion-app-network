# 🎨 Zion App Network — Consolidated Design & Content Pattern (2026-10-08, v2)

All published pages (showcases, cross-showcases, homepage feature pages) MUST follow this single pattern so the whole network looks, reads and navigates the same.

## 1. Structure (in order)
1. `<nav class="langbar">` — language switcher with ALL FIVE languages: English · Português · Español · Français · Deutsch, one link per published translation, `active` class on current language
2. `<header>` — gradient banner, H1 with emoji, one-paragraph pitch, 1–2 CTA buttons (Discovery CTA always present)
3. Suite/batch `<section>`s — H2 with emoji + `.cards` grid of `.card` items (title, 1-sentence description, Live app + Repo links)
4. **Discovery benefits `<section>`** — describe the free questionnaire, on-screen suggestions, and what requesting an email copy does and does not confirm.
5. "Explore the Network" `<section>` — hub, homepage, GitHub hub, sibling showcases
6. `<footer>` — `© 2026 Zion Tech Group — ziontechgroup.com · Part of the Zion AI App Network`

## 2. Canonical URLs to interlink (every page)
- Hub: https://ziontechgroup.com/zion-app-network/
- GitHub hub: https://github.com/Zion-support/zion-app-network
- Discovery questionnaires: [English](https://ziontechgroup.com/en/discovery/) · [Português (BR)](https://ziontechgroup.com/discovery/) · [Español](https://ziontechgroup.com/es/discovery/) · [Français](https://ziontechgroup.com/fr/discovery/) · [Deutsch](https://ziontechgroup.com/de/discovery/).
- Informational pages are separate from the questionnaire: [English Discovery guide](https://ziontechgroup.com/apps/discovery-showcase.html) and the [Discovery showcase in the App Network](https://ziontechgroup.com/zion-app-network/app/network-discovery-showcase.html). Use published same-language guides only after verifying their URLs.
- Homepage: https://ziontechgroup.com/
- October cross-showcase: https://ziontechgroup.com/zion-app-network/app/network-october-2026-cross-showcase.html

## 3. Design tokens
- Font: system-ui stack; body color #0f172a on #f8fafc
- Header gradient: hub pages `#0ea5e9 → #6366f1`; homepage features `#1e3a8a → #0ea5e9`
- Cards: white, 1px #e2e8f0 border, 12px radius, subtle shadow
- CTAs: primary #1e3a8a (homepage) / #6366f1 (hub), `.green` #059669 for Discovery, `.sky`/`.alt` #0ea5e9
- H2 accent: 3px bottom border (#0ea5e9 homepage / #6366f1 hub)

## 4. Translations — FIVE-language standard
- Languages: **en** (canonical, no suffix), **pt-BR** (`-pt`), **es** (`-es`), **fr** (`-fr`), **de** (`-de`)
- Same file name with suffix, e.g. `network-october-2026-cross-showcase.html` / `-pt.html` / `-es.html` / `-fr.html` / `-de.html`.
- Every translated page carries `<link rel="alternate" hreflang>` for all five + full 5-language langbar nav
- Translate headings, descriptions, benefits and CTAs; keep app proper names and URLs unchanged
- For an informational guide, verify the same-language destination before linking it. Do not infer a route from a suffix.
- Five-language reference: the published October 2026 cross-showcase and its language navigation. Verify any other example before reuse.

## 5. Discovery rules
- The questionnaire is free and online. Answer seven business questions and see up to four suggested tools, guides or services on screen. No payment or meeting is required. Never add a payment requirement to Discovery pages.
- Submitting the form requests an email copy for you and Zion Commercial (commercial@ziontechgroup.com). A submission or provider acceptance does not confirm receipt in either inbox.
- The published pages and navigation were checked without submitting a questionnaire. This does not verify email delivery. Use the [delivery runbook](DISCOVERY-AUTOMATION.md) for test approval and receipt evidence.

## 6. Deployment
- Public web content only goes in repos that serve on the custom domain: `zion-support.github.io` (public/) and `zion-app-network` (served at /zion-app-network/)
- Repo-root .md files in zion-support.github.io are NOT publicly served — publish HTML under public/
- Pages deploys take ~5–8 minutes after commit — always verify 200 with curl after waiting
- CATALOG.md (~52KB) and APPS_INDEX.md (~45KB) are too large to rewrite via API each session — consolidate via rollup files (e.g. APPS_INDEX-BATCHES-92-113.md)

## 7. Historical backfill snapshot (2026-10-08)
These notes record the release plan at the time, not a current route or translation audit.

- Recorded as complete at the time: October 2026 cross-showcase, the then-current homepage feature, batch 98 showcase, and Discovery guides.
- Pending backfill: batch showcases 70–97 and 99–113 (FR/DE + 5-lang nav)

© 2026 Zion Tech Group