# Intelligence Lab Roadmap

Status: experimental foundation. No product implementation or release authorization.

| Gate | Deliverable | Exit criterion |
| --- | --- | --- |
| LAB-00 | Repository, typed contracts, tests, CI | Initial source published; contract tests and CI verified; limitations recorded |
| LAB-01 | Multi-source investigative traces | Pinned Reference Mission, Engineering Stories, adapter and Core sources; explicit intent labels, ambiguity and intent changes; synthetic versus human traces distinguished; lineage-disjoint development, validation and held-out traces |
| LAB-02 | Deterministic reference baseline | Last-event and tuned weighted-history baselines; reproducible metrics and test vectors |
| LAB-03 | Sequential probabilistic intent estimation | Compare HMM/Bayesian approaches against LAB-02 on held-out traces; report accuracy, switch delay, abstention, calibration limits and failures |
| LAB-04 | Question ranking | Compare deterministic ranker with local ML reranker on admitted questions; report ranking quality, latency, resource costs and invalid suggestions |
| LAB-05 | Scope planning | Rank deterministic Scope candidates; test missing qualifiers, provenance, scope breadth, unsupported answers and stale context |
| LAB-06 | Studio integration dossier | Define adapter/response mapping for existing graphs, lists, questions and optional Intelligence Monitor; qualify fallback, session isolation and user control; request separate REGIA approval |

The immediate objective is Intelligent Responsive Studio using existing UI components. Adaptive composition of layouts and tools is deferred. LAB-00 to LAB-06 are laboratory gates, not changes to the governing Studio roadmap.

## Evaluation discipline

Freeze evaluation criteria before fitting models. Do not select thresholds on the final hold-out set. Compare against strong deterministic baselines; synthetic results cannot establish real engineer usefulness. Record exact code, data, configuration, model and environment versions, seeds where relevant, metrics and negative findings. Reuse QS-01 concepts and negative evidence rather than requalifying historical work without cause.

Stop at each gate for review. No changes to Studio, Core, Reference Mission or Architecture Lab are authorized by this roadmap.
