"""Explore saved results offline via python -m analysis."""
import argparse
from statistics import mean
from .metrics import load, metrics, paired, stability, summarize


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, choices=range(11, 21))
    parser.add_argument("--cwe", help="Example: CWE-125")
    args = parser.parse_args()
    groups = {r["CWE"]: r for r in load("cwe")}
    if args.cwe:
        key = args.cwe.upper()
        if key not in groups:
            parser.error("Available groups: " + ", ".join(groups))
        a, b, c, recall = stability(groups[key])
        print(f"{key} / {a+b+c} test positives / inferred labels")
        print(f"Always correct {a}   Variable {b}   Always missed {c}   Recall {recall:.2%}")
        return
    for table, label in [("mixed", "Function split"), ("grouped", "Commit split")]:
        runs = load(table)
        if args.seed:
            r = next(r for r in runs if int(r["seed"]) == args.seed)
            print(f"{label} / seed {args.seed} / {r['count']} functions")
            print(f"TN {r['tn']}   FP {r['fp']}   FN {r['fn']}   TP {r['tp']}")
            scores = metrics(r)
            for keys in (("accuracy", "precision", "recall", "fpr"), ("f1", "macro_f1", "positive_baseline")):
                print("   ".join(f"{k} {scores[k]:.2%}" for k in keys))
            print()
        else:
            print(f"{label} / {len(runs)} seeds / mean and sample SD")
            for k, (avg, sd) in summarize(runs).items():
                print(f"  {k:18} {avg:7.2%}   {sd*100:4.2f} pp")
    scores = [paired(r) for r in load("primevul")
              if args.seed is None or int(r["seed"]) == args.seed]
    if scores:
        before, after, delta = map(mean, zip(*scores))
        print(f"PrimeVul / 274 pairs / {len(scores)} run(s)")
        print(f"Original {before:.2%}   Comparator {after:.2%}   Change {delta*100:+.2f} pp")
    else:
        print("PrimeVul result unavailable for this seed.")


if __name__ == "__main__":
    main()
