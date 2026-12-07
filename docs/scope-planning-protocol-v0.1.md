# LAB-05 Scope planning protocol v0.1

Frozen before evaluating the scope ranking comparison. This is a bounded laboratory proof, not an implementation of Studio or Core. Source semantics are derived from Studio investigationModel.ts at 5be85870290b75f27a2eac8cb7ef091088afcc3c and Core conformance fixtures at 5196e128974510b4cbd3bcd89ea971ff2b68301b.

## Semantic boundary

Scope is an answer-validity boundary, not a graph filter. A candidate is a proposal, never an accepted scope. The caller owns session/generation/revision, known exact entity references and admitted loaded declarations, results and evidence association metadata. Fixture digests other than explicitly attributed source identities are synthetic test identities, not actual artifact checksums. No cryptographic authentication of upstream content is performed here.

Participation: generate singleton declaration scopes and an all-admitted declaration scope, including zero-match cases. Match anchor by exact domain and ID, not text. Compare: two distinct declaration identities in the same context; ordered operands if explicitly supplied, otherwise canonical pair ordering. Projection: one declaration and one loaded exact Result bound to its scenario ID and source SHA-256. Association: additionally an admitted Evidence Set binding for the exact Result and scenario. Execution is unsupported. Missing bindings produce no ready proposal, with an explicit disposition. All candidates retain UNKNOWN mission-wide coverage and UNAVAILABLE assessment. Reject foreign contexts and contradictory duplicates; stale or forged proposals fail re-materialization. Do not equate projection success or association with runtime proof.

The planner uses an intentionally bounded population (max 12 declarations, 24 results, 48 evidence records). Excess is rejected, not silently truncated. Participation uses exact-reference adjacency from caller-supplied declaration atoms, not graph proximity. No semantic atom correspondence, transitive relationship inference or full mission materialization. Explicit operands/result/declaration qualifiers constrain candidate generation; the accepted scope is never automatically mutated.

## Ranking experiment

Compare a fixed structural baseline (explicit request qualifiers are enforced by generation, exact anchor match and scope size for participation; canonical ID tie-break otherwise), BM25 and the same frozen local MiniLM cross-encoder as LAB-04. The optional text scorers see the same authored context and deterministic candidate descriptions; no labels or split IDs. All score backends order only materialized candidates. Reject malformed or nonfinite score vectors. Text ranking has no authority over validity. No fitting or tuning. Grade labels are synthetic, defined by exact expected candidate bindings. Report nDCG@3, top-1 relevant, MRR and invalid proposal escape count; negative cases with no candidate are counted separately. No statistical superiority or user usefulness claims.

Scope cases use new task formulations and synthetic read-model fixtures; source families overlap earlier research. Not blind and not independent across milestones. Report all cases, exact source pins, configuration and limitations. Model acquisition is separate from local inference. No new native source execution or Studio integration. Product authorization remains separate.
