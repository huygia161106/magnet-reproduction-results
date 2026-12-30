# MAGNET reproduction and evaluation

[Tiếng Việt](docs/bao-cao.md) · [Evaluation protocol](docs/protocol.md) · [Results](results) · [Verification script](scripts/verify.py)

How much does a graph model learn beyond a simple baseline, and how often does it change its decision across runs? This student project evaluates MAGNET on a reconstructed FFmpeg + QEMU split and studies a separate ranking task on paired PrimeVul examples.

**Headline finding.** On 2,236 held-out functions, the mean positive-class F1 was **62.95%**. Predicting the positive label every time already gives **61.63%**. The gap is only **1.32 percentage points**. A closer look at false alarms, missed labels and variation across seeds gives a more useful picture of the model.

## Evidence at a glance

| Question | Observation | Evidence |
| --- | --- | --- |
| How stable is the classifier? | Mean F1 62.95%, sample SD 1.11 pp across 10 seeds on one split | [Per-seed counts and metrics](results/mixed.csv) |
| Which decisions repeat? | 214 of 1,240 negatives were always flagged. 28 of 996 positives were always missed. | [Prediction frequency counts](results/stability.csv) |
| How much of the test set has a CWE assignment? | The team inferred 21 categories for 444 of 996 positives from commit evidence. | [Group counts](results/cwe.csv) |
| Does the paired comparison improve ordering? | Mean correct ordering rose from 52.31% to 73.36% on 274 pairs across 9 seeds. | [Paired results](results/primevul.csv) |
| How does imbalance change the picture? | A separate Fan et al. pilot achieved 75.69% accuracy and 18.95% positive F1. | [Pilot confusion matrix](results/fan-pilot.csv) |

## Check the numbers

From the repository root, run this command with Python 3.9 or later. It uses only the standard library and works offline.

~~~sh
python scripts/verify.py
~~~

The script recomputes threshold metrics from confusion matrices, checks the per-function frequency distributions and reconciles the paired gains and losses. It verifies the published aggregates. Independent model inference requires the original checkpoints and data, which are outside this repository.

## What changes across seeds?

![Counts by inferred CWE. Blue denotes 10 correct predictions, amber denotes 1 to 9 and red denotes none.](assets/final31.png)

Among the 996 positive test functions, **404** received the positive label in every run, **564** changed labels and **28** received the negative label in every run. The chart covers the eight largest inferred groups. Each bar counts distinct functions. [Read the numerical table and limitations](docs/bao-cao.md).

## Project scope

- **Reproduction.** Evaluated a reconstructed dataset under a fixed random split and compared 10 training seeds. The original authors' exact split IDs were unavailable.
- **Error analysis.** Separated training variation from repeated errors and compared results across projects and graph sizes. The project uses commit-derived CWE groupings for retrospective analysis.
- **Extension.** Compared two ways of ordering paired versions of a function. The team kept the MAGNET checkpoint frozen and evaluated a separate comparator. This measures relative ordering, not correctness of both binary labels.

The published material consists of aggregate results, experiment notes and a verification utility. Raw source samples, personal identifiers, model weights and account-specific logs are excluded.

## References and attribution

The research baseline is [MAGNET, Wen et al.](https://arxiv.org/abs/2212.14274), with [upstream implementation](https://github.com/Xin-Cheng-Wen/MAGNET). The paired evaluation uses [PrimeVul](https://github.com/DLVulDet/PrimeVul). The ranking extension draws on [Burges et al., Learning to Rank using Gradient Descent](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/). All numbers above describe this student project.
