# hand_checks.md: what the user checks by hand, and what they found

This is the evidence for the verification part of the grade (20%): *what you checked, how, and against what*. Fill in the "Result" lines as you go. If something is wrong, write it down here **and** tell the agent, so it goes into `mistakes.md`.

Open the CSV and xlsx files in Excel. The data files are in `data/derived/` and `data/raw/`.

---

## Task 1: Blind check of the behaviour labels (~30–45 min)

*Changed 2026-11-18 (plan.md §5.3, §12; mistakes.md M7). The old task, labelling all 200 full reviews (~2–3 h), is dropped; `handlabel_200.xlsx` is no longer used.*

**File:** `data/derived/check_sheet.xlsx` (made by `06_check_behaviour.py --build`; the blank sheet is not kept, the filled copy is `data/raw/check_sheet_done.xlsx`, which `06` scores)
**Rules:** `docs/definitions/codebook.md` sections 1 and 2. Keep them open.

Two coders (the local model and a blind Claude second coder) labelled the 200 check reviews. The sheet holds every case where they disagree, plus some where they agree, mixed together. You don't see who said what.

1. **Don't open** `check_sheet_key.csv`, `handlabel_200_key.csv`, `behaviour*.csv`, `model_calls.jsonl` or anything in `data/derived/second_coder/` until you're done.
2. Rows are grouped by trait. For each row, read the `question` and the `passage`, then pick a code in `your_code` (column F). Use `not_mentioned` when the passage doesn't state it (G1, G6).
3. If the passage isn't enough, look the review up by `review_ref` in the second sheet `full_reviews` and write `yes` in `needed_full_review`.
4. Hard case? A few words in `note`.
5. When done, **save a copy as `data/raw/check_sheet_done.xlsx`**.

- Time: not recorded (the user's choice, 2026-11-18).
- Result (2026-11-18): **done.** All 109 items coded; 27 needed the full review; no notes. Saved as `data/raw/check_sheet_done.xlsx`. Scores: `results/06_check_behaviour/report.md`.

## Task 2: Check the airline business-model table (~15 min)

**File:** `data/derived/airline_business_model_draft.csv` (30 airlines, drafted by the agent)

1. For each row, open `source_url` and check `business_model` (`full_service` / `low_cost` / `hybrid`). Look closely at the 4 rows with `agent_confidence` = medium (Aer Lingus, Alaska, JetBlue, Virgin Australia).
2. Change a value if you disagree, and write `yes` in `user_checked` for every row.
3. **Save it as `data/raw/airline_business_model.csv`.**

- Result (2026-11-12): **done.** All 30 rows checked against the sources; **0 values changed**. The user agreed with every categorisation and found the agent's classification conservative. Saved as `data/raw/airline_business_model.csv`.
- Side finding (agent): Excel saved the file with `;` as the separator. Two agent notes contained a `;`, so they were cut off (Aer Lingus, JetBlue), and the Aer Lingus row has no `yes` in `user_checked`. The business-model values are unaffected. The user's statement "agreed completely" covers Aer Lingus. Logged as mistakes.md M6.

## Task 3: Three claims from the data report (~10 min)

**Claims:** section 7 of `results/03_describe/data_report.md`
**File to check them in:** `data/derived/task3_check.xlsx` (made by `03_describe.py`: all 64,540 rows of `reviews_clean.csv`, only the six columns needed, no review text). *Changed 2026-11-19 (M10): the CSV itself breaks in Excel.*

Filter: `seat_type` and `type_of_traveller` not empty, `has_text` = TRUE. Then:
1. The share with `overall_rating` = 1 (expected 38.0%).
2. The mean `overall_rating` where `seat_type` = business_class (expected 5.96).
3. The airline with the most rows (expected american-airlines, 5,747).

- First attempt (2026-11-19), on `reviews_clean.csv` converted to xlsx in Excel: 38.1%; 5.966; american-airlines with **5,585** rows. The user noticed text in some number columns and suspected the conversion. Cause (agent): Excel split rows at the review text's quotation marks and line breaks, so ~160 American Airlines rows were shifted or lost. The same three numbers recomputed in code from the CSV: 38.0%, 5.962, 5,747. Logged as mistakes.md M10. Not counted as a pass; redone on `task3_check.xlsx`.
- Result (second attempt, 2026-11-19, on `task3_check.xlsx`): **done, all three match.** Share with rating 1 = 0.379672841 (38.0%); business-class mean = 5.96236927 (5.96); american-airlines with 5,747 rows. Identical to the code values to the last digit shown.

## Task 4: Cleaning check, 10 of 30 rows (~10 min)

**File:** `results/01_clean_reviews/cleaning_check_sample.xlsx` (the same 30 rows as the `.csv`, as xlsx under rule 9)

For 10 rows, open the raw file `data/raw/Skytrax Airline Review Data.xlsx` at the row in `excel_row`. Check that the airline, date, rating, seat type, traveller type and route match.

- Result (2026-11-19): **done**, user reports all checked rows match. The user added a column `checked`; 10 rows are marked `Yes` (excel_row 2364, 7883, 11901, 13331, 21357, 31842, 35232, 38811, 47140, 51887; the first read showed 8 because the file wasn't saved yet). Saved as `data/raw/cleaning_check_done.xlsx`.

## Task 5: Haul check, 10 of 30 routes (~10 min)

**File:** `results/02_add_haul/haul_check_sample.xlsx` (the same 30 routes as the `.csv`, as xlsx under rule 9)

For 10 routes, look up the distance between the two airports on a distance calculator (e.g. search "<code> to <code> distance"). Check that it's within ~5% of `distance_km`, and that `haul` is right (short < 1,500 km, medium 1,500–4,000 km, long > 4,000 km).

How the distance is defined (`02_add_haul.py`): straight line from the **origin to the final destination; a stopover (`via`) is ignored**. Where a city has several airports (e.g. `london -> LGW,LHR,STN`), the midpoint of those airports is used, so compare with the city's main airport and allow a little more slack. Mark each checked route `yes` in a column `checked`; when done, the agent copies the file to `data/raw/haul_check_done.xlsx`.

- Result (2026-11-19): **done, all 10 match** (distance within ~5%, haul label right). Checked: sxm_to_dtw, lax_to_adl_via_akl, johannesburg_to_amsterdam_via_london, hba_to_syd, nashville_to_long_beach, san_francisco_to_shanghai_via_taipei, lhr_to_lax_via_ist, cork_to_moscow_via_paris, kef_to_ord, antalya_to_sydney_via_istanbul_/_bangkok (6 via routes, 3 city-name routes with several airports, all 3 haul classes). Saved as `data/raw/haul_check_done.xlsx`.

## Task 6: Headline numbers recomputed without the agent (after the full run, ~10 min)

**File:** `results/09_compare/task6_check.xlsx` (made by `09_compare.py`: the 3,000 L2 pairs only, columns `raw_row`, `airline_name`, `overall_rating` = the real rating, `overall` = the synthetic rating; xlsx under rule 9)

No filter needed (the file holds only L2). Then:
1. The mean of (`overall` − `overall_rating`): the mean paired difference (H1).
2. Per airline, the mean of `overall_rating` and of `overall`; then Spearman's ρ between the two columns of 30 airline means (H4): rank both columns with `RANK.AVG` and take `CORREL` of the ranks.

Compare with `results/09_compare/metrics.csv`. The agent records both values in `docs/verification/numbers_traced.md` (skill `trace-number`).

- Result (2026-11-20): **done, both match to every digit shown.** Mean paired difference (H1) = 1.756666667 (`metrics.csv`: 1.7567); Spearman ρ of the 30 airline means via `RANK.AVG` + `CORREL` (H4) = 0.489541611 (`metrics.csv`: 0.4895). The user's workbook is saved as `data/raw/task6_check_done.xlsx`; recorded in `docs/verification/numbers_traced.md`.
