"""Evaluate admitted question ranking using frozen authored cases."""
import argparse
import hashlib
import json
from math import log2
from pathlib import Path
import platform
from time import perf_counter

from .benchmark import ROOT
from .question_ranker import BM25, Question, rank


def dcg(grades):
    return sum((2 ** g - 1) / log2(i + 2) for i, g in enumerate(grades[:3]))


def evaluate(corpus, scorer):
    questions = {q["id"]: q["text"] for q in corpus["questions"]}
    rows = []
    for case in corpus["cases"]:
        candidates = tuple(Question(c["id"], questions[c["id"]], c["state"]) for c in case["candidates"])
        start = perf_counter()
        ranking = rank(case["context"], candidates, scorer)
        latency = (perf_counter() - start) * 1000
        admitted = {q.id for q in candidates if q.state != "unsupported" and q.id != "execution"}
        grade = case["relevance"]
        ideal = dcg(sorted((grade[q] for q in admitted), reverse=True))
        actual = [grade[q["id"]] for q in ranking]
        rr = next((1 / (i + 1) for i, g in enumerate(actual) if g > 0), 0)
        rows.append({"id": case["id"], "split": case["split"], "ranking": ranking,
                     "relevance": grade, "latency_ms": latency,
                     "ndcg3": dcg(actual) / ideal if ideal else None,
                     "rr": rr if ideal else None,
                     "top1_grade2": int(bool(actual) and actual[0] == 2) if ideal else None,
                     "unsupported_escape": sum(q["id"] not in admitted for q in ranking),
                     "no_relevant": not bool(ideal)})
    summary = {}
    for split in ("development", "validation", "held_out"):
        part = [r for r in rows if r["split"] == split]
        relevant = [r for r in part if not r["no_relevant"]]
        summary[split] = {"cases": len(part), "no_relevant_cases": len(part) - len(relevant),
                          "ndcg3": sum(r["ndcg3"] for r in relevant) / len(relevant) if relevant else None,
                          "mrr": sum(r["rr"] for r in relevant) / len(relevant) if relevant else None,
                          "top1_grade2": sum(r["top1_grade2"] for r in relevant),
                          "relevant_cases": len(relevant),
                          "unsupported_escape": sum(r["unsupported_escape"] for r in part)}
    return {"summary": summary, "cases": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "datasets/question-ranking-v0.1.json")
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/lab04-report.json")
    args = parser.parse_args()
    raw = args.corpus.read_bytes()
    corpus = json.loads(raw)
    report = {"protocol": "LAB-04-v0.1", "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "python": platform.python_version(), "platform": platform.platform(),
              "bm25": evaluate(corpus, BM25()), "neural": "NOT RUN"}
    if args.model_dir:
        from .neural_ranker import LocalCrossEncoder
        from importlib.metadata import version
        model = LocalCrossEncoder(args.model_dir)
        report["neural"] = evaluate(corpus, model)
        report["model"] = {**model.metadata, "tokenizers": version("tokenizers")}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("BM25", json.dumps(report["bm25"]["summary"], sort_keys=True))
    print("NEURAL", json.dumps(report["neural"]["summary"] if isinstance(report["neural"], dict) else report["neural"], sort_keys=True))


if __name__ == "__main__":
    main()
