import unittest

from orbitfabric_intelligence.baseline import (
    Config, Estimator, INTENTS, Observation, UNIFORM, decide, extract,
)
from orbitfabric_intelligence.benchmark import evaluate, metrics, replay, select


class BaselineTests(unittest.TestCase):
    def test_generic_cue(self):
        signal = extract(Observation("entity_inspected", "thermal.warning"))
        self.assertTrue(signal.informative)
        self.assertEqual(signal.scores[1], 1)

    def test_neutral_return(self):
        signal = extract(Observation("investigation_returned", "battery.warning"))
        self.assertFalse(signal.informative)
        self.assertEqual(signal.scores, UNIFORM)

    def test_last_event_neutral_abstains(self):
        model = Estimator(Config("last_event", 0, .1))
        model.update(Observation("evidence_inspected", "unknown"))
        self.assertIsNone(model.update(Observation("entity_inspected", "xyz"))["prediction"])

    def test_weighted_neutral_preserves(self):
        model = Estimator(Config("weighted_history", .5, .1))
        first = model.update(Observation("entity_inspected", "fault"))
        second = model.update(Observation("investigation_returned", "evidence"))
        self.assertEqual(first["scores"], second["scores"])

    def test_history_switch(self):
        model = Estimator(Config("weighted_history", .5, .1))
        self.assertEqual(model.update(Observation("entity_inspected", "fault"))["prediction"], "operations")
        self.assertEqual(model.update(Observation("evidence_inspected", "unknown"))["prediction"], "verification")

    def test_weights_normalized_relative(self):
        model = Estimator(Config("weighted_history", .75, .1))
        result = model.update(Observation("entity_inspected", "fault"))
        self.assertAlmostEqual(sum(result["scores"].values()), 1)
        self.assertEqual(result["weight_kind"], "relative_score")

    def test_ties_abstain(self):
        self.assertIsNone(decide(UNIFORM, 0))

    def test_margin_abstains(self):
        self.assertIsNone(decide((.4, .35, .15, .05, .05), .1))

    def test_invalid_config(self):
        with self.assertRaises(ValueError):
            Config("weighted_history", 1, .1)

    def test_reset_between_traces(self):
        t = {"id": "test", "events": [{"sequence": 0, "kind": "entity_inspected", "target": "xyz"}],
             "labels": [{"sequence": 0, "acceptable_intents": list(INTENTS)}]}
        config = Config("weighted_history", .5, .1)
        self.assertEqual(replay(t, config), replay(t, config))
        self.assertIsNone(replay(t, config)["rows"][0]["prediction"])

    def test_metrics_and_switch(self):
        def row(labels, prediction):
            return {"acceptable_intents": labels, "prediction": prediction, "top1": prediction}
        m = metrics([{"rows": [row(["operations"], "operations"),
                               row(["operations", "verification"], None),
                               row(["verification"], "operations"),
                               row(["verification"], "verification")]}])
        self.assertEqual((m["correct"], m["incorrect"], m["abstained"]), (2, 1, 1))
        self.assertEqual(m["switch_delays_events"], [1])
        self.assertEqual(m["utility"], .25)

    def test_unresolved_switch(self):
        m = metrics([{"rows": [{"acceptable_intents": ["system"], "prediction": "system", "top1": "system"},
                               {"acceptable_intents": ["verification"], "prediction": None, "top1": None}]}])
        self.assertEqual(m["unresolved_switches"], 1)

    def test_held_out_rejected(self):
        with self.assertRaisesRegex(ValueError, "held-out"):
            evaluate([], Config("last_event", 0, .1), "held_out")

    def test_selection_does_not_read_validation_or_held_out(self):
        t = {"id": "test", "split": "development",
             "events": [{"sequence": 0, "kind": "entity_inspected", "target": "fault"}],
             "labels": [{"sequence": 0, "acceptable_intents": ["operations"]}]}
        first = select([t], "weighted_history")
        second = select([t, {"split": "validation"}, {"split": "held_out"}], "weighted_history")
        self.assertEqual(first, second)

    def test_labels_do_not_change_prediction(self):
        t = {"id": "test", "events": [{"sequence": 0, "kind": "entity_inspected", "target": "fault"}],
             "labels": [{"sequence": 0, "acceptable_intents": ["operations"]}]}
        config = Config("last_event", 0, .1)
        a = replay(t, config)["rows"][0]
        t["labels"][0]["acceptable_intents"] = ["system"]
        b = replay(t, config)["rows"][0]
        self.assertEqual(a["scores"], b["scores"])
        self.assertEqual(a["prediction"], b["prediction"])


if __name__ == "__main__":
    unittest.main()
