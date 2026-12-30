"""Check the reported counts and metrics offline. Requires only Python 3.9+."""
import csv
from math import isclose
from pathlib import Path
from statistics import mean, stdev

RESULTS = Path(__file__).resolve().parents[1] / "results"


def rows(name):
    with (RESULTS / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(condition, label):
    if not condition:
        raise ValueError(label)


def counts(r, *fields):
    return tuple(int(r[k]) for k in fields)


def binary(r):
    tn, fp, fn, tp = counts(r, "tn", "fp", "fn", "tp")
    total = tp + tn + fp + fn
    check(min(tn, fp, fn, tp) >= 0 and total == int(r["count"]), "confusion matrix")
    metrics = dict(accuracy=(tp + tn) / total, precision=tp / (tp + fp),
                   recall=tp / (tp + fn), f1=2 * tp / (2 * tp + fp + fn))
    for name, value in metrics.items():
        check(isclose(value, float(r[name])), f"seed {r['seed']} {name}")
    metrics["macro_f1"] = (metrics["f1"] + 2 * tn / (2 * tn + fp + fn)) / 2
    return metrics


def main():
    runs = rows("mixed")
    check([int(r["seed"]) for r in runs] == list(range(11, 21)), "classification seeds")
    metrics = [binary(r) for r in runs]
    replay = {r["group"]: r for r in rows("replay")}
    for r in runs:
        seed = r["seed"]
        tn, fp, fn, tp = counts(r, "tn", "fp", "fn", "tp")
        check((tn + fp, fn + tp) == (1240, 996), "split")
        for group, size, successes in [("All positive", 996, tp + int(seed == "18")),
                                        ("All negative", 1240, fp)]:
            rate = float(replay[group]["seed_" + seed])
            check(round(rate * size / 100) == successes, f"local replay {seed}")
    for k in metrics[0]:
        vals = [m[k] for m in metrics]
        print(f"Mixed {k:10s} {mean(vals):.2%}  SD {stdev(vals):.2%}")
    print(f"Always-positive F1 {1992/3232:.2%}")
    hist = {(int(r["label"]), int(r["positive_calls"])): int(r["functions"])
            for r in rows("stability")}
    for label, n, total in [(0, 1240, 6373), (1, 996, 7508)]:
        h = [hist[label, k] for k in range(11)]
        check(sum(h) == n and sum(k * v for k, v in enumerate(h)) == total, "histogram")
    print(f"All 10 runs: FP {hist[0,10]}, FN {hist[1,0]}, TP {hist[1,10]}")
    groups = rows("cwe")
    check(len({r["CWE"] for r in groups}) == len(groups) == 21, "CWE count")
    check(sum(int(r["n"]) for r in groups) == 444, "CWE coverage")
    for r in groups:
        n, tp, fn = counts(r, "n", "TP", "FN")
        h = [int(r[f"right_{k}"]) for k in range(11)]
        check(sum(h) == n and sum(i*v for i, v in enumerate(h)) == tp, r["CWE"])
        check((h[-1], sum(h[1:-1]), h[0]) == counts(r, "always_right", "mixed",
                                                     "always_missed"), r["CWE"])
        check(tp + fn == 10*n and fn - 10*h[0] == int(r["FN_mixed"]), "FN")
        check(abs(float(r["recall_pct"]) - 10*tp/n) <= 0.000501, "CWE recall")
        check(sum(round(float(replay[r["CWE"]][f"seed_{s}"])*n/100)
                  for s in range(11, 21)) == tp, "CWE per-seed totals")
    print("CWE: 21 inferred groups, 444/996 positive functions")
    for r in rows("strata"):
        n, calls, positive = counts(r, "n", "total_calls", "positive_calls")
        check(calls == n*10 and abs(100*positive/calls - float(r["percent"])) < 0.000501,
              "subgroup rates")
    pairs = rows("primevul")
    check([int(r["seed"]) for r in pairs] == list(range(11,20)), "paired seeds")
    for r in pairs:
        base, correct, gain, loss = counts(r, "base_correct", "correct", "gained", "lost")
        check(counts(r, "valid_pairs", "test_pairs") == (298, 274), "paired split")
        check(correct == base + gain - loss and 0 <= loss <= base and 0 <= gain <= 274-base,
              "paired transitions")
        for prefix in ("base_", ""):
            check(int(r[prefix+"correct"])+int(r[prefix+"ties"]) <= 274, "ties")
    base, final = [mean(int(r[field])/274 for r in pairs)
                   for field in ("base_correct", "correct")]
    print(f"PrimeVul: {base:.2%} to {final:.2%}, {(final-base)*100:+.2f} pp")
    pilot = binary(rows("fan-pilot")[0])
    print(f"Fan pilot F1 {pilot['f1']:.2%}")
    print("All consistency checks passed.")


if __name__ == "__main__":
    main()
