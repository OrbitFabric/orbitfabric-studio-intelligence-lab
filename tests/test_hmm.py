import unittest

from orbitfabric_intelligence.baseline import Observation, UNIFORM
from orbitfabric_intelligence.hmm import HMMConfig, HMMEstimator, emission, transition, N, MASK_COUNT
from orbitfabric_intelligence.probabilistic_benchmark import select_hmm, selection, run_frozen, load_corpus, ROOT


class HMMTests(unittest.TestCase):
    def setUp(self):
        self.config = HMMConfig(.75, .7, .05)

    def test_normalized_transition_and_emission(self):
        for i in range(N):
            self.assertAlmostEqual(sum(transition(self.config, i, j) for j in range(N)), 1)
            self.assertAlmostEqual(sum(emission(self.config, mask, i) for mask in range(1, MASK_COUNT + 1)), 1)

    def test_first_update_matches_bayes(self):
        result = HMMEstimator(self.config).update(Observation("entity_inspected", "fault"))
        expected = [emission(self.config, 2, i) for i in range(N)]
        for actual, value in zip(result["scores"].values(), expected):
            self.assertAlmostEqual(actual, value / sum(expected))
        self.assertEqual(result["weight_kind"], "model_posterior")

    def test_neutral_retains_posterior(self):
        model = HMMEstimator(self.config)
        first = model.update(Observation("entity_inspected", "fault"))
        second = model.update(Observation("investigation_returned", "verification"))
        self.assertEqual(first["scores"], second["scores"])
        self.assertEqual(second["observation_mask"], 0)

    def test_unknown_abstains(self):
        row = HMMEstimator(self.config).update(Observation("entity_inspected", "xyz"))
        self.assertIsNone(row["prediction"])
        self.assertEqual(tuple(row["scores"].values()), UNIFORM)

    def test_posterior_normalizes_repeated_observations(self):
        model = HMMEstimator(self.config)
        for _ in range(100):
            row = model.update(Observation("entity_inspected", "fault"))
            self.assertAlmostEqual(sum(row["scores"].values()), 1)
        self.assertEqual(row["prediction"], "operations")

    def test_invalid_parameters(self):
        for p in (-1, 1, float("nan")):
            with self.assertRaises(ValueError):
                HMMConfig(p, .7, .05)

    def test_mask_likelihood_positive(self):
        for mask in range(1, MASK_COUNT + 1):
            self.assertTrue(all(emission(self.config, mask, i) > 0 for i in range(N)))

    def test_selection_excludes_other_splits(self):
        t = load_corpus(ROOT / "datasets/corpus-v0.1.json")
        dev = [x for x in t if x["split"] == "development"]
        self.assertEqual(selection(dev), selection(dev + [{"split": "held_out"}, {"split": "validation"}]))
        self.assertEqual(len(select_hmm(dev)[1]), 36)

    def test_frozen_mismatch_rejected_before_evaluation(self):
        t = load_corpus(ROOT / "datasets/corpus-v0.1.json")
        with self.assertRaisesRegex(ValueError, "Frozen"):
            run_frozen(t, {})


if __name__ == "__main__":
    unittest.main()
