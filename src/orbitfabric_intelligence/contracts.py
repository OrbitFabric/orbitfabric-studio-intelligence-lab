"""Provisional LAB-00 in-process contracts.

Candidate admission and authoritative materialization belong to the caller.
This module checks response envelopes, not mission truth or execution consent.
"""
from dataclasses import dataclass
from enum import StrEnum
from math import isclose, isfinite
from typing import Protocol


def _nonempty(value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Expected nonempty identifier")


def _counter(value: int) -> None:
    if type(value) is not int or value < 0:
        raise ValueError("Expected nonnegative integer")


def _unit(value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Expected numeric weight")
    if not isfinite(value) or not 0 <= value <= 1:
        raise ValueError("Weight outside [0, 1]")


@dataclass(frozen=True, slots=True)
class ContextToken:
    session_id: str
    generation: int
    revision: int

    def __post_init__(self) -> None:
        _nonempty(self.session_id)
        _counter(self.generation)
        _counter(self.revision)


@dataclass(frozen=True, slots=True)
class EntityRef:
    domain: str
    entity_id: str

    def __post_init__(self) -> None:
        _nonempty(self.domain)
        _nonempty(self.entity_id)


class EventKind(StrEnum):
    SUBJECT_SELECTED = "subject_selected"
    ENTITY_INSPECTED = "entity_inspected"
    RELATIONSHIP_FOLLOWED = "relationship_followed"
    QUESTION_SELECTED = "question_selected"
    SCENARIO_EXPLORED = "scenario_explored"
    EVIDENCE_INSPECTED = "evidence_inspected"
    SCOPE_REFINED = "scope_refined"
    INVESTIGATION_RETURNED = "investigation_returned"


@dataclass(frozen=True, slots=True)
class InvestigationEvent:
    token: ContextToken
    sequence: int
    kind: EventKind
    subject: EntityRef | None = None
    target_id: str | None = None

    def __post_init__(self) -> None:
        _counter(self.sequence)
        if not isinstance(self.kind, EventKind):
            raise ValueError("Unknown event kind")
        if self.target_id is not None:
            _nonempty(self.target_id)


class CandidateKind(StrEnum):
    QUESTION = "question"
    SCOPE = "scope"
    FOCUS = "focus"


class Readiness(StrEnum):
    READY = "ready"
    NEEDS_BINDING = "needs_binding"


@dataclass(frozen=True, slots=True)
class Candidate:
    candidate_id: str
    kind: CandidateKind
    authority_refs: tuple[str, ...]
    readiness: Readiness = Readiness.READY

    def __post_init__(self) -> None:
        _nonempty(self.candidate_id)
        if not isinstance(self.kind, CandidateKind) or not isinstance(self.readiness, Readiness):
            raise ValueError("Invalid candidate kind or readiness")
        if not self.authority_refs:
            raise ValueError("Candidate needs caller-supplied authority references")
        for ref in self.authority_refs:
            _nonempty(ref)


@dataclass(frozen=True, slots=True)
class IntelligenceContext:
    token: ContextToken
    candidates: tuple[Candidate, ...] = ()
    anchor: EntityRef | None = None
    explicit_question_id: str | None = None
    scope_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        ids = [candidate.candidate_id for candidate in self.candidates]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate candidate ID")
        if self.explicit_question_id is not None:
            _nonempty(self.explicit_question_id)
        for scope_id in self.scope_ids:
            _nonempty(scope_id)


class WeightKind(StrEnum):
    MODEL_POSTERIOR = "model_posterior"
    RELATIVE_SCORE = "relative_score"


@dataclass(frozen=True, slots=True)
class IntentWeight:
    intent_id: str
    weight: float

    def __post_init__(self) -> None:
        _nonempty(self.intent_id)
        _unit(self.weight)


@dataclass(frozen=True, slots=True)
class Suggestion:
    candidate_id: str
    relevance: float

    def __post_init__(self) -> None:
        _nonempty(self.candidate_id)
        _unit(self.relevance)


@dataclass(frozen=True, slots=True)
class IntelligenceResponse:
    token: ContextToken
    backend_id: str
    weight_kind: WeightKind
    intent_weights: tuple[IntentWeight, ...] = ()
    suggestions: tuple[Suggestion, ...] = ()
    signal_sequences: tuple[int, ...] = ()

    def __post_init__(self) -> None:
        _nonempty(self.backend_id)
        if not isinstance(self.weight_kind, WeightKind):
            raise ValueError("Unknown weight kind")
        ids = [item.intent_id for item in self.intent_weights]
        if len(set(ids)) != len(ids):
            raise ValueError("Duplicate intent")
        if self.intent_weights and self.weight_kind == WeightKind.MODEL_POSTERIOR:
            if not isclose(sum(item.weight for item in self.intent_weights), 1.0, abs_tol=1e-9):
                raise ValueError("Model posterior must sum to one")
        for sequence in self.signal_sequences:
            _counter(sequence)


class IntelligenceBackend(Protocol):
    def evaluate(
        self, context: IntelligenceContext, events: tuple[InvestigationEvent, ...]
    ) -> IntelligenceResponse:
        """Return optional recommendations; never mutate caller state."""
        ...


def validate_response(
    context: IntelligenceContext,
    response: IntelligenceResponse,
    events: tuple[InvestigationEvent, ...] = (),
) -> IntelligenceResponse:
    """Reject stale or unadmitted suggestions. No source/consent verification."""
    if context.token != response.token:
        raise ValueError("Stale response context")
    permitted = {candidate.candidate_id for candidate in context.candidates}
    seen: set[str] = set()
    for suggestion in response.suggestions:
        if suggestion.candidate_id not in permitted:
            raise ValueError("Unadmitted candidate")
        if suggestion.candidate_id in seen:
            raise ValueError("Duplicate suggestion")
        seen.add(suggestion.candidate_id)
    valid_signals = set()
    for event in events:
        if (event.token.session_id != context.token.session_id
                or event.token.generation != context.token.generation
                or event.token.revision > context.token.revision):
            raise ValueError("Foreign or future event context")
        if event.sequence in valid_signals:
            raise ValueError("Duplicate event sequence")
        valid_signals.add(event.sequence)
    if not set(response.signal_sequences) <= valid_signals:
        raise ValueError("Unknown explanation signal")
    return response
