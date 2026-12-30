"""Small, independent checks on the public evaluation code."""
import unittest
from analysis.metrics import load, metrics, paired, stability, summarize


class MetricsTests(unittest.TestCase):
    def test_asymmetric_errors(self):
        m = metrics(dict(tn=7, fp=3, fn=1, tp=9, count=20))
        self.assertAlmostEqual(m["precision"], .75)
        self.assertAlmostEqual(m["recall"], .9)
        self.assertAlmostEqual(m["fpr"], .3)
        self.assertAlmostEqual(m["macro_f1"], (18/22 + 14/18)/2)

    def test_no_alerts(self):
        m = metrics(dict(tn=10, fp=0, fn=2, tp=0, count=12))
        self.assertEqual((m["precision"], m["recall"], m["f1"]), (0, 0, 0))
        self.assertAlmostEqual(m["positive_baseline"], 4/14)

    def test_invalid_input(self):
        for tn, n in [(1, 0), (-1, 2), (0, 0)]:
            with self.assertRaises(ValueError):
                metrics(dict(tn=tn, fp=0, fn=0, tp=0, count=n))

    def test_duplicate_seed(self):
        with self.assertRaises(ValueError):
            summarize([dict(seed="14"), dict(seed="14")])

    def test_ties_are_unsuccessful(self):
        row = dict(test_pairs=10, base_correct=5, correct=7, gained=3, lost=1,
                   base_ties=2, ties=1)
        self.assertEqual(paired(row), (0.5, 0.7, 0.2))
        with self.assertRaises(ValueError):
            paired(dict(row, ties=4))
        with self.assertRaises(ValueError):
            paired(dict(row, lost=2))

    def test_frequency_weighting(self):
        row = {f"right_{i}": int(i in (0, 1, 8, 10)) for i in range(11)}
        self.assertEqual(stability(dict(row, n=4)), (1, 2, 1, 19/40))
        with self.assertRaises(ValueError):
            stability(dict(row, n=5))

    def test_reported_means(self):
        for table, pct in [("mixed", 62.95), ("grouped", 59.02)]:
            self.assertEqual(round(100*summarize(load(table))["f1"][0], 2), pct)

    def test_results_use_distinct_denominators(self):
        self.assertEqual({int(r["count"]) for r in load("mixed")}, {2236})
        self.assertEqual({int(r["count"]) for r in load("grouped")}, {2139})
        self.assertEqual({int(r["test_pairs"]) for r in load("primevul")}, {274})


if __name__ == "__main__":
    unittest.main()
