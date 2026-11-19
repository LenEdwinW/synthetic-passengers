# Handover (updated 2026-11-19, midday; written with the skill `handover`)

For a new chat: read `AGENTS.md` (the single instruction file; `CLAUDE.md` only imports it) and `plan.md` first. This file is the current state and the road to the hand-in.

## The project in five lines

1. **Question:** do LLM "synthetic passengers" rate their flights like the real passengers did? (brief idea 12)
2. **Data:** 64,740 Skytrax reviews → 3,000 sampled (30 airlines × 100). Each sampled review is one real passenger.
3. **Personas:** each review gets a digital twin that copies its trip facts (airline, seat, traveller type, route, haul, date, aircraft). L2 = those facts; L3 = L2 + the pre-flight behaviours that passed the check (only loyalty status).
4. **Model:** `llama3.1:8b`, local via Ollama, every call logged and cached.
5. **Test:** H1 positivity bias, H2 smaller spread, H3 compressed segment gaps, H4 airline ranking, H5 does L3 beat L2; cluster-bootstrap CIs by airline. Rejection rules and thresholds fixed in `plan.md` §3 (all decisions settled, §13).

## Pipeline and status

| Step | Script | Status |
|---|---|---|
| Clean, haul, data report, sample | `01`–`04` | done |
| Behaviour check of the 200 (Llama + blind Claude coder + the user's 109-item sheet) | `05 --handlabel`, `06` | done: only `loyalty_status` kept (κ 0.73 on the enriched half); `travel_party` 0.45 and `airline_familiarity` 0.41 dropped (`results/06_check_behaviour/kept_traits.csv`) |
| L2 personas (3,000) | `08` via `src/run_overnight.sh` | **partly done**: 2,041 of 3,000 answers in the cache (`data/derived/model_calls.jsonl`); the first run was killed at 01:41 by a Claude app restart (M9) |
| Extraction (3,000), leakage check, L3 personas, analysis H1–H5 | `05` → `06` → `07` → `08` → `09` via `src/run_overnight.sh` | **next: tonight** (~4.5 h) |

## What the user does next

1. **Tonight:** plug in the Mac, keep Ollama open, pause OneDrive syncing (menu bar → Pause syncing → 24 h), then in the **macOS Terminal app** (not the Claude panel):
   `cd ~/Library/CloudStorage/OneDrive-Personal/1_Studium/2_Master/20595_BusinessAnalytics/Individual_AI_Assignment/my-analysis && bash src/run_overnight.sh`
   Then tell the agent it started. If it stops, the same command resumes from the cache.
2. After the run: Task 6, the headline recomputed in Excel (~10 min, `docs/hand_checks.md`). Hand checks 3, 4, 5 are done (2026-11-19, all match; filled files in `data/raw/`).
3. Ask the professor what "generalisable agents" means; give him access to the private repo.

## What the agent does next

1. **Before the run:** the pre-flight checks of the skill `long-model-run`; a few minutes after the start, read the log (`data/derived/logs/`) and report the speed.
2. **After the run:** the skill's after-run checks (log, invalid answers, leak and leakage checks, 10 prompts and answers read by hand), then read `results/09_compare/report.md` with the user; every quoted number via `trace-number`; no causal claims.
3. Brief requirements: **run twice** (step by step with approval, then by the agent alone; list the choices made without asking) and the **fresh-session re-run** (skill `fresh-rerun`).
4. Repo for the professor: setup guide (Ollama, model digest, `uv sync`), what happens on a digest mismatch, which outputs to commit, a README note that other hardware may match on the metrics but not answer for answer.
5. Write-up with the user; `mistakes.md` kept current (skill `log-mistake`). Hand-in: beginning of December.

## Open decisions (the user decides)

- Which outputs go on GitHub: the small ones (`behaviour.csv`, `synthetic.csv`, `model_calls.jsonl`, `second_coder/`, `check_sheet_done.xlsx`) committed, the large ones (`reviews_clean.csv`, 63 MB) as download links + MD5 checksums? (The user said "not now" on 2026-11-18.)
- `llm_log.py` stops if the model digest isn't `46e0c10c039e`: keep it stopping, or only warn on the professor's machine?
- Optional, only after the first draft: a small Gemini Flash-Lite robustness check of the L2 personas (discussed 2026-11-19; not in the plan).

## The professor's answers (Teams, 2026-11-17)

1. Digital twins instead of population means: **"Its fine."**
2. Storing the model outputs so the analysis can be rerun from them: **fine; he may rerun the model himself.**
3. The hand-in needs **"code in GitHub with generalisable agents, reflection, and verification checks"**. "Generalisable agents" is still to be asked.

## Rules that are easy to forget

- `plan.md` changes only for real design changes, and only after asking.
- Log your own mistakes (M1–M9 so far) with `log-mistake`; `mistakes.md` starts with the table "From mistakes to rules and skills": keep it current.
- Every file the user opens in Excel is `.xlsx` with only the needed columns, never CSV (rule 9); anything the user made by hand goes into `data/raw/` (no version history in `data/derived/`).
- Long runs: macOS Terminal app, OneDrive paused (rule 11).
- Commit and push straight to `main`.
