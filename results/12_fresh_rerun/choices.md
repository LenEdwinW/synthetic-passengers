# choices.md: choices made in the fresh-session re-run that plan.md did not fix

Made by the fresh session on 2026-11-30, from `plan.md` (v0.4), `data/README.md`, `docs/taxonomy.json`, `docs/codebook.md` and `docs/fresh_rerun_brief.md` only. Script: `src/12_fresh_rerun.py`. One line per choice: what I chose, and why.

## Data and pairing

1. **Pairing key = `raw_row`**, sample inner-joined to the L2 answers (one-to-one, asserted). Why: `raw_row` is the review ID in both files.
2. **Invalid answers are dropped, never repaired** (`valid == False` filter, plus a 1–10 range check on `overall`). Why: plan §5.3/§10.12 say invalid is counted, never fixed. In this data 0 of 3,082 answers were invalid, so the filter removes nothing.
3. **A review without a valid L2 answer leaves the whole analysis** (inner join). Why: the comparison is paired (plan §5.1). Here all 3,000 have one.
4. **Real outcome = `overall_rating` as is** (integers 1–10), no rescaling. Why: same scale as the persona's question.
5. **Real `recommended` coded yes = 1, no = 0; synthetic boolean True = 1.** A missing real value would be left out of the real share only (none in the sample).
6. **Business model read with `sep=";"`** and joined on `airline_name` (many-to-one, asserted complete). Why: data/README.md §5.

## H1 (bias)

7. **Headline = mean of the 3,000 paired differences, synthetic L2 − real**, every review weighted equally. Why: plan §6.1 says "mean paired difference"; with 100 reviews per airline, review weighting equals airline weighting.
8. **H1 uses L2 only**, not L3. Why: L2 exists for all reviews; L3 only for the trait subset (H5).
9. **Recommendation shares (real, synthetic, difference) are reported as secondary metrics with CIs**, but do not enter the H1 verdict. Why: plan §10.2, the rating is the primary outcome.
10. **Rejection test on the CI, not on a p-value:** H1 rejected if the CI's lower bound ≤ 0.

## H2 (spread)

11. **SD with ddof = 1 over all 3,000 reviews**, ratio = SD(synthetic L2) / SD(real). Why: the plain sample SD; plan does not say which.
12. **"Within airline × seat" = pooled within-cell SD** (sqrt of the pooled within-cell variance over cells with ≥ 2 reviews), ratio synthetic / real. Reported as a secondary metric; the H2 verdict uses the overall ratio. Why: plan §6.2 names the metric but not how to combine cells; pooling avoids unstable ratios in tiny cells.
13. **In the bootstrap, a duplicated airline is a separate cell** (its own copy id) for the within-cell SD and for the airline means of H4. Why: otherwise duplicates would merge into one cell and shrink the within-cell variance.

## H3 (segment gaps)

14. **Cabin gap = `business_class` − `economy_class` mean only.** `premium_economy` (117) and `first_class` (76) are left out of both groups. Why: plan names "business vs. economy class"; adding first to business or premium economy to economy would mix cabins plan does not name.
15. **Traveller gap = `business` − leisure**, leisure = `solo_leisure` + `couple_leisure` + `family_leisure` pooled (review-weighted). Why: those are the three leisure codes in the taxonomy; plan says "business vs. leisure traveller".
16. **Business-model gap = `full_service` − `low_cost`; the 2 hybrid airlines (Aer Lingus, Virgin Australia, 200 reviews) are left out of this gap only**, but stay in every other metric. Why: plan §11 lists 4 low-cost airlines ("6 incl. hybrid"), so the low-cost group is the 4; taxonomy keeps hybrid as a separate code.
17. **Gap = difference of group means over reviews** (not mean of airline-level gaps). Why: simplest reading of "gap"; same unit as H1.
18. **Gap ratio = synthetic gap / real gap** (synthetic L2). Why: plan §6.3 "gap ratio"; ratio < 1 = compressed.
19. **"Opposite sign" is judged on the point estimates of the two gaps; "as large as it" on the CI of the ratio** (rejected if the upper bound ≥ 1, which covers both "includes 1" and "exceeds 1"). Why: plan §3 gives the CI only for the ratio.
20. **H3 overall is supported only if all three gaps pass;** each gap also gets its own verdict row. Why: H3 is stated for the real segment gaps in general; one failing gap is a counter-example.
21. **Bootstrap resamples where a gap cannot be computed** (no low-cost airline drawn: 22 of 2,000) **are dropped from that metric's CI only**; `n_boot_used` in metrics.csv shows it. Why: the gap is undefined there; I did not stratify the bootstrap by business model because plan says "cluster bootstrap by airline" without strata.
22. **The traveller gap ratio is reported, but its CI is meaningless** (real gap −0.10 with a CI through 0, so the ratio's denominator crosses 0; CI −17 to 18). I kept the rule as written (CI includes 1 → rejected) and flag it here rather than change the rule. The two gaps have the same sign at the point estimate (both negative), so the rejection comes from the size test, not the direction.

## H4 (ranking) and the verdict rule

23. **Airline means = mean of the 100 reviews per airline; synthetic = L2.** Why: L2 covers every review.
24. **Spearman ρ via scipy, ties get average ranks** (scipy default). Why: standard; ties are unlikely with 100-review means.
25. **H4 is judged on the point estimate of ρ** (rejected if ρ < 0.5), CI reported alongside. Why: plan §3 says "if ρ is below 0.5", no CI. Note: the estimate (0.490) is just below the threshold and the CI (0.13 to 0.75) spans it, so this verdict is fragile.
26. **"MAE of airline mean ratings" = mean over the 30 airlines of |synthetic L2 mean − real mean|.** Why: plan §3 verdict rule; L2 again.
27. **Verdict rule judged on point estimates** (ρ ≥ 0.7 for ranking; additionally MAE ≤ 0.5 for levels). Why: plan gives the thresholds without CIs.

## H5 (behaviours)

28. **Trait subset = the reviews that have an L3 answer in synthetic.csv** (82 reviews, 23 airlines), as the brief says. I did not rebuild the subset from behaviour.csv.
29. **MAE(L2) and MAE(L3) on the same 82 reviews, difference L2 − L3** (positive = L3 better). Bias and SD ratio for both levels reported as secondary metrics (plan §6.5).
30. **H5 bootstrap = the same airline-cluster resample as everything else** (all 30 airlines drawn; the subset is the drawn airlines' L3 reviews), so the subset size varies across resamples (58–107). Why: one joint bootstrap for all metrics; airlines without subset reviews simply contribute none.
31. **No leakage caveat applied here.** The leakage regression (plan §5.3) belongs to script 06 and is outside the brief's list of metrics.

## Inference and output

32. **Cluster bootstrap: draw 30 airlines with replacement, take all their reviews, recompute every metric; 2,000 resamples; one `numpy.random.default_rng(20595)` stream; airlines drawn from the sorted list of names.** Why: plan §6; sorting makes the draw reproducible regardless of file order.
33. **Percentile CIs (2.5th and 97.5th percentiles)**, not BCa or basic. Why: plan does not say; percentile is the simplest and does not assume symmetry.
34. **Point estimates come from the full data, not the bootstrap mean.**
35. **Numbers stored with 4 decimals in metrics.csv, 3 in hypotheses.csv.** Rounding only at output.
36. **The verdict labels are "supported" / "rejected"** (not rejected ≠ proven). For the verdict rule: "yes" / "no".
37. **No figures** (distribution plot of plan §6.2 not made). Why: the brief asks only for metrics.csv, hypotheses.csv and choices.md.
