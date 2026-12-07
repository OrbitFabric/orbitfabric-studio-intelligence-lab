import json
from pathlib import Path
import tempfile
import unittest

from orbitfabric_intelligence.benchmark import run
from orbitfabric_intelligence.monitor import render_report

CORPUS = Path(__file__).resolve().parents[1] / "datasets/corpus-v0.1.json"


class MonitorTests(unittest.TestCase):
    def test_report_and_monitor_are_deterministic(self):
        report = run(CORPUS)
        self.assertEqual(report, run(CORPUS))
        self.assertEqual(report["held_out"], "NOT RUN")
        html = render_report(report)
        self.assertEqual(html, render_report(report))
        embedded = html.split('<script id="report" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), report)
        self.assertNotIn("hold-ping-system", html)
        self.assertNotIn("hold-finch-data", html)

    def test_reject_held_out_payload(self):
        with self.assertRaises(ValueError):
            render_report({"held_out": "RUN"})

    def test_escape_script_terminator(self):
        report = run(CORPUS)
        report["algorithms"]["last_event"]["development"]["traces"][0]["rows"][0]["target"] = "</script><script>alert(1)</script>"
        html = render_report(report)
        self.assertNotIn("</script><script>alert(1)", html)
        embedded = html.split('<script id="report" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), report)


if __name__ == "__main__":
    unittest.main()
