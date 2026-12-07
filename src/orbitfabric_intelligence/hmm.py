"""Categorical five-state HMM for LAB-03; assumed, uncalibrated model."""
from dataclasses import dataclass
from math import isfinite

from .baseline import INTENTS, UNIFORM, Observation, decide, extract

N = len(INTENTS)
MASK_COUNT = (1 << N) - 1
MASKS_PER_STATE = 1 << (N - 1)


@dataclass(frozen=True)
class HMMConfig:
    persistence: float
    emission_strength: float
    margin: float
    algorithm: str = "hmm"

    def __post_init__(self):
        if self.algorithm != "hmm":
            raise ValueError("Invalid HMM algorithm")
        for value in (self.persistence, self.emission_strength, self.margin):
            if not isfinite(value) or not 0 <= value <= 1:
                raise ValueError("Invalid HMM parameter")
        if self.persistence == 1 or self.emission_strength == 1:
            raise ValueError("Degenerate transition/emission")


def transition(config, source, target):
    return config.persistence if source == target else (1 - config.persistence) / (N - 1)


def emission(config, mask, state):
    if not 1 <= mask <= MASK_COUNT or not 0 <= state < N:
        raise ValueError("Invalid observation or state")
    return ((1 - config.emission_strength) / MASK_COUNT
            + (config.emission_strength / MASKS_PER_STATE if mask & (1 << state) else 0))


class HMMEstimator:
    def __init__(self, config: HMMConfig):
        self.config = config
        self.posterior = UNIFORM

    def update(self, observation: Observation) -> dict:
        signal = extract(observation)
        mask = sum(1 << i for i, score in enumerate(signal.scores) if score > 0) if signal.informative else 0
        prior = self.posterior
        predicted = prior
        likelihoods = (1.0,) * N
        if mask:
            predicted = tuple(sum(prior[j] * transition(self.config, j, i) for j in range(N)) for i in range(N))
            likelihoods = tuple(emission(self.config, mask, i) for i in range(N))
            joint = tuple(a * b for a, b in zip(predicted, likelihoods))
            total = sum(joint)
            self.posterior = tuple(v / total for v in joint)
        return {
            "scores": dict(zip(INTENTS, self.posterior)),
            "weight_kind": "model_posterior",
            "prediction": decide(self.posterior, self.config.margin),
            "top1": decide(self.posterior, 0),
            "cues": list(signal.cues),
            "informative": signal.informative,
            "observation_mask": mask,
            "prior": dict(zip(INTENTS, prior)),
            "predicted_prior": dict(zip(INTENTS, predicted)),
            "likelihoods": dict(zip(INTENTS, likelihoods)),
        }
