# LAB-04 initial comparison results

Source checkpoint: a426b68ca27e56117ab683a0c72f036401160578.
Protocol: docs/question-ranking-protocol-v0.1.md.
Contract CI: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47803636357
Neural CI: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47803636282
Retained evidence: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47803636282/artifacts/16053235474
Artifact SHA-256: 951016baa4a09d3955dac5f421b9d97363e36bcf3a17d71cb24d337e038e3611.

58 standard-library tests on Python 3.11/3.12/3.13, all jobs green. Local CPU ONNX model acquisition and inference ran successfully in the separate Python 3.12 job. No remote inference API.

| Split | Cases | Relevant cases | BM25 nDCG@3 | MiniLM nDCG@3 | BM25 MRR | MiniLM MRR | Grade-2 top-1 BM25 / MiniLM |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Development | 5 | 4 | 0.657369 | 0.759015 | 0.625 | 0.750 | 1 / 2 |
| Validation | 3 | 2 | 0.637706 | 0.829501 | 1.000 | 0.750 | 1 / 1 |
| Held-out | 6 | 5 | 0.680173 | 0.734304 | 0.666667 | 0.800 | 2 / 2 |

Unsupported escape: zero for both rankers in all splits. Admission is deterministic and tested, not a learned property. Each split has one case with no relevant admitted question. The ranker still emits an ordering in these cases; no abstention policy is established. The cross-mission Compare request is excluded by fixture admission; a partial participation question remains grade 1, so a grade-2 top-1 is not attainable in that case.

The neural model improves the primary ranking metric on every split and MRR on held-out, but validation MRR decreases and held-out grade-2 top-1 does not improve. Results are small, synthetic, authored and visible; no statistical generalization, calibrated confidence or engineer usefulness claim. BM25 is an untuned fixed lexical baseline; no comparison against stronger semantic or hybrid rankers. Context strings and readiness fixtures are hypothetical, not extracted from a live Studio session. The report retains individual scoring timings and model hashes; latency and resource suitability are not yet qualified. No browser or Studio integration test. No production model promotion.

Disposition: initial comparative experiment PASS, exploratory improvement, candidate retained, NOT PROMOTED. Do not tune against these held-out cases; use fresh independently authored cases for future evaluation. Model files are acquired from the pinned revision and not committed; top-level dependency pins are not a complete transitive lock.
