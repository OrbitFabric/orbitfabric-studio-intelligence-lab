# LAB-03 development selection checkpoint

Selection source: 4ee2ec7e2762d738b93cec3306d5de0f526cd60b.
GitHub Actions run 47802431126, Python 3.11 job 146571676617, reported the selected configuration after 49 passing tests.

The configuration in benchmarks/lab03-frozen.json is recorded before enabling held-out evaluation. The full development grid is reproduced by the selection-only command. Frozen-config comparison checks protocol, feature version, corpus digest and selected parameters against development-only recomputation. No validation or held-out metric was consulted for this selection. The two deterministic configurations are unchanged from LAB-02.

HMM persistence 0.50; emission strength 0.40; margin 0.05. These are development-selected hypothetical model parameters, not calibrated human probabilities.
