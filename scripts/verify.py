"""Check the reported counts and metrics offline. Requires only Python 3.9+."""
from math import isclose
from pathlib import Path
from statistics import mean, stdev
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis.metrics import ROOT, load as rows, metrics, paired, stability


def check(condition, label):
    if not condition:
        raise ValueError(label)


def counts(r, *fields):
    return tuple(int(r[k]) for k in fields)


def binary(r):
    calculated = metrics(r)
    for name in ("accuracy", "precision", "recall", "f1", "macro_f1"):
        if name in r:
            check(isclose(calculated[name], float(r[name])), f"seed {r['seed']} {name}")
    return calculated


def main():
    config = json.loads((ROOT / "configs/experiments.json").read_text(encoding="utf8"))
    cls = config["classification"]
    for key, table in [("function_split", "mixed"), ("commit_split", "grouped")]:
        spec = cls[key]
        check(sum(spec["sizes"].values()) == 22361, key)
        data = rows(table)
        check([int(r["seed"]) for r in data] == cls["training_seeds"], key)
        for r in data:
            check(int(r["count"]) == spec["sizes"]["test"], key)
            check(int(r["tp"]) + int(r["fn"]) == spec["test_positive"], key)
    grouped = [binary(r) for r in rows("grouped")]
    print(f"Grouped F1 {mean(m['f1'] for m in grouped):.2%}")
    runs = rows("mixed")
    check([int(r["seed"]) for r in runs] == list(range(11, 21)), "classification seeds")
    scores = [binary(r) for r in runs]
    replay = {r["group"]: r for r in rows("replay")}
    for r in runs:
        seed = r["seed"]
        tn, fp, fn, tp = counts(r, "tn", "fp", "fn", "tp")
        check((tn + fp, fn + tp) == (1240, 996), "split")
        for group, size, successes in [("All positive", 996, tp + int(seed == "18")),
                                        ("All negative", 1240, fp)]:
            rate = float(replay[group]["seed_" + seed])
            check(round(rate * size / 100) == successes, f"local replay {seed}")
    for k in scores[0]:
        vals = [m[k] for m in scores]
        print(f"Mixed {k:10s} {mean(vals):.2%}  SD {stdev(vals):.2%}")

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
        stability(r)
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
    check([int(r["seed"]) for r in pairs] == config["pair_comparison"]["available_seeds"], "paired seeds")
    for r in pairs:
        paired(r)
        sizes = config["pair_comparison"]["sizes"]
        check(counts(r, "valid_pairs", "test_pairs") == (sizes["validation"], sizes["test"]),
              "paired split")
    base, final, delta = map(mean, zip(*(paired(r) for r in pairs)))
    print(f"PrimeVul: {base:.2%} to {final:.2%}, {delta*100:+.2f} pp")
    pilot = binary(rows("fan-pilot")[0])
    print(f"Fan pilot F1 {pilot['f1']:.2%}")
    print("All consistency checks passed.")


if __name__ == "__main__":
    main()
