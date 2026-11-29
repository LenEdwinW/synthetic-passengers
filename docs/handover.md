# Handover (updated 2026-11-29, evening; written with the skill `handover`)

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

## Where we are (29 Nov): work from `todo.md`

`todo.md` (root, temporary, deleted at the end) is the ordered road to the hand-in, 14 steps. **Steps 1–4 are done** (requirements, ontology, sub-agents, prompt check). **Next: step 5, run twice**, then step 6, the fresh-session re-run. The decisions of 29 Nov are written into the steps themselves:
- Hand-in (email): one GitHub repo with the agents' code, a README, an error analysis (.md/PDF) and a **one-page** reflection (.md/PDF); link + zip on Blackboard by **Sun 6 Dec 2026, 23:59**. So `writeup.md` will be split (step 12).
- Ontology: taxonomy exists; add a things / relations / rules section to `data/README.md` (step 11) and error types for M1–M13 (step 8). Both accepted by the user.
- Sub-agents: used for the "agent alone" run (step 5) and the fresh re-run (step 6), each as a separate session with a written brief; nothing written yet. No sub-agents inside the pipeline.
- Prompt check found M13 (L3 = 54 "elite status" + 28 "member" sentences; write-up fixed). Other findings in `todo.md` step 4.

## What the user does next

1. Read `todo.md` and say go for step 5.
2. Send the syllabus reflection points (needed for step 12) and your own list of agent mistakes (step 7).

## What the agent does next

1. Step 5 (run twice), step 6 (fresh re-run; first fix the `fresh-rerun` skill, it names `src/10_…` and `11_…`, now taken by the app and the placebo test).
2. Then `todo.md` steps 7–14 in order.

## The UI (`src/10_app.py`, optional, plan.md §9 and §14 2026-11-20)

Four tabs, redesigned 2026-11-20 at your request (interactive Altair charts, coloured cards, scorecard; palette from the dataviz skill, validated light/dark; toolbar of plain Streamlit widgets: Rerun, Clear cache, Print, Record screen buttons and Auto rerun / Dark mode switches; only Dark mode and Record screen click Streamlit's hidden menu, with retries; Auto rerun = the app's own 2-s check of the app file and the results files; Deploy and ⋮ hidden; Ask the twins shows a full-screen progress overlay and disables itself while running): Results (reads `results/09_compare/`), Why the twins fail (nine reasons from the literature, each tied to this study's numbers and tagged tested / seen / not tested; Atari et al. 2023 and Sharma et al. 2023 are outside the reading list, check them), About the study, and a new-product test with example buttons and the placebo benchmark: N twins from filtered real reviewers are re-asked with one added product sentence; their answers without it come from the cache, so the change is paired. Calls logged as `app_product_v1`; nothing written to `results/`. Tested headless (Streamlit `AppTest`) and in the browser. First observation (2 tests, n = 10 each): any described new feature raised ratings (lie-flat beds +0.50, free Wi-Fi +1.30, recommend 40% → 100%). Possibly the same agreeableness as H1; untested. Placebo test done (`src/11_placebo.py`, `results/11_placebo/`, same 30 twins): neutral product +0.07 [−0.47, +0.60], negative (€20 carry-on fee) −0.20 [−0.67, +0.27], but recommend 33% → 0%. So the twins do NOT reward any mention; their 1–10 rating barely moves, their recommendation reacts. Any added sentence reshuffles individual ratings (only 27–30% unchanged), so tests with n = 10 are mostly noise; the app now asks at least 30 twins (`MIN_TWINS`). Positive control on the same 30 twins: free Wi-Fi +1.70 [+1.27, +2.10], recommend 33% → 100%, no twin lower. So the rating moves up for a benefit but hardly down for a cost; the recommendation follows both. No ground truth for how real passengers would react.

## Open decisions (the user decides)

- Which outputs go on GitHub: the small ones (`behaviour.csv`, `synthetic.csv`, `model_calls.jsonl`, `second_coder/`, `check_sheet_done.xlsx`) committed, the large ones (`reviews_clean.csv`, 63 MB) as download links + MD5 checksums? (The user said "not now" on 2026-11-18; decided in `todo.md` step 11, the zip for Blackboard counts too.)
- `llm_log.py` stops if the model digest isn't `46e0c10c039e`: keep it stopping, or only warn on the professor's machine?
- Optional, only after the first draft: a small Gemini Flash-Lite robustness check of the L2 personas (discussed 2026-11-19; not in the plan).

## The professor's answers (Teams, 2026-11-17)

1. Digital twins instead of population means: **"Its fine."**
2. Storing the model outputs so the analysis can be rerun from them: **fine; he may rerun the model himself.**
3. The hand-in needs **"code in GitHub with generalisable agents, reflection, and verification checks"**. Read on 29 Nov via lecture 12 as: the small agents in the code (`05`, `08`, second coder, UI test) + `AGENTS.md` and the skills; the README names them.
4. Email (29 Nov or earlier): due Sun 6 Dec 2026 23:59; repo = code, README, error analysis, one-page reflection (syllabus points); link + zip on Blackboard.

## Rules that are easy to forget

- `plan.md` changes only for real design changes, and only after asking.
- Log your own mistakes (M1–M13 so far) with `log-mistake`; `mistakes.md` starts with the table "From mistakes to rules and skills": keep it current.
- Every file the user opens in Excel is `.xlsx` with only the needed columns, never CSV (rule 9); anything the user made by hand goes into `data/raw/` (no version history in `data/derived/`).
- Long runs: macOS Terminal app, OneDrive paused (rule 11).
- Commit and push straight to `main`.
