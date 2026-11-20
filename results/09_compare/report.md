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

## Exploratory (added 2026-11-20 after reading the results; descriptive, not hypothesis tests)

Synthetic vs real rating by real-rating band (`exploratory_by_real_band.csv`):

| Real rating | n | Mean real | Mean synthetic | Synthetic recommends |
|---|---|---|---|---|
| 1 | 1,069 | 1.00 | 5.99 | 23% |
| 2-3 | 509 | 2.40 | 6.23 | 30% |
| 4-7 | 484 | 5.69 | 6.54 | 37% |
| 8-9 | 567 | 8.53 | 6.42 | 35% |
| 10 | 371 | 10.00 | 6.67 | 40% |

Airlines by real mean, with the synthetic rank (`exploratory_airline_means.csv`; rank 1 = best):

| Airline | Model | Mean real | Mean synthetic | Rank real | Rank synthetic |
|---|---|---|---|---|---|
| china-southern-airlines | full_service | 7.88 | 5.69 | 1 | 22 |
| garuda-indonesia | full_service | 7.86 | 6.60 | 2 | 12 |
| qatar-airways | full_service | 7.26 | 7.84 | 3 | 3 |
| singapore-airlines | full_service | 6.81 | 8.32 | 4 | 1 |
| cathay-pacific-airways | full_service | 6.22 | 7.87 | 5 | 2 |
| thai-airways | full_service | 6.05 | 6.24 | 6 | 14 |
| malaysia-airlines | full_service | 5.49 | 5.90 | 7 | 18 |
| air-france | full_service | 5.08 | 5.73 | 8 | 21 |
| lufthansa | full_service | 5.05 | 6.14 | 9 | 15.5 |
| swiss-international-air-lines | full_service | 4.81 | 7.23 | 10 | 5 |
| emirates | full_service | 4.75 | 7.48 | 11 | 4 |
| klm-royal-dutch-airlines | full_service | 4.48 | 6.87 | 12 | 8 |
| virgin-australia | hybrid | 4.46 | 6.61 | 13 | 11 |
| philippine-airlines | full_service | 4.32 | 6.25 | 14 | 13 |
| british-airways | full_service | 4.13 | 5.68 | 15 | 23 |
| aer-lingus | hybrid | 4.09 | 6.14 | 16 | 15.5 |
| turkish-airlines | full_service | 3.93 | 7.09 | 17 | 6 |
| spicejet | low_cost | 3.74 | 5.04 | 18 | 29 |
| delta-air-lines | full_service | 3.65 | 5.81 | 19 | 19 |
| air-canada | full_service | 3.63 | 5.93 | 20 | 17 |
| sas-scandinavian-airlines | full_service | 3.61 | 5.79 | 21 | 20 |
| airasia | low_cost | 3.58 | 5.19 | 22 | 27 |
| etihad-airways | full_service | 3.57 | 7.00 | 23 | 7 |
| aeromexico | full_service | 3.47 | 5.60 | 24 | 25 |
| air-india | full_service | 3.43 | 5.02 | 25 | 30 |
| alaska-airlines | full_service | 3.30 | 6.76 | 26 | 9 |
| jetblue-airways | low_cost | 3.06 | 6.71 | 27 | 10 |
| jetstar-airways | low_cost | 2.97 | 5.14 | 28 | 28 |
| american-airlines | full_service | 2.59 | 5.61 | 29.5 | 24 |
| united-airlines | full_service | 2.59 | 5.28 | 29.5 | 26 |
