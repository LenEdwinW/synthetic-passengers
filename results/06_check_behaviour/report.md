# Behaviour labels: model vs. checked truth

Made by `src/06_check_behaviour.py`. Truth = the user's code where checked (all disagreements + sampled agreements), otherwise the code both coders agreed on.

| Trait | Half | n | Model accuracy | Model κ | Cases (truth) | Cases (model) | Claude κ |
|---|---|---|---|---|---|---|---|
| travel_party | random | 100 | 0.90 | 0.45 | 14 | 5 | 0.87 |
| travel_party | enriched | 100 | 0.76 | 0.45 | 35 | 18 | 0.92 |
| travel_party | all | 200 | 0.83 | 0.47 | 49 | 23 | 0.91 |
| loyalty_status | random | 100 | 0.99 | 0.80 | 3 | 2 | 1.00 |
| loyalty_status | enriched | 100 | 0.92 | 0.73 | 18 | 16 | 0.83 |
| loyalty_status | all | 200 | 0.95 | 0.75 | 21 | 18 | 0.86 |
| airline_familiarity | random | 100 | 0.87 | 0.33 | 15 | 6 | 0.96 |
| airline_familiarity | enriched | 100 | 0.76 | 0.41 | 32 | 18 | 0.91 |
| airline_familiarity | all | 200 | 0.81 | 0.40 | 47 | 24 | 0.93 |

**Checked agreements overturned by the user:** travel_party agree_found: 0 of 5; travel_party agree_none: 1 of 5; loyalty_status agree_found: 1 of 5; loyalty_status agree_none: 1 of 5; airline_familiarity agree_found: 0 of 5; airline_familiarity agree_none: 1 of 2

**Disagreements, whose side the user took:** travel_party: model 2, Claude 29, neither 4 (of 35); loyalty_status: model 2, Claude 6, neither 1 (of 9); airline_familiarity: model 2, Claude 34, neither 2 (of 38)

**Claude quotes failing the verbatim rule (downgraded):** {'travel_party': 0, 'loyalty_status': 0, 'airline_familiarity': 0}

**Kept in L3** (model κ ≥ 0.6 on the enriched half): loyalty_status

**Cue gate (random half):** travel_party: 2 of 14 true cases had no cue word; loyalty_status: 1 of 3 true cases had no cue word; airline_familiarity: 4 of 15 true cases had no cue word

**Leakage check:** R² 0.274 with L2 attributes, 0.276 with the traits added (Δ +0.001; flag if > 0.1): not flagged.

Caveat: agreements that were not checked are assumed correct; `agreement_check.csv` shows how often a checked agreement was wrong. Both coders are models, so errors they share are only caught by that sample.
