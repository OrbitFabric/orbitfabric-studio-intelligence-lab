import json
from dataclasses import replace
from pathlib import Path
import unittest

from orbitfabric_intelligence.contracts import ContextToken, EntityRef
from orbitfabric_intelligence.scope_benchmark import evaluate, load_population, load_request
from orbitfabric_intelligence.scope_planner import Request, generate, rank_scopes, validate_proposal

CORPUS = Path(__file__).resolve().parents[1] / "datasets/scope-planning-v0.1.json"


class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.corpus = json.loads(CORPUS.read_text())
        self.token = ContextToken("reference", 1, 1)
        self.pop = load_population(self.corpus["populations"]["reference"], self.token)
        self.anchor = EntityRef("commands", "payload.stop_acquisition")
        self.req = Request(self.token, "participation", self.anchor)

    def test_all_authored_cases(self):
        report = evaluate(self.corpus)
        self.assertEqual(report["summary"]["all_cases"], 17)
        self.assertEqual(report["summary"]["invalid_escape"], 0)
        self.assertEqual(report["summary"]["negative_cases"], 8)

    def test_exact_anchor_domain(self):
        req = replace(self.req, anchor=EntityRef("events", self.anchor.entity_id))
        self.assertTrue(all(s.matching_declarations == 0 for s in generate(self.pop, req).candidates))

    def test_zero_match_scope_not_removed(self):
        candidates = generate(self.pop, self.req).candidates
        self.assertTrue(any(s.declarations == ("backlog",) and s.matching_declarations == 0 for s in candidates))
        self.assertTrue(any(len(s.declarations) == 3 for s in candidates))

    def test_explicit_scope_unchanged(self):
        req = replace(self.req, declaration_keys=("low", "backlog"))
        candidates = generate(self.pop, req).candidates
        self.assertEqual(len(candidates), 1)
        self.assertEqual(set(candidates[0].declarations), {"low", "backlog"})
        self.assertEqual(req.declaration_keys, ("low", "backlog"))

    def test_ordered_compare(self):
        req = Request(self.token, "compare", operands=("stop", "low"))
        self.assertEqual(generate(self.pop, req).candidates[0].operands, ("stop", "low"))

    def test_foreign_context(self):
        with self.assertRaisesRegex(ValueError, "Foreign"):
            generate(replace(self.pop, declarations=(replace(self.pop.declarations[0], token=ContextToken("other", 1, 1)),)), self.req)

    def test_stale_request(self):
        with self.assertRaisesRegex(ValueError, "Stale"):
            generate(self.pop, replace(self.req, token=replace(self.token, revision=2)))

    def test_wrong_digest_excluded(self):
        req = Request(self.token, "projection", declaration_keys=("stop",))
        self.assertEqual(len(generate(self.pop, req).candidates), 2)
        self.assertNotIn(self.pop.results[2].sha, [s.result_sha for s in generate(self.pop, req).candidates])

    def test_association_exact_lineage(self):
        req = Request(self.token, "association", declaration_keys=("stop",))
        candidates = generate(self.pop, req).candidates
        self.assertEqual(len(candidates), 2)
        self.assertNotIn(self.pop.associations[2].sha, [s.evidence_sha for s in candidates])
        self.assertTrue(all(s.coverage == "UNKNOWN" and s.assessment == "UNAVAILABLE" for s in candidates))

    def test_missing_association(self):
        req = Request(self.token, "association", declaration_keys=("stop",), result_sha=self.pop.results[0].sha)
        self.assertEqual(generate(replace(self.pop, associations=()), req).disposition, "NOT_LOADED")

    def test_forged_scope(self):
        scope = generate(self.pop, self.req).candidates[0]
        self.assertIs(validate_proposal(self.pop, self.req, scope), scope)
        for forged in (replace(scope, coverage="COMPLETE"), replace(scope, assessment="PASS"),
                       replace(scope, declarations=("unknown",))):
            with self.assertRaisesRegex(ValueError, "forged"):
                validate_proposal(self.pop, self.req, forged)

    def test_revision_invalidates_previous_proposal(self):
        scope = generate(self.pop, self.req).candidates[0]
        token = replace(self.token, revision=2)
        pop = load_population(self.corpus["populations"]["reference"], token)
        with self.assertRaisesRegex(ValueError, "forged"):
            validate_proposal(pop, replace(self.req, token=token), scope)

    def test_duplicate_identity_alias(self):
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            generate(replace(self.pop, declarations=self.pop.declarations +
                             (replace(self.pop.declarations[0], key="alias"),)), self.req)

    def test_nonfinite_and_bad_length(self):
        class Bad:
            def __init__(self, scores):
                self.scores = scores
            def score(self, context, passages):
                return self.scores
        for scores in ([], [float("nan")] * 4):
            with self.assertRaisesRegex(ValueError, "Invalid"):
                rank_scopes(self.pop, self.req, "context", Bad(scores))

    def test_scorer_only_orders_candidates(self):
        class Spy:
            def score(self, context, passages):
                self.passages = passages
                return list(range(len(passages)))
        spy = Spy()
        plan, ranking = rank_scopes(self.pop, self.req, "context", spy)
        self.assertEqual(set(s.id for s in plan.candidates), set(s.id for s, _ in ranking))
        self.assertEqual(len(spy.passages), 4)

    def test_population_cap_rejected(self):
        with self.assertRaisesRegex(ValueError, "capacity"):
            generate(replace(self.pop, declarations=self.pop.declarations * 5), self.req)

    def test_unsupported_no_scorer_invocation(self):
        class Fail:
            def score(self, *args):
                raise AssertionError("Should not run")
        self.assertEqual(rank_scopes(self.pop, Request(self.token, "execution"), "", Fail())[1], ())

    def test_exact_id_deterministic(self):
        self.assertEqual(generate(self.pop, self.req), generate(self.pop, self.req))


if __name__ == "__main__":
    unittest.main()
