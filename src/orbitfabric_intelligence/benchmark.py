"""LAB-02 baseline evaluation. No held-out evaluation in this module."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path

from .baseline import Config, Estimator, FEATURE_VERSION, INTENTS, Observation

PROTOCOL = "LAB-02-v0.1"
ROOT = Path(__file__).resolve().parents[2]


def replay(trace, config):
    estimator = Estimator(config)
    rows = []
    for event, label in zip(trace["events"], trace["labels"], strict=True):
        if event["sequence"] != label["sequence"]:
            raise ValueError("Misaligned event and label")
        result = estimator.update(Observation(event["kind"], event["target"]))
        rows.append({"sequence": event["sequence"], "kind": event["kind"], "target": event["target"],
                     "acceptable_intents": label["acceptable_intents"], **result})
    return {"id": trace["id"], "rows": rows}


def metrics(replays):
    rows = [row for trace in replays for row in trace["rows"]]
    n = len(rows)
    correct = sum(row["prediction"] in row["acceptable_intents"] for row in rows)
    committed = sum(row["prediction"] is not None for row in rows)
    incorrect = committed - correct
    ambiguous = [row for row in rows if len(row["acceptable_intents"]) > 1]
    singleton = [row for row in rows if len(row["acceptable_intents"]) == 1]

    def ratio(a, b):
        return a / b if b else None

    delays = []
    unresolved = 0
    switches = 0
    for trace in replays:
        rr = trace["rows"]
        previous = None
        onsets = []
        for i, row in enumerate(rr):
            labels = row["acceptable_intents"]
            if len(labels) == 1 and labels[0] != previous:
                onsets.append((i, labels[0], previous is not None))
                previous = labels[0]
        for j, (start, intent, is_switch) in enumerate(onsets):
            if not is_switch:
                continue
            switches += 1
            end = onsets[j + 1][0] if j + 1 < len(onsets) else len(rr)
            delay = next((i - start for i in range(start, end)
                          if rr[i]["prediction"] == intent), None)
            if delay is None:
                unresolved += 1
            else:
                delays.append(delay)
    return {
        "events": n, "correct": correct, "incorrect": incorrect,
        "abstained": n - committed, "coverage": ratio(committed, n),
        "selective_accuracy": ratio(correct, committed),
        "top1_set_hit_rate": ratio(sum(r["top1"] in r["acceptable_intents"] for r in rows), n),
        "ambiguous_events": len(ambiguous),
        "ambiguous_coverage": ratio(sum(r["prediction"] is not None for r in ambiguous), len(ambiguous)),
        "singleton_events": len(singleton),
        "singleton_coverage": ratio(sum(r["prediction"] is not None for r in singleton), len(singleton)),
        "utility": ratio(correct - incorrect, n),
        "switches": switches, "resolved_switches": len(delays),
        "unresolved_switches": unresolved, "switch_delays_events": delays,
        "mean_resolved_switch_delay": ratio(sum(delays), len(delays)),
    }


def evaluate(traces, config, split):
    if split not in {"development", "validation"}:
        raise ValueError("LAB-02 excludes held-out evaluation")
    selected = [t for t in traces if t["split"] == split]
    if not selected:
        raise ValueError("Empty split")
    runs = [replay(t, config) for t in selected]
    return {"metrics": metrics(runs), "traces": runs}


def select(traces, algorithm):
    grid = [Config(algorithm, r, m)
            for r in ([0] if algorithm == "last_event" else [.25, .50, .75])
            for m in [.05, .10, .20]]
    ranked = []
    for config in grid:
        result = evaluate(traces, config, "development")["metrics"]
        ranked.append((config, result))
    winner = max(ranked, key=lambda x: (x[1]["utility"], -x[1]["incorrect"],
                                        -x[0].margin, -x[0].retention))
    return winner[0], [{"config": asdict(c), "metrics": m} for c, m in ranked]


def run(path):
    raw = Path(path).read_bytes()
    corpus = json.loads(raw)
    if tuple(corpus["intents"]) != INTENTS:
        raise ValueError("Unexpected intent vocabulary")
    traces = corpus["traces"]
    report = {"protocol": PROTOCOL, "feature_version": FEATURE_VERSION,
              "corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "weight_kind": "relative_score", "held_out": "NOT RUN", "algorithms": {}}
    for algorithm in ("last_event", "weighted_history"):
        config, grid = select(traces, algorithm)
        report["algorithms"][algorithm] = {
            "config": asdict(config), "development_grid": grid,
            "development": evaluate(traces, config, "development"),
            "validation": evaluate(traces, config, "validation"),
        }
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "datasets/corpus-v0.1.json")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/lab02-report.json")
    args = parser.parse_args()
    report = run(args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print("Protocol:", report["protocol"], "Corpus SHA-256:", report["corpus_sha256"])
    for name, result in report["algorithms"].items():
        print(name, json.dumps(result["config"], sort_keys=True))
        for split in ("development", "validation"):
            print(split, json.dumps(result[split]["metrics"], sort_keys=True))
    print("Held-out: NOT RUN")


if __name__ == "__main__":
    main()
