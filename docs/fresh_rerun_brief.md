# Brief for the fresh-session re-run (plan.md §7.6; brief: "run by the agent on its own" and "the same question re-run in a fresh session")

Written 2026-11-30 by the first session (skill `fresh-rerun`), reference commit `3df728c`. You are a new agent session with no memory of the earlier work. Your job is to redo the **analysis** of this project on your own, from the plan alone, so that your numbers can later be compared with the first run's.

## Work on your own

- **Don't ask the user anything.** Whenever the plan leaves a point open, decide it yourself, the way you think is right, and write it down (see "Choices" below). This run is also the brief's "main analysis run by the agent on its own".
- AGENTS.md tells every agent to read `docs/handover.md` first. **For this task that rule is suspended**: don't open it.
- All other AGENTS.md rules apply (relative paths, print rows before/after every filter, fixed seeds, no causal claims, commit and push to `main` when done).

## What you may open

1. `plan.md`: the question, the hypotheses H1–H5, the rules that reject them (§3), the design (§5) and the analysis (§6). This is your specification.
2. `data/README.md`: what every column means.
3. `docs/taxonomy.json` and `docs/codebook.md`: the categories.
4. The data, as finished inputs:
   - `data/derived/sample.csv`: the 3,000 real reviews of the sample (the real rating is `overall_rating`, the real recommendation `recommended`, the segments `seat_type`, `type_of_traveller`, `airline_name`).
   - `data/derived/synthetic.csv`: the model's answers, one row per review (`raw_row`) and persona level (`level` L2 or L3): `overall` (1–10), `recommended`, `valid`.
   - `data/raw/airline_business_model.csv`: business model per airline (user-checked; check its separator).

The model calls are **not** to be redone: the answers in `synthetic.csv` are final. You re-run the analysis, not the model.

## What you must not open

Anything that shows the first run's numbers or reasoning: `results/` (all of it), `src/09_compare.py` and every script numbered after it (`10_app.py`, `11_placebo.py`, `check_identical.py`), `writeup.md`, `mistakes.md`, `todo.md`, everything in `docs/` except `taxonomy.json` and `codebook.md`, and the git history (`git log`, `git show`, `git diff` of old commits: the commit messages carry results). Scripts `01`–`08` you don't need either. If you open a forbidden file by accident, say so in your report.

## Task

1. Write **`src/12_fresh_rerun.py`**. It reads the inputs above and computes, as `plan.md` §3 and §6 define them:
   - H1 mean paired difference synthetic − real (L2), H2 SD ratio, H3 the three segment gaps and their ratios, H4 Spearman ρ of the 30 airline means, H5 MAE(L2) − MAE(L3) on the reviews that have an L3 answer;
   - the verdict rule (usable for ranking / for levels);
   - 95% CIs by a cluster bootstrap by airline, 2,000 resamples, seed 20595;
   - the verdict for each hypothesis, by the rejection rules of §3.
2. It writes its numbers only to **`results/12_fresh_rerun/`**: `metrics.csv` (one row per metric: name, estimate, CI low, CI high) and `hypotheses.csv` (hypothesis, estimate with CI, verdict).
3. Run it from the project root: `uv run python src/12_fresh_rerun.py`.
4. Write **`results/12_fresh_rerun/choices.md`**: every choice you made that `plan.md` did not fix, one line each, with what you chose and why. For example: which seat types or traveller types go into which group, how the hybrid airlines are handled, how invalid answers or missing values are treated, the CI method, ties in ranks, rounding. Be complete: this list is graded.
5. Commit only your new files (`src/12_fresh_rerun.py`, `results/12_fresh_rerun/`) and push to `main`.

## Report (your final message)

Short: the headline numbers with CIs and verdicts, the number of choices in `choices.md`, the files you opened, and anything in `plan.md` you found ambiguous.
