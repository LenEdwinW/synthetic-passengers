# Handover: the whole project on one page (updated 2026-11-18, evening)

For a new chat: read `AGENTS.md` (the single instruction file; `CLAUDE.md` only imports it) and `plan.md` first. This file is the current state and the road to the hand-in.

## The project in five lines

1. **Question:** do LLM "synthetic passengers" rate their flights like the real passengers did? (brief idea 12)
2. **Data:** 64,740 Skytrax reviews → 3,000 sampled (30 airlines × 100). Each sampled review is one real passenger.
3. **Personas:** each review gets a digital twin that copies its trip facts (airline, seat, traveller type, route, haul, date, aircraft). L2 = those facts; L3 = L2 + pre-flight behaviours read from the review text (travel party, loyalty status, airline familiarity).
4. **Model:** `llama3.1:8b`, local via Ollama, every call logged and cached.
5. **Test:** H1 positivity bias, H2 smaller spread, H3 compressed segment gaps, H4 airline ranking, H5 does L3 beat L2; cluster-bootstrap CIs by airline. Rejection rules fixed in `plan.md` §3.

## Pipeline and status

| Step | Script | Status |
|---|---|---|
| Clean the reviews | `01_clean_reviews.py` | done |
| Route distance / haul | `02_add_haul.py` | done |
| Data report | `03_describe.py` | done |
| Sample 3,000 + the 200 check reviews | `04_sample.py` | done |
| Behaviour labels for the 200 (Llama) | `05 --handlabel` | done |
| Blind second coder for the 200 (Claude) | `src/prompts/second_coder.md` | done |
| Blind check sheet, filled by the user | `06 --build` → `data/raw/check_sheet_done.xlsx` | done (109 items) |
| Score the check → which traits go into L3 | `06` | done: only `loyalty_status` kept (κ 0.73 enriched); `travel_party` 0.45 and `airline_familiarity` 0.41 dropped |
| L2 prompts, L2 answers, extraction of all 3,000, L3 prompts and answers, analysis | `src/run_overnight.sh` (07 → 08 → 05 → 06 → 07 → 08 → 09) | **tonight** |

## The model run (resume on the night of 19–20 Nov)

The first attempt (18 Nov, 22:58) was killed at 01:41 by a Claude app restart (mistakes.md M9). All 1,991 finished L2 answers are cached; about 960 L2 calls, the extraction (~2,250 calls), L3 and the analysis remain, ~4.5 h.

**The user:** plug in the Mac, keep the Ollama app running, **pause OneDrive syncing** (menu bar → Pause syncing → 24 h), and start the run in the **macOS Terminal app** (not the Claude panel):
`cd ~/Library/CloudStorage/OneDrive-Personal/1_Studium/2_Master/20595_BusinessAnalytics/Individual_AI_Assignment/my-analysis && bash src/run_overnight.sh`
If it stops, run the same command again: everything done is cached. L3 = L2 + loyalty status only (the other two traits failed the check).

## After the run (19 Nov onwards)

**The agent:**
1. Check the log (`data/derived/logs/`), the invalid-answer counts, the leakage check, and the 10 example prompts in `results/07_make_personas/`.
2. Read `results/09_compare/report.md` with the user; interpret H1–H5 without causal claims.
3. Brief requirements: (a) **run twice**: once step by step with approval (workflow), once by the agent alone, and list the choices the agent made without asking; (b) **fresh-session re-run** from `plan.md` alone, differences explained.
4. Repo for the professor: setup guide (Ollama, model digest, `uv sync`), what to do on a digest mismatch, which outputs to commit (see below), README note that other hardware may match on metrics but not answer for answer.

**The user:**
1. Hand checks 3, 4, 5 in `docs/hand_checks.md` (~30 min together).
2. **Headline recomputed without the agent:** mean paired difference and Spearman ρ in Excel from `results/09_compare/pairs.csv` (plan §7.5).
3. Decide: where the proposed rules from M4, M6, M7, M8 go (`AGENTS.md` or `CLAUDE.md`), or not at all.
4. Ask the professor what "generalisable agents" means; give him access to the private repo.
5. Write-up (with the agent), `mistakes.md` complete. Hand-in: beginning of December.

## The professor's answers (Teams, 2026-11-17)

1. Digital twins instead of population means: **"Its fine."**
2. Storing the model outputs so the analysis can be rerun from them: **fine; he may rerun the model himself.**
3. The hand-in needs **"code in GitHub with generalisable agents, reflection, and verification checks"**. "Generalisable agents" is still unclear.

## Open for the professor's rerun (the user said "not now" on 2026-11-18)

- The GitHub repo is **private**.
- `data/raw/` and `data/derived/` are git-ignored. Decide: commit the small outputs (`behaviour.csv`, `synthetic.csv`, `model_calls.jsonl`, `second_coder/`, `check_sheet_done.xlsx`), and give download links + MD5 checksums for the large ones (`reviews_clean.csv` is 63 MB).
- `llm_log.py` stops if the model digest isn't `46e0c10c039e`: decide stop vs. warn.

## Rules that are easy to forget

- Don't edit `plan.md` for bookkeeping, only for real design changes, and ask first.
- Log your own mistakes in `mistakes.md` (M1–M9 so far; skill `log-mistake`).
- Procedures live in `.claude/skills/` (listed in `AGENTS.md`); `long-model-run` before tonight's run.
- Files the user edits by hand are `.xlsx` (M6). Files in `data/derived/` have no version history: anything the user made by hand goes into `data/raw/`.
- Commit and push straight to `main`.
