# From a function to an evaluation record

[Overview](../README.md) · [Experiment settings](../configs/experiments.json)

## What the model represents

The reference design is [MAGNET by Wen and coauthors](https://arxiv.org/abs/2212.14274). The student project used [this upstream revision](https://github.com/Xin-Cheng-Wen/MAGNET/tree/c9753fe59d5ead5268cc4bf57c611448e21dec1e) as a reference. This page describes the archived implementation at a conceptual level.

```mermaid
flowchart TD
    A["One function"] --> B["Code property graph"]
    B --> C["Node text represented by Word2Vec"]
    B --> D["Typed relations between statements, expressions and symbols"]
    C --> E["Graph attention"]
    D --> E
    E --> F["BiGRU and pooling"]
    F --> G["Function representation"]
    G --> H["Binary classifier"]
    G --> I["Separate comparison of two versions"]
    H --> J["Confusion matrix for each seed"]
    I --> K["Correct pair orderings for each seed"]
```

A graph retains relationships that a sequence of tokens alone does not directly encode. The project groups nodes into statements, expressions and symbols. A meta-path describes a pattern of typed connections. The attention layers assign learned weights to messages, and the readout combines node states into a representation of the function. The binary classifier produces two class scores.

A high score does not explain which statement mattered or which CWE applies. The archived reports contain no controlled experiment that isolates the contribution of attention, pooling or any one kind of edge.

## What the public code does

The public code starts at the aggregate tables. No raw function or account credentials enter the analysis package.

| Component | Input | Output |
| --- | --- | --- |
| [Metrics](../analysis/metrics.py) | Counts per run, frequency histograms and paired transitions | F1, macro-F1, recall, FPR, sample SD and ordering differences |
| [CLI](../analysis/__main__.py) | A seed, a group or the full collection | A compact text summary |
| [Charts](../analysis/plots.py) | The same tables used by the CLI | Three figures for reports and notebooks |
| [Verifier](../scripts/verify.py) | Experiment settings and aggregate files | Cross-table checks and recomputed metrics |
| [Tests](../tests/test_analysis.py) | Synthetic edge cases and selected published totals | Regression checks |

The chart data come from the same CSV files used by the command-line tool. Saved notebook outputs make the calculations readable directly on GitHub.
