# Handover (updated 2026-11-20, morning; written with the skill `handover`)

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
| L2 personas, extraction, leakage check, L3, analysis H1–H5 | `05`–`09` via `src/run_overnight.sh` | **done** (2026-11-19 22:31 → 2026-11-20 02:23, no stop): 3,000 L2 + 82 L3 answers, 0 invalid; leak check 0 problems; leakage ΔR² 0.0014, not flagged. Checks: `docs/after_run_check.md` |
| Headline numbers traced | `docs/numbers_traced.md` | **done** by the agent (all equal `results/09_compare/metrics.csv`); the user recomputed H1 and H4 in Excel (Task 6), identical |

First results (`results/09_compare/hypotheses.csv`, not yet read with the user): H1 supported (+1.76), H2 supported (SD ratio 0.42), H3 compressed only for business vs economy, H4 rejected (ρ 0.49), H5 rejected (n = 82).

## What the user does next

1. All hand checks 1–6 are done (filled files in `data/raw/`); Task 6 matched H1 and H4 to every digit.
2. Results read with the agent (2026-11-20). **Edit `writeup.md` draft 1.1** (§1.7 = UI + placebo check, exploratory): the `[USER: …]` places (the reflection in your own voice, references). UI built on 2026-11-20 at your request (`src/10_app.py`; start: `uv run streamlit run src/10_app.py`).
3. Ask the professor what "generalisable agents" means; give him access to the private repo.

## What the agent does next

1. Results read with the user (2026-11-20). Two EXPLORATORY tables added to `09` at the user's OK (by real-rating band; airline means and ranks): label them exploratory in the write-up. Interpretation notes: H1 is a pull to the middle (synthetic ~6–6.7 whatever the real rating); H3 traveller gap untestable (real gap ≈ 0); H3 business model and H4 = CI too wide, not "shown wrong"; H5 = the status sentence raised ratings (a controlled comparison inside this model only). Every quoted number via `trace-number`; no causal claims beyond that. Note for the limitations: 85 of 3,000 prompts have odd route text from the raw data (`docs/after_run_check.md` §5).
3. Brief requirements: **run twice** (step by step with approval, then by the agent alone; list the choices made without asking) and the **fresh-session re-run** (skill `fresh-rerun`).
4. Repo for the professor: setup guide (Ollama, model digest, `uv sync`), what happens on a digest mismatch, which outputs to commit, a README note that other hardware may match on the metrics but not answer for answer.
5. Write-up with the user; `mistakes.md` kept current (skill `log-mistake`, M1–M12 so far). Hand-in: beginning of December.

## The UI (`src/10_app.py`, optional, plan.md §9 and §14 2026-11-20)

Four tabs, redesigned 2026-11-20 at your request (interactive Altair charts, coloured cards, scorecard; palette from the dataviz skill, validated light/dark; toolbar of plain Streamlit widgets: Rerun, Clear cache, Print, Record screen buttons and Auto rerun / Dark mode switches; only Dark mode and Record screen click Streamlit's hidden menu, with retries; Auto rerun = the app's own 2-s check of the app file and the results files; Deploy and ⋮ hidden; Ask the twins shows a full-screen progress overlay and disables itself while running): Results (reads `results/09_compare/`), Why the twins fail (nine reasons from the literature, each tied to this study's numbers and tagged tested / seen / not tested; Atari et al. 2023 and Sharma et al. 2023 are outside the reading list, check them), About the study, and a new-product test with example buttons and the placebo benchmark: N twins from filtered real reviewers are re-asked with one added product sentence; their answers without it come from the cache, so the change is paired. Calls logged as `app_product_v1`; nothing written to `results/`. Tested headless (Streamlit `AppTest`) and in the browser. First observation (2 tests, n = 10 each): any described new feature raised ratings (lie-flat beds +0.50, free Wi-Fi +1.30, recommend 40% → 100%). Possibly the same agreeableness as H1; untested. Placebo test done (`src/11_placebo.py`, `results/11_placebo/`, same 30 twins): neutral product +0.07 [−0.47, +0.60], negative (€20 carry-on fee) −0.20 [−0.67, +0.27], but recommend 33% → 0%. So the twins do NOT reward any mention; their 1–10 rating barely moves, their recommendation reacts. Any added sentence reshuffles individual ratings (only 27–30% unchanged), so tests with n = 10 are mostly noise; the app now asks at least 30 twins (`MIN_TWINS`). Positive control on the same 30 twins: free Wi-Fi +1.70 [+1.27, +2.10], recommend 33% → 100%, no twin lower. So the rating moves up for a benefit but hardly down for a cost; the recommendation follows both. No ground truth for how real passengers would react.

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
- Log your own mistakes (M1–M12 so far) with `log-mistake`; `mistakes.md` starts with the table "From mistakes to rules and skills": keep it current.
- Every file the user opens in Excel is `.xlsx` with only the needed columns, never CSV (rule 9); anything the user made by hand goes into `data/raw/` (no version history in `data/derived/`).
- Long runs: macOS Terminal app, OneDrive paused (rule 11).
- Commit and push straight to `main`.
