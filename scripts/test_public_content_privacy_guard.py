import importlib.util
import html
import json
from urllib.parse import unquote
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import patch
spec = importlib.util.spec_from_file_location("guard", Path(__file__).with_name("public_content_privacy_guard.py"))
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
class GuardTests(TestCase):
    def test_safe_public_content(self):
        diff="+++ b/docs/guide.md\n@@ -0,0 +1,2 @@\n+Pricing calculators compare cost estimates.\n+Our public site https://ziontechgroup.com/apps/ is free.\n"
        report=guard.scan_patch(diff)
        self.assertEqual(report["status"],"pass")
        self.assertEqual(report["scanned_added_lines"],2)
    def test_private_links_and_tokens_redacted(self):
        diff=("+++ b/docs/new.md\n@@ -0,0 +1,3 @@\n"
             "+https://mail.google.com/mail/u/0/#all/example\n"
             "+https://app.notion.com/p/private\n"
             "+github_pat_"+"a"*32+"\n")
        report=guard.scan_patch(diff)
        self.assertEqual(report["finding_count"],3)
        self.assertNotIn("github_pat_",str(report))
        self.assertEqual(set(x["rule"] for x in report["findings"]),{"private-gmail-deeplink","private-notion-page","github-token-like"})
    def test_private_artifact_pattern_blocks_synthetic_url_without_echo(self):
        # Construct a synthetic URL; never include a real private artifact in test fixtures.
        fake = "https://backend.composio.dev" + "/api/v3/sl/" + "synthetic-placeholder"
        encoded = fake.replace(":", "%3A").replace("/", "%2F")
        diff = "+++ b/docs/sample.md\n@@ -0,0 +1,2 @@\n+" + fake.upper() + "\n+" + encoded + "\n"
        report = guard.scan_patch(diff)
        self.assertEqual(report["finding_count"], 2)
        self.assertEqual({f["rule"] for f in report["findings"]}, {"private-composio-artifact"})
        self.assertNotIn("synthetic-placeholder", str(report).lower())

    def test_public_audit_evidence_does_not_publish_private_artifact_links(self):
        root = Path(__file__).parents[1]
        rule = dict(guard.RULES)["private-composio-artifact"]
        files = (
            "CATALOG-PRODUCTIVITY-REVIEW.md",
            "CONSTRUCTION106-RELEASE-2026-10-13.md",
            "FIELD-ALIAS-QA-2026-10-10-v2.md",
            "FIELD-EVIDENCE-ALIASES-2026-10-10.md",
            "TRANSLATIONS-COVERAGE-2026-10-12.md",
            "TRANSLATIONS-STATUS.md",
            "apps-route-audit-summary-2026-10-10.json",
        )
        for name in files:
            with self.subTest(file=name):
                source = (root / name).read_text(encoding="utf-8")
                # Failure reports the path, never a matching value or source excerpt.
                self.assertFalse(bool(rule.search(html.unescape(unquote(source)))),
                                 "Private artifact reference in public evidence file")

    def test_route_audit_public_metrics_preserve_schema_without_private_report(self):
        root = Path(__file__).parents[1]
        data = json.loads((root / "apps-route-audit-summary-2026-10-10.json").read_text(encoding="utf-8"))
        expected = {
            "source_commit": "2274991ce0bd14ea552bc4113f98e26e263dec02",
            "scope": "167 HTML routes directly listed in public/apps; generated, prefix and other routes excluded",
            "http_status_counts": {"200": 167},
            "declared_language_counts": {"en": 147, "pt-BR": 8, "es": 4, "fr": 4, "de": 4},
            "with_canonical": 127,
            "with_any_hreflang": 30,
            "with_all_five_plus_default": 12,
            "in_scope_directed_edges": 1048,
            "reciprocal_directed_edges": 378,
            "body_translation_and_capability": "not certified",
            "detailed_report": None,
        }
        # Do not echo unexpected field values in a failing test.
        self.assertTrue(data == expected, "Public audit metrics or schema changed")

    def test_removed_lines_not_scanned(self):
        diff="+++ b/docs/guide.md\n@@ -1 +1 @@\n-https://app.notion.com/p/old\n+Public content only.\n"
        self.assertEqual(guard.scan_patch(diff)["finding_count"],0)
    def test_encoded_html_and_nonpublic_fixtures(self):
        diff="+++ b/public/sample.html\n@@ -0,0 +1 @@\n+https%3A%2F%2Fapp.hubspot.com%2Fcontacts%2F123\n+++ b/scripts/test_public_content_privacy_guard.py\n@@ -0,0 +1 @@\n+https://mail.google.com/mail/u/0/#all/private\n"
        report=guard.scan_patch(diff)
        self.assertEqual(report["finding_count"],1)
        self.assertEqual(report["findings"][0]["rule"],"private-hubspot-record")
    def test_workflow_triggers_cover_every_scanned_extension(self):
        workflow = Path(__file__).parents[1] / ".github/workflows/public-content-privacy-guard.yml"
        text = workflow.read_text(encoding="utf-8")
        for suffix in guard.CONTENT_SUFFIXES:
            self.assertIn("'**/*" + suffix + "'", text, "Missing trigger for " + suffix)
    def test_invalid_commit_sha_rejected(self):
        with self.assertRaises(ValueError):
            guard.get_patch(".", "main", "HEAD")
if __name__ == "__main__":
    main()
