# Research corpus v0.1

LAB-01 seed corpus: 17 pinned source files and 19 authored synthetic traces. No human interaction data or new producer execution. The inventory includes Reference Mission, Engineering Stories R1/R2/R3, four adapter repositories, Core examples and SAFE Is Not Ready (reserved). Architecture Lab remains governing context, not a training source.

## Split discipline

Development: Reference Mission/R1/R2 and the related demo-3u/COSMOS/F Prime examples. The latter share command vocabulary and potentially related contract ancestry, so they are not independent test cases. Validation: R3 and EDS-cFS together. Held-out: openSVF ping and FINCH-inspired examples. SAFE Is Not Ready remains reserved at the public G0 main baseline; no G1 assessment is presumed.

The held-out split is frozen by case lineage, not by random event. It is visible to the authors and is NOT a blind independent test set. No tuning on held-out traces. Broad semantic overlap between examples remains possible. Future human-authored and independently reviewed traces are required for external validity.

## Format

Each source carries repository, full commit, exact file path and Git blob SHA, authority category and split. Each trace contains ordered observations and separately stored admissible intent labels. `goal`, `tags`, `labels`, source IDs, split and lineage are evaluation metadata, not permissible estimator inputs. The estimator may use observable event kind and engineering target features; do not memorize repository names, exact trace IDs or target IDs as intent labels. Derive a common feature representation before fitting, with no label-dependent feature construction. Domain text can be used by a future ranker with a separately declared protocol.

An event target is a literal source locator, not necessarily a typed Studio EntityRef. These are hypothetical investigation interactions, including inspection of documentation or a retained projection record; they are not asserted to be supported native GUI paths today. No expected Scenario outcome is a runtime observation. Documentation about retained proof is not itself a new execution or verified bundle.

Labels represent possible intent interpretations from the authored task, not measured human mental states. Multiple acceptable labels mean ambiguity, not a uniform posterior. Repeated events and Return deliberately include cases where latest surface does not determine the goal. The dataset is small and deliberately curated; it cannot establish statistical generalization or calibrated probabilities.

## Reproduction

From the repository root:

    PYTHONPATH=src python -m unittest discover -s tests -v

Tests check shape, pinned identity syntax, lineage split isolation, event sequencing, labels and coverage. They do not authenticate remote blobs offline, verify semantic correctness automatically or claim native Studio compatibility. Source files were inspected at the listed revisions during corpus authoring. No source files are copied into this repository.
