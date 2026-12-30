# Paired evaluation on PrimeVul

The project asks whether the original model and a separate comparison head agree with the recorded order of two versions of the same function. The original checkpoint stays frozen. Changing the comparator does not update the single-function classifier.

![One before-and-after comparison per recorded seed](../assets/charts/pairs.png)

## One row, worked by hand

For seed 14, the original ordering was correct on 147 pairs. The comparator corrected 99 previous errors and lost 43 previously correct orderings. That gives **147 + 99 − 43 = 203** correct orderings out of 274 pairs. The result is 74.09% for this seed. It is distinct from the nine-seed mean of 73.36%.

The equality is checked for every row by [paired](../analysis/metrics.py). The test denominator includes ties. Both success rates use exactly the same 274 pairs for each seed.

## Attribution

[PrimeVul](https://github.com/DLVulDet/PrimeVul) supplies the paired data. [RankNet](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/) is the earlier reference for pairwise learning. The student experiment applies a separate comparator to frozen MAGNET representations. The results here belong to this project.

[Recorded runs](../results/primevul.csv) · [Executed notebook](../notebooks/03-paired-comparison.ipynb) · [Limitations](limitations.md)
