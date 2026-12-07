# LAB-00 contract notes

Status: provisional Python research contract v0. No wire protocol or production runtime chosen.

The current Studio investigation model already distinguishes an exact Anchor, a selected Question, explicit Scope and Result identity. Preserve those semantics. An Inspector selection is a signal, not an automatic Anchor change.

## Data flow

1. Studio or a replay fixture emits a typed InvestigationEvent with an exact context token and a monotonically increasing sequence within the session.
2. The deterministic caller supplies IntelligenceContext, including exact Anchor and admitted candidates. The candidate generator is future work.
3. An interchangeable IntelligenceBackend estimates intent and ranks candidate IDs. It never writes mission data or executes actions.
4. validate_response rejects stale tokens, unknown candidates, duplicate proposals and malformed scores. This is an envelope/admissibility check, NOT a substitute for authoritative Scope validation, source provenance verification or consent.
5. The caller maps accepted suggestions into presentation affordances. User choice controls Anchor, Question, Scope, navigation and actions. Missing bindings remain explicit.

## Observability

Intent weights declare their interpretation: model posterior or relative score. A normalized posterior is not necessarily calibrated. Rank scores are distinct from intent weights and must not be presented as probabilities. Backend identity and explanatory signal IDs are available for the optional Intelligence Monitor; explanations identify supplied signals, not proof of causal attribution.

## Limits

The context token binds mission session, generation and investigation revision. Event ordering, authoritative candidate admission, backend timeout/fallback, asynchronous cancellation, context resets and replay persistence remain integration/experiment work. Repeated or neutral events and Return require explicit evaluation in later gates. No live telemetry, spacecraft execution, fabricated facts or automatic changes to accepted Scope. No actual user traces in LAB-00.

Python dataclasses are a local experiment API. A future versioned serialization contract must be independently specified before Studio integration. Exact reference and candidate IDs are opaque and supplied by the deterministic caller.
