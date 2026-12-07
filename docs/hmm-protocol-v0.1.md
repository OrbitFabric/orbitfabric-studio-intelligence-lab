# LAB-03 HMM protocol v0.1

Frozen before model selection and held-out evaluation. Same corpus digest, feature extractor and metrics as LAB-02. No changes to the corpus, baseline features or labels. The held-out split is author-visible and synthetic, not a blind test.

Five hidden states match the intent vocabulary. A non-neutral observation is the nonempty bit mask of positive lexical cue scores. This deliberately discards cue magnitude; the same extractor feeds both baselines and HMM, but the observation encoding differs. There are 31 possible masks and 16 containing any given state.

Initial state is uniform. Transition: diagonal p, off-diagonal (1-p)/4. Emission: P(mask|state) = (1-s)/31 + s/16 if the mask contains state, otherwise (1-s)/31. The emission row sums to one. This is a genuine categorical HMM with hypothesized parameters, not a learned or calibrated model. Neutral observations, including Return, leave posterior unchanged; no transition on neutral events. No state restoration or duplicate-event suppression.

Filter: predict with transition matrix, multiply by emission likelihood and normalize. Decision uses LAB-02 top-two margin. Posterior means probability conditional on this assumed model, not calibrated human intent probability.

Development grid: p in [0.20, 0.50, 0.75, 0.90], s in [0.40, 0.70, 0.90], margin in [0.05, 0.10, 0.20]. Select maximum LAB-02 utility, then fewer incorrect decisions, smaller margin, smaller p, smaller s. Freeze selected config and LAB-02 winners before enabling held-out evaluation. No retuning based on validation or held-out. Report all splits and per-event diagnostics. Compare held-out utility against the strongest baseline on that split; if no improvement, do not promote the HMM. Even an improvement is exploratory only. Calibration not assessed because labels are sets of synthetic acceptable interpretations, not observed latent states. Latency/resource benchmarking deferred.

Repeated runs of the frozen configuration reproduce evidence; they do not represent new independent evaluations. No product integration or changes to authoritative engineering state.
