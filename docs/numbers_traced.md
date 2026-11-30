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
| −0.20 [−0.44, +0.06], n = 82 (CI corrected 2026-11-30, M14; was [−0.41, −0.02]) | H5: MAE L2 − MAE L3 on the trait subset (3.65 vs 3.84) | `metrics.csv` (`h5_mae_diff_L2_minus_L3` −0.1951) | `src/09_compare.py` | −0.1951 (3.6463 − 3.8415) | |
| 41% / 31% | share recommending, real / synthetic | `metrics.csv` (`recommend_share_real`, `recommend_share_synthetic`) | `src/09_compare.py` | 0.4090 / 0.3073 | |
| 5.99 / 6.23 / 6.54 / 6.42 / 6.67 | EXPLORATORY: mean synthetic rating for real ratings 1 / 2–3 / 4–7 / 8–9 / 10 (n 1,069 / 509 / 484 / 567 / 371) | `results/09_compare/exploratory_by_real_band.csv` | `src/09_compare.py` | 5.99 / 6.23 / 6.54 / 6.42 / 6.67 (`pd.cut` on `pairs.csv`, computed before the table existed) | |
| 1 → 22, 2 → 12 | EXPLORATORY: real rank → synthetic rank of China Southern (7.88 vs 5.69) and Garuda (7.86 vs 6.60) | `results/09_compare/exploratory_airline_means.csv` | `src/09_compare.py` | 7.88 / 5.69 and 7.86 / 6.60 (groupby on `pairs.csv`) | |
| +2.16 / +2.57 | H5 subset (n = 82): mean synthetic − real, L2 / L3 | `metrics.csv` (`h5_bias_L2` 2.1585, `h5_bias_L3` 2.5732) | `src/09_compare.py` | 6.35 − 4.20 and 6.77 − 4.20 on `pairs.csv` (rounded means; 2.1585 / 2.5732 to 4 decimals) | |
| 64,740 → 64,540; 61,927 | raw reviews → after cleaning; eligible | `results/01_clean_reviews/cleaning_log.csv`; `results/03_describe/data_report.md` | `src/01_clean_reviews.py`, `src/03_describe.py` | 61,927 recomputed from `task3_check.xlsx` (2026-11-19) | |
| 0.73 / 0.45 / 0.41 | κ on the enriched half: loyalty status / travel party / airline familiarity | `results/06_check_behaviour/kept_traits.csv` | `src/06_check_behaviour.py` | not recomputed (the script scores the user's own sheet) | |
| 69 / 6 of 82; 4 of 27 | disagreements the user resolved for Claude / for the model; checked agreements overturned | `results/06_check_behaviour/report.md` | `src/06_check_behaviour.py` | summed from the report's per-trait counts: 29+6+34, 2+2+2, 35+9+38; 0+1+1+1+0+1, 5+5+5+5+5+2 | |
| +0.07 [−0.47, +0.60]; −0.20 [−0.67, +0.27] | EXPLORATORY placebo: mean rating change, same 30 twins, neutral (logo on headrest covers) / negative (€20 carry-on fee) | `results/11_placebo/summary.csv` | `src/11_placebo.py` | point estimates recomputed from `results/11_placebo/pairs.csv` (value counts of the paired change: neutral sum +2 / 30, negative −6 / 30) | |
| 33% → 0% | EXPLORATORY placebo: twins recommending, without → with the carry-on fee | `results/11_placebo/summary.csv` | `src/11_placebo.py` | not recomputed | |
| +1.70 [+1.27, +2.10]; 33% → 100% | EXPLORATORY placebo, positive control (free high-speed Wi-Fi), same 30 twins: mean rating change; recommending | `results/11_placebo/summary.csv` | `src/11_placebo.py` | +1.70 recomputed from `results/11_placebo/pairs.csv` | |

The CIs are from the script's cluster bootstrap (2,000 resamples by airline, seed 20595) and were not recomputed independently; rerunning the script reproduced them exactly.

Rows marked EXPLORATORY were added on 2026-11-20 after the results had been read with the user. They describe; they don't test a hypothesis, and they have no CIs. The write-up must label them that way.
