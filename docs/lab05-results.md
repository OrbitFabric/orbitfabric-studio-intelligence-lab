# LAB-05 initial Scope planning results

Source checkpoint: 4f6186a883198ac83dc957d1a648c1ef6e807e07.
Protocol: docs/scope-planning-protocol-v0.1.md.
Contract CI: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47807769362
Scope CI: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47807769185
Evidence: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47807769185/artifacts/16054348014
Artifact SHA-256: de4c18df5e7ee0ac23dc16e1584f18e0811dc6734a8d799b9341772ff35d7541.

76 standard-library tests on Python 3.11/3.12/3.13, all jobs green. Local CPU ONNX comparison succeeded in the separate Python 3.12 job.

17 authored cases: 9 with proposals (5 competitive, 4 single-candidate); 8 without proposals. All expected dispositions matched; no invalid proposal escaped in any ranker. This is a deterministic constraint enforced by the generator and revalidation, not a learned guarantee.

| Ranker | Competitive nDCG@3 | Competitive MRR | Competitive grade-2 top-1 | All positive nDCG@3 |
| --- | ---: | ---: | ---: | ---: |
| Structural | 0.742033 | 0.766667 | 1/5 | 0.856685 |
| BM25 | 0.964263 | 1.000000 | 4/5 | 0.980146 |
| MiniLM | 0.964263 | 1.000000 | 4/5 | 0.980146 |

Text ranking improves over the fixed structural baseline on these fixtures. MiniLM does not improve the aggregate metrics over BM25; keep BM25 as the simpler scope-ranking reference. These are exploratory results, not a statistical or production promotion claim. Cases overlap earlier source lineages and are not blind or independently authored.

The read-model population is synthetic and bounded, with selected exact reference subsets and fixture digests, not live Core exports or real evidence authentication. The generator assumes caller-admitted observations and does not verify actual accounting/artifact contents. Unknown mission-wide coverage and unavailable assessment are preserved. No runtime execution, semantic atom correspondence, transitive graph inference or actual Studio integration is established. Candidate descriptions are authored and limited. The current ranking uses fixed descriptions, not an actual user intent stream. No performance qualification.

Disposition: LAB-05 research PASS, deterministic admissibility and proposal generation retained for integration design, MiniLM scope ranking NOT PROMOTED. LAB-06 must reconcile the experimental interfaces with actual Studio contracts before any product implementation authorization.
