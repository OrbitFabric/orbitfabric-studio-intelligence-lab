# LAB-04 question ranking protocol v0.1

Frozen before evaluating ranking. Separate dataset from LAB-03. Four supported typed question IDs and the unsupported execution ID are derived from Studio investigationModel.ts at the pinned source. Contexts and readiness fixtures are authored synthetic examples, not current Studio read-model outputs. R3/EDS are validation; related OreSat/university examples are grouped in held-out, as is the SpaceLab lineage. Existing LAB-01 corpus is unchanged. No new runtime or projection proof is claimed.

## Boundaries

Rank only caller-admitted question IDs. A needs_binding candidate is a suggestion, not an answer; preserve readiness in output. The execution question is unsupported by the pinned Studio model, even if it is the user's preferred question. Do not rank it or convert relevance into authorization. All cases contain the unsupported candidate as a negative control. When all admitted grades are zero, report the top recommendation as an irrelevant suggestion, not a successful answer. Automatic abstention policy is not yet selected. No label, split, source ID or case ID enters the ranker.

## Comparison

Compare lexical BM25 (k1=1.2, b=0.75, computed over admitted question descriptions per case) and a zero-shot local CPU cross-encoder, cross-encoder/ms-marco-MiniLM-L6-v2, revision eeed17e3bfc6fa06a790f2d12a9501fec587fccf, ONNX model.onnx. The publisher describes the model as English text ranking trained on MS MARCO, Apache-2.0. It is not aerospace-specific or trained for query-to-question ranking. Candidate passage is the question plus a short description of the semantic task. Input context is an authored natural-language investigation summary, not inferred from real interactions. Both rankers receive exactly the same text and candidate set. Raw scores are not probabilities. No fitting or threshold tuning; deterministic ID tie-break. No remote inference. Explicit model acquisition from the pinned public revision is separate from local inference. No provider code execution or pickle weights.

Report graded nDCG@3, MRR of first positively relevant admitted question, top-1 grade-2 hit, unsupported escape count, no-relevant-candidate cases, and per-case ranking including readiness. Metrics exclude no-relevant cases from nDCG/MRR/top1 denominators but report their count and top suggestion. Report per-case scoring latency and model loading separately; timing is descriptive, not a product SLA. Record model file SHA-256, runtime package versions and platform. No promotion solely on this small synthetic author-visible set. Real user labels, candidate generation, integration of implicit intent and confidence/abstention are deferred.

Model source: https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2/tree/eeed17e3bfc6fa06a790f2d12a9501fec587fccf
