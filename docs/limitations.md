# What the results support

[Overview](../README.md) · [Detailed evidence](protocol.md)

## A change in split changes the question

A function-level random split allows other functions from a test commit to appear in training. This occurred for 1,495 of 2,236 random-split test functions. A commit-grouped split asks how performance changes when whole commits are held together. Its test set contains 2,139 functions. The 3.94 percentage point difference in mean F1 uses unrounded means from two different test populations. It cannot identify the effect of overlap by itself.

| Test population | Positive share | Always-positive F1 | Mean F1 | Mean macro-F1 | Mean false positive rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Random | 996 / 2,236 | 61.63% | 62.95% | 60.31% | 51.40% |
| Grouped | 953 / 2,139 | 61.64% | 59.02% | 48.36% | 72.31% |

The ten seeds repeat model fitting on each fixed split. Treating all calls as independent examples would understate uncertainty. Standard deviations here measure run-to-run variation on the same split.

## Interpreting the error groups

Of 996 positives, 444 have inferred CWE labels. Project composition varies between groups. For example, 22 of 24 examples in the CWE-125 group are from FFmpeg. Project-wide recall and false positive rates are both higher on FFmpeg. Those differences complicate any comparison of group recalls. There is no equivalent CWE assignment for the 1,240 negatives. A per-CWE false positive rate cannot be recovered from these files.

The 28 persistent misses are disagreements with dataset labels. The count does not establish 28 independently verified security defects. Commit descriptions can reflect maintenance, multiple changes or context outside a single function.

## Why the paired result is exploratory

The comparator was evaluated repeatedly on the same test pairs during development. Sixteen previously examined examples entered the final training set. We report only the nine completed runs in the archived collection and do not impute seed 20. In addition, a model can order two versions correctly while assigning both to the same class. A gain in ranking accuracy cannot be added to binary F1.

## Boundaries of the release

The repository reproduces aggregate calculations and figures. Training, checkpoint replay, original score reconstruction and independent label adjudication require materials outside this release. The checksums identify specific archived files. A checksum alone does not independently validate a claimed result.
