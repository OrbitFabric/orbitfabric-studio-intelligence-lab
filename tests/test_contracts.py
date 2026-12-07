import unittest
from dataclasses import replace

from orbitfabric_intelligence.contracts import (
    Candidate, CandidateKind, ContextToken, EntityRef, EventKind,
    IntelligenceContext, IntelligenceResponse, IntentWeight,
    InvestigationEvent, Readiness, Suggestion, WeightKind, validate_response,
)


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.token = ContextToken("mission-session", 1, 2)
        self.candidate = Candidate(
            "q-participation", CandidateKind.QUESTION, ("core:scenario",),
            Readiness.NEEDS_BINDING,
        )
        self.context = IntelligenceContext(
            self.token, (self.candidate,), EntityRef("command", "example.command"),
        )
        self.event = InvestigationEvent(
            ContextToken("mission-session", 1, 1), 0, EventKind.ENTITY_INSPECTED,
            self.context.anchor,
        )
        self.response = IntelligenceResponse(
            self.token, "test-fixture", WeightKind.MODEL_POSTERIOR,
            (IntentWeight("system", .25), IntentWeight("verification", .75)),
            (Suggestion("q-participation", .9),), (0,),
        )

    def test_admitted_response(self):
        self.assertIs(validate_response(self.context, self.response, (self.event,)), self.response)
        self.assertEqual(self.context.candidates[0].readiness, Readiness.NEEDS_BINDING)

    def test_empty_response_is_valid(self):
        response = IntelligenceResponse(self.token, "fallback", WeightKind.RELATIVE_SCORE)
        self.assertIs(validate_response(self.context, response), response)

    def test_reject_stale_generation(self):
        with self.assertRaisesRegex(ValueError, "Stale"):
            validate_response(self.context, replace(self.response, token=replace(self.token, generation=0)))

    def test_reject_stale_revision(self):
        with self.assertRaisesRegex(ValueError, "Stale"):
            validate_response(self.context, replace(self.response, token=replace(self.token, revision=1)))

    def test_reject_other_session(self):
        with self.assertRaisesRegex(ValueError, "Stale"):
            validate_response(self.context, replace(self.response, token=replace(self.token, session_id="other")))

    def test_reject_unadmitted_candidate(self):
        with self.assertRaisesRegex(ValueError, "Unadmitted"):
            validate_response(self.context, replace(self.response, suggestions=(Suggestion("unknown", .8),)))

    def test_reject_duplicate_candidates(self):
        with self.assertRaisesRegex(ValueError, "Duplicate candidate"):
            replace(self.context, candidates=(self.candidate, self.candidate))

    def test_reject_duplicate_suggestions(self):
        with self.assertRaisesRegex(ValueError, "Duplicate suggestion"):
            validate_response(self.context, replace(self.response, suggestions=self.response.suggestions * 2))

    def test_reject_unknown_signal(self):
        with self.assertRaisesRegex(ValueError, "Unknown explanation"):
            validate_response(self.context, self.response)

    def test_reject_foreign_event(self):
        with self.assertRaisesRegex(ValueError, "Foreign"):
            validate_response(self.context, self.response, (replace(self.event, token=ContextToken("other", 1, 1)),))

    def test_reject_duplicate_sequence(self):
        with self.assertRaisesRegex(ValueError, "Duplicate event"):
            validate_response(self.context, self.response, (self.event, self.event))

    def test_reject_invalid_weights(self):
        for weight in (-.1, 1.1, float("nan"), float("inf"), True):
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                IntentWeight("system", weight)

    def test_posterior_normalization(self):
        with self.assertRaisesRegex(ValueError, "sum"):
            replace(self.response, intent_weights=(IntentWeight("system", .5),))

    def test_relative_scores_need_not_sum_to_one(self):
        response = replace(
            self.response, weight_kind=WeightKind.RELATIVE_SCORE,
            intent_weights=(IntentWeight("system", .5), IntentWeight("verification", .9)),
        )
        self.assertIs(validate_response(self.context, response, (self.event,)), response)

    def test_candidate_requires_authority_reference(self):
        with self.assertRaises(ValueError):
            Candidate("q", CandidateKind.QUESTION, ())


if __name__ == "__main__":
    unittest.main()
