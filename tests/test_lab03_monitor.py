import json
import unittest

from orbitfabric_intelligence.probabilistic_benchmark import ROOT, load_corpus, run_frozen
from orbitfabric_intelligence.monitor import render_report


class Lab03MonitorTests(unittest.TestCase):
    def test_synthetic_monitor_has_three_algorithms(self):
        # Synthetic fixture only: real held-out evaluation is the separate CI step.
        from orbitfabric_intelligence.baseline import INTENTS
        row = {"scores": {k: .2 for k in INTENTS}, "weight_kind": "relative_score"}
        fixture = {"traces": [{"rows": [row]}]}
        report = {"protocol": "LAB-03-v0.1", "held_out": "RUN",
                  "algorithms": {k: {s: fixture for s in ("development", "validation", "held_out")}
                                 for k in ("last_event", "weighted_history", "hmm")}}
        html = render_report(report)
        self.assertIn('<option value="hmm">HMM</option>', html)
        self.assertIn('<option value="held_out">Held-out</option>', html)
        self.assertIn("Model posterior (uncalibrated)", html)
        embedded = html.split('<script id="report" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), report)

    def test_frozen_selection_replay_on_development_only(self):
        from orbitfabric_intelligence.probabilistic_benchmark import selection
        traces = load_corpus(ROOT / "datasets/corpus-v0.1.json")
        frozen = json.loads((ROOT / "benchmarks/lab03-frozen.json").read_text())
        selected = selection([t for t in traces if t["split"] == "development"])
        self.assertEqual(frozen, {k: selected[k] for k in frozen})


if __name__ == "__main__":
    unittest.main()
