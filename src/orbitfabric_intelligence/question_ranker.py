"""Rank caller-admitted engineering questions without changing their readiness."""
from collections import Counter
from dataclasses import dataclass
from math import isfinite, log
import re
from typing import Protocol


@dataclass(frozen=True)
class Question:
    id: str
    text: str
    state: str


class Scorer(Protocol):
    def score(self, context: str, passages: tuple[str, ...]) -> list[float]:
        ...


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    def score(self, context, passages):
        docs = [Counter(tokens(p)) for p in passages]
        n = len(docs)
        if not n:
            return []
        lengths = [sum(d.values()) for d in docs]
        avg = sum(lengths) / n or 1
        query = set(tokens(context))
        result = []
        for doc, length in zip(docs, lengths):
            score = 0.0
            for term in sorted(query):
                df = sum(term in d for d in docs)
                tf = doc[term]
                idf = log(1 + (n - df + .5) / (df + .5))
                score += idf * tf * 2.2 / (tf + 1.2 * (.25 + .75 * length / avg))
            result.append(score)
        return result


def rank(context: str, candidates: tuple[Question, ...], scorer: Scorer):
    ids = [q.id for q in candidates]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate question ID")
    if any(q.state not in {"ready", "needs_binding", "unsupported"} for q in candidates):
        raise ValueError("Unknown admission state")
    admitted = tuple(q for q in candidates if q.state != "unsupported" and q.id != "execution")
    if not admitted:
        return []
    scores = scorer.score(context, tuple(q.text for q in admitted))
    if len(scores) != len(admitted) or any(not isfinite(s) for s in scores):
        raise ValueError("Invalid rank scores")
    return sorted(
        [{"id": q.id, "state": q.state, "score": float(s)}
         for q, s in zip(admitted, scores, strict=True)],
        key=lambda row: (-row["score"], row["id"]),
    )
