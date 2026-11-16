"""06_check_behaviour.py: the user's 200 hand labels vs. the model's labels (plan.md §5.3, §7.3).

Input   data/raw/handlabels_200.xlsx          the user's labels (sheet 'labels'), made before seeing any model label
        data/derived/handlabel_200_key.csv    label_id -> raw_row, half (random / enriched)
        data/derived/behaviour.csv            the model's labels (05_extract_behaviour.py)
        data/derived/sample.csv               for the leakage regression
Output  results/06_check_behaviour/agreement.csv    per trait x half: n, accuracy, Cohen's kappa, cases
        results/06_check_behaviour/confusion.csv    human code x model code counts, per trait
        results/06_check_behaviour/gate_misses.csv  random half: human-coded traits the cue gate never sent
        results/06_check_behaviour/leakage.csv      R2 of the real rating: L2 attributes vs. + traits
        results/06_check_behaviour/kept_traits.csv  which traits go into L3 (kappa >= 0.6 on the enriched half)
        results/06_check_behaviour/report.md

Run from the project root:  uv run python src/06_check_behaviour.py
(--labels / --behaviour point to other files, e.g. dummy files for a pipeline test.)
"""

import argparse
import importlib.util
from pathlib import Path

import pandas as pd
import statsmodels.formula.api as smf

LABELS = Path("data/raw/handlabels_200.xlsx")
KEY = Path("data/derived/handlabel_200_key.csv")
BEHAV = Path("data/derived/behaviour.csv")
SAMPLE = Path("data/derived/sample.csv")
TRAITS = ["travel_party", "loyalty_status", "airline_familiarity"]
KAPPA_MIN = 0.6        # plan.md §5.3 ([OPEN] confirm)
LEAK_R2 = 0.10         # plan.md §5.3


def cue_patterns():
    """The cue words of 05_extract_behaviour.py (imported, so both scripts use the same lists)."""
    spec = importlib.util.spec_from_file_location("extract", Path(__file__).with_name("05_extract_behaviour.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.CUE_RE


def kappa(a, b):
    """Cohen's kappa for two label series."""
    cats = sorted(set(a) | set(b))
    n = len(a)
    if n == 0:
        return float("nan")
    po = (a.values == b.values).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in cats)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--labels", default=str(LABELS))
    ap.add_argument("--behaviour", default=str(BEHAV))
    ap.add_argument("--out", default="results/06_check_behaviour")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    human = pd.read_excel(args.labels, sheet_name="labels")
    key = pd.read_csv(KEY)
    model = pd.read_csv(args.behaviour)
    print(f"[load] hand labels {len(human)}, key {len(key)}, model labels {len(model):,}")
    empty = human[TRAITS].isna().sum()
    assert empty.sum() == 0, f"hand labels have empty cells: {empty.to_dict()}"
    h = human[["label_id"] + TRAITS].merge(key, on="label_id")
    d = h.merge(model[["raw_row", "status"] + TRAITS], on="raw_row", suffixes=("_human", "_model"))
    assert len(d) == len(human) == 200, "every hand-labelled review must have a model label"

    rows, conf = [], []
    for t in TRAITS:
        for half in ["random", "enriched", "all"]:
            x = d if half == "all" else d[d.half == half]
            hu, mo = x[f"{t}_human"], x[f"{t}_model"]
            rows.append({"trait": t, "half": half, "n": len(x), "accuracy": round((hu == mo).mean(), 3),
                         "kappa": round(kappa(hu, mo), 3),
                         "cases_human": int((hu != "not_mentioned").sum()),
                         "cases_model": int((mo != "not_mentioned").sum()),
                         "both_found_same_code": int(((hu == mo) & (hu != "not_mentioned")).sum())})
        c = pd.crosstab(d[f"{t}_human"], d[f"{t}_model"]).stack().reset_index()
        c.columns = ["human", "model", "n"]
        conf.append(c.assign(trait=t))
    agree = pd.DataFrame(rows)
    agree.to_csv(out / "agreement.csv", index=False)
    pd.concat(conf)[["trait", "human", "model", "n"]].to_csv(out / "confusion.csv", index=False)

    # What the cue gate missed: random half, human found a trait, but the review has no cue word for it
    cues = cue_patterns()
    s = pd.read_csv(SAMPLE, usecols=["raw_row", "review_header", "review_text"])
    r = d[d.half == "random"].merge(s, on="raw_row")
    hay = r.review_header.fillna("") + " " + r.review_text.fillna("")
    miss = []
    for t in TRAITS:
        found = r[f"{t}_human"] != "not_mentioned"
        gated_out = ~hay.str.contains(cues[t])
        miss.append({"trait": t, "human_cases_random_half": int(found.sum()),
                     "missed_by_cue_gate": int((found & gated_out).sum())})
    pd.DataFrame(miss).to_csv(out / "gate_misses.csv", index=False)

    # Leakage check: do the traits explain the real rating beyond the L2 attributes?
    full = pd.read_csv(SAMPLE).merge(model[["raw_row"] + TRAITS], on="raw_row")
    full["flown_year"] = pd.to_datetime(full.flown_month).dt.year.fillna(0).astype(int).astype(str)
    full["is_connecting"] = full.is_connecting.astype(str)
    base = "overall_rating ~ C(airline_name) + C(seat_type) + C(type_of_traveller) + C(haul) + C(is_connecting) + C(flown_year)"
    r2_base = smf.ols(base, data=full).fit().rsquared
    r2_full = smf.ols(base + " + " + " + ".join(f"C({t})" for t in TRAITS), data=full).fit().rsquared
    leak = pd.DataFrame([{"n": len(full), "r2_L2_attributes": round(r2_base, 4), "r2_plus_traits": round(r2_full, 4),
                          "delta_r2": round(r2_full - r2_base, 4), "flag_leakage": r2_full - r2_base > LEAK_R2}])
    leak.to_csv(out / "leakage.csv", index=False)

    enr = agree[agree.half == "enriched"].set_index("trait")
    kept = pd.DataFrame({"trait": TRAITS, "kappa_enriched": [enr.loc[t, "kappa"] for t in TRAITS]})
    kept["keep_in_L3"] = kept.kappa_enriched >= KAPPA_MIN
    kept.to_csv(out / "kept_traits.csv", index=False)

    md = ["# Behaviour labels: hand vs. model", "", "Made by `src/06_check_behaviour.py`.", "",
          "| Trait | Half | n | Accuracy | Cohen's κ | Cases (human) | Cases (model) |", "|---|---|---|---|---|---|---|"]
    md += [f"| {x.trait} | {x.half} | {x.n} | {x.accuracy:.2f} | {x.kappa:.2f} | {x.cases_human} | {x.cases_model} |"
           for x in agree.itertuples()]
    md += ["", f"**Kept in L3** (κ ≥ {KAPPA_MIN} on the enriched half): "
           + (", ".join(kept[kept.keep_in_L3].trait) or "none"), "",
           "**Cue gate (random half):** " + "; ".join(f"{m['trait']}: {m['missed_by_cue_gate']} of {m['human_cases_random_half']} human cases missed" for m in miss), "",
           f"**Leakage check:** R² {r2_base:.3f} with L2 attributes, {r2_full:.3f} with the traits added "
           f"(Δ {r2_full - r2_base:+.3f}; flag if > {LEAK_R2}): {'FLAGGED' if r2_full - r2_base > LEAK_R2 else 'not flagged'}."]
    (out / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
