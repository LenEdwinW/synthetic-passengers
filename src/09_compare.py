"""09_compare.py: real vs. synthetic passengers, hypotheses H1-H5 (plan.md §3, §6).

Input   data/derived/synthetic.csv              (08_run_personas.py) raw_row, level, overall, recommended, valid
        data/derived/sample.csv                 (04_sample.py) the real answers and segments
        data/raw/airline_business_model.csv     (user-checked; semicolon-separated)
Output  results/09_compare/pairs.csv            one row per review x level: real and synthetic answer
        results/09_compare/task6_check.xlsx     L2 pairs, 4 columns, for the user's Excel recomputation (hand check Task 6; rule 9)
        results/09_compare/metrics.csv          every metric with its 95% cluster-bootstrap CI
        results/09_compare/hypotheses.csv       verdict per hypothesis, by the rules fixed in plan.md §3
        results/09_compare/report.md            the numbers in words, generated here
        results/09_compare/exploratory_by_real_band.csv  EXPLORATORY (not a hypothesis): synthetic vs real by real-rating band
        results/09_compare/exploratory_airline_means.csv EXPLORATORY: real and synthetic mean rating and rank per airline
        results/09_compare/fig_*.png            distribution, airline means, segment gaps

Run from the project root:
  uv run python src/09_compare.py                 the real analysis
  uv run python src/09_compare.py --pilot         pipeline test on the 50 pilot answers
                                                  (writes to results/09_compare/pilot/, NOT a result)

Inference: cluster bootstrap by airline (airlines resampled with replacement), 2,000 resamples,
seed 20595, percentile 95% CIs (plan.md §6).
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

SYNTH = Path("data/derived/synthetic.csv")
PILOT = Path("results/08_run_personas/pilot_pairs.csv")
SAMPLE = Path("data/derived/sample.csv")
BUSINESS = Path("data/raw/airline_business_model.csv")
SEED, N_BOOT = 20595, 2000
MIN_CELL = 5          # airline x seat cells need >= 5 reviews for a within-cell SD ratio
# Thresholds fixed in plan.md §3 (confirmed 2026-11-18)
H4_MIN_RHO, RANK_RHO, LEVEL_MAE = 0.5, 0.7, 0.5
LEISURE = ["solo_leisure", "couple_leisure", "family_leisure"]
GAPS = {  # name: (column, group A, group B)  gap = mean(A) - mean(B)
    "business_vs_economy_class": ("seat_type", ["business_class"], ["economy_class"]),
    "business_vs_leisure_traveller": ("type_of_traveller", ["business"], LEISURE),
    "full_service_vs_low_cost": ("business_model", ["full_service"], ["low_cost"]),
}


def load(pilot):
    real = pd.read_csv(SAMPLE, usecols=["raw_row", "airline_name", "overall_rating", "recommended",
                                        "seat_type", "type_of_traveller"]
                       ).rename(columns={"recommended": "real_recommended"})
    bm = pd.read_csv(BUSINESS, sep=";", usecols=["airline_name", "business_model"])
    n = len(real)
    real = real.merge(bm, on="airline_name", how="left")
    assert len(real) == n and real["business_model"].notna().all(), "airline table must cover all 30 airlines"
    if pilot:
        syn = pd.read_csv(PILOT, usecols=["raw_row", "level", "overall", "recommended", "valid"])
    else:
        syn = pd.read_csv(SYNTH)
    print(f"[load] synthetic: {len(syn):,} rows {syn.level.value_counts().to_dict()}; real sample: {n:,}")
    n0 = len(syn)
    syn = syn[syn["valid"]]
    print(f"[filter] {n0:,} -> {len(syn):,} rows: dropped invalid model answers")
    df = syn.merge(real, on="raw_row", how="inner")
    assert len(df) == len(syn), "every synthetic answer must match one sampled review"
    df["diff"] = df["overall"] - df["overall_rating"]
    df["syn_rec"] = df["recommended"].astype(str).str.lower().eq("true")
    df["real_rec"] = df["real_recommended"].eq("yes")
    # Trait subset = the reviews that have an L3 prompt, i.e. at least one KEPT trait found
    # (07_make_personas.py uses only the traits in results/06_check_behaviour/kept_traits.csv).
    df["in_trait_subset"] = df.raw_row.isin(set(syn.loc[syn.level == "L3", "raw_row"]))
    print(f"[H5] trait subset: {df.loc[df.in_trait_subset, 'raw_row'].nunique():,} reviews with an L3 answer")
    return df


def gap(d, col, a, b, y):
    ga, gb = d.loc[d[col].isin(a), y], d.loc[d[col].isin(b), y]
    return ga.mean() - gb.mean() if len(ga) and len(gb) else np.nan


def metrics_l2(d):
    """All L2 metrics for one (possibly resampled) dataset."""
    m = {"n": len(d), "mean_real": d.overall_rating.mean(), "mean_synthetic": d.overall.mean(),
         "bias_mean_diff": d["diff"].mean(), "mae": d["diff"].abs().mean(),
         "recommend_share_real": d.real_rec.mean(), "recommend_share_synthetic": d.syn_rec.mean(),
         "sd_real": d.overall_rating.std(), "sd_synthetic": d.overall.std()}
    m["sd_ratio"] = m["sd_synthetic"] / m["sd_real"]
    cells = d.groupby(["airline_name", "seat_type"]).filter(lambda g: len(g) >= MIN_CELL)
    if len(cells):
        sd = cells.groupby(["airline_name", "seat_type"]).agg(r=("overall_rating", "std"), s=("overall", "std"))
        sd = sd[sd.r > 0]
        m["sd_ratio_within_airline_seat"] = (sd.s / sd.r).mean() if len(sd) else np.nan
    for name, (col, a, b) in GAPS.items():
        rg, sg = gap(d, col, a, b, "overall_rating"), gap(d, col, a, b, "overall")
        m[f"gap_real_{name}"], m[f"gap_synthetic_{name}"] = rg, sg
        m[f"gap_ratio_{name}"] = sg / rg if rg and not np.isnan(rg) else np.nan
    air = d.groupby("airline_name").agg(real=("overall_rating", "mean"), syn=("overall", "mean"))
    m["n_airlines"] = len(air)
    m["spearman_rho_airlines"] = air.real.corr(air.syn, method="spearman") if len(air) >= 3 else np.nan
    m["mae_airline_means"] = (air.syn - air.real).abs().mean()
    return m


def metrics_l3(d):
    """L2 vs. L3 on the trait subset (H5)."""
    t = d[d.in_trait_subset.fillna(False).astype(bool)]
    if not (t.level == "L3").any():
        return {}
    # Pair L2 and L3 per review AND airline cluster: in a bootstrap resample an airline drawn twice has the
    # same raw_row values twice (renamed airline_name "<airline>#<i>"); keying on raw_row alone made
    # pivot_table average the copies into one row, so the CIs were too narrow (mistakes.md M14).
    w = t.pivot_table(index=["airline_name", "raw_row"], columns="level", values=["overall", "overall_rating"]).dropna()
    real, l2, l3 = w[("overall_rating", "L2")], w[("overall", "L2")], w[("overall", "L3")]
    return {"h5_n_trait_subset": len(w), "h5_mae_L2": (l2 - real).abs().mean(), "h5_mae_L3": (l3 - real).abs().mean(),
            "h5_mae_diff_L2_minus_L3": (l2 - real).abs().mean() - (l3 - real).abs().mean(),
            "h5_bias_L2": (l2 - real).mean(), "h5_bias_L3": (l3 - real).mean(),
            "h5_sd_ratio_L2": l2.std() / real.std(), "h5_sd_ratio_L3": l3.std() / real.std()}


def all_metrics(df):
    m = metrics_l2(df[df.level == "L2"])
    m.update(metrics_l3(df))
    return m


def bootstrap(df):
    rng = np.random.default_rng(SEED)
    airlines = df.airline_name.unique()
    idx = {a: np.flatnonzero(df.airline_name.values == a) for a in airlines}
    draws = []
    for _ in range(N_BOOT):
        pick = rng.choice(airlines, size=len(airlines), replace=True)
        rows = np.concatenate([idx[a] for a in pick])
        b = df.iloc[rows].copy()
        # a duplicated airline counts as a separate cluster (for the airline means / ranking)
        b["airline_name"] = np.repeat([f"{a}#{i}" for i, a in enumerate(pick)], [len(idx[a]) for a in pick])
        draws.append(all_metrics(b))
    return pd.DataFrame(draws)


def verdicts(m, ci):
    lo, hi = ci["ci_low"], ci["ci_high"]
    out = []
    out.append(("H1", "Synthetic ratings are higher (positivity bias)",
                f"mean diff {m['bias_mean_diff']:+.2f} [{lo['bias_mean_diff']:+.2f}, {hi['bias_mean_diff']:+.2f}]",
                "supported" if lo["bias_mean_diff"] > 0 else "rejected"))
    out.append(("H2", "Synthetic spread is smaller (SD ratio < 1)",
                f"SD ratio {m['sd_ratio']:.2f} [{lo['sd_ratio']:.2f}, {hi['sd_ratio']:.2f}]",
                "supported" if hi["sd_ratio"] < 1 else "rejected"))
    for name in GAPS:
        k, rg = f"gap_ratio_{name}", m[f"gap_real_{name}"]
        sg = m[f"gap_synthetic_{name}"]
        if np.isnan(m[k]):
            v = "not testable"
        elif np.sign(sg) != np.sign(rg):
            v = "rejected (opposite sign)"
        else:
            v = "supported (compressed)" if hi[k] < 1 else "rejected (not compressed)"
        out.append((f"H3 {name}", "Gap reproduced in direction but compressed",
                    f"real {rg:+.2f}, synthetic {sg:+.2f}, ratio {m[k]:.2f} [{lo[k]:.2f}, {hi[k]:.2f}]", v))
    rho = m["spearman_rho_airlines"]
    out.append(("H4", "Airlines ranked similarly (rho >= 0.5)",
                f"rho {rho:.2f} [{lo['spearman_rho_airlines']:.2f}, {hi['spearman_rho_airlines']:.2f}] over {m['n_airlines']} airlines",
                "not testable" if np.isnan(rho) else ("supported" if rho >= H4_MIN_RHO else "rejected")))
    if "h5_mae_diff_L2_minus_L3" in m:
        k = "h5_mae_diff_L2_minus_L3"
        out.append(("H5", "Behaviours reduce the error (MAE L2 - L3 > 0, trait subset)",
                    f"MAE diff {m[k]:+.2f} [{lo[k]:+.2f}, {hi[k]:+.2f}], n = {m['h5_n_trait_subset']}",
                    "supported" if lo[k] > 0 else "rejected"))
    else:
        out.append(("H5", "Behaviours reduce the error", "no L3 answers yet", "not testable"))
    rank_ok = not np.isnan(rho) and rho >= RANK_RHO
    level_ok = rank_ok and m["mae_airline_means"] <= LEVEL_MAE
    out.append(("Verdict", "Usable for ranking airlines (rho >= 0.7)", f"rho {rho:.2f}", "yes" if rank_ok else "no"))
    out.append(("Verdict", "Usable for predicting levels (also MAE of airline means <= 0.5)",
                f"MAE {m['mae_airline_means']:.2f}", "yes" if level_ok else "no"))
    return pd.DataFrame(out, columns=["hypothesis", "statement", "estimate [95% CI]", "verdict"])


BANDS = ([0, 1, 3, 7, 9, 10], ["1", "2-3", "4-7", "8-9", "10"])  # real rating bands (exploratory, added 2026-11-20)


def exploratory(df, out):
    """Two descriptive tables added after the results were read (2026-11-20). Not hypothesis tests, no CIs."""
    l2 = df[df["level"] == "L2"].copy()
    l2["real_band"] = pd.cut(l2["overall_rating"], BANDS[0], labels=BANDS[1])
    band = (l2.groupby("real_band", observed=True)
            .agg(n=("overall", "size"), mean_real=("overall_rating", "mean"), mean_synthetic=("overall", "mean"),
                 sd_synthetic=("overall", "std"), recommend_synthetic=("syn_rec", "mean"))
            .round(3).reset_index())
    band.to_csv(out / "exploratory_by_real_band.csv", index=False)
    air = (l2.groupby(["airline_name", "business_model"])
           .agg(n=("overall", "size"), mean_real=("overall_rating", "mean"), mean_synthetic=("overall", "mean"))
           .reset_index())
    air["rank_real"] = air["mean_real"].rank(ascending=False, method="average")
    air["rank_synthetic"] = air["mean_synthetic"].rank(ascending=False, method="average")
    air["rank_shift"] = air["rank_synthetic"] - air["rank_real"]
    air = air.round(3).sort_values("rank_real")
    air.to_csv(out / "exploratory_airline_means.csv", index=False)
    print(f"[exploratory] {len(band)} rating bands, {len(air)} airlines")
    return band, air


def figures(df, out):
    d = df[df.level == "L2"]
    dist = pd.DataFrame({"real": d.overall_rating.value_counts(normalize=True),
                         "synthetic": d.overall.value_counts(normalize=True)}).reindex(range(1, 11)).fillna(0)
    ax = dist.plot.bar(figsize=(7, 3.5), color=["#4C72B0", "#DD8452"])
    ax.set_xlabel("Overall rating"); ax.set_ylabel("Share of reviews"); ax.set_title("Real vs. synthetic ratings (L2)")
    plt.tight_layout(); plt.savefig(out / "fig_distribution.png", dpi=150); plt.close()

    air = d.groupby("airline_name").agg(real=("overall_rating", "mean"), syn=("overall", "mean"))
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(air.real, air.syn, color="#4C72B0")
    ax.plot([1, 10], [1, 10], color="grey", lw=1, ls="--")
    ax.set_xlim(1, 10); ax.set_ylim(1, 10)
    ax.set_xlabel("Real mean rating"); ax.set_ylabel("Synthetic mean rating"); ax.set_title("Airline means")
    plt.tight_layout(); plt.savefig(out / "fig_airline_means.png", dpi=150); plt.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    args = ap.parse_args()
    out = Path("results/09_compare/pilot" if args.pilot else "results/09_compare")
    out.mkdir(parents=True, exist_ok=True)

    df = load(args.pilot)
    df.to_csv(out / "pairs.csv", index=False)
    if not args.pilot:  # hand check Task 6: only the columns needed, as xlsx (AGENTS.md rule 9, M10)
        t6 = df[df["level"] == "L2"][["raw_row", "airline_name", "overall_rating", "overall"]]
        t6.to_excel(out / "task6_check.xlsx", index=False, sheet_name="L2_pairs")
        print(f"[export] task6_check.xlsx: {len(t6):,} L2 rows of {len(df):,} pairs")
    m = all_metrics(df)
    boot = bootstrap(df)
    ci = pd.DataFrame({"estimate": pd.Series(m), "ci_low": boot.quantile(0.025), "ci_high": boot.quantile(0.975)})
    ci.index.name = "metric"
    ci.round(4).to_csv(out / "metrics.csv")
    hyp = verdicts(m, ci)
    hyp.to_csv(out / "hypotheses.csv", index=False)
    figures(df, out)
    band, air = exploratory(df, out)

    title = "PILOT (pipeline test on 50 answers, NOT a result)" if args.pilot else "Results"
    md = [f"# {title}", "",
          f"Made by `src/09_compare.py{' --pilot' if args.pilot else ''}`. {m['n']:,} L2 pairs over {m['n_airlines']} airlines; "
          f"95% CIs from a cluster bootstrap by airline ({N_BOOT:,} resamples, seed {SEED}).", "",
          f"- Mean rating: real {m['mean_real']:.2f}, synthetic {m['mean_synthetic']:.2f}; SD real {m['sd_real']:.2f}, synthetic {m['sd_synthetic']:.2f}.",
          f"- Recommend: real {m['recommend_share_real']:.0%}, synthetic {m['recommend_share_synthetic']:.0%}.", "",
          "| Hypothesis | Statement | Estimate [95% CI] | Verdict |", "|---|---|---|---|"]
    md += [f"| {r.hypothesis} | {r.statement} | {r._3} | {r.verdict} |" for r in hyp.itertuples()]
    md += ["", "![distribution](fig_distribution.png)", "", "![airline means](fig_airline_means.png)"]
    md += ["", "## Exploratory (added 2026-11-20 after reading the results; descriptive, not hypothesis tests)", "",
           "Synthetic vs real rating by real-rating band (`exploratory_by_real_band.csv`):", "",
           "| Real rating | n | Mean real | Mean synthetic | Synthetic recommends |", "|---|---|---|---|---|"]
    md += [f"| {r.real_band} | {r.n:,} | {r.mean_real:.2f} | {r.mean_synthetic:.2f} | {r.recommend_synthetic:.0%} |"
           for r in band.itertuples()]
    md += ["", "Airlines by real mean, with the synthetic rank (`exploratory_airline_means.csv`; rank 1 = best):", "",
           "| Airline | Model | Mean real | Mean synthetic | Rank real | Rank synthetic |", "|---|---|---|---|---|---|"]
    md += [f"| {r.airline_name} | {r.business_model} | {r.mean_real:.2f} | {r.mean_synthetic:.2f} | {r.rank_real:g} | {r.rank_synthetic:g} |"
           for r in air.itertuples()]
    (out / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
