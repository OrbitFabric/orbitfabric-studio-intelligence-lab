import json
from pathlib import Path
import unittest

from orbitfabric_intelligence.question_ranker import BM25, Question, rank
from orbitfabric_intelligence.question_benchmark import evaluate, dcg

CORPUS = Path(__file__).resolve().parents[1] / "datasets/question-ranking-v0.1.json"


class RankerTests(unittest.TestCase):
    def test_only_admitted_and_readiness_preserved(self):
        class Spy:
            def score(self, context, passages):
                self.passages = passages
                return [1.0, 0.0]
        spy = Spy()
        result = rank("context", (Question("a", "alpha", "needs_binding"),
                                  Question("execution", "unsupported", "ready"),
                                  Question("b", "beta", "ready"),
                                  Question("c", "blocked", "unsupported")), spy)
        self.assertEqual(spy.passages, ("alpha", "beta"))
        self.assertEqual([x["id"] for x in result], ["a", "b"])
        self.assertEqual(result[0]["state"], "needs_binding")

    def test_all_blocked(self):
        self.assertEqual(rank("x", (Question("execution", "execute", "unsupported"),), BM25()), [])

    def test_bad_score(self):
        class Bad:
            def score(self, context, passages):
                return [float("nan")]
        with self.assertRaises(ValueError):
            rank("x", (Question("a", "x", "ready"),), Bad())

    def test_duplicate_and_unknown_state(self):
        q = Question("a", "a", "ready")
        with self.assertRaises(ValueError):
            rank("a", (q, q), BM25())
        with self.assertRaises(ValueError):
            rank("a", (Question("a", "a", "unknown"),), BM25())

    def test_bm25_relevance(self):
        result = rank("mapping projection", (Question("a", "mapping projection", "ready"),
                                             Question("b", "evidence association", "ready")), BM25())
        self.assertEqual(result[0]["id"], "a")

    def test_corpus_and_exclusions(self):
        corpus = json.loads(CORPUS.read_text())
        result = evaluate(corpus, BM25())
        sources = {s["id"]: s for s in corpus["sources"]}
        lineage_splits = {}
        for case in corpus["cases"]:
            self.assertEqual(lineage_splits.setdefault(case["lineage"], case["split"]), case["split"])
            self.assertTrue(all(sources[s]["lineage"] == case["lineage"] for s in case["sources"]))
            self.assertEqual(set(case["relevance"]), {q["id"] for q in case["candidates"]})
        self.assertEqual(sum(m["cases"] for m in result["summary"].values()), 14)
        self.assertTrue(all(m["unsupported_escape"] == 0 for m in result["summary"].values()))
        self.assertTrue(all(m["no_relevant_cases"] >= 1 for m in result["summary"].values()))
        cross = next(x for x in result["cases"] if x["id"] == "hold-ore-compare")
        self.assertNotIn("compare", [q["id"] for q in cross["ranking"]])

    def test_dcg(self):
        self.assertEqual(dcg([2, 0, 0]), 3)
        self.assertEqual(dcg([0, 0]), 0)


if __name__ == "__main__":
    unittest.main()
