"""01_clean_reviews.py: load the raw Skytrax file, clean it, write one tidy table.

Input   data/raw/Skytrax Airline Review Data.xlsx   (read-only, never modified)
Output  data/derived/reviews_clean.csv               one row per kept review
        results/01_clean_reviews/cleaning_log.csv     every row drop, with counts and reason
        results/01_clean_reviews/column_summary.csv   missing share and type per column
        results/01_clean_reviews/flagged_rows.csv     rows kept but repaired/flagged, for hand review
        results/01_clean_reviews/cleaning_check_sample.csv  30 random rows to compare by hand with the raw xlsx
        results/01_clean_reviews/cleaning_check_sample.xlsx the same rows, the copy the user opens in Excel

Run from the project root:  uv run python src/01_clean_reviews.py

Cleaning choices (AGENTS.md rule 4; also listed in data/README.md):
  C1  Drop exact duplicate rows (all 19 columns identical).
  C2  Drop repeated review texts; keep the first occurrence in file order.
      The same text posted twice is one passenger experience, not two.
  C3  Drop rows with no overall rating (it is the primary outcome).
  C4  Recode `trip_verified` (9 spellings + page artefacts) to verified / not_verified / unknown.
  C5  Strip the scraping artefact "⚑ <Airline> Ranking" from the end of review texts.
  C6  Strip a leading "Trip Verified |" / "Not Verified |" prefix from review texts.
  C7  Flag (keep) rows where the start of the review text spilled into `trip_verified`.
  C8  Parse `date_flown` ("august_2025") to a month; split `route` into origin / destination / via.
  Rows with missing review text are kept (ratings still usable) and marked `has_text = False`.
"""

from pathlib import Path

import pandas as pd

RAW = Path("data/raw/Skytrax Airline Review Data.xlsx")
DERIVED = Path("data/derived")
RESULTS = Path("results/01_clean_reviews")
SEED = 20595

log_rows = []


def log_step(step, before, after, reason):
    """Print and record a row-count change (AGENTS.md rule 2)."""
    print(f"[{step}] {before:,} -> {after:,} rows (dropped {before - after:,}): {reason}")
    log_rows.append({"step": step, "rows_before": before, "rows_after": after,
                     "dropped": before - after, "reason": reason})


def recode_verified(value):
    """C4: map the many spellings of the verified flag to three levels."""
    if pd.isna(value):
        return "unknown"
    v = str(value).lower().replace(" ", "")
    if "notverified" in v or "unverified" in v:
        return "not_verified"
    if "verified" in v:
        return "verified"
    return "unknown"  # e.g. "China Southern Ranking": a page label, not a flag


def main():
    DERIVED.mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)

    df = pd.read_excel(RAW)
    df.insert(0, "raw_row", range(len(df)))  # stable ID back to the raw file (0-based, excluding header)
    log_step("load", len(df), len(df), f"read {RAW.name}, {df.shape[1] - 1} raw columns")

    # C1: exact duplicates (ignore raw_row, which is unique by construction)
    n = len(df)
    df = df[~df.drop(columns="raw_row").duplicated(keep="first")]
    log_step("C1", n, len(df), "exact duplicate rows")

    # C2: same review text posted more than once (missing texts are not compared)
    n = len(df)
    dup_text = df["review_text"].notna() & df["review_text"].duplicated(keep="first")
    df = df[~dup_text]
    log_step("C2", n, len(df), "repeated review text, kept first occurrence")

    # C3: primary outcome missing
    n = len(df)
    df = df[df["over_all_rating"].notna()]
    log_step("C3", n, len(df), "missing overall rating")

    # C7 flag before C4 overwrites the raw value: verified field holds review text
    tv = df["trip_verified"].astype("string").fillna("")
    df["flag_text_in_verified"] = tv.str.len() >= 40

    # C4
    df["verified"] = df["trip_verified"].map(recode_verified)

    # C5, C6: text artefacts
    text = df["review_text"].astype("string")
    df["flag_ranking_artefact"] = text.str.contains("⚑", regex=False).fillna(False)
    text = text.str.replace(r"\s*⚑[^⚑]*Ranking\s*$", "", regex=True)
    text = text.str.replace(r"^\s*(✅\s*)?(Trip Verified|Not Verified|Verified Review|Unverified)\s*\|\s*",
                            "", regex=True)
    df["review_text"] = text.str.strip()
    df["has_text"] = df["review_text"].notna() & (df["review_text"].str.len() > 0)

    # C8: dates and route
    df["review_date"] = pd.to_datetime(df["review_date"], errors="coerce")
    df["review_year"] = df["review_date"].dt.year
    df["flown_month"] = pd.to_datetime(df["date_flown"].str.replace("_", " "), format="%B %Y",
                                       errors="coerce")
    # 'akl_to_lhr_via_can' -> origin akl, destination lhr, via can; irregular strings give missing parts
    parts = df["route"].str.extract(r"^(?P<origin>.+?)_to_(?P<destination>.+?)(?:_via_(?P<via>.+))?$")
    df[["origin", "destination", "via"]] = parts
    # nullable boolean: missing when the route itself is missing
    df["is_connecting"] = df["route"].astype("string").str.contains("_via_", regex=False).astype("boolean")

    df = df.rename(columns={"over_all_rating": "overall_rating",
                            "food__beverages": "food_beverages",
                            "wifi__connectivity": "wifi_connectivity"})
    df = df.drop(columns=["trip_verified"])  # replaced by `verified`

    # Rows kept but worth a human look
    flagged = df[df["flag_text_in_verified"] | df["flag_ranking_artefact"]]
    flagged[["raw_row", "airline_name", "review_date", "review_header", "flag_text_in_verified",
             "flag_ranking_artefact"]].to_csv(RESULTS / "flagged_rows.csv", index=False)
    print(f"flagged (kept) rows: {len(flagged)} "
          f"(text in verified field: {df['flag_text_in_verified'].sum()}, "
          f"ranking artefact: {df['flag_ranking_artefact'].sum()})")

    # Summaries
    summary = pd.DataFrame({
        "dtype": df.dtypes.astype(str),
        "n_missing": df.isna().sum(),
        "share_missing": df.isna().mean().round(4),
        "n_unique": df.nunique(dropna=True),
    }).rename_axis("column").reset_index()
    summary.to_csv(RESULTS / "column_summary.csv", index=False)

    df.to_csv(DERIVED / "reviews_clean.csv", index=False)

    # Hand check (plan.md §7.1): 30 random kept rows. excel_row = row number in the raw xlsx
    # (row 1 is the header, so raw_row 0 is Excel row 2).
    chk = df.sample(30, random_state=SEED)[["raw_row", "airline_name", "review_date", "overall_rating",
                                           "seat_type", "type_of_traveller", "route", "date_flown",
                                           "verified", "review_header"]].copy()
    chk.insert(1, "excel_row", chk["raw_row"] + 2)
    chk["review_date"] = chk["review_date"].dt.date
    chk = chk.sort_values("excel_row")
    chk.to_csv(RESULTS / "cleaning_check_sample.csv", index=False)
    chk.to_excel(RESULTS / "cleaning_check_sample.xlsx", index=False)  # the copy the user opens (rule 9, M10)
    pd.DataFrame(log_rows).to_csv(RESULTS / "cleaning_log.csv", index=False)

    print(f"final: {len(df):,} rows x {df.shape[1]} columns -> {DERIVED / 'reviews_clean.csv'}")
    print(f"airlines: {df['airline_name'].nunique()}, reviews with text: {df['has_text'].sum():,}")
    print("verified:", df["verified"].value_counts().to_dict())
    print(f"review_date: {df['review_date'].min().date()} to {df['review_date'].max().date()}; "
          f"flown_month parsed: {df['flown_month'].notna().sum():,} of {df['date_flown'].notna().sum():,}")
    print(f"route split ok: {df['destination'].notna().sum():,} of {df['route'].notna().sum():,}")


if __name__ == "__main__":
    main()
