"""The two-site coverage case links back to the native staffing example."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StaffingCaseReturnTest(unittest.TestCase):
    def test_crew_adds_staffing_after_existing_calculator(self):
        layout = (ROOT / "_layouts/work_cases.html").read_text(encoding="utf-8")
        self.assertEqual(layout.count("data-staffing-example"), 1)
        crew = layout.split("== 'crew' %}", 1)[1].split("{% elsif", 1)[0]
        self.assertLess(crew.index("shiftCalculatorLabel"), crew.index("data-staffing-example"))
        self.assertIn('app-network-batch55-sept27{{ team_suffix }}.html#v0', crew)
        self.assertIn('href="https://ziontechgroup.com/it-staffing-calculator/{{ staffing_page }}#staffing-example"', crew)
        self.assertRegex(crew, r'data-staffing-example[^>]+hreflang="{{ ui.lang }}"')
        pages = crew.split("{% capture staffing_page %}", 1)[1].split("{% endcapture %}", 1)[0]
        self.assertNotIn("{% else %}", pages)
        self.assertEqual(dict(re.findall(r"{% when '([a-z]+)' %}([^{}]+)", pages)),
                         {"pt": "index-pt-br.html", "es": "index-es.html", "fr": "index-fr.html", "de": "index-de.html"})
        labels = crew.split("{% capture staffing_label %}", 1)[1].split("{% endcapture %}", 1)[0]
        self.assertEqual(set(re.findall(r"{% when '([a-z]+)' %}", labels)), {"pt", "es", "fr", "de"})
        self.assertIn("{% else %}See the fictional IT staffing example", labels)
