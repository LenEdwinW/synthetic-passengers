# First run vs. blind fresh-session re-run

Made by `src/13_compare_rerun.py` from `results/09_compare/` and `results/12_fresh_rerun/`. "Same" = equal when rounded to 3 decimals.

**Metrics compared:** 28. Same estimate: 27. Same CI: 19. **Verdicts:** 9 of 9 the same.

## Metrics that differ

| Metric | First run | Re-run | Same estimate | Same CI |
|---|---|---|---|---|
| sd_ratio_within_airline_seat | 0.395 [0.361, 0.435] | 0.369 [0.351, 0.389] | no | no |
| h5_n_trait_subset | 82.000 [37.000, 66.000] | 82.000 [58.000, 107.000] | yes | no |
| h5_mae_L2 | 3.646 [3.286, 3.977] | 3.646 [3.188, 4.079] | yes | no |
| h5_mae_L3 | 3.841 [3.488, 4.185] | 3.841 [3.397, 4.289] | yes | no |
| h5_mae_diff_L2_minus_L3 | -0.195 [-0.409, -0.018] | -0.195 [-0.437, 0.065] | yes | no |
| h5_bias_L2 | 2.159 [1.434, 2.848] | 2.159 [1.220, 3.028] | yes | no |
| h5_bias_L3 | 2.573 [1.851, 3.326] | 2.573 [1.605, 3.493] | yes | no |
| h5_sd_ratio_L2 | 0.442 [0.394, 0.501] | 0.442 [0.378, 0.522] | yes | no |
| h5_sd_ratio_L3 | 0.412 [0.372, 0.456] | 0.412 [0.362, 0.468] | yes | no |

## Verdicts

| Hypothesis | First run | Re-run | Same |
|---|---|---|---|
| H1 | supported | supported | yes |
| H2 | supported | supported | yes |
| H3 business_vs_economy_class | supported (compressed) | supported | yes |
| H3 business_vs_leisure_traveller | rejected (not compressed) | rejected | yes |
| H3 full_service_vs_low_cost | rejected (not compressed) | rejected | yes |
| H4 | rejected | rejected | yes |
| H5 | rejected | rejected | yes |
| Usable for ranking airlines | no | no | yes |
| Usable for predicting levels | no | no | yes |

## Reported by one run only (not compared)

- First run only: mae
- Re-run only: H1_share_recommend_diff_L2
- The re-run adds an overall H3 row (supported only if all three gaps pass); the first run gives one verdict per gap.
