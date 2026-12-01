---
name: fresh-rerun
description: Runs the brief's fresh-session re-run - a new agent session with no memory of this one redoes the analysis from plan.md alone, and the differences from results/ are found and explained. Use for the brief's "same question re-run in a fresh session" requirement, or any independent replication of a result.
---

# fresh-rerun

**Where it comes from.** The brief's requirement of a fresh-session re-run (`plan.md` §7.6). Sharpened after its first use on 2026-11-30, which found M14 → rule 12 (and the worktree warning in step 3).

The brief asks for "the same question re-run in a fresh session or with the other free model, and the differences explained". Studies show that re-running the same agent moves a quarter to a third of estimates by more than two standard errors (Kohler et al. 2026), so differences are expected. The point is to find and explain them.

## Steps

1. **Freeze the reference.** Note the current commit (`git log -1`) and copy the headline numbers from `results/09_compare/metrics.csv` and `hypotheses.csv` into the comparison table (step 5). Don't show them to the fresh session.
2. **Write the brief for the fresh session** (save it as `docs/agent_briefs/blind_rerun.md`):
   - Inputs: `plan.md`, `data/README.md`, `docs/definitions/taxonomy.json`, and the finished model answers `data/derived/synthetic.csv` + `data/derived/sample.csv` + `data/raw/airline_business_model.csv`. The model calls are **not** redone (cost, and they are cached); the re-run tests the analysis.
   - Task: compute H1–H5 as `plan.md` §3 and §6 define them, write the code as `src/<next free number>_fresh_rerun.py`, which writes its numbers only to `results/<same name>/` (the normal layout: one script, one results folder). The first re-run, 2026-11-30, used `12_fresh_rerun`; `13` and `14` are taken too.
   - Forbidden (anything that shows the first run's numbers or reasoning): `results/` (all of it), `src/09_compare.py` and every later script, `analysis.md`, `mistakes.md`, `docs/` except `taxonomy.json` and `codebook.md`, `todo.md`, the git history (`git log`, `git show`: commit messages carry results), this chat. AGENTS.md tells every agent to read `docs/handover.md` first: the brief must say that this rule is suspended for the re-run.
   - Work without asking: the session decides every open point itself and writes it down (step 4), so it is also the brief's "run by the agent on its own" (`docs/verification/run_twice.md`, run B).
3. **Start it in a new session** (a fresh chat or subagent with no shared context) in this repo's own folder, **not in a git worktree**: a worktree has only committed files (no `reviews_clean.csv`, nothing uncommitted) and its own branch. The forbidden list keeps it blind; it only adds its own new files. No branch (AGENTS.md: commit to `main`).
4. **Ask it for a list of every choice it made** that `plan.md` didn't fix (bootstrap details, how ties or missing values were handled, rounding, filters). This also covers the brief's "list of the choices the agent made without asking".
5. **Compare.** Rerun (or adapt) `src/13_compare_rerun.py`, which reads both results and writes `results/13_compare_rerun/comparison.md`: one row per metric (original value and CI, re-run value and CI, difference, same verdict yes/no). Make this table with a script, not by hand (rule 3).
6. **Explain each difference.** Trace it to a concrete choice (different filter, seed, CI method, a bug on either side). To decide which side is wrong, change one thing in the original code and see whether it reproduces the re-run's number exactly (how M14 was confirmed). If the original was wrong, that is a mistake: skill `log-mistake`. If `plan.md` was ambiguous, propose a clarification to the user (rule 4).
7. Record it in `docs/verification/run_twice.md` (run B) and summarise for the user: which verdicts held, which moved and why.

Different confidence intervals are the most likely finding: the first re-run (2026-11-30) matched 27 of 28 estimates, and its only real difference was a bug in the first run's bootstrap (M14). That is why AGENTS.md rule 12 asks for every CI to be reproduced by independent code.
