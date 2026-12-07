# Experiments

## LAB-02: deterministic intent estimation

From a repository checkout, with Python 3.11+:

    PYTHONPATH=src python -m orbitfabric_intelligence.benchmark
    PYTHONPATH=src python -m orbitfabric_intelligence.monitor

Open artifacts/lab02-monitor.html in a browser. Select algorithm, split and trace; step through the observations. No server, no external scripts and no runtime dependencies. The monitor displays the actual benchmark output, not simulated presentation values.

The report is deterministic for the pinned corpus and code. GitHub Actions retains the report and HTML as an artifact for Python 3.12. Browser interaction is not validated by the Python unit tests; those verify generation and embedded report fidelity.

See docs/benchmark-protocol-v0.1.md for the frozen selection and evaluation rules. Held-out is NOT RUN in this gate.

## LAB-03: HMM comparison

    PYTHONPATH=src python -m orbitfabric_intelligence.probabilistic_benchmark --selection-only --output artifacts/lab03-selection.json
    PYTHONPATH=src python -m orbitfabric_intelligence.probabilistic_benchmark
    PYTHONPATH=src python -m orbitfabric_intelligence.monitor --report artifacts/lab03-report.json --output artifacts/lab03-monitor.html

The frozen configuration is in benchmarks/lab03-frozen.json. The report compares all three estimators across development, validation and held-out traces. Open artifacts/lab03-monitor.html for replay. The HMM produces model posteriors conditional on its hypothesized parameters, not calibrated probabilities of actual engineer intent.

## LAB-04: question ranking

Baseline only (standard library):

    PYTHONPATH=src python -m orbitfabric_intelligence.question_benchmark

Optional local neural backend (Python 3.12, CPU):

    python -m pip install -r experiments/requirements-lab04.txt
    PYTHONPATH=src python experiments/acquire_lab04_model.py artifacts/model
    PYTHONPATH=src python -m orbitfabric_intelligence.question_benchmark --model-dir artifacts/model

The acquisition step requires network access. Inference uses only local ONNX and tokenizer files; no remote inference API. Output: artifacts/lab04-report.json. No model weights are committed. See docs/question-ranking-protocol-v0.1.md. Exact runtime dependency pins are top-level, not a fully locked transitive environment. 

## LAB-05: bounded Scope planning

    PYTHONPATH=src python -m orbitfabric_intelligence.scope_benchmark

Optional neural comparison with the same local model already acquired for LAB-04:

    PYTHONPATH=src python -m orbitfabric_intelligence.scope_benchmark --model-dir artifacts/model

The report retains candidate identities, authority and coverage boundaries, readiness dispositions, relevance grades and per-case ranking. Competitive cases (more than one candidate) are reported separately from trivial single-candidate cases. See docs/scope-planning-protocol-v0.1.md. This is a synthetic laboratory read model, not native Studio or Core validation.

## LAB-06: integrated experimental engine

    PYTHONPATH=src python -m orbitfabric_intelligence.integration_demo

Optional local neural backend using the previously acquired LAB-04 model:

    PYTHONPATH=src python -m orbitfabric_intelligence.integration_demo --model-dir artifacts/model

Open artifacts/lab06-cockpit.html. The viewer replays actual engine outputs from an authored sequence with explicit question choices, Return reset, disabled inference and injected scoring failure. It is not a live Studio interface and does not accept or execute a Scope. See docs/studio-integration-dossier.md for the proposed native slice and its gates.
