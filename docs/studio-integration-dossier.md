# LAB-06 Studio integration dossier

Status: experimental composition and proposal for REGIA review. No Studio product implementation authorized.

## Candidate architecture

Use Weighted History for intent, local MiniLM for advisory question ordering (BM25 fallback), deterministic Scope generation and validation, BM25 Scope ordering. Keep HMM and alternative rankers interchangeable research backends. No calibrated human intent probabilities. No inference backend owns engineering facts, execution consent or accepted investigation state.

The lab composition is synchronous and in-process Python. A future Studio integration should isolate optional inference outside the UI thread, use a versioned typed transport with strict validation and latest-context cancellation, bound requests and timeouts, and retain deterministic Studio behavior on disable/failure. Runtime transport and packaging remain undecided; do not introduce a mandatory Python service or modify Core.

## Source mapping (Studio main 5be85870290b75f27a2eac8cb7ef091088afcc3c)

- App.tsx: selectEntity, inspect, navigation and Return are distinct. Emit only explicit user-origin semantic interactions; programmatic hydration, focus and recommendation rendering are not independent intent observations. Do not equate inspection with Anchor change.
- InvestigationPanel.tsx: explicit question, Anchor, selected declaration keys, resultSha256, left/right Compare operands and investigation history are caller-owned. Question suggestions may be ranked without selection. An explicit question remains authoritative regardless of estimated intent.
- investigationModel.ts: observationKey, admitObservation, evaluateInvestigation and compareDeclarations govern exact identities, membership and answer disposition. Python lab keys and fixture references are not substitutes. Map actual Core atom references (domain plus ID), full declaration identity and accepted source generation. Reconcile aliases, missing qualifiers and selected vs candidate population. Scope membership and rendering focus remain separate. Existing selected scope is not silently narrowed or broadened.
- evidenceUnderstanding.ts: require exact Result digest and scenario lineage; distinguish retained association, projection accounting, observed behavior and assessment. The lab fixture cannot attest real artifact custody, accounting validity or Evidence Set association semantics. Revalidate against native producer models at acceptance.
- Scope proposals must not become accepted state until an explicit user action rechecks current revision and actual caller authority. Execution remains unsupported. Coverage UNKNOWN and assessment UNAVAILABLE are not promoted.
- Return: restore caller-owned investigation checkpoint and use its matching event prefix, or reset inference history. The lab resets on Return rather than claiming checkpoint restoration. Session or generation change invalidates old results.

## First product slice proposed

Existing InvestigationPanel and shared Inspector: optional ordered question suggestions; keep explicit choice, existing list and navigation available. Scope suggestions as separate cards/rows, with declaration names, exact identity/authority, missing bindings and coverage boundary. No automatic navigation or layout changes. Intelligence Monitor: compact toggle, backend/fallback status, relative intent scores, context signals, raw ranking scores labeled as relevance, and abstention/review status. Graph/list emphasis may be proposed only for already represented exact identities, after a separate mapping review; no graph rewriting in this gate.

The experiment assembles event filtering, intent replay, context summarization, question rank, explicit-question scope proposal and stale response validation. It does not answer Engineering Questions or execute operations. The ranker displays advisory ordering only, with no automatic top-question selection; no calibrated abstention threshold is claimed. Empty context or absent informative signal suppresses implicit recommendation. Explicit question planning remains possible without inferred intent. Neural failure falls back to lexical ordering; malformed population rejects rather than guesses. Transport exceptions, timeout, cancellation and OS isolation are future native integration tests.

## REGIA decision gate

Proposed first native slice after visual convergence is accepted: read-only suggestions and optional monitor using a pinned Studio revision. No SP5 or adaptive layout authorization. Before promotion require source mapping and negative contract tests, actual Core/Result/Evidence admission, native browser and desktop replay, disabled/offline and timeout behavior, stale response and Return tests, explicit user acceptance, performance budget on target machines, independent engineer evaluation and model/license/dependency review. Benchmark real investigation usefulness against deterministic navigation and retain negative findings. Current synthetic replay and CI are not native qualification. No external telemetry or remote inference. Do not interpret LAB-06 completion as product GO.
