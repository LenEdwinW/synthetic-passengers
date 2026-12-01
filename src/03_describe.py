"""03_describe.py: first data report on the cleaned reviews (brief, session 1).

Input   data/derived/reviews_clean.csv   (01_clean_reviews.py)
        data/derived/route_haul.csv      (02_add_haul.py)
        docs/definitions/taxonomy.json               (trigger words of the 3 behaviours)
Output  results/03_describe/data_report.md        the report, every number generated here
        results/03_describe/airlines.csv          per airline: reviews, eligible reviews, mean rating
        results/03_describe/rating_by_segment.csv mean / SD / n of overall rating per segment
        results/03_describe/trigger_rates.csv     share of eligible reviews with a trigger word
        results/03_describe/fig_rating_hist.png, fig_reviews_per_year.png, fig_rating_by_seat.png
        data/derived/task3_check.xlsx              all rows, only the 5 columns hand check Task 3 needs
                                                   (no free text, so Excel can't split rows; M10)

Run from the project root:  uv run python src/03_describe.py

"Eligible" = usable for the sample in plan.md §5.5: known seat type, traveller type and
overall rating, and non-empty review text (needed for the behaviour extraction).
This script only describes; it drops nothing from any file.
"""

import json
import os
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

CLEAN = Path("data/derived/reviews_clean.csv")
TASK3 = Path("data/derived/task3_check.xlsx")
TASK3_COLS = ["raw_row", "airline_name", "overall_rating", "seat_type", "type_of_traveller", "has_text"]
HAUL = Path("data/derived/route_haul.csv")
TAXONOMY = Path("docs/definitions/taxonomy.json")
OUT = Path("results/03_describe")
MIN_ELIGIBLE = 300      # plan.md §5.5: airlines with at least 300 reviews
N_AIRLINES = 30
LLAMA_CUTOFF_YEAR = 2024  # flights from 2024 on are after llama3.1's training data (~Dec 2023)


def pct(x):
    return f"{100 * x:.1f}%"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CLEAN, parse_dates=["review_date", "flown_month"])
    haul = pd.read_csv(HAUL, usecols=["route", "haul", "distance_km"])
    print(f"[load] reviews_clean.csv: {len(df):,} rows; route_haul.csv: {len(haul):,} routes")
    n0 = len(df)
    df = df.merge(haul, on="route", how="left")
    assert len(df) == n0, "merge changed the row count"
    df["haul"] = df["haul"].fillna("unknown")
    print(f"[merge] haul joined on route: {n0:,} -> {len(df):,} rows (left join, no rows lost)")

    df["eligible"] = (df["seat_type"].notna() & df["type_of_traveller"].notna()
                      & df["overall_rating"].notna() & df["has_text"])
    el = df[df["eligible"]]
    print(f"eligible reviews: {len(el):,} of {len(df):,}")

    # --- hand check Task 3: an xlsx without free text (M10: Excel misreads the CSV's text) --
    # Written to a temporary file first and then swapped in: writing over the existing file in place timed out
    # repeatedly on 2026-12-01 while OneDrive was syncing it, and left an empty file behind (mistakes.md M19).
    tmp = TASK3.with_name(TASK3.stem + "_tmp.xlsx")
    df[TASK3_COLS].to_excel(tmp, index=False, sheet_name="reviews")
    os.replace(tmp, TASK3)
    print(f"[export] {TASK3}: {len(df):,} rows (all rows, unfiltered), columns {TASK3_COLS}")

    # --- airlines -------------------------------------------------------------------------
    air = (df.groupby("airline_name")
           .agg(reviews=("raw_row", "size"), eligible=("eligible", "sum"),
                mean_rating=("overall_rating", "mean"),
                share_economy=("seat_type", lambda s: (s == "economy_class").mean()))
           .sort_values("eligible", ascending=False).reset_index())
    air["mean_rating"] = air["mean_rating"].round(2)
    air["share_economy"] = air["share_economy"].round(3)
    air["rank_by_eligible"] = range(1, len(air) + 1)
    air.to_csv(OUT / "airlines.csv", index=False)
    n_ok = (air["eligible"] >= MIN_ELIGIBLE).sum()
    top = air.head(N_AIRLINES)

    # --- segments -------------------------------------------------------------------------
    seg_rows = []
    for col in ["seat_type", "type_of_traveller", "haul", "verified"]:
        g = el.groupby(col)["overall_rating"].agg(["size", "mean", "std"])
        for val, r in g.iterrows():
            seg_rows.append({"segment": col, "value": val, "n": int(r["size"]),
                             "mean": round(r["mean"], 2), "sd": round(r["std"], 2)})
    seg = pd.DataFrame(seg_rows)
    seg.to_csv(OUT / "rating_by_segment.csv", index=False)

    # --- trigger words (how rare are the behaviours?) --------------------------------------
    tax = json.loads(TAXONOMY.read_text())["variables"]
    text = (el["review_header"].fillna("") + " " + el["review_text"].fillna("")).str.lower()
    trig_rows, any_hit = [], pd.Series(False, index=el.index)
    for var in ["travel_party", "loyalty_status", "airline_familiarity"]:
        words = tax[var]["trigger_words"]
        pat = r"\b(?:" + "|".join(re.escape(w.lower()) for w in words) + r")\b"
        hit = text.str.contains(pat, regex=True)
        any_hit |= hit
        trig_rows.append({"variable": var, "share_with_trigger": round(hit.mean(), 4), "n": int(hit.sum())})
    trig_rows.append({"variable": "any of the 3", "share_with_trigger": round(any_hit.mean(), 4),
                      "n": int(any_hit.sum())})
    trig = pd.DataFrame(trig_rows)
    trig.to_csv(OUT / "trigger_rates.csv", index=False)

    # --- figures --------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(6, 3.5))
    el["overall_rating"].value_counts().sort_index().plot.bar(ax=ax, color="#4C72B0")
    ax.set_xlabel("Overall rating (1-10)"); ax.set_ylabel("Reviews")
    ax.set_title("Real overall ratings are U-shaped (eligible reviews)")
    fig.tight_layout(); fig.savefig(OUT / "fig_rating_hist.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    df["review_year"].value_counts().sort_index().plot.bar(ax=ax, color="#4C72B0")
    ax.set_xlabel("Year of review"); ax.set_ylabel("Reviews"); ax.set_title("Reviews per year (all)")
    fig.tight_layout(); fig.savefig(OUT / "fig_reviews_per_year.png", dpi=150); plt.close(fig)

    order = ["economy_class", "premium_economy", "business_class", "first_class"]
    s = seg[seg["segment"] == "seat_type"].set_index("value").loc[order]
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(s.index.str.replace("_", " "), s["mean"], color="#4C72B0")
    ax.set_ylabel("Mean overall rating"); ax.set_ylim(0, 10); ax.set_title("Mean rating by seat type")
    fig.tight_layout(); fig.savefig(OUT / "fig_rating_by_seat.png", dpi=150); plt.close(fig)

    # --- report ---------------------------------------------------------------------------
    r = el["overall_rating"]
    flown_year = el["flown_month"].dt.year
    after = (flown_year >= LLAMA_CUTOFF_YEAR).mean()
    seat = seg[seg["segment"] == "seat_type"].set_index("value")
    trav = seg[seg["segment"] == "type_of_traveller"].set_index("value")
    hl = seg[seg["segment"] == "haul"].set_index("value")
    rec = (el["recommended"] == "yes").mean()

    def seg_table(t):
        return "\n".join(f"| {v} | {int(x.n):,} | {x['mean']:.2f} | {x.sd:.2f} |" for v, x in t.iterrows())

    md = f"""# First data report

Made by `src/03_describe.py` from `data/derived/reviews_clean.csv` and `route_haul.csv`. Every number here is computed by that script.

## 1. Size

- **{len(df):,} reviews** of **{df['airline_name'].nunique()} airlines**, reviewed {df['review_date'].min().date()} to {df['review_date'].max().date()}.
- **Eligible for the sample** (known seat type, traveller type, rating, and review text): **{len(el):,}** ({pct(len(el) / len(df))}).
- **{n_ok} airlines** have at least {MIN_ELIGIBLE} eligible reviews (plan.md §5.5 needs 30). The 30 largest have between {top['eligible'].min():,} and {top['eligible'].max():,} eligible reviews each.

## 2. The outcome: overall rating (eligible reviews)

- Mean **{r.mean():.2f}**, median **{r.median():.0f}**, SD **{r.std():.2f}** on the 1–10 scale.
- **{pct((r == 1).mean())}** give a 1, **{pct((r == 10).mean())}** give a 10, and only **{pct(r.between(4, 7).mean())}** give 4–7. The distribution is U-shaped: people with strong experiences write reviews.
- **{pct(rec)}** would recommend the airline.

This matters for H2: a synthetic passenger that answers "6 or 7" every time would match the mean poorly and the spread very poorly.

![rating histogram](fig_rating_hist.png)

## 3. Segments (eligible reviews)

| Seat type | n | Mean | SD |
|---|---|---|---|
{seg_table(seat.loc[order])}

| Traveller type | n | Mean | SD |
|---|---|---|---|
{seg_table(trav)}

| Haul | n | Mean | SD |
|---|---|---|---|
{seg_table(hl.loc[['short_haul', 'medium_haul', 'long_haul', 'unknown']])}

Real segment gaps that H3 will test: business minus economy class = **{seat.loc['business_class', 'mean'] - seat.loc['economy_class', 'mean']:+.2f}** points; business minus solo-leisure traveller = **{trav.loc['business', 'mean'] - trav.loc['solo_leisure', 'mean']:+.2f}** points.

![rating by seat](fig_rating_by_seat.png)

## 4. Time

- Reviews per year fall after 2019 (COVID), recover in 2022–2023 and fall again in 2024; 2025 only runs to August.
- **{pct(after)}** of eligible reviews are for flights in {LLAMA_CUTOFF_YEAR} or later, i.e. after llama3.1's training data (~Dec 2023). That is enough for the optional memorisation check (plan.md §9).

![reviews per year](fig_reviews_per_year.png)

## 5. How often the behaviours might be mentioned (trigger words)

Share of eligible reviews containing at least one trigger word from `docs/definitions/taxonomy.json`. This is an **upper bound**: many hits are false (e.g. "gold members boarded first").

| Behaviour | Reviews with a trigger word | Share |
|---|---|---|
""" + "\n".join(f"| {x.variable} | {x.n:,} | {pct(x.share_with_trigger)} |" for x in trig.itertuples()) + f"""

With ~3,000 sampled reviews, at most about **{int(round(any_hit.mean() * 3000, -1)):,}** would have a trigger word. The trait subset for H5 will be smaller.

## 6. The 30 largest airlines (by eligible reviews)

| # | Airline | Eligible | Mean rating | Share economy |
|---|---|---|---|---|
""" + "\n".join(f"| {x.rank_by_eligible} | {x.airline_name} | {x.eligible:,} | {x.mean_rating:.2f} | {pct(x.share_economy)} |"
                for x in top.itertuples()) + f"""

Mean ratings range from **{top['mean_rating'].min():.2f}** to **{top['mean_rating'].max():.2f}**. A wide range makes the ranking test (H4) meaningful.

## 7. Three claims for the hand check (brief, session 1)

Check these yourself in Excel in `data/derived/task3_check.xlsx` (all rows of `reviews_clean.csv`, only the columns needed; the CSV itself breaks in Excel because of its review text, M10). "Eligible" means: `seat_type` and `type_of_traveller` not empty and `has_text` = TRUE (all rows already have a rating). Filter those first, then:
1. The share of eligible reviews with overall rating 1 is {pct((r == 1).mean())}.
2. The mean overall rating of business-class reviews is {seat.loc['business_class', 'mean']:.2f}.
3. `{top.iloc[0]['airline_name']}` has the most eligible reviews: {top.iloc[0]['eligible']:,}.
"""
    (OUT / "data_report.md").write_text(md)
    print(f"wrote {OUT / 'data_report.md'}; {n_ok} airlines with >= {MIN_ELIGIBLE} eligible reviews")


if __name__ == "__main__":
    main()
