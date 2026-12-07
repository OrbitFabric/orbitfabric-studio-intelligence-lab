"""Deterministic intent baselines. Scores are relative, not probabilities."""
from dataclasses import dataclass
import re

INTENTS = ("system", "operations", "verification", "integration", "data_product")
FEATURE_VERSION = "generic-lexical-v0.1"
UNIFORM = tuple(1 / len(INTENTS) for _ in INTENTS)

# Generic domain cues, not exact mission identifiers or labels.
CUES = {
    "system": {"rule", "allowed", "mode", "modes", "subsystem", "structure", "identity", "effects"},
    "operations": {"fault", "warning", "battery", "voltage", "power", "autonomy", "auto", "dispatch", "degraded", "pointing", "readiness", "conditions", "safe"},
    "verification": {"expect", "expected", "evidence", "verification", "verdict", "status", "inconclusive", "characterization", "runtime", "observed", "assessment", "passed", "failed"},
    "integration": {"adapter", "projection", "projected", "mapping", "profile", "dictionary", "generated", "native", "component", "dispatcher", "allocation", "topicid", "interface", "layout", "procedure"},
    "data_product": {"data", "histogram", "storage", "backlog", "pending", "bytes", "downlink", "capacity", "compression", "compress", "link"},
}


@dataclass(frozen=True)
class Observation:
    kind: str
    target: str


@dataclass(frozen=True)
class Signal:
    scores: tuple[float, ...]
    cues: tuple[str, ...]
    informative: bool


def extract(observation: Observation) -> Signal:
    if observation.kind == "investigation_returned":
        return Signal(UNIFORM, ("neutral_return",), False)
    # Split camelCase and punctuation; generic words only.
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", observation.target)
    words = set(re.findall(r"[a-z0-9]+", text.lower()))
    scores = [0.0] * len(INTENTS)
    cues = []
    for i, intent in enumerate(INTENTS):
        matches = sorted(words & CUES[intent])
        if matches:
            scores[i] += len(matches)
            cues.extend(f"{intent}:{word}" for word in matches)
    if observation.kind == "evidence_inspected":
        scores[2] += 2
        cues.append("event:evidence_inspected")
    elif observation.kind == "scenario_explored":
        scores[2] += 1
        cues.append("event:scenario_explored")
    total = sum(scores)
    return Signal(tuple(v / total for v in scores) if total else UNIFORM, tuple(cues), bool(total))


@dataclass(frozen=True)
class Config:
    algorithm: str
    retention: float
    margin: float

    def __post_init__(self):
        if self.algorithm not in {"last_event", "weighted_history"}:
            raise ValueError("Unknown algorithm")
        if not 0 <= self.retention < 1 or not 0 <= self.margin <= 1:
            raise ValueError("Invalid configuration")


def decide(scores: tuple[float, ...], margin: float) -> str | None:
    order = sorted(range(len(INTENTS)), key=lambda i: (-scores[i], i))
    delta = scores[order[0]] - scores[order[1]]
    return INTENTS[order[0]] if delta > 1e-12 and delta + 1e-12 >= margin else None


class Estimator:
    def __init__(self, config: Config):
        self.config = config
        self.scores = UNIFORM

    def update(self, observation: Observation) -> dict:
        signal = extract(observation)
        if self.config.algorithm == "last_event":
            self.scores = signal.scores
        elif signal.informative:
            r = self.config.retention
            self.scores = tuple(r * a + (1 - r) * b for a, b in zip(self.scores, signal.scores))
        return {
            "scores": dict(zip(INTENTS, self.scores)),
            "weight_kind": "relative_score",
            "prediction": decide(self.scores, self.config.margin),
            "top1": decide(self.scores, 0),
            "cues": list(signal.cues),
            "informative": signal.informative,
        }
