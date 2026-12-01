"""04_sample.py: the analysis sample and the 200-review check set (plan.md §5.3, §5.5).

Input   data/derived/reviews_clean.csv, data/derived/route_haul.csv, docs/definitions/taxonomy.json (frozen v1.0)
Output  data/derived/sample.csv                  3,000 reviews: 30 airlines x 100
        data/derived/handlabel_200_key.csv       which half (random / enriched) each item is in.
                                                 DO NOT open while labelling.
        data/derived/airline_list.csv            the 30 airlines (input for the business-model table)
        results/04_sample/sample_summary.csv     reviews per airline x seat x traveller, sample vs. eligible
        results/04_sample/handlabel_summary.csv  size of each half and of the enriched pool

Run from the project root:  uv run python src/04_sample.py

Rules (seed 20595 everywhere):
  S1  Eligible = known seat type, traveller type and overall rating, and non-empty review text.
  S2  The 30 airlines with the most eligible reviews (each has >= 600, plan needs >= 300).
  S3  100 reviews per airline, stratified by seat type x traveller type with proportional
      allocation (largest remainder), so each airline's sample has its real segment mix.
  S4  Hand labels: 100 random reviews from the sample, plus 100 drawn from the remaining sample
      reviews that contain a trigger word of any of the 3 behaviours (docs/definitions/taxonomy.json).
      Shuffled together; the half is stored only in the key file.
"""

import json
import re
from pathlib import Path

import pandas as pd

CLEAN = Path("data/derived/reviews_clean.csv")
HAUL = Path("data/derived/route_haul.csv")
TAXONOMY = Path("docs/definitions/taxonomy.json")
DERIVED = Path("data/derived")
OUT = Path("results/04_sample")
SEED = 20595
N_AIRLINES, PER_AIRLINE, N_RANDOM, N_ENRICHED = 30, 100, 100, 100
TRAITS = ["travel_party", "loyalty_status", "airline_familiarity"]


def allocate(counts, total):
    """Proportional allocation with largest remainder; never more than a cell has."""
    exact = counts / counts.sum() * total
    quota = exact.astype(int).clip(upper=counts)
    rest = (exact - quota).sort_values(ascending=False)
    for cell in rest.index:
        if quota.sum() >= total:
            break
        if quota[cell] < counts[cell]:
            quota[cell] += 1
    return quota


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tax = json.loads(TAXONOMY.read_text())
    assert tax["_meta"]["frozen_on"], "taxonomy must be frozen before sampling"

    df = pd.read_csv(CLEAN)
    n = len(df)
    df = df.merge(pd.read_csv(HAUL, usecols=["route", "distance_km", "haul"]), on="route", how="left")
    df["haul"] = df["haul"].fillna("unknown")
    assert len(df) == n
    print(f"[load] {n:,} reviews (haul joined, no rows lost)")

    # S1
    el = df[df["seat_type"].notna() & df["type_of_traveller"].notna()
            & df["overall_rating"].notna() & df["has_text"]]
    print(f"[S1] {n:,} -> {len(el):,} rows: eligible (seat, traveller, rating, text known)")

    # S2
    top = el["airline_name"].value_counts().head(N_AIRLINES)
    el30 = el[el["airline_name"].isin(top.index)]
    print(f"[S2] {len(el):,} -> {len(el30):,} rows: the {N_AIRLINES} airlines with most eligible reviews "
          f"(smallest has {top.min():,})")

    # S3
    parts, summary = [], []
    for i, airline in enumerate(sorted(top.index)):
        a = el30[el30["airline_name"] == airline]
        counts = a.groupby(["seat_type", "type_of_traveller"]).size()
        quota = allocate(counts, PER_AIRLINE)
        for (seat, trav), q in quota.items():
            cell = a[(a["seat_type"] == seat) & (a["type_of_traveller"] == trav)]
            if q:
                parts.append(cell.sample(int(q), random_state=SEED + i))
            summary.append({"airline_name": airline, "seat_type": seat, "type_of_traveller": trav,
                            "eligible": len(cell), "sampled": int(q)})
    sample = pd.concat(parts).sort_values(["airline_name", "raw_row"]).reset_index(drop=True)
    assert len(sample) == N_AIRLINES * PER_AIRLINE and sample["raw_row"].is_unique
    print(f"[S3] {len(el30):,} -> {len(sample):,} rows: {PER_AIRLINE} per airline, stratified seat x traveller")
    sample.to_csv(DERIVED / "sample.csv", index=False)
    pd.DataFrame(summary).to_csv(OUT / "sample_summary.csv", index=False)
    pd.DataFrame({"airline_name": sorted(top.index)}).to_csv(DERIVED / "airline_list.csv", index=False)

    # S4: hand-label set
    rnd = sample.sample(N_RANDOM, random_state=SEED)
    rest = sample.drop(rnd.index)
    text = (rest["review_header"].fillna("") + " " + rest["review_text"].fillna("")).str.lower()
    words = [w for t in TRAITS for w in tax["variables"][t]["trigger_words"]]
    pat = r"\b(?:" + "|".join(re.escape(w.lower()) for w in words) + r")\b"
    pool = rest[text.str.contains(pat, regex=True)]
    enr = pool.sample(N_ENRICHED, random_state=SEED)
    print(f"[S4] hand labels: {N_RANDOM} random + {N_ENRICHED} enriched "
          f"(enriched pool = {len(pool):,} of {len(rest):,} remaining sample reviews)")
    hl = pd.concat([rnd.assign(half="random"), enr.assign(half="enriched")])
    hl = hl.sample(frac=1, random_state=SEED).reset_index(drop=True)
    hl.insert(0, "label_id", range(1, len(hl) + 1))
    hl[["label_id", "raw_row", "half"]].to_csv(DERIVED / "handlabel_200_key.csv", index=False)
    pd.DataFrame([{"half": "random", "n": N_RANDOM}, {"half": "enriched", "n": N_ENRICHED},
                  {"half": "enriched_pool_size", "n": len(pool)},
                  {"half": "remaining_sample", "n": len(rest)}]).to_csv(OUT / "handlabel_summary.csv", index=False)


if __name__ == "__main__":
    main()
