# How to read the evidence

[Overview](../README.md) · [Vietnamese report](bao-cao.md)

## Fixed-split classification

The Mixed Random split uses 22,361 FFmpeg and QEMU functions, with 17,889 for training, 2,236 for validation and 2,236 for testing. The split seed is 10. Each of the ten training seeds (11–20) uses the same test set. Validation positive F1 selects the checkpoint within each run. The recorded training environment used a Tesla T4, Python 3.11.17, PyTorch 2.2.2+cu121 and DGL 1.1.3+cu121. The runs used four layers, batch size 512, learning rate 0.0005, weight decay 0.0000012 and patience 30.

[Mixed results](../results/mixed.csv) store Kaggle test metrics as fractions. The confusion matrix uses actual labels as rows and predicted labels as columns, with class 0 first. F1 = 2TP / (2TP + FP + FN). Macro-F1 averages the F1 values for the two classes. Across runs we report arithmetic means and sample standard deviations. Variation across seeds does not quantify uncertainty over new projects.

The local replay used a laptop RTX 3050, PyTorch 1.9.0+cu111, DGL 0.7.2 and batch size 128. Nine confusion matrices agree exactly. Seed 18 has one more true positive and one fewer false negative in the replay. For this reason the classification table uses Kaggle counts, while stability, subgroup results, ROC-AUC and average precision use the local replay. Mean local ROC-AUC was 0.6870 and average precision was 0.6457. Computing those two metrics independently would require the individual scores.

## Comparing split protocols

The [commit-grouped runs](../results/grouped.csv) use 17,990 training, 2,232 validation and 2,139 test functions. The test set has 953 positives and 1,186 negatives. Each row comes from the final test entry in a saved Kaggle session log. Repeated identical log messages were counted once. The log digest is stored beside the counts. See the [archived configuration](../configs/experiments.json).

The always-positive rule has F1 equal to twice the positive count divided by the sum of the test size and the positive count. The grouped baseline is 1,906 / 3,092. The random baseline is 1,992 / 3,232. The figure compares seed-level outcomes on different populations.

## Files and denominators

| File | Unit and interpretation |
| --- | --- |
| [stability.csv](../results/stability.csv) | Distinct functions by actual label and number of positive calls over 10 checkpoints. |
| [cwe.csv](../results/cwe.csv) | Inferred groups among positives. The right_k columns count functions correctly classified k times. TP and FN count calls, and FN_mixed counts misses for functions with 1–9 correct calls. Rates are percentages. |
| [replay.csv](../results/replay.csv) | Positive call rate (%) per seed. This is recall on positive examples and false positive rate on negative examples. |
| [strata.csv](../results/strata.csv) | One grouping at a time. The band is a node count range. The seen field denotes a project and commit also present in training. Confidence describes the evidence used to assign a category. Overlapping rows must not be summed. |
| [primevul.csv](../results/primevul.csv) | Pair counts on a common test set. A gain is a previously incorrect ordering that becomes correct. A loss is the reverse. Ties do not count as correct. |
| [fan-pilot.csv](../results/fan-pilot.csv) | Test results for the separate 20,400-function pilot. The positive-to-negative ratio was 1 to 16. |
| [sources.csv](../results/sources.csv) and [inputs.sha256](../results/inputs.sha256) | SHA-256 digests of original local evidence. These are identifiers for comparison with retained originals. They cannot establish the validity of an unavailable file on their own. |

## Pair experiment

The comparator used 2,223 training pairs, including 16 pairs previously examined in an exploratory evaluation. Validation on 298 pairs selected an epoch from up to five. The comparison uses 274 held-out pairs shared by seeds 11–19. The original model orders the two versions by its class margin. The second method uses a separate trained comparator with the original weights frozen. A correct ordering does not imply that both versions have correct individual labels. This study reused the test set during development and is exploratory. Seed 20 was excluded because a completed comparator result was unavailable in the local archive.

## Verification boundaries

The verifier checks arithmetic and cross-file consistency. It does not train a model, inspect source code, infer CWE labels, reconstruct individual decisions or verify a checkpoint from its hash alone. The outcome tables describe the archived runs. No part of the upstream model implementation is redistributed here.
