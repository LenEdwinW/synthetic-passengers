"""13_compare_rerun.py: the first run (09_compare.py) vs. the blind fresh-session re-run (12_fresh_rerun.py).

plan.md §7.6; skill fresh-rerun step 5; docs/verification/run_twice.md (run B).

Input   results/09_compare/metrics.csv, results/09_compare/hypotheses.csv        (first run)
        results/12_fresh_rerun/metrics.csv, results/12_fresh_rerun/hypotheses.csv (fresh re-run)
Output  results/13_compare_rerun/comparison.csv   one row per metric both runs report: both estimates and CIs,
                                                  the differences, same estimate / same CI (to 3 decimals)
        results/13_compare_rerun/verdicts.csv     one row per hypothesis: both verdicts, same yes/no
        results/13_compare_rerun/comparison.md    both tables in words

Run from the project root:  uv run python src/13_compare_rerun.py
The two scripts name their metrics differently; NAMES maps first-run name -> re-run name. A metric only one run
reports is listed at the end, not compared.
"""

from pathlib import Path

import pandas as pd

A, B, OUT = Path("results/09_compare"), Path("results/12_fresh_rerun"), Path("results/13_compare_rerun")
NAMES = {
    "mean_real": "H1_mean_real",
    "mean_synthetic": "H1_mean_synthetic_L2",
    "bias_mean_diff": "H1_mean_paired_diff_L2",
    "recommend_share_real": "H1_share_recommend_real",
    "recommend_share_synthetic": "H1_share_recommend_synthetic_L2",
    "sd_real": "H2_sd_real",
    "sd_synthetic": "H2_sd_synthetic_L2",
    "sd_ratio": "H2_sd_ratio",
    "sd_ratio_within_airline_seat": "H2_sd_ratio_within_airline_seat",
    "gap_real_business_vs_economy_class": "H3_cabin_business_vs_economy_gap_real",
    "gap_synthetic_business_vs_economy_class": "H3_cabin_business_vs_economy_gap_synthetic_L2",
    "gap_ratio_business_vs_economy_class": "H3_cabin_business_vs_economy_gap_ratio",
    "gap_real_business_vs_leisure_traveller": "H3_traveller_business_vs_leisure_gap_real",
    "gap_synthetic_business_vs_leisure_traveller": "H3_traveller_business_vs_leisure_gap_synthetic_L2",
    "gap_ratio_business_vs_leisure_traveller": "H3_traveller_business_vs_leisure_gap_ratio",
    "gap_real_full_service_vs_low_cost": "H3_model_fullservice_vs_lowcost_gap_real",
    "gap_synthetic_full_service_vs_low_cost": "H3_model_fullservice_vs_lowcost_gap_synthetic_L2",
    "gap_ratio_full_service_vs_low_cost": "H3_model_fullservice_vs_lowcost_gap_ratio",
    "spearman_rho_airlines": "H4_spearman_rho_airline_means",
    "mae_airline_means": "VERDICT_mae_airline_means_L2",
    "h5_n_trait_subset": "H5_n_trait_subset",
    "h5_mae_L2": "H5_mae_L2",
    "h5_mae_L3": "H5_mae_L3",
    "h5_mae_diff_L2_minus_L3": "H5_mae_diff_L2_minus_L3",
    "h5_bias_L2": "H5_bias_L2",
    "h5_bias_L3": "H5_bias_L3",
    "h5_sd_ratio_L2": "H5_sd_ratio_L2",
    "h5_sd_ratio_L3": "H5_sd_ratio_L3",
}
HYP = {  # first-run hypothesis label -> re-run label
    "H1": "H1", "H2": "H2",
    "H3 business_vs_economy_class": "H3_cabin_business_vs_economy",
    "H3 business_vs_leisure_traveller": "H3_traveller_business_vs_leisure",
    "H3 full_service_vs_low_cost": "H3_model_fullservice_vs_lowcost",
    "H4": "H4", "H5": "H5",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    a = pd.read_csv(A / "metrics.csv").set_index("metric")
    b = pd.read_csv(B / "metrics.csv").set_index("metric")
    rows = []
    for na, nb in NAMES.items():
        ra, rb = a.loc[na], b.loc[nb]
        row = {"metric": na, "rerun_name": nb,
               "first_estimate": ra.estimate, "first_ci_low": ra.ci_low, "first_ci_high": ra.ci_high,
               "rerun_estimate": rb.estimate, "rerun_ci_low": rb.ci_low, "rerun_ci_high": rb.ci_high}
        row["diff_estimate"] = rb.estimate - ra.estimate
        row["same_estimate"] = round(ra.estimate, 3) == round(rb.estimate, 3)
        row["same_ci"] = (round(ra.ci_low, 3), round(ra.ci_high, 3)) == (round(rb.ci_low, 3), round(rb.ci_high, 3))
        rows.append(row)
    comp = pd.DataFrame(rows)
    comp.round(4).to_csv(OUT / "comparison.csv", index=False)

    ha = pd.read_csv(A / "hypotheses.csv")
    hb = pd.read_csv(B / "hypotheses.csv").set_index("hypothesis")
    ver = []
    for _, r in ha[ha.hypothesis.isin(HYP)].iterrows():
        vb = hb.loc[HYP[r.hypothesis], "verdict"]
        va = r.verdict
        ver.append({"hypothesis": r.hypothesis, "first_verdict": va, "rerun_verdict": vb,
                    "same": va.split(" ")[0] == vb.split(" ")[0]})
    for label, rb_label in [("Usable for ranking airlines", "VERDICT_ranking"), ("Usable for predicting levels", "VERDICT_levels")]:
        va = ha.loc[ha.statement.str.startswith(label), "verdict"].iloc[0]
        vb = hb.loc[rb_label, "verdict"]
        ver.append({"hypothesis": label, "first_verdict": va, "rerun_verdict": vb, "same": va == vb})
    ver = pd.DataFrame(ver)
    ver.to_csv(OUT / "verdicts.csv", index=False)

    only_a = sorted(set(a.index) - set(NAMES) - {"n", "n_airlines"})
    only_b = sorted(set(b.index) - set(NAMES.values()))
    f = lambda e, lo, hi: f"{e:.3f} [{lo:.3f}, {hi:.3f}]"
    md = ["# First run vs. blind fresh-session re-run", "",
          "Made by `src/13_compare_rerun.py` from `results/09_compare/` and `results/12_fresh_rerun/`. "
          "\"Same\" = equal when rounded to 3 decimals.", "",
          f"**Metrics compared:** {len(comp)}. Same estimate: {comp.same_estimate.sum()}. Same CI: {comp.same_ci.sum()}. "
          f"**Verdicts:** {ver.same.sum()} of {len(ver)} the same.", "",
          "## Metrics that differ", "", "| Metric | First run | Re-run | Same estimate | Same CI |", "|---|---|---|---|---|"]
    for r in comp[~(comp.same_estimate & comp.same_ci)].itertuples():
        md.append(f"| {r.metric} | {f(r.first_estimate, r.first_ci_low, r.first_ci_high)} | "
                  f"{f(r.rerun_estimate, r.rerun_ci_low, r.rerun_ci_high)} | {'yes' if r.same_estimate else 'no'} | "
                  f"{'yes' if r.same_ci else 'no'} |")
    md += ["", "## Verdicts", "", "| Hypothesis | First run | Re-run | Same |", "|---|---|---|---|"]
    md += [f"| {r.hypothesis} | {r.first_verdict} | {r.rerun_verdict} | {'yes' if r.same else 'no'} |" for r in ver.itertuples()]
    md += ["", "## Reported by one run only (not compared)", "",
           f"- First run only: {', '.join(only_a) or 'none'}", f"- Re-run only: {', '.join(only_b) or 'none'}",
           "- The re-run adds an overall H3 row (supported only if all three gaps pass); the first run gives one verdict per gap."]
    (OUT / "comparison.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
