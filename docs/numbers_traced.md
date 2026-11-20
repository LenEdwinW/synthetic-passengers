# numbers_traced.md: headline numbers traced to their source

Kept with the skill `trace-number`. Every number: the file and script that made it, an independent recomputation (a few lines of pandas on `results/09_compare/pairs.csv`, not the script's own functions), and later the user's Excel recomputation (hand check Task 6). Run: overnight run of 2026-11-19/20, `09_compare.py` rerun 2026-11-20 with identical `metrics.csv`.

| Number | Meaning | File (metric) | Script | Independent recomputation (agent, 2026-11-20) | User in Excel (Task 6) |
|---|---|---|---|---|---|
| +1.76 [1.28, 2.18] | H1: mean synthetic − real rating, L2, n = 3,000 | `results/09_compare/metrics.csv` (`bias_mean_diff` 1.7567) | `src/09_compare.py` | 1.7567 | 1.756666667 (2026-11-20) |
| 4.53 / 6.29 | mean real / synthetic rating | `metrics.csv` (`mean_real`, `mean_synthetic`) | `src/09_compare.py` | 4.5287 / 6.2853 | |
| 0.42 [0.39, 0.45] | H2: SD synthetic / SD real | `metrics.csv` (`sd_ratio` 0.4232) | `src/09_compare.py` | 0.4232 | |
| 0.41 [0.24, 0.60] | H3: business − economy gap, synthetic / real (+0.77 / +1.90) | `metrics.csv` (`gap_ratio_business_vs_economy_class` 0.4066) | `src/09_compare.py` | 0.4066 (0.7730 / 1.9011) | |
| 0.49 [0.13, 0.75] | H4: Spearman ρ of the 30 airline means | `metrics.csv` (`spearman_rho_airlines` 0.4895) | `src/09_compare.py` | 0.4895 | 0.489541611 (2026-11-20) |
| 1.99 | MAE of the 30 airline means | `metrics.csv` (`mae_airline_means` 1.9867) | `src/09_compare.py` | 1.9867 | |
| −0.20 [−0.41, −0.02], n = 82 | H5: MAE L2 − MAE L3 on the trait subset (3.65 vs 3.84) | `metrics.csv` (`h5_mae_diff_L2_minus_L3` −0.1951) | `src/09_compare.py` | −0.1951 (3.6463 − 3.8415) | |
| 41% / 31% | share recommending, real / synthetic | `metrics.csv` (`recommend_share_real`, `recommend_share_synthetic`) | `src/09_compare.py` | 0.4090 / 0.3073 | |

The CIs are from the script's cluster bootstrap (2,000 resamples by airline, seed 20595) and were not recomputed independently; rerunning the script reproduced them exactly.
