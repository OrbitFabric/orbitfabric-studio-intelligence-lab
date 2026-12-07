import json
import re
import unittest
from collections import defaultdict
from pathlib import Path

from orbitfabric_intelligence.contracts import EventKind

CORPUS = Path(__file__).resolve().parents[1] / "datasets" / "corpus-v0.1.json"
SHA = re.compile(r"[0-9a-f]{40}")


class CorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
        cls.sources = {s["id"]: s for s in cls.corpus["sources"]}
        cls.traces = cls.corpus["traces"]
        cls.intents = set(cls.corpus["intents"])

    def test_unique_ids(self):
        self.assertEqual(len(self.sources), len(self.corpus["sources"]))
        self.assertEqual(len({t["id"] for t in self.traces}), len(self.traces))

    def test_pinned_sources(self):
        for source in self.sources.values():
            self.assertRegex(source["commit"], SHA)
            self.assertEqual(len(source["commit"]), 40)
            self.assertRegex(source["blob"], SHA)
            self.assertEqual(len(source["blob"]), 40)
            self.assertTrue(source["repository"].startswith("OrbitFabric/"))
            self.assertTrue(source["path"])

    def test_lineages_do_not_cross_splits(self):
        splits = defaultdict(set)
        for source in self.sources.values():
            splits[source["lineage"]].add(source["split"])
        for trace in self.traces:
            splits[trace["lineage"]].add(trace["split"])
        self.assertTrue(all(len(v) == 1 for v in splits.values()))

    def test_event_references_and_label_alignment(self):
        for trace in self.traces:
            self.assertEqual(trace["origin"], "synthetic_expert_authored")
            self.assertTrue(trace["events"])
            self.assertEqual(len(trace["events"]), len(trace["labels"]))
            for index, (event, label) in enumerate(zip(trace["events"], trace["labels"])):
                self.assertEqual(event["sequence"], index)
                self.assertEqual(label["sequence"], index)
                self.assertEqual(set(event), {"sequence", "kind", "source_id", "target"})
                EventKind(event["kind"])
                source = self.sources[event["source_id"]]
                self.assertEqual(source["split"], trace["split"])
                self.assertEqual(source["lineage"], trace["lineage"])
                self.assertTrue(event["target"])
                self.assertTrue(label["acceptable_intents"])
                self.assertLessEqual(set(label["acceptable_intents"]), self.intents)

    def test_development_contains_all_intents(self):
        singleton_labels = {
            label["acceptable_intents"][0]
            for trace in self.traces if trace["split"] == "development"
            for label in trace["labels"] if len(label["acceptable_intents"]) == 1
        }
        self.assertEqual(singleton_labels, self.intents)

    def test_required_challenge_cases(self):
        tags = {tag for trace in self.traces for tag in trace["tags"]}
        self.assertLessEqual(
            {"switch", "ambiguous", "repeated", "neutral_return", "missing_evidence", "shared_prefix", "negative_evidence"},
            tags,
        )
        self.assertEqual({t["split"] for t in self.traces}, {"development", "validation", "held_out"})

    def test_reserved_is_not_consumed(self):
        self.assertTrue(any(s["split"] == "reserved" for s in self.sources.values()))
        self.assertFalse(any(t["split"] == "reserved" for t in self.traces))


if __name__ == "__main__":
    unittest.main()
