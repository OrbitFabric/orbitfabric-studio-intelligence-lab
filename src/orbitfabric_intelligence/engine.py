"""LAB-06 advisory composition. Never writes accepted investigation state."""
from dataclasses import dataclass
from math import isfinite

from .baseline import Config, Estimator, Observation, INTENTS, UNIFORM
from .contracts import ContextToken, InvestigationEvent, EventKind
from .question_ranker import BM25, Question, rank
from .scope_planner import Population, Request, Scope, generate, rank_scopes, validate_proposal

MAX_EVENTS = 64
QUESTION_IDS = {"participation", "projection", "association", "compare", "execution"}


@dataclass(frozen=True)
class SignalEvent:
    event: InvestigationEvent
    origin: str = "user"


@dataclass(frozen=True)
class EngineInput:
    token: ContextToken
    population: Population
    questions: tuple[Question, ...]
    events: tuple[SignalEvent, ...] = ()
    request: Request | None = None
    explicit_context: str = ""
    enabled: bool = True


@dataclass(frozen=True)
class EngineOutput:
    token: ContextToken
    status: str
    question_backend: str
    intent: tuple[tuple[str, float], ...]
    estimated_intent: str | None
    signals: tuple[tuple[int, tuple[str, ...]], ...]
    question_order: tuple[tuple[str, str, float], ...]
    question_disposition: str
    scope_disposition: str
    scopes: tuple[tuple[Scope, float], ...]
    explicit_question: str | None
    diagnostic: str = ""


def _validate_input(data):
    if data.population.token != data.token:
        raise ValueError("Stale population")
    if data.request is not None and data.request.token != data.token:
        raise ValueError("Stale explicit request")
    if len(data.events) > MAX_EVENTS:
        raise ValueError("Event history exceeds laboratory limit")
    previous = -1
    revision = -1
    for item in data.events:
        e = item.event
        if item.origin not in {"user", "programmatic", "recommendation"}:
            raise ValueError("Unknown event origin")
        if (e.token.session_id != data.token.session_id or e.token.generation != data.token.generation
                or e.token.revision > data.token.revision):
            raise ValueError("Foreign or future event")
        if e.sequence <= previous or e.token.revision < revision:
            raise ValueError("Nonmonotonic event history")
        previous, revision = e.sequence, e.token.revision
    ids = [q.id for q in data.questions]
    if len(set(ids)) != len(ids) or not set(ids) <= QUESTION_IDS:
        raise ValueError("Unknown or duplicate question")
    if any(q.state not in {"ready", "needs_binding", "unsupported"} for q in data.questions):
        raise ValueError("Invalid question state")
    if len(data.explicit_context) > 2048:
        raise ValueError("Context too large")


def evaluate(data: EngineInput, neural=None) -> EngineOutput:
    _validate_input(data)
    explicit = data.request.question if data.request else None
    empty = tuple(zip(INTENTS, UNIFORM))
    if not data.enabled:
        return EngineOutput(data.token, "DISABLED", "none", empty, None, (), (), "DISABLED",
                            "DISABLED", (), explicit)
    model = Estimator(Config("weighted_history", .25, .05))
    signals = []
    terms = []
    estimate = None
    weights = empty
    for item in data.events:
        e = item.event
        if item.origin != "user":
            continue
        if e.kind == EventKind.INVESTIGATION_RETURNED:
            model = Estimator(Config("weighted_history", .25, .05))
            signals, terms, estimate, weights = [], [], None, empty
            continue
        target = e.target_id or (e.subject.entity_id if e.subject else "")
        row = model.update(Observation(e.kind.value, target))
        weights = tuple(row["scores"].items())
        estimate = row["prediction"]
        if row["informative"]:
            signals.append((e.sequence, tuple(row["cues"])))
        terms.append(f"{e.kind.value}: {target}")
    # Input to ranking is derived from the actual replay prefix, not evaluation labels.
    context = " ".join(([f"Estimated investigative focus: {estimate.replace('_', ' ')}."] if estimate else [])
                       + terms[-8:] + ([data.explicit_context] if data.explicit_context.strip() else []))
    question_rows = []
    backend = "none"
    diagnostic = ""
    disposition = "NO_INFORMATIVE_CONTEXT"
    if signals or data.explicit_context.strip():
        backend = "minilm" if neural is not None else "bm25"
        try:
            question_rows = rank(context, data.questions, neural if neural is not None else BM25())
        except Exception as exc:
            if neural is None:
                raise
            backend = "bm25_fallback"
            diagnostic = f"Optional neural scoring failed: {type(exc).__name__}"
            question_rows = rank(context, data.questions, BM25())
        if not question_rows:
            disposition = "NO_ADMITTED_QUESTION"
        elif backend.startswith("bm25") and question_rows[0]["score"] <= 0:
            question_rows = []
            disposition = "NO_LEXICAL_SUPPORT"
        else:
            disposition = "ADVISORY_ORDER_ONLY"
    scope_disposition = "AWAIT_EXPLICIT_QUESTION"
    scopes = ()
    if data.request is not None:
        # Explicit request is never replaced by the suggested question.
        if explicit != "execution" and not any(q.id == explicit and q.state != "unsupported" for q in data.questions):
            scope_disposition = "QUESTION_NOT_ADMITTED"
        else:
            plan, scopes = rank_scopes(data.population, data.request, context, BM25())
            scope_disposition = plan.disposition
    output = EngineOutput(data.token, "DEGRADED" if diagnostic else "ACTIVE", backend, weights, estimate,
                          tuple(signals), tuple((r["id"], r["state"], r["score"]) for r in question_rows),
                          disposition, scope_disposition, scopes, explicit, diagnostic)
    return validate_output(data, output)


def validate_output(data, output):
    _validate_input(data)
    if tuple(k for k, _ in output.intent) != INTENTS or any(
            not isfinite(v) or not 0 <= v <= 1 for _, v in output.intent):
        raise ValueError("Invalid intent scores")
    if abs(sum(v for _, v in output.intent) - 1) > 1e-9:
        raise ValueError("Invalid intent normalization")
    if output.estimated_intent is not None and output.estimated_intent not in INTENTS:
        raise ValueError("Invalid estimated intent")
    valid_sequences = {item.event.sequence for item in data.events if item.origin == "user"}
    if any(seq not in valid_sequences for seq, _ in output.signals):
        raise ValueError("Invalid signal provenance")
    if output.token != data.token or output.explicit_question != (data.request.question if data.request else None):
        raise ValueError("Stale or mismatched response")
    if not data.enabled and (output.question_order or output.scopes):
        raise ValueError("Disabled inference emitted proposals")
    admitted = {q.id: q.state for q in data.questions if q.state != "unsupported" and q.id != "execution"}
    seen = set()
    for qid, state, score in output.question_order:
        if qid not in admitted or state != admitted[qid] or qid in seen or not isfinite(score):
            raise ValueError("Invalid question proposal")
        seen.add(qid)
    seen.clear()
    if output.scopes and data.request is None:
        raise ValueError("Scope without explicit question")
    if output.scopes and output.explicit_question not in admitted:
        raise ValueError("Scope question not admitted")
    for scope, score in output.scopes:
        if scope.id in seen or not isfinite(score):
            raise ValueError("Invalid scope ranking")
        validate_proposal(data.population, data.request, scope)
        seen.add(scope.id)
    return output


def review_scope(data, output, proposal_id):
    """Review exact proposal only; caller still owns explicit acceptance and native validation."""
    validate_output(data, output)
    if not data.enabled:
        raise ValueError("Inference disabled")
    for scope, _ in output.scopes:
        if scope.id == proposal_id:
            return validate_proposal(data.population, data.request, scope)
    raise ValueError("Unknown proposal")
