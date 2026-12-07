"""Bounded deterministic scope proposals over caller-admitted observations."""
from dataclasses import asdict, dataclass
from hashlib import sha256
from itertools import combinations
import json
from math import isfinite
import re

from .contracts import ContextToken, EntityRef

SHA = re.compile(r"[0-9a-f]{64}")
QUESTIONS = {"participation", "compare", "projection", "association", "execution"}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def require_sha(value):
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise ValueError("Invalid SHA-256 identity")


@dataclass(frozen=True)
class Declaration:
    token: ContextToken
    key: str
    scenario_id: str
    scenario_sha: str
    title: str
    refs: tuple[EntityRef, ...] = ()


@dataclass(frozen=True)
class Result:
    token: ContextToken
    sha: str
    scenario_id: str
    scenario_sha: str
    title: str


@dataclass(frozen=True)
class Association:
    token: ContextToken
    sha: str
    result_sha: str
    scenario_id: str
    scenario_sha: str


@dataclass(frozen=True)
class Population:
    token: ContextToken
    known_entities: tuple[EntityRef, ...]
    declarations: tuple[Declaration, ...]
    results: tuple[Result, ...] = ()
    associations: tuple[Association, ...] = ()


@dataclass(frozen=True)
class Request:
    token: ContextToken
    question: str
    anchor: EntityRef | None = None
    declaration_keys: tuple[str, ...] = ()
    result_sha: str | None = None
    operands: tuple[str, ...] = ()


@dataclass(frozen=True)
class Scope:
    token: ContextToken
    question: str
    anchor: EntityRef | None
    declarations: tuple[str, ...]
    result_sha: str | None
    evidence_sha: str | None
    operands: tuple[str, ...]
    source_identities: tuple[tuple[str, str, str], ...]
    matching_declarations: int
    description: str
    authority: str
    coverage: str = "UNKNOWN"
    assessment: str = "UNAVAILABLE"

    @property
    def id(self):
        return digest(asdict(self))


@dataclass(frozen=True)
class Plan:
    disposition: str
    candidates: tuple[Scope, ...] = ()


def _index(items, key):
    index = {}
    for item in items:
        identity = key(item)
        if identity in index:
            raise ValueError("Duplicate or contradictory population identity")
        index[identity] = item
    return index


def _validate(pop, req):
    if pop.token != req.token:
        raise ValueError("Stale request context")
    if req.question not in QUESTIONS:
        raise ValueError("Unknown question")
    if len(pop.declarations) > 12 or len(pop.results) > 24 or len(pop.associations) > 48:
        raise ValueError("Population exceeds bounded laboratory capacity")
    for item in (*pop.declarations, *pop.results, *pop.associations):
        if item.token != pop.token:
            raise ValueError("Foreign or stale observation")
        require_sha(item.scenario_sha)
        if not item.scenario_id:
            raise ValueError("Missing scenario identity")
    for d in pop.declarations:
        if not d.key or not d.title:
            raise ValueError("Missing declaration identity")
    for r in pop.results:
        require_sha(r.sha)
    for a in pop.associations:
        require_sha(a.sha)
        require_sha(a.result_sha)
    # Reject duplicate exact source identities rather than treat aliases as independent operands.
    _index(pop.declarations, lambda d: (d.scenario_id, d.scenario_sha))
    ds = _index(pop.declarations, lambda d: d.key)
    rs = _index(pop.results, lambda r: r.sha)
    _index(pop.associations, lambda a: (a.sha, a.result_sha, a.scenario_id, a.scenario_sha))
    if len(set(req.declaration_keys)) != len(req.declaration_keys):
        raise ValueError("Duplicate requested declarations")
    if req.result_sha is not None:
        require_sha(req.result_sha)
    if req.result_sha is not None and req.question not in {"projection", "association"}:
        raise ValueError("Result qualifier not applicable")
    if req.operands and req.question != "compare":
        raise ValueError("Operands not applicable")
    return ds, rs


def generate(pop: Population, req: Request) -> Plan:
    ds, rs = _validate(pop, req)
    if req.question == "execution":
        return Plan("UNSUPPORTED")
    if req.anchor is not None and req.anchor not in pop.known_entities:
        return Plan("UNAVAILABLE")
    if any(key not in ds for key in (*req.declaration_keys, *req.operands)):
        return Plan("UNAVAILABLE")
    selected = tuple(sorted(req.declaration_keys or tuple(ds)))
    if not selected:
        return Plan("PENDING_BINDING")
    if req.question == "participation" and req.anchor is None:
        return Plan("PENDING_BINDING")
    if req.question == "compare" and req.operands and (
            len(req.operands) != 2 or len(set(req.operands)) != 2
            or not set(req.operands) <= set(selected)):
        return Plan("PENDING_BINDING")
    if req.result_sha is not None and req.result_sha not in rs:
        return Plan("NOT_LOADED")
    scopes = []

    def make(keys, result=None, evidence=None, operands=()):
        records = tuple(ds[k] for k in keys)
        matching = sum(req.anchor is not None and req.anchor in d.refs for d in records)
        authority = {"participation": "Core Scenario declarations",
                     "compare": "Core Scenario declarations",
                     "projection": "Result-owned projection accounting",
                     "association": "Retained evidence associations; no assessment"}[req.question]
        description = f"{req.question}: " + "; ".join(d.title for d in records)
        if req.question == "participation":
            description += f"; {matching} declaration(s) reference the selected subject; {len(keys)} declaration(s) in scope"
        if result:
            description += f"; Result: {result.title}"
        if evidence:
            description += "; exact retained evidence association"
        scopes.append(Scope(req.token, req.question, req.anchor, tuple(keys),
                            result.sha if result else None, evidence.sha if evidence else None,
                            tuple(operands), tuple((d.key, d.scenario_id, d.scenario_sha) for d in records),
                            matching, description, authority))

    if req.question == "participation":
        if req.declaration_keys:
            make(selected)
        else:
            for key in selected:
                make((key,))
            if len(selected) > 1:
                make(selected)
    elif req.question == "compare":
        if req.operands:
            make(req.operands, operands=req.operands)
        else:
            for pair in combinations(selected, 2):
                make(pair, operands=pair)
    else:
        if req.declaration_keys and len(selected) != 1:
            return Plan("PENDING_BINDING")
        candidate_results = (rs[req.result_sha],) if req.result_sha else tuple(rs.values())
        for key in selected:
            d = ds[key]
            for result in candidate_results:
                if (d.scenario_id, d.scenario_sha) != (result.scenario_id, result.scenario_sha):
                    continue
                if req.question == "projection":
                    make((key,), result)
                else:
                    for a in pop.associations:
                        if (a.result_sha, a.scenario_id, a.scenario_sha) == (
                                result.sha, d.scenario_id, d.scenario_sha):
                            make((key,), result, a)
    if not scopes:
        if req.result_sha and not any(
                (ds[k].scenario_id, ds[k].scenario_sha) ==
                (rs[req.result_sha].scenario_id, rs[req.result_sha].scenario_sha) for k in selected):
            return Plan("UNAVAILABLE")
        return Plan("NOT_LOADED" if req.question in {"projection", "association"} else "PENDING_BINDING")
    return Plan("PROPOSALS", tuple(sorted(scopes, key=lambda x: x.id)))


def validate_proposal(pop, req, proposal):
    current = generate(pop, req)
    if proposal not in current.candidates:
        raise ValueError("Stale or forged scope proposal")
    return proposal


def rank_scopes(pop, req, context, scorer=None):
    plan = generate(pop, req)
    if not plan.candidates:
        return plan, ()
    candidates = plan.candidates
    if scorer is None:
        # Exact reference match, then smallest justified candidate. No implicit breadth expansion.
        scores = [float((s.matching_declarations > 0) * 2 - len(s.declarations) * .01)
                  if s.question == "participation" else 0.0 for s in candidates]
    else:
        scores = scorer.score(context, tuple(s.description for s in candidates))
    if len(scores) != len(candidates) or any(not isfinite(s) for s in scores):
        raise ValueError("Invalid scope ranking scores")
    ordered = tuple(sorted(zip(candidates, scores, strict=True), key=lambda x: (-x[1], x[0].id)))
    for scope, _ in ordered:
        validate_proposal(pop, req, scope)
    return plan, ordered
