# LAB-06 laboratory composition results

Source checkpoint: 363cd26f99acb03a99cfd2b1b42a938f398bd69d.
Contract CI: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47808803937
Composition CI: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47808803867
Evidence: https://github.com/OrbitFabric/orbitfabric-studio-intelligence-lab/actions/runs/47808803867/artifacts/16052999386
Artifact SHA-256: 6aac7119adff01579dc2b6ab07820c1b41b09ad6e4f30768eff11098be02339a.

92 standard-library tests per Python 3.11/3.12/3.13 environment passed. Separate local CPU ONNX composition job passed.

| Replay | Frames | Exact proposal reviews | Previous-revision rejections | Injected scoring fallbacks |
| --- | ---: | ---: | ---: | ---: |
| BM25 local | 11 | 8 | 10 | 0 |
| Injected neural failure | 11 | 8 | 10 | 8 |
| MiniLM local | 11 | 8 | 10 | 0 |

All replays preserve explicit question choice; unsupported execution generates no Scope. Initial absence of informative context suppresses implicit recommendations. Programmatic events do not affect inference. Return resets inference; disabling produces no suggestions. Reviews revalidate lab proposals without accepting or changing investigation state.

The 33 frames are three executions of one authored journey, not 33 independent user observations. Scope reviews and stale rejections are repeated per backend. The report and HTML are generated from actual Python output. HTML browser interaction was not exercised; tests validate embedded report fidelity. The lab tests scoring failure, not model initialization failure, OS process timeout or cancellation. No real producer authority, native read-model integration, calibrated question abstention, native Return checkpoint restore, resource qualification or independent human usefulness is established. Ready/needs-binding metadata is caller-supplied. Lab input identity, not upstream artifact authenticity, is checked. No accepted Scope mutation or execution is implemented.

Disposition: LAB-06 laboratory composition PASS; REGIA integration dossier ready for review; product integration NOT AUTHORIZED. See docs/studio-integration-dossier.md for the proposed next bounded native slice.
