# Independent check of the placebo test (rule 12)

Made by `src/14_check_placebo.py` from the raw model log, without `11_placebo.py`'s code or `pairs.csv`. Bootstrap = own percentile bootstrap over the twins (2,000, seed 20595); t = paired t interval.

| Product | n | Change (11 / 14) | CI 11 | CI 14 bootstrap | CI 14 t | Up / same / down (11 / 14) | Recommend (11 / 14) |
|---|---|---|---|---|---|---|---|
| neutral | 30 | +0.07 / +0.07 | [-0.47, +0.60] | [-0.47, +0.57] | [-0.49, +0.62] | 40% / 27% / 33% / 40% / 27% / 33% | 33% -> 27% / 33% -> 27% |
| negative | 30 | -0.20 / -0.20 | [-0.67, +0.27] | [-0.70, +0.27] | [-0.71, +0.31] | 33% / 30% / 37% / 33% / 30% / 37% | 33% -> 0% / 33% -> 0% |
| positive | 30 | +1.70 / +1.70 | [+1.27, +2.10] | [+1.27, +2.13] | [+1.26, +2.14] | 77% / 23% / 0% / 77% / 23% / 0% | 33% -> 100% / 33% -> 100% |
