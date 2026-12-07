"""Replay authored Scope requests against the same candidate generator."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import platform

from .benchmark import ROOT
from .contracts import ContextToken, EntityRef
from .question_benchmark import dcg
from .question_ranker import BM25
from .scope_planner import (
    Association, Declaration, Population, Request, Result, rank_scopes,
)


def load_population(data, token):
    return Population(token, tuple(EntityRef(**x) for x in data["known_entities"]),
                      tuple(Declaration(token, **{**d, "refs": tuple(EntityRef(**x) for x in d["refs"])})
                            for d in data["declarations"]),
                      tuple(Result(token, **r) for r in data["results"]),
                      tuple(Association(token, **a) for a in data["associations"]))


def load_request(data, token):
    values = dict(data)
    if values.get("anchor"):
        values["anchor"] = EntityRef(**values["anchor"])
    for key in ("declaration_keys", "operands"):
        if key in values:
            values[key] = tuple(values[key])
    return Request(token, **values)


def grade(scope, labels):
    return max((g["grade"] for g in labels
                if tuple(g["declarations"]) == scope.declarations
                and g["result_sha"] == scope.result_sha and g["evidence_sha"] == scope.evidence_sha), default=0)


def evaluate(corpus, scorer=None):
    rows = []
    for case in corpus["cases"]:
        token = ContextToken(case["population"], 1, 1)
        pop = load_population(corpus["populations"][case["population"]], token)
        request = load_request(case["request"], token)
        plan, ranked = rank_scopes(pop, request, case["context"], scorer)
        if plan.disposition != case["expected"]:
            raise ValueError(f"Unexpected disposition: {case['id']}")
        grades = [grade(s, case["grades"]) for s, _ in ranked]
        # Check that every positive label resolves to a materialized proposal.
        for label in case["grades"]:
            if not any(grade(s, [label]) > 0 for s in plan.candidates):
                raise ValueError(f"Unmaterialized expected scope: {case['id']}")
        ideal = dcg(sorted(grades, reverse=True))
        rr = next((1 / (i + 1) for i, g in enumerate(grades) if g > 0), 0)
        rows.append({"id": case["id"], "disposition": plan.disposition, "candidates": len(plan.candidates),
                     "ndcg3": dcg(grades) / ideal if ideal else None, "rr": rr if ideal else None,
                     "top1_grade2": int(bool(grades) and grades[0] == 2) if ideal else None,
                     "invalid_escape": sum(s not in plan.candidates for s, _ in ranked),
                     "ranking": [{"id": s.id, "score": float(score), "grade": g, **asdict(s)}
                                 for (s, score), g in zip(ranked, grades, strict=True)]})
    positives = [r for r in rows if r["ndcg3"] is not None]
    competitive = [r for r in positives if r["candidates"] > 1]

    def summary(part):
        n = len(part)
        return {"cases": n, "ndcg3": sum(r["ndcg3"] for r in part) / n if n else None,
                "mrr": sum(r["rr"] for r in part) / n if n else None,
                "top1_grade2": sum(r["top1_grade2"] for r in part)}

    return {"summary": {"all_cases": len(rows), "negative_cases": sum(not r["candidates"] for r in rows),
                        "invalid_escape": sum(r["invalid_escape"] for r in rows),
                        "positive": summary(positives), "competitive": summary(competitive)},
            "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "datasets/scope-planning-v0.1.json")
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/lab05-report.json")
    args = parser.parse_args()
    raw = args.corpus.read_bytes()
    corpus = json.loads(raw)
    report = {"protocol": "LAB-05-v0.1", "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "python": platform.python_version(), "platform": platform.platform(),
              "structural": evaluate(corpus), "bm25": evaluate(corpus, BM25()), "neural": "NOT RUN"}
    if args.model_dir:
        from .neural_ranker import LocalCrossEncoder
        model = LocalCrossEncoder(args.model_dir)
        report["neural"] = evaluate(corpus, model)
        report["model"] = model.metadata
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for key in ("structural", "bm25", "neural"):
        value = report[key]
        print(key.upper(), json.dumps(value["summary"] if isinstance(value, dict) else value, sort_keys=True))


if __name__ == "__main__":
    main()
