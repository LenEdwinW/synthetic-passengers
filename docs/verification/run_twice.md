# run_twice.md: the main analysis run twice (brief, session of 12 Nov)

The brief asks for the main analysis "run twice: once step by step, approving each step (a workflow), and once by the agent on its own (an agent)", plus "a list of the choices the agent made without asking you".

- **Run A, workflow** (this file, 2026-11-30): the pipeline `01` → `09` re-run one script at a time in the Claude Code session, each step proposed by the agent and started only after the user's OK. Every model call comes from the cache (`data/derived/model_calls.jsonl`), so no new model call is sent. After each step, `src/check_identical.py` compares every output with the first run: `results/` against the last commit, `data/derived/` against a copy taken before the re-run (it is not in git).
- **Run B, agent** (see the section below once done): a fresh Claude Code session with no memory of this one gets only `plan.md`, the data description and the stored model answers, writes and runs its own analysis without asking, and lists every choice it made. The same session is the brief's fresh-session re-run (`plan.md` §7.6).

## Run A: step by step, with approval

Before the re-run, the helper compared the first run with itself: 0 files not identical (sanity check of the helper).

| Step | Script | User's OK | Rows (in → out) | Outputs compared | Result |
|---|---|---|---|---|---|
| 1 | `01_clean_reviews.py` | 2026-11-30 | 64,740 → 64,540 (−64 duplicate rows, −20 repeated texts, −116 no rating) | 5 files in `results/01_clean_reviews/` + `reviews_clean.csv` | all identical |
| 2 | `02_add_haul.py` | 2026-11-30 | 64,540 reviews → 36,223 distinct routes, 32,102 matched (88.6%); 4,852 reviews with haul unknown | 3 files in `results/02_add_haul/` + `route_haul.csv` | all identical |
| 3 | `03_describe.py` | 2026-11-30 | 64,540 → 64,540 (describes only; haul joined, no rows lost); 61,927 eligible | 7 files in `results/03_describe/` (incl. 3 figures, byte for byte) + `task3_check.xlsx` | all identical |
| 4 | `04_sample.py` | 2026-11-30 | 64,540 → 61,927 eligible → 46,334 (30 airlines, smallest 609) → 3,000 (100 per airline); check set 100 random + 100 enriched (pool 514) | 2 files in `results/04_sample/` + `sample.csv`, `handlabel_200_key.csv`, `airline_list.csv` | all identical |
| 5 | `05_extract_behaviour.py --handlabel`, then `05_extract_behaviour.py` | 2026-11-30 | 3,000 → 200 check reviews (41 without a cue word, not sent); then all 3,000 (1,179 without a cue word); trait subset 567 | `summary.csv`, `test_run.csv` in `results/05_extract_behaviour/` + `behaviour_200.csv`, `behaviour.csv`, `model_calls.jsonl` | all identical; **0 model calls sent** (159 + 1,821 answers from the log) |
| 6 | `06_check_behaviour.py --build`, then `06_check_behaviour.py` | 2026-11-30 | build: 109 items from 90 reviews (82 disagreements + 27 sampled agreements); scoring against `data/raw/check_sheet_done.xlsx` | rebuilt sheet vs. the sheet the user filled: same 109 items and passages (checked column by column, the user's answer columns excluded); `check_sheet_key.csv` + 10 files in `results/06_check_behaviour/` | all identical; κ loyalty status 0.73 (enriched half), only `loyalty_status` kept; leakage Δ R² +0.001. The rebuilt `check_sheet.xlsx` was deleted afterwards (it was not in `data/derived/` before the re-run) |
| 7 | `07_make_personas.py` | 2026-11-30 | 3,000 reviews → 3,082 prompts (3,000 L2 + 82 L3; L3 uses only `loyalty_status`, read from `kept_traits.csv`) | `example_prompts.md`, `leak_check.csv` + `prompts.jsonl` | all identical; leak check 0 problems in 3,082 prompts |
| 8 | `08_run_personas.py --pilot 50`, then `08_run_personas.py` | 2026-11-30 | 3,082 prompts → 50 pilot prompts (L2, seed 20595); then all 3,082 → `synthetic.csv` 3,082 rows, 100% valid | 3 pilot files in `results/08_run_personas/` + `synthetic.csv`, `model_calls.jsonl` | all identical; **0 model calls sent** (3,082 answers from the log) |
| 9 | `09_compare.py` | 2026-11-30 | 3,082 answers, 0 invalid dropped → 3,082 pairs (3,000 L2 + 82 L3); 2,000 bootstrap resamples by airline | 15 files in `results/09_compare/` (incl. `pilot/`, figures byte for byte, `task6_check.xlsx` by cell values) | all identical: every metric, CI and verdict (H1 +1.76 [+1.28, +2.18] … H5 −0.20 [−0.41, −0.02]) |

**Result of run A.** All nine steps, run one at a time with approval, reproduced the first run (the overnight run of 2026-11-19/20 and the scripts run before it) exactly: 70 output files compared (49 in `results/`, 21 in `data/derived/`), 0 different, 0 model calls sent. What this shows: the pipeline is deterministic from `data/raw/` plus the model log (fixed seeds, sorted outputs, cached calls). What it doesn't show: whether the *model* would give the same answers again. That would need the 7–8 hour run without the cache; the logged answers were checked once (same prompt + seed = same answer, `plan.md` §5.4, 2026-11-12).

**Found on the way.**
- `plan.md` §8 says `04_sample.py` drafts the airline business-model table. No script ever wrote `airline_business_model_draft.csv`: the agent wrote it directly on 2026-11-12 from its own knowledge, the user checked all 30 rows and saved them in `data/raw/` (hand check Task 2). The data is checked; the description of where it came from is wrong. To decide in todo step 8 whether this is M14.
- `06 --build` writes `check_sheet.xlsx`, which the user then fills and saves under `data/raw/`; it rebuilt identical to the sheet the user labelled (same 109 items, same passages).

## Choices the agent made without asking (brief: "a list of the choices the agent made without asking you")

Drafted by the agent on 2026-11-30 from the scripts, by comparing them with `plan.md` (§3, §5, §6, §10). Choices `plan.md` fixes, or that the user approved (§12), are not listed. **To be checked by the user.**

| # | Choice | Where | Effect, if any |
|---|---|---|---|
| 1 | The eight cleaning rules C1–C8, e.g. drop repeated review texts and keep the first one; strip scraping artefacts | `01_clean_reviews.py` | −20 repeated texts; listed in `data/README.md` after the fact |
| 2 | Airport matching rules M1–M4 and their order; a city with several airports uses their midpoint; a stopover (`via`) is ignored for the distance | `02_add_haul.py` | 88.6% of routes matched; the "via ignored" rule led to M11 |
| 3 | "Eligible" also requires a non-empty review text (needed for the extraction) | `03`, `04` | 64,540 → 61,927 |
| 4 | Stratified sampling with proportional allocation by largest remainder | `04_sample.py` | each airline's 100 keep its seat × traveller mix |
| 5 | The cue-word lists of the cue gate, chosen broad "for recall" | `05_extract_behaviour.py` | 1,179 of 3,000 reviews never sent; misses measured on the random half |
| 6 | Evidence rule details: quote ≥ 3 words, ≤ 12 words in the prompt, must contain a cue word; one retry, then `invalid` | `05_extract_behaviour.py` | method v4 was approved as a whole (§12), these thresholds not one by one |
| 7 | Check sheet: 5 checked agreements per trait and kind; passage = quoted sentence ± 1 | `06_check_behaviour.py` | 27 checked agreements, 4 overturned |
| 8 | Persona wording: the system prompt ("writing your review on the Skytrax website"), the sentence per trait, reason asked before the rating | `07_make_personas.py` | see todo step 4 |
| 9 | Aircraft only if the free-text field names a type (regex) | `07_make_personas.py` | 1,447 of 3,000 L2 prompts name an aircraft |
| 10 | Seed = the review's row number, the same for L2 and L3 | `08_run_personas.py` | L2 and L3 differ only in the prompt |
| 11 | H3 groups: business vs. economy class leaves out premium economy and first class; full-service vs. low-cost leaves out the hybrid airlines; leisure = solo + couple + family | `09_compare.py` | defines the three gaps |
| 12 | Percentile bootstrap CIs; a resampled airline drawn twice counts as two clusters | `09_compare.py` | all CIs |
| 13 | Airline ranks with ties averaged; within-cell SD ratio only for cells with ≥ 5 reviews | `09_compare.py` | H4; `sd_ratio_within_airline_seat` |
| 14 | Recommendation compared as a share, never tested | `09_compare.py` | 41% vs 31% is descriptive |
| 15 | The airline business-model draft written from the agent's knowledge, not from a script | `data/derived/airline_business_model_draft.csv` | checked by the user, 0 changes |

## Run B: by the agent on its own (= the fresh-session re-run, plan.md §7.6)

- **How.** On 2026-11-30 the first session wrote `docs/agent_briefs/blind_rerun.md` (skill `fresh-rerun`) and started a new Claude Code session with no memory of this one ("Fresh-session re-run of the analysis (blind)"). It was told not to ask the user anything and not to open `results/`, `src/09_compare.py`, `writeup.md`, `mistakes.md`, the rest of `docs/` or the git history. It wrote `src/12_fresh_rerun.py` from `plan.md` alone, ran it, and listed **37 choices** it made without asking in `results/12_fresh_rerun/choices.md`. Commit `173486a`.
- **Comparison.** `src/13_compare_rerun.py` → `results/13_compare_rerun/comparison.md`: of 28 metrics both runs report, **27 have the same estimate**, 19 the same CI; **all 9 verdicts are the same**.
- **Difference 1, a method choice (neither run wrong):** the secondary metric "SD ratio within airline × seat" (0.395 vs 0.369). The first run averages the per-cell SD ratios over cells with ≥ 5 reviews; the re-run pools the within-cell variance over cells with ≥ 2 reviews (its choice 12). `plan.md` §6.2 names the metric but not how to combine cells. Not used in any verdict or in the write-up.
- **Difference 2, a bug in the first run:** every H5 confidence interval. In `09_compare.py`, the H5 function pairs L2 and L3 with `pivot_table(index="raw_row")`. In a bootstrap resample an airline drawn twice has the same `raw_row` values twice, and `pivot_table` averages them into one row, so the duplicate airline's reviews counted once instead of twice (the resampled subset had 37–66 reviews in 95% of draws instead of 58–107). The other metrics don't pivot and were not affected. Checked: the first run's code with the pairing keyed on review *and* resampled airline reproduces the re-run's CI exactly (−0.4367, +0.0650). Effect: H5 −0.20, CI **[−0.44, +0.06]** (`hypotheses.csv`; −0.4367 to +0.0650 in `metrics.csv`) instead of [−0.41, −0.02]. The verdict stays "rejected" (the CI includes 0), but the reading "the error grew" no longer holds: the L3 sentence did not reduce the error, and whether it increased it is not shown.
- **Fixed 2026-11-30 (user's OK), logged as `mistakes.md` M14:** `09_compare.py` now pairs on airline cluster and review. Rerun: only the 8 `h5_*` CIs and the H5 row changed (`metrics.csv`, `hypotheses.csv`, `report.md`). `13_compare_rerun.py` rerun: 27 of 28 estimates and **27 of 28 CIs** now the same; the one remaining difference is the method choice above. `writeup.md` (§1.5, §1.6), `docs/verification/numbers_traced.md` and the UI's H5 text corrected.
