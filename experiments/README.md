# Experiments

## LAB-02: deterministic intent estimation

From a repository checkout, with Python 3.11+:

    PYTHONPATH=src python -m orbitfabric_intelligence.benchmark
    PYTHONPATH=src python -m orbitfabric_intelligence.monitor

Open artifacts/lab02-monitor.html in a browser. Select algorithm, split and trace; step through the observations. No server, no external scripts and no runtime dependencies. The monitor displays the actual benchmark output, not simulated presentation values.

The report is deterministic for the pinned corpus and code. GitHub Actions retains the report and HTML as an artifact for Python 3.12. Browser interaction is not validated by the Python unit tests; those verify generation and embedded report fidelity.

See docs/benchmark-protocol-v0.1.md for the frozen selection and evaluation rules. Held-out is NOT RUN in this gate.
