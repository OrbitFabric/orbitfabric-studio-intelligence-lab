"""LAB-03: select on development, evaluate only with frozen config."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path

from .baseline import Config, Estimator, FEATURE_VERSION, INTENTS, Observation
from .benchmark import ROOT, metrics, select
from .hmm import HMMConfig, HMMEstimator

PROTOCOL = "LAB-03-v0.1"
CORPUS_DIGEST = "bf75aa2750b45097793faa938a85d9bed71039c0f636de6660719a42c0cce45c"


def load_corpus(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != CORPUS_DIGEST:
        raise ValueError("Corpus digest mismatch")
    corpus = json.loads(raw)
    if tuple(corpus["intents"]) != INTENTS:
        raise ValueError("Intent vocabulary mismatch")
    return corpus["traces"]


def replay(trace, config):
    estimator = HMMEstimator(config) if isinstance(config, HMMConfig) else Estimator(config)
    rows = []
    for event, label in zip(trace["events"], trace["labels"], strict=True):
        if event["sequence"] != label["sequence"]:
            raise ValueError("Misaligned event and label")
        result = estimator.update(Observation(event["kind"], event["target"]))
        rows.append({"sequence": event["sequence"], "kind": event["kind"], "target": event["target"],
                     "acceptable_intents": label["acceptable_intents"], **result})
    return {"id": trace["id"], "rows": rows}


def evaluate(traces, config, split):
    selected = [t for t in traces if t["split"] == split]
    if not selected:
        raise ValueError("Empty split")
    runs = [replay(t, config) for t in selected]
    return {"metrics": metrics(runs), "traces": runs}


def select_hmm(traces):
    dev = [t for t in traces if t["split"] == "development"]
    grid = []
    for p in [.20, .50, .75, .90]:
        for s in [.40, .70, .90]:
            for m in [.05, .10, .20]:
                config = HMMConfig(p, s, m)
                grid.append((config, evaluate(dev, config, "development")["metrics"]))
    winner = max(grid, key=lambda x: (x[1]["utility"], -x[1]["incorrect"],
                                      -x[0].margin, -x[0].persistence, -x[0].emission_strength))
    return winner[0], [{"config": asdict(c), "metrics": m} for c, m in grid]


def selection(traces):
    dev = [t for t in traces if t["split"] == "development"]
    configs = {}
    grids = {}
    for algorithm in ("last_event", "weighted_history"):
        c, g = select(dev, algorithm)
        configs[algorithm] = asdict(c)
        grids[algorithm] = g
    c, g = select_hmm(dev)
    configs["hmm"] = asdict(c)
    grids["hmm"] = g
    return {"protocol": PROTOCOL, "corpus_sha256": CORPUS_DIGEST,
            "feature_version": FEATURE_VERSION, "configs": configs, "development_grids": grids}


def run_frozen(traces, frozen):
    # Verification compares development selection only, not validation or held-out.
    selected = selection(traces)
    if frozen != {key: selected[key] for key in ("protocol", "corpus_sha256", "feature_version", "configs")}:
        raise ValueError("Frozen configuration does not match development selection")
    report = {"protocol": PROTOCOL, "corpus_sha256": CORPUS_DIGEST,
              "feature_version": FEATURE_VERSION, "held_out": "RUN",
              "calibration": "NOT ASSESSED", "algorithms": {}}
    for name, values in frozen["configs"].items():
        config = HMMConfig(**values) if name == "hmm" else Config(**values)
        report["algorithms"][name] = {
            "config": values,
            **{split: evaluate(traces, config, split) for split in ("development", "validation", "held_out")},
        }
    utility = {name: result["held_out"]["metrics"]["utility"] for name, result in report["algorithms"].items()}
    report["disposition"] = ("EXPLORATORY_IMPROVEMENT" if utility["hmm"] > max(utility["last_event"], utility["weighted_history"])
                             else "NO_DEMONSTRATED_IMPROVEMENT")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--corpus", type=Path, default=ROOT / "datasets/corpus-v0.1.json")
    parser.add_argument("--selection-only", action="store_true")
    parser.add_argument("--frozen", type=Path, default=ROOT / "benchmarks/lab03-frozen.json")
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts/lab03-report.json")
    args = parser.parse_args()
    traces = load_corpus(args.corpus)
    if args.selection_only:
        report = selection(traces)
        print("FROZEN_CONFIGS", json.dumps(report["configs"], sort_keys=True))
    else:
        report = run_frozen(traces, json.loads(args.frozen.read_text(encoding="utf-8")))
        for name, result in report["algorithms"].items():
            print(name, json.dumps(result["config"], sort_keys=True))
            for split in ("development", "validation", "held_out"):
                print(split, json.dumps(result[split]["metrics"], sort_keys=True))
        print("Disposition:", report["disposition"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
