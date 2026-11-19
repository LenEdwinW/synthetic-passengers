---
name: fresh-rerun
description: Run the brief's fresh-session re-run - a new agent session with no memory of this one redoes the analysis from plan.md alone, and the differences from results/ are found and explained. Use for the brief's "same question re-run in a fresh session" requirement, or any independent replication of a result.
---

# fresh-rerun

The brief asks for "the same question re-run in a fresh session or with the other free model, and the differences explained". Studies show that re-running the same agent moves a quarter to a third of estimates by more than two standard errors (Kohler et al. 2026), so differences are expected. The point is to find and explain them.

## Steps

1. **Freeze the reference.** Note the current commit (`git log -1`) and copy the headline numbers from `results/09_compare/metrics.csv` and `hypotheses.csv` into the comparison table (step 5). Don't show them to the fresh session.
2. **Write the brief for the fresh session** (save it as `docs/fresh_rerun_brief.md`):
   - Inputs: `plan.md`, `data/README.md`, `docs/taxonomy.json`, and the finished model answers `data/derived/synthetic.csv` + `data/derived/sample.csv` + `data/raw/airline_business_model.csv`. The model calls are **not** redone (cost, and they are cached); the re-run tests the analysis.
   - Task: compute H1–H5 as `plan.md` §3 and §6 define them, write the code as `src/10_fresh_rerun.py`, which writes its numbers only to `results/10_fresh_rerun/` (the normal layout: one script, one results folder).
   - Forbidden: `src/09_compare.py`, `results/`, `mistakes.md`, `docs/handover.md`, this chat.
3. **Start it in a new session** (a fresh chat or subagent with no shared context) in this repo. The forbidden list keeps it blind; it only adds its own new files. No branch (AGENTS.md: commit to `main`).
4. **Ask it for a list of every choice it made** that `plan.md` didn't fix (bootstrap details, how ties or missing values were handled, rounding, filters). This also covers the brief's "list of the choices the agent made without asking".
5. **Compare.** Write `src/11_compare_rerun.py`, which reads both results and writes `results/11_compare_rerun/comparison.md`: one row per metric (original value and CI, re-run value and CI, difference, same verdict yes/no). Make this table with a script, not by hand (rule 3).
6. **Explain each difference.** Trace it to a concrete choice (different filter, seed, CI method, a bug on either side). If the original was wrong, that is a mistake: skill `log-mistake`. If `plan.md` was ambiguous, propose a clarification to the user (rule 4).
7. Summarise for the user: which verdicts held, which moved and why.
