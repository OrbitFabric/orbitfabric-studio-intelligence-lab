# Intelligence Lab status

Updated 2026-12-07. Research lane governed by [Architecture Lab #203 activation](https://github.com/OrbitFabric/OrbitFabric-Architecture-Lab/issues/203#issuecomment-7479498753).

| Gate | State |
| --- | --- |
| LAB-00 | PASS, foundation |
| LAB-01 | PASS, multi-source synthetic corpus |
| LAB-02 | PASS, deterministic baselines |
| LAB-03 | Research PASS; HMM NOT PROMOTED |
| LAB-04 | Initial comparison PASS; MiniLM exploratory improvement; NOT PROMOTED |
| LAB-05 | Research PASS; bounded Scope generation and ranking; neural advantage NOT DEMONSTRATED |
| LAB-06 | Laboratory composition PASS; native product integration NOT AUTHORIZED |

Latest experimental checkpoint: [LAB-06](https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/tree/363cd26f99acb03a99cfd2b1b42a938f398bd69d), [contract CI](https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47808803937), [composition CI](https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47808803867), [results](docs/lab06-results.md), [integration dossier](docs/studio-integration-dossier.md).

Candidate composition: Weighted History, optional MiniLM question ranking with BM25 scoring-failure fallback, deterministic Scope generation/validation and BM25 Scope ordering. No model is production-qualified.

Next: REGIA review of the proposed first native slice after visual convergence acceptance. No automatic product GO. Native read-model and transport mapping, disabled/offline and timeout behavior, actual artifact authority, Return restoration, computational budget, independently authored user evaluation and model/license/dependency review remain pending. The offline cockpit is a replay viewer, not a live Studio interface. Detailed evidence stays in this repository.
