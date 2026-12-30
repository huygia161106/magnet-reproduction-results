"""Binary classification and ranking summaries. All rates use the interval [0, 1]."""
from csv import DictReader
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(__file__).resolve().parents[1]


def load(table):
    """Read a CSV from the checkout, independent of the current directory."""
    with (ROOT / "results" / f"{table}.csv").open(encoding="utf-8", newline="") as src:
        return list(DictReader(src))


def ratio(num, den):
    """Use zero for a metric with a zero denominator."""
    return num / den if den else 0.0


def metrics(row):
    tn, fp, fn, tp = (int(row[name]) for name in ("tn", "fp", "fn", "tp"))
    n = tn + fp + fn + tp
    if min(tn, fp, fn, tp) < 0 or n == 0 or n != int(row["count"]):
        raise ValueError("Invalid confusion matrix or inconsistent sample count")
    f1 = ratio(2 * tp, 2 * tp + fp + fn)
    return {
        "accuracy": (tp + tn) / n,
        "precision": ratio(tp, tp + fp),
        "recall": ratio(tp, tp + fn),
        "fpr": ratio(fp, fp + tn),
        "f1": f1,
        "macro_f1": (f1 + ratio(2 * tn, 2 * tn + fp + fn)) / 2,
        "positive_baseline": 2 * (tp + fn) / (n + tp + fn),
    }


def summarize(runs):
    """Equal weight per seed. The SD measures training variation on one split."""
    if len(runs) < 2 or len({r["seed"] for r in runs}) != len(runs):
        raise ValueError("Expected at least two distinct seeds and no duplicate runs")
    scores = [metrics(r) for r in runs]
    summary = {}
    for key in scores[0]:
        values = [m[key] for m in scores]
        summary[key] = (mean(values), stdev(values))
    return summary


def paired(row):
    """Ties stay in the denominator and are counted as unsuccessful orderings."""
    n, base, correct, won, lost, t0, t1 = (
        int(row[key]) for key in ("test_pairs", "base_correct", "correct",
                                  "gained", "lost", "base_ties", "ties")
    )
    if (n <= 0 or min(base, correct, won, lost, t0, t1) < 0
            or base + t0 > n or correct + t1 > n or lost > base
            or won > n - base or correct != base + won - lost):
        raise ValueError("Inconsistent pair counts")
    return base / n, correct / n, (won - lost) / n


def stability(row):
    """Count unique positive functions and reconstruct the recall over ten runs."""
    h = [int(row[f"right_{k}"]) for k in range(11)]
    n = sum(h)
    if min(h) < 0 or n == 0 or n != int(row["n"]):
        raise ValueError("Inconsistent frequency counts")
    return h[10], sum(h[1:10]), h[0], sum(k * v for k, v in enumerate(h)) / (10 * n)
