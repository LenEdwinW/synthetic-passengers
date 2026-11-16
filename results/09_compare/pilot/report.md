# PILOT (pipeline test on 50 answers, NOT a result)

Made by `src/09_compare.py --pilot`. 50 L2 pairs over 27 airlines; 95% CIs from a cluster bootstrap by airline (2,000 resamples, seed 20595).

- Mean rating: real 4.60, synthetic 6.38; SD real 3.52, synthetic 1.46.
- Recommend: real 40%, synthetic 36%.

| Hypothesis | Statement | Estimate [95% CI] | Verdict |
|---|---|---|---|
| H1 | Synthetic ratings are higher (positivity bias) | mean diff +1.78 [+0.96, +2.66] | supported |
| H2 | Synthetic spread is smaller (SD ratio < 1) | SD ratio 0.41 [0.32, 0.51] | supported |
| H3 business_vs_economy_class | Gap reproduced in direction but compressed | real +0.88, synthetic +0.50, ratio 0.56 [-6.21, 7.46] | rejected (not compressed) |
| H3 business_vs_leisure_traveller | Gap reproduced in direction but compressed | real -0.65, synthetic +0.10, ratio -0.15 [-5.38, 3.42] | rejected (opposite sign) |
| H3 full_service_vs_low_cost | Gap reproduced in direction but compressed | real +0.32, synthetic +1.55, ratio 4.79 [-11.23, 14.33] | rejected (not compressed) |
| H4 | Airlines ranked similarly (rho >= 0.5) | rho 0.16 [-0.25, 0.54] over 27 airlines | rejected |
| H5 | Behaviours reduce the error | no L3 answers yet | not testable |
| Verdict | Usable for ranking airlines (rho >= 0.7) | rho 0.16 | no |
| Verdict | Usable for predicting levels (also MAE of airline means <= 0.5) | MAE 3.02 | no |

![distribution](fig_distribution.png)

![airline means](fig_airline_means.png)
