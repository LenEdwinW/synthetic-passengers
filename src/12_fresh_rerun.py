"""12_fresh_rerun.py: independent fresh-session re-run of the analysis H1-H5 (plan.md §3, §6, §7.6).

Written from plan.md alone (docs/agent_briefs/blind_rerun.md), without the first run's code or numbers.
Inputs (finished, not regenerated here):
  data/derived/sample.csv              3,000 real reviews (overall_rating, recommended, segments)
  data/derived/synthetic.csv           model answers per raw_row x level (L2 for all, L3 for the trait subset)
  data/raw/airline_business_model.csv  business model per airline (semicolon-separated)
Outputs (only here): results/12_fresh_rerun/metrics.csv, hypotheses.csv
The choices not fixed by plan.md are listed in results/12_fresh_rerun/choices.md.

Run from the project root:  uv run python src/12_fresh_rerun.py
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SEED = 20595
N_BOOT = 2000
OUT = Path("results/12_fresh_rerun")
OUT.mkdir(parents=True, exist_ok=True)


def log_rows(step, before, after, reason):
    print(f"[{step}] rows {before:,} -> {after:,} (dropped {before - after:,}): {reason}")


# ---------------------------------------------------------------- load
sample = pd.read_csv("data/derived/sample.csv")
synth = pd.read_csv("data/derived/synthetic.csv")
bm = pd.read_csv("data/raw/airline_business_model.csv", sep=";")
print(f"sample.csv: {len(sample):,} rows; synthetic.csv: {len(synth):,} rows; business model: {len(bm)} airlines")
assert sample["raw_row"].is_unique, "raw_row must be unique in sample.csv"
assert bm["airline_name"].is_unique

# ---------------------------------------------------------------- clean the synthetic answers
n0 = len(synth)
synth = synth[synth["valid"].astype(bool)].copy()
log_rows("S1", n0, len(synth), "drop synthetic answers with valid == False (never repaired)")
n0 = len(synth)
synth = synth[synth["overall"].between(1, 10)].copy()
log_rows("S2", n0, len(synth), "drop synthetic overall ratings outside 1-10")
assert not synth.duplicated(["raw_row", "level"]).any(), "one answer per raw_row x level expected"

l2 = synth[synth["level"] == "L2"][["raw_row", "overall", "recommended"]].rename(
    columns={"overall": "syn_l2", "recommended": "syn_rec_l2"})
l3 = synth[synth["level"] == "L3"][["raw_row", "overall", "recommended"]].rename(
    columns={"overall": "syn_l3", "recommended": "syn_rec_l3"})
print(f"L2 answers: {len(l2):,}; L3 answers: {len(l3):,}")

# ---------------------------------------------------------------- build the paired table
df = sample[["raw_row", "airline_name", "seat_type", "type_of_traveller", "overall_rating", "recommended"]].copy()
df = df.rename(columns={"overall_rating": "real", "recommended": "real_rec_raw"})

n0 = len(df)
df = df.merge(bm[["airline_name", "business_model"]], on="airline_name", how="left", validate="many_to_one")
log_rows("M1", n0, len(df), "left join business model on airline_name")
assert df["business_model"].notna().all(), "every sampled airline must have a business model"

n0 = len(df)
df = df.merge(l2, on="raw_row", how="inner", validate="one_to_one")
log_rows("M2", n0, len(df), "inner join L2 synthetic answer on raw_row (reviews without a valid L2 answer leave)")

n0 = len(df)
df = df.merge(l3, on="raw_row", how="left", validate="one_to_one")
log_rows("M3", n0, len(df), "left join L3 answer on raw_row (only the trait subset has one)")
unmatched_l3 = set(l3["raw_row"]) - set(df["raw_row"])
assert not unmatched_l3, f"L3 answers without an L2 pair: {len(unmatched_l3)}"

n0 = len(df)
df = df[df["real"].between(1, 10)].copy()
log_rows("F1", n0, len(df), "drop reviews with a real overall rating missing or outside 1-10")

# recommended: real is 'yes'/'no', synthetic is boolean
df["real_rec"] = df["real_rec_raw"].map({"yes": 1.0, "no": 0.0})
df["syn_rec_l2"] = df["syn_rec_l2"].astype(float)
df["syn_rec_l3"] = df["syn_rec_l3"].map({True: 1.0, False: 0.0})
print(f"real recommended missing: {df['real_rec'].isna().sum()} (kept for ratings, left out of the share)")

# segment groups (H3); premium_economy, first_class, hybrid are outside the comparisons
df["g_cabin"] = df["seat_type"].map({"business_class": "A", "economy_class": "B"})
df["g_trip"] = np.where(df["type_of_traveller"] == "business", "A",
                        np.where(df["type_of_traveller"].isin(["solo_leisure", "couple_leisure", "family_leisure"]), "B", None))
df["g_model"] = df["business_model"].map({"full_service": "A", "low_cost": "B"})
for g, lab in [("g_cabin", "business_class(A) vs economy_class(B)"),
               ("g_trip", "business(A) vs leisure(B)"),
               ("g_model", "full_service(A) vs low_cost(B)")]:
    vc = df[g].value_counts(dropna=False).to_dict()
    print(f"H3 {lab}: {vc}; airlines with group B: {df.loc[df[g] == 'B', 'airline_name'].nunique()}")

df["has_l3"] = df["syn_l3"].notna()
print(f"trait subset (reviews with an L3 answer): {df['has_l3'].sum()} of {len(df)}, "
      f"airlines: {df.loc[df['has_l3'], 'airline_name'].nunique()}")
print(f"final paired table: {len(df):,} reviews, {df['airline_name'].nunique()} airlines")


# ---------------------------------------------------------------- metrics
def gap(d, gcol, col):
    a = d.loc[d[gcol] == "A", col]
    b = d.loc[d[gcol] == "B", col]
    if len(a) == 0 or len(b) == 0:
        return np.nan
    return a.mean() - b.mean()


def pooled_within_sd(d, col, cells):
    grp = d.groupby(cells)[col]
    n = grp.count()
    var = grp.var(ddof=1)
    keep = n >= 2
    return np.sqrt(((n[keep] - 1) * var[keep]).sum() / (n[keep] - 1).sum())


def metrics(d):
    m = {}
    # H1 bias
    m["H1_mean_real"] = d["real"].mean()
    m["H1_mean_synthetic_L2"] = d["syn_l2"].mean()
    m["H1_mean_paired_diff_L2"] = (d["syn_l2"] - d["real"]).mean()
    rr = d["real_rec"].dropna()
    m["H1_share_recommend_real"] = rr.mean()
    m["H1_share_recommend_synthetic_L2"] = d["syn_rec_l2"].mean()
    m["H1_share_recommend_diff_L2"] = d["syn_rec_l2"].mean() - rr.mean()
    # H2 spread
    m["H2_sd_real"] = d["real"].std(ddof=1)
    m["H2_sd_synthetic_L2"] = d["syn_l2"].std(ddof=1)
    m["H2_sd_ratio"] = m["H2_sd_synthetic_L2"] / m["H2_sd_real"]
    # within airline x seat: pooled within-cell SD (cells with >= 2 reviews); the bootstrap
    # copy id keeps a duplicated airline as its own cell
    cells = ["boot_cluster", "seat_type"] if "boot_cluster" in d else ["airline_name", "seat_type"]
    m["H2_sd_ratio_within_airline_seat"] = pooled_within_sd(d, "syn_l2", cells) / pooled_within_sd(d, "real", cells)
    # H3 segment gaps
    for key, g in [("cabin_business_vs_economy", "g_cabin"),
                   ("traveller_business_vs_leisure", "g_trip"),
                   ("model_fullservice_vs_lowcost", "g_model")]:
        rg, sg = gap(d, g, "real"), gap(d, g, "syn_l2")
        m[f"H3_{key}_gap_real"] = rg
        m[f"H3_{key}_gap_synthetic_L2"] = sg
        m[f"H3_{key}_gap_ratio"] = sg / rg if (not np.isnan(rg) and rg != 0) else np.nan
    # H4 ranking: airline means (in the bootstrap, a duplicated airline is a separate point)
    key = "boot_cluster" if "boot_cluster" in d else "airline_name"
    am = d.groupby(key)[["real", "syn_l2"]].mean()
    m["H4_spearman_rho_airline_means"] = spearmanr(am["real"], am["syn_l2"]).statistic
    m["VERDICT_mae_airline_means_L2"] = (am["syn_l2"] - am["real"]).abs().mean()
    # H5 trait subset
    t = d[d["has_l3"]]
    if len(t) >= 2:
        mae2 = (t["syn_l2"] - t["real"]).abs().mean()
        mae3 = (t["syn_l3"] - t["real"]).abs().mean()
        m["H5_n_trait_subset"] = len(t)
        m["H5_mae_L2"] = mae2
        m["H5_mae_L3"] = mae3
        m["H5_mae_diff_L2_minus_L3"] = mae2 - mae3
        m["H5_bias_L2"] = (t["syn_l2"] - t["real"]).mean()
        m["H5_bias_L3"] = (t["syn_l3"] - t["real"]).mean()
        m["H5_sd_ratio_L2"] = t["syn_l2"].std(ddof=1) / t["real"].std(ddof=1)
        m["H5_sd_ratio_L3"] = t["syn_l3"].std(ddof=1) / t["real"].std(ddof=1)
    return m


point = metrics(df)

# ---------------------------------------------------------------- cluster bootstrap by airline
rng = np.random.default_rng(SEED)
airlines = np.array(sorted(df["airline_name"].unique()))
by_airline = {a: g for a, g in df.groupby("airline_name")}
boot = []
for b in range(N_BOOT):
    draw = rng.choice(airlines, size=len(airlines), replace=True)
    d = pd.concat([by_airline[a].assign(boot_cluster=i) for i, a in enumerate(draw)], ignore_index=True)
    boot.append(metrics(d))
boot = pd.DataFrame(boot)

rows = []
for name, est in point.items():
    s = boot[name].dropna() if name in boot else pd.Series(dtype=float)
    lo, hi = (np.percentile(s, [2.5, 97.5]) if len(s) else (np.nan, np.nan))
    rows.append({"metric": name, "estimate": est, "ci_low": lo, "ci_high": hi, "n_boot_used": len(s)})
met = pd.DataFrame(rows)
met.to_csv(OUT / "metrics.csv", index=False, float_format="%.4f")
print(met.to_string(index=False, float_format=lambda x: f"{x:.3f}"))


# ---------------------------------------------------------------- verdicts (plan.md §3)
def r(name):
    row = met.set_index("metric").loc[name]
    return row["estimate"], row["ci_low"], row["ci_high"]


def fmt(name):
    e, lo, hi = r(name)
    return f"{e:.3f} [{lo:.3f}, {hi:.3f}]"


hyp = []
e, lo, hi = r("H1_mean_paired_diff_L2")
hyp.append(("H1", "mean paired diff synthetic - real (L2)", fmt("H1_mean_paired_diff_L2"),
            "rejected" if lo <= 0 else "supported",
            "rejected if CI includes 0 or is negative"))
e, lo, hi = r("H2_sd_ratio")
hyp.append(("H2", "SD ratio synthetic / real (L2)", fmt("H2_sd_ratio"),
            "rejected" if hi >= 1 else "supported",
            "rejected if CI includes or exceeds 1"))
h3_all = True
for key, lab in [("cabin_business_vs_economy", "business vs economy class"),
                 ("traveller_business_vs_leisure", "business vs leisure traveller"),
                 ("model_fullservice_vs_lowcost", "full-service vs low-cost")]:
    rg = r(f"H3_{key}_gap_real")[0]
    sg = r(f"H3_{key}_gap_synthetic_L2")[0]
    e, lo, hi = r(f"H3_{key}_gap_ratio")
    opposite = np.sign(sg) != np.sign(rg)
    not_compressed = hi >= 1
    v = "rejected" if (opposite or not_compressed) else "supported"
    h3_all &= v == "supported"
    hyp.append((f"H3_{key}", f"gap ratio {lab} (real gap {rg:.3f}, synthetic gap {sg:.3f})",
                fmt(f"H3_{key}_gap_ratio"), v,
                "rejected if synthetic gap has the opposite sign or CI of the ratio reaches 1"))
hyp.append(("H3", "all three segment gaps reproduced in direction and compressed", "see H3_* rows",
            "supported" if h3_all else "rejected", "supported only if every gap passes"))
e, lo, hi = r("H4_spearman_rho_airline_means")
hyp.append(("H4", "Spearman rho of 30 airline means, real vs synthetic L2", fmt("H4_spearman_rho_airline_means"),
            "rejected" if e < 0.5 else "supported", "rejected if rho (point estimate) < 0.5"))
e, lo, hi = r("H5_mae_diff_L2_minus_L3")
n5 = int(point["H5_n_trait_subset"])
hyp.append(("H5", f"MAE(L2) - MAE(L3) on the trait subset (n = {n5})", fmt("H5_mae_diff_L2_minus_L3"),
            "rejected" if lo <= 0 else "supported", "rejected if CI includes 0 or is negative"))
rho = point["H4_spearman_rho_airline_means"]
mae_a = point["VERDICT_mae_airline_means_L2"]
rank_ok = rho >= 0.7
level_ok = rank_ok and mae_a <= 0.5
hyp.append(("VERDICT_ranking", "usable for ranking airlines (rho >= 0.7)", fmt("H4_spearman_rho_airline_means"),
            "yes" if rank_ok else "no", "point estimate of rho"))
hyp.append(("VERDICT_levels", "usable for predicting levels (rho >= 0.7 and MAE of airline means <= 0.5)",
            fmt("VERDICT_mae_airline_means_L2"), "yes" if level_ok else "no", "point estimates"))

hyp = pd.DataFrame(hyp, columns=["hypothesis", "metric", "estimate_ci95", "verdict", "rule"])
hyp.to_csv(OUT / "hypotheses.csv", index=False)
print()
print(hyp.to_string(index=False))
print(f"\nwrote {OUT / 'metrics.csv'} and {OUT / 'hypotheses.csv'}")
