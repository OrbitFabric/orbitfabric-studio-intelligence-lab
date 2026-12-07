import json
from dataclasses import replace
from pathlib import Path
import unittest

from orbitfabric_intelligence.contracts import ContextToken, EntityRef, EventKind, InvestigationEvent
from orbitfabric_intelligence.engine import EngineInput, SignalEvent, evaluate, review_scope, validate_output
from orbitfabric_intelligence.integration_demo import run, render_report, FailedNeural
from orbitfabric_intelligence.question_ranker import Question
from orbitfabric_intelligence.scope_benchmark import load_population
from orbitfabric_intelligence.scope_planner import Request

ROOT = Path(__file__).resolve().parents[1]
SCOPES = ROOT / "datasets/scope-planning-v0.1.json"
QUESTIONS = ROOT / "datasets/question-ranking-v0.1.json"


class EngineTests(unittest.TestCase):
    def setUp(self):
        token = ContextToken("reference", 1, 2)
        pop = load_population(json.loads(SCOPES.read_text())["populations"]["reference"], token)
        q = tuple(Question(x["id"], x["text"], "unsupported" if x["id"] == "execution" else "needs_binding")
                  for x in json.loads(QUESTIONS.read_text())["questions"])
        e = SignalEvent(InvestigationEvent(token, 0, EventKind.ENTITY_INSPECTED, target_id="battery warning"))
        self.data = EngineInput(token, pop, q, (e,), Request(token, "participation",
                              EntityRef("commands", "payload.stop_acquisition")), "Find scenario participation")

    def test_explicit_question_wins(self):
        o = evaluate(self.data)
        self.assertEqual(o.estimated_intent, "operations")
        self.assertEqual(o.explicit_question, "participation")
        self.assertTrue(o.scopes)
        self.assertTrue(all(s.question == "participation" for s, _ in o.scopes))

    def test_no_scope_without_explicit_question(self):
        o = evaluate(replace(self.data, request=None))
        self.assertFalse(o.scopes)
        self.assertEqual(o.scope_disposition, "AWAIT_EXPLICIT_QUESTION")

    def test_no_implicit_context(self):
        o = evaluate(replace(self.data, events=(), explicit_context="", request=None))
        self.assertFalse(o.question_order)
        self.assertIsNone(o.estimated_intent)

    def test_programmatic_ignored(self):
        other = SignalEvent(InvestigationEvent(self.data.token, 1, EventKind.EVIDENCE_INSPECTED, target_id="runtime evidence"), "programmatic")
        a, b = evaluate(self.data), evaluate(replace(self.data, events=self.data.events + (other,)))
        self.assertEqual(a, b)

    def test_recommendation_render_ignored(self):
        other = SignalEvent(InvestigationEvent(self.data.token, 1, EventKind.EVIDENCE_INSPECTED, target_id="runtime evidence"), "recommendation")
        self.assertEqual(evaluate(self.data), evaluate(replace(self.data, events=self.data.events + (other,))))

    def test_return_resets(self):
        other = SignalEvent(InvestigationEvent(self.data.token, 1, EventKind.INVESTIGATION_RETURNED))
        o = evaluate(replace(self.data, events=self.data.events + (other,), explicit_context="", request=None))
        self.assertIsNone(o.estimated_intent)
        self.assertFalse(o.signals)
        self.assertFalse(o.question_order)

    def test_fallback(self):
        o = evaluate(self.data, FailedNeural())
        self.assertEqual(o.status, "DEGRADED")
        self.assertEqual(o.question_backend, "bm25_fallback")
        self.assertEqual(o.question_order, evaluate(self.data).question_order)

    def test_disabled(self):
        o = evaluate(replace(self.data, enabled=False), FailedNeural())
        self.assertEqual(o.status, "DISABLED")
        self.assertFalse(o.scopes or o.question_order)

    def test_foreign_event_rejected(self):
        e = self.data.events[0]
        with self.assertRaisesRegex(ValueError, "Foreign"):
            evaluate(replace(self.data, events=(replace(e, event=replace(e.event, token=ContextToken("foreign", 1, 2))),)))

    def test_duplicate_sequence_rejected(self):
        with self.assertRaisesRegex(ValueError, "Nonmonotonic"):
            evaluate(replace(self.data, events=self.data.events * 2))

    def test_execution_never_proposed(self):
        o = evaluate(replace(self.data, request=Request(self.data.token, "execution")))
        self.assertEqual(o.scope_disposition, "UNSUPPORTED")
        self.assertFalse(o.scopes)
        self.assertNotIn("execution", [q[0] for q in o.question_order])

    def test_proposal_review_does_not_mutate(self):
        o = evaluate(self.data)
        s = o.scopes[0][0]
        self.assertEqual(review_scope(self.data, o, s.id), s)
        self.assertEqual(evaluate(self.data), o)

    def test_stale_review(self):
        o = evaluate(self.data)
        with self.assertRaisesRegex(ValueError, "Stale"):
            review_scope(replace(self.data, token=ContextToken("reference", 1, 3)), o, o.scopes[0][0].id)

    def test_forged_assessment(self):
        o = evaluate(self.data)
        s, score = o.scopes[0]
        with self.assertRaisesRegex(ValueError, "forged"):
            validate_output(self.data, replace(o, scopes=((replace(s, assessment="PASS"), score),)))

    def test_unadmitted_question(self):
        data = replace(self.data, questions=tuple(q for q in self.data.questions if q.id != "participation"))
        o = evaluate(data)
        self.assertEqual(o.scope_disposition, "QUESTION_NOT_ADMITTED")
        self.assertFalse(o.scopes)

    def test_demo_replay(self):
        report = run(SCOPES, QUESTIONS)
        self.assertEqual(report, run(SCOPES, QUESTIONS))
        for frames in report["journeys"].values():
            self.assertEqual(len(frames), 11)
            self.assertEqual(sum(f["previous_revision_rejected"] is True for f in frames), 10)
            self.assertEqual(frames[8]["output"]["scope_disposition"], "UNSUPPORTED")
            self.assertEqual(frames[-1]["output"]["status"], "DISABLED")
        html = render_report(report)
        embedded = html.split('<script id="report" type="application/json">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(embedded), json.loads(json.dumps(report)))


if __name__ == "__main__":
    unittest.main()
