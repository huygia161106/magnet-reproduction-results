# MAGNET reproduction and evaluation

**How much does the test split change the result?** We evaluated a graph-based classifier on 22,361 FFmpeg and QEMU functions, compared ten training seeds and checked which errors repeated. A separate experiment measured how well two methods ranked paired versions of a function.

[50-second walkthrough](presentation/walkthrough.mp4) · [Báo cáo tiếng Việt](docs/bao-cao.md) · [Report PDF](presentation/report.pdf) · [Selected slides](presentation/slides.pdf) · [Project contributions](CONTRIBUTIONS.md)

![Positive F1 across ten training seeds. The random split averages 62.95% and the commit-grouped split averages 59.02%.](assets/charts/split.png)

The model scored **1.32 percentage points above** an always-positive baseline on the random split. On the commit-grouped split, it fell **2.63 points below** its baseline. The two test sets contain different functions. This comparison shows how the conclusion depends on the evaluation protocol.

| Test split | Functions | Positive F1 | Always-positive F1 | Macro-F1 | False positive rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Random by function](results/mixed.csv) | 2,236 | 62.95% | 61.63% | 60.31% | 51.40% |
| [Grouped by commit](results/grouped.csv) | 2,139 | 59.02% | 61.64% | 48.36% | 72.31% |

Percentages are means across seeds 11–20. Differences use unrounded values. [See the methodology](docs/protocol.md) and [limits of the comparison](docs/limitations.md).

## Run the analysis

Clone the repository and use Python 3.9+ for the commands below. They run offline with the standard library.

~~~sh
git clone https://github.com/huygia161106/magnet-reproduction-results.git
cd magnet-reproduction-results
python -m analysis
python -m analysis --seed 14
python -m analysis --cwe CWE-125
python scripts/verify.py
python -m unittest discover -s tests -v
~~~

The [verification script](scripts/verify.py) recomputes metrics from confusion matrices and checks counts across files. The release contains aggregate data and analysis code. Replaying model inference requires the original samples and checkpoints, which remain outside this repository.

## Explore the experiments

| Executed notebook | What to check | Data |
| --- | --- | --- |
| [01 · Classification](notebooks/01-classification.ipynb) | Compare both splits to a simple baseline and inspect a single run. | [Experiment settings](configs/experiments.json) |
| [02 · Error stability](notebooks/02-stability.ipynb) | Reconcile counts of functions with counts of individual predictions. | [Histograms](results/stability.csv), [CWE groups](results/cwe.csv) |
| [03 · Pair ranking](notebooks/03-paired-comparison.ipynb) | Count gains and losses on the same 274 pairs for each seed. | [PrimeVul](results/primevul.csv) |

For figure generation and notebook execution, install the optional dependencies in a virtual environment with Python 3.11+.

~~~sh
python -m pip install -r requirements.txt
python -m analysis.plots
python scripts/run_notebooks.py
~~~

### Which errors persisted?

Of 996 positive functions, **404** received the positive label in every run, **564** changed labels and **28** were always missed. Of 1,240 negatives, **214** were always flagged. The team inferred CWE categories for 444 positives from commit evidence. These groupings are approximate. [Explore the subgroup results](results/strata.csv).

<details>
<summary>View the prediction frequency distribution</summary>

![Distribution of positive calls out of ten by actual label](assets/charts/stability.png)

</details>

### Did pair ordering improve?

Across nine archived runs, the mean fraction of correctly ordered PrimeVul pairs rose from **52.31% to 73.36%**. The comparison used a frozen MAGNET checkpoint for each seed. Ordering two versions correctly does not guarantee two correct binary predictions. This evaluation was exploratory because the test set was viewed during development. [Read the worked example](docs/primevul.md).

![Correct ordering rates for the baseline and the comparator for seeds 11 through 19](assets/charts/pairs.png)

### What happens under class imbalance?

In the [Fan et al. pilot](results/fan-pilot.csv), 120 of 2,040 test functions were positive. Accuracy reached 75.69%, while positive F1 was 18.95%. That pilot is separate from the FFmpeg and QEMU experiments.

## Documentation and credit

[Architecture and pipeline](docs/architecture.md) · [Data dictionary](docs/protocol.md) · [Interpretation](docs/limitations.md) · [Citation](CITATION.cff)

This student project builds on [MAGNET](https://arxiv.org/abs/2212.14274) and its [upstream implementation](https://github.com/Xin-Cheng-Wen/MAGNET). The pair experiment uses [PrimeVul](https://github.com/DLVulDet/PrimeVul) and draws on [RankNet](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/). All experimental results reported here belong to the student project.
