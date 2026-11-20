# Results

Made by `src/09_compare.py`. 3,000 L2 pairs over 30 airlines; 95% CIs from a cluster bootstrap by airline (2,000 resamples, seed 20595).

- Mean rating: real 4.53, synthetic 6.29; SD real 3.53, synthetic 1.49.
- Recommend: real 41%, synthetic 31%.

| Hypothesis | Statement | Estimate [95% CI] | Verdict |
|---|---|---|---|
| H1 | Synthetic ratings are higher (positivity bias) | mean diff +1.76 [+1.28, +2.18] | supported |
| H2 | Synthetic spread is smaller (SD ratio < 1) | SD ratio 0.42 [0.39, 0.45] | supported |
| H3 business_vs_economy_class | Gap reproduced in direction but compressed | real +1.90, synthetic +0.77, ratio 0.41 [0.24, 0.60] | supported (compressed) |
| H3 business_vs_leisure_traveller | Gap reproduced in direction but compressed | real -0.10, synthetic -0.22, ratio 2.24 [-17.14, 17.68] | rejected (not compressed) |
| H3 full_service_vs_low_cost | Gap reproduced in direction but compressed | real +1.41, synthetic +0.89, ratio 0.63 [-0.10, 1.60] | rejected (not compressed) |
| H4 | Airlines ranked similarly (rho >= 0.5) | rho 0.49 [0.13, 0.75] over 30 airlines | rejected |
| H5 | Behaviours reduce the error (MAE L2 - L3 > 0, trait subset) | MAE diff -0.20 [-0.41, -0.02], n = 82 | rejected |
| Verdict | Usable for ranking airlines (rho >= 0.7) | rho 0.49 | no |
| Verdict | Usable for predicting levels (also MAE of airline means <= 0.5) | MAE 1.99 | no |

![distribution](fig_distribution.png)

![airline means](fig_airline_means.png)
