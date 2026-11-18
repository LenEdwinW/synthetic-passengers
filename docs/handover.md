# Handover for a new chat (2026-11-18)

Read `CLAUDE.md`, `AGENTS.md` and `plan.md` first. This file holds what is not written down anywhere else yet.

## Where the project stands

- Done and committed: scripts `01`–`09` and `llm_log.py`. `06` and `09` have only been tested on dummy data and on the 50-persona pilot.
- Model runs: only the pilot (50 L2 personas) has run. The behaviour extraction (`05`) was stopped part-way. 182 v4 calls are cached; about 1,500 are needed, which takes ~3 h. Nothing is running.
- Final deadline: beginning of December 2026. **Don't start long model runs unless the user asks.** The user prefers work that doesn't load the laptop.

## The professor's answers (Teams, 2026-11-17)

1. Digital twins (each persona copies one real reviewer's trip facts) instead of population means: **"Its fine."**
2. Storing the model outputs so the analysis can be rerun from them: **fine. He may rerun the model himself.**
3. What the hand-in needs: **"code in GitHub with generalisable agents, reflection, and verification checks"**. What "generalisable agents" means is unclear; the user still has to ask him.

## Not ready for the professor's rerun (the user said "not now" on 2026-11-18)

- The GitHub repo is **private**. The user has to give the professor access.
- `data/raw/` and `data/derived/` are git-ignored, so no data, hand labels or model outputs are on GitHub. A decision is needed:
  - commit the small outputs (`behaviour.csv`, `synthetic.csv`, `model_calls.jsonl`, the second-coder labels and the check sheet)
  - for the large files (`reviews_clean.csv` is 63 MB), give download links and MD5 checksums instead
- `llm_log.py` stops if the model digest isn't `46e0c10c039e`. If the professor's download of `llama3.1:8b` has a different digest, his run stops. Write a setup guide, and decide whether a mismatch stops the run or only warns.
- On other hardware, results may match on the metrics but not answer for answer. Say this in the README.

## Waiting on the user

- **Hand checks** (`docs/hand_checks.md`): Task 1 (blind check sheet, ~30–45 min; changed 2026-11-18, M7; save as `data/raw/check_sheet_done.xlsx`), and Tasks 3, 4 and 5. Task 2 is done.
- **Decisions:**
  - approve extraction method v4 (then update plan §5.3; this is a real design change)
  - temperature 0.8
  - the verdict thresholds (ρ 0.7, MAE 0.5) and κ 0.6
  - OK to start the full model runs
- **Later:** the write-up draft (the user said "not now").

## Order of the remaining model work (only after the user's OK)

1. Finish `05` (extraction).
2. After the check sheet is done, run `06` (scoring), which decides which traits go into L3.
3. Rerun `07` to build the L3 prompts.
4. Run `08` in full: ~3,000 L2 + several hundred L3 prompts, overnight.
5. Run `09` without `--pilot`.
6. Brief requirements: run everything twice, recompute the headline numbers by hand, do a fresh-session rerun, and list the choices the agent made without asking.

## Rules that are easy to forget

- Never show the user a model label for a hand-label review before they've finished labelling.
- Don't edit `plan.md` for bookkeeping, only for real design changes, and ask first.
- Log your own mistakes in `mistakes.md` (M1–M6 so far).
- Commit and push straight to `main`.
