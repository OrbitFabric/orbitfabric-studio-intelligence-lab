# LAB-02 benchmark protocol v0.1

Frozen before executing the baseline comparison. Corpus: datasets/corpus-v0.1.json at e82289cc832c5138c306329c574b1004a18acec9. The dataset is small, synthetic and author-visible, not an independent blind test.

## Inputs and split

Use only event kind and generic lexical cues in the observed target text. No label, goal, tag, repository, trace ID, lineage, source ID or split enters the estimator. Do not match entire target IDs, product names or source-specific mapping names. Generic lexical features are provisional proxies for typed Studio entity/relationship metadata. Their design is informed by the development corpus and engineering semantics, not an independent feature-learning result.

Select weighted-history retention and abstention margin on development only. Validation is reported after selection, never used to change the selected configuration in this gate. Held-out is not evaluated in LAB-02 and must not be used to adjust feature rules or fit parameters.

## Algorithms

- Last-event: use the current informative observation only. Neutral observations yield equal scores and abstention.
- Weighted history: exponentially mix normalized informative observations and previous relative scores; neutral events retain previous state. Start uniform per trace.
- Shared feature extractor and tie handling. Relative scores are not probabilities. Abstain on ties or insufficient top-two margin. Return is neutral in v0.1, not a restored checkpoint; measure this limitation.

Grid: retention 0.25, 0.50, 0.75; margin 0.05, 0.10, 0.20 for both algorithms (last-event does not use retention). Choose by maximum selective utility (correct recommendation +1, incorrect -1, abstention 0) per event on development. Ties: fewer incorrect recommendations, then smaller margin, then smaller retention. These weights are provisional research preferences, not user preference estimates.

## Metrics

For each event, acceptable intent labels are a set, not a probability distribution. Report total events, correct/incorrect committed predictions, abstentions, coverage, selective accuracy, top-1 set hit rate (ties count as unresolved), ambiguity subset coverage, singleton subset coverage and utility. Report switch delay on transitions between successive different singleton labels, allowing intervening ambiguous labels; count from the new singleton onset to the first correct committed prediction within its segment. Report unresolved switches separately. Do not calculate calibration metrics on relative scores. Include per-trace diagnostics, not only aggregate metrics.

LAB-03 must compare on the same features and frozen evaluation definitions, with a predeclared selection procedure and retained config, before a single held-out evaluation. A more confident distribution is not sufficient evidence of superiority. Compare latency/resource cost in a separately specified experiment.

## Reproducibility

Standard-library Python 3.11+. No random sampling or network access at runtime. Benchmark output includes corpus SHA-256, protocol ID, selected parameters, counts and per-trace predictions. A local HTML monitor visualizes exactly these predictions, not live inference in Studio. No automatic changes to Anchor, Scope, mission or execution state.
