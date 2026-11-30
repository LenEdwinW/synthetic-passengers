# todo.md: road to the hand-in (temporary, delete before submitting)

**Due:** Sunday, 6 December 2026, 23:59. **Submit on Blackboard:** the GitHub repo link + a zip of the repo.

**The repo must contain (professor's email):**
1. Code: the code of the agents
2. README: how the repo is structured and where each part is
3. Error analysis (.md or PDF): the errors found, where they were, how they were analysed
4. Reflection (.md or PDF): **one page** on what you learned: what you did, how, why, how you connect the dots, following the reflection points in the syllabus

Today is 29 Nov, so there are 7 days left. Tick a box when its step is done.

---

## A. Settle what the target is (decisions first, they can change later steps)

- [x] **1. Requirements checklist.** Settled 29 Nov from the brief, the email, the rubric (Appendix B) and the Teams chat:
  - Rubric: Verification 20% ("the method is what is marked, not whether errors happened"), Analysis 50%, Reflection 30% (what went wrong, why, what it implies for relying on the agent next time).
  - Email: one repo = code of the agents + README (structure, where each part is) + error analysis (.md/PDF) + **one-page** reflection (.md/PDF). Submit link + zip on Blackboard by Sun 6 Dec 23:59.
  - Professor (Teams): digital twins fine; stored outputs fine, he may rerun the model himself; "code in GitHub with **generalisable agents**, reflection, and verification checks". Reading of "generalisable agents" from lecture 12 (slides 3, 47, 52): the small agents inside the code (persona twin `08`, behaviour labeller `05`, blind second coder, UI product test) plus the instructions and skills that make the coding agent's work repeatable (`AGENTS.md`, `.claude/skills/`). The README should name these agents explicitly (→ step 11).
  - Still open: the syllabus reflection points (you send them before step 12).
- [x] **2. Ontology: needed or not?** Settled 29 Nov from lecture 12 (Knowledge for agents):
  - **Taxonomy: have it.** `docs/taxonomy.json` (fixed codes, frozen v1.0) + `docs/codebook.md` (definitions, rules) + the script enforcing it (invalid code → retry → `invalid`; verbatim evidence rule). That is exactly slides 13–16.
  - **Ontology: mostly there, not written as one.** The lecture says `data/README.md` + things, relations and rules = an ontology (slides 32–33), and "every rule is a check you can run". `data/README.md` has the columns, units and missing values, but not the things/relations/rules section. Proposed (small, ~30 lines, no model calls, ~30 min agent, ~5 min of your reading; serves analysis + verification): add that section to `data/README.md` (Real passenger/Review, Airline, Trip, Twin L2/L3, Trait, Model call; e.g. "each sampled review has exactly one L2 twin", "a twin's prompt never contains the review text or rating", "an empty cell means missing, never False/0" (M1)) and point each rule to the check that already enforces it. → accepted 29 Nov; do with step 11.
  - **Taxonomy of mistakes** (slide 19): tag each M1–M12 with an error type, so the error analysis can say which kind happened most. Small, serves reflection. → accepted 29 Nov; do with step 8.
- [x] **3. Sub-agents: useful or not?** Decide where they would fit (e.g. the fresh-session re-run, or an audit). If yes, they belong in steps 5–6, so decide before those.
  Agent's proposal, **accepted by you 29 Nov** (with the ontology section and the mistake types from step 2). Lecture 12, slide 52: a sub-agent is "a side job that needs a clean context window", example "a second session that audits the analysis".
  - **Yes, for the fresh-session re-run (step 6):** that is the textbook case. It must not see this chat or `results/`. Run it as a separate Claude Code session you can open and save (better evidence than a hidden sub-agent). Cost: ~30–60 min of agent time, no model calls, ~10 min of your reading.
  - **Yes, for "by the agent alone" in run twice (step 5):** the same mechanism, one unattended session that logs every choice it made.
  - **Optional, critic audit (brief idea 9):** a fresh session reads the write-up and checks every number and claim against `results/`; you decide which criticisms hold. ~30 min agent, ~15 min of yours; serves verification. Only if time is left after step 12.
  - **No, inside the pipeline:** the persona twins don't need an orchestrator (idea 16 is a different project), and an 8B local model handles tools poorly. Adding it would be the scope creep of M4.
  - Already there in effect: the blind Claude second coder (`src/prompts/second_coder.md`) worked with its own context and a list of forbidden files, which is a sub-agent in the lecture's sense. Worth saying so in the README / reflection (you know how it was launched; I found no record of it).
  *Why 2 and 3 here:* both are design questions. If the answer is "yes", it changes steps 5–6 and the README; if it's "no", the write-up should say why in a sentence.
- [x] **4. Check the Ollama prompts.** Done 29 Nov (agent; you still read the examples below). 5,143 logged calls (20 of them duplicates, M12), 4 prompt families: extraction v1–v4 (1,881 calls, temperature 0), persona L2 (3,000) and L3 (82) (temperature 0.8), the UI product test + placebo (180, both logged as `app_product_v1`). Findings:
  - **Error found, logged as M13 and fixed in `writeup.md`:** L3 is not one "elite status" sentence. 54 twins got "You hold elite status…", 28 got "You are a member of a frequent-flyer programme." H5 numbers unchanged.
  - Good, worth saying in the write-up: the extraction prompt carries the codebook §1–2 word for word plus a JSON schema whose only allowed values are the taxonomy codes, and the code checks the quoted evidence (exactly lecture 12, slide 16). The persona answer asks for the reason *before* the rating.
  - For interpretation (step 12, trace from `results/09_compare/pairs.csv` first): the L2 twins never answered 1 (0 of 3,000), and 10 only twice, while 1,069 real reviewers gave 1. 42% of the twins answered 6.
  - Design choices to name as limitations, not fix: the prompt gives no anchor for how harsh real Skytrax ratings are; one draw per twin at temperature 0.8; the frame "you are writing your review on Skytrax".
  - Cosmetic, not worth changing (would break the cache): "You are travelling…" next to "You flew…", "The aircraft was: A380", airline slugs ("delta-air-lines") in the extraction prompt; the placebo shares the purpose label `app_product_v1` with the UI.
  - Example prompts to read yourself: `results/07_make_personas/example_prompts.md`.
- (old text of step 4:) **Check the Ollama prompts.** Read every prompt sent to `llama3.1:8b` (persona L2/L3, behaviour extraction, UI product test, placebo) in `src/` and the logged calls: how were the twins prompted, and is anything leading or inconsistent?
  *Why before the reruns:* if you find something, it goes into the limitations and `mistakes.md` before we rerun. We won't redo the 4-hour model run; a finding gets documented, not fixed.

## B. The two brief requirements still open (evidence for verification)

- [x] **5. Run twice.** Run A done 30 Nov: 70 files identical, 0 model calls (`docs/run_twice.md`, with the list of choices made without asking, for you to check). Run B = the fresh session of step 6 (37 choices, `results/12_fresh_rerun/choices.md`). Once step by step with your approval (workflow), once by the agent alone (agent), plus the list of choices the agent made without asking. Model calls replay from the cache, so this takes minutes, not hours (decide whether that's acceptable).
- [x] **6. Fresh-session re-run.** Done 30 Nov: 27 of 28 estimates, all 9 verdicts the same; it found a bug in the H5 CIs (M14, fixed; write-up corrected). Open: your OK on the rule M14 proposes. (Old text:) A new session with no memory redoes the analysis from `plan.md` alone (skill `fresh-rerun`); the differences are explained.
  *Why 5–6 before the write-up:* their results go into the verification part and the error analysis; they may also produce new mistakes to log.

## C. Errors and how they became rules and skills (the 30% axis)

- [x] **6a. Rule 12 for the placebo CIs.** Done 30 Nov: `src/14_check_placebo.py` rebuilt the 30 pairs from the raw model log; point estimates and shares identical, CIs within 0.03 (own bootstrap and a t interval). (Old text:) The H1–H5 CIs are now reproduced by independent code (the fresh re-run). The three placebo CIs in `writeup.md` §1.7 (`results/11_placebo/summary.csv`) are not yet: a short independent script, no model calls, ~15 min agent. Do with step 12 at the latest.
- [x] **7. Cross-check** done 30 Nov: of your 4 points, 3 are learnings (now write-up §2.4), 1 was an unlogged agent mistake (now M15). (Old text:) your own mistake list against `mistakes.md`.** You send your list; we merge the ones that are missing (skill `log-mistake`) and mark who caught each one.
- [x] **8. Check `mistakes.md` itself:** done 30 Nov: error types A–F with an overview of M1–M16, table complete, M16 logged, rule 13 adopted. (Old text:) content correct, M11/M12 in the table, "how caught" counts right. This file becomes (the core of) the **error analysis** deliverable.
- [x] **9. Skills coherent with the repo.** Done 30 Nov: all 6 checked against the repo and lecture 12's house rules (descriptions now in the third person); `fresh-rerun`, `log-mistake`, `trace-number`, `long-model-run`, `handover` updated with today's lessons (M14, M15, error types, rules 12–13); AGENTS.md deadline line made exact. (Old text:) Every skill in `.claude/skills/` must match the current scripts, file names and outputs (no stale paths or steps). Already seen: `fresh-rerun` names `src/10_fresh_rerun.py` and `src/11_compare_rerun.py`, but 10 and 11 are now the app and the placebo test (fix before step 6). Also check against lecture 12's house rules (name = folder, description says what + when, one level of references).
- [x] **10. Mistake → rule → skill chain.** Done 30 Nov: each SKILL.md names its origin; table "The chain, skill by skill" in `mistakes.md`. Honest result: 2 of 6 skills grew directly from mistakes, 3 from brief requirements, 1 from your need; all 6 were sharpened by later mistakes. (Old text:) Show for each skill which logged mistake it grew from and which `AGENTS.md` rule sits in between (the table at the top of `mistakes.md`, made complete and stated in the README / reflection).
  *Why 9 before 10:* the chain only means something if the skills are correct first.

## D. The deliverables

- [x] **11a. Upload all the data** Done 30 Nov: `data/raw/` and `data/derived/` committed byte for byte (`data/** -text`), except `reviews_clean.csv` (60 MB, rebuilt identically by `01`). Tested: a fresh clone from GitHub (34 MB .git) ran `01`–`04`, `07`, `09`, `13` and reproduced every committed result (Excel files by cell values). (Old text:) (your request, 29 Nov), otherwise the professor can't run the code. Today `data/raw/` and `data/derived/` are git-ignored. Sizes: `data/raw/` ≈ 37 MB (Skytrax xlsx 25 MB, airports 12 MB, your check files), `data/derived/` ≈ 90 MB (`reviews_clean.csv` 60 MB, `model_calls.jsonl` 18 MB). GitHub warns above 50 MB per file and refuses above 100 MB, so `reviews_clean.csv` needs Git LFS or compressing, or is simply rebuilt by `01_clean_reviews.py` from the raw xlsx. At minimum, `data/raw/` + `model_calls.jsonl` (the cache, so no 7-hour model rerun). Change `.gitignore`; check the licences (Skytrax data CC BY 4.0, OurAirports public domain: both allow it). The zip for Blackboard must contain the same.
- [x] **11. Repo ready for the professor.** Done 30 Nov: new README (where each deliverable is, results table, the agents, how to run in three levels), ontology section in `data/README.md` §0, `llm_log.py` opt-in `LLM_ALLOW_OTHER_DIGEST=1` for a re-run with another model version (default still stops). **Still yours:** give the professor access to the private repo. **For step 12:** `reflection.md` is linked from the README but doesn't exist yet. (Old text:) A detailed README (structure, where each deliverable is, how to run: `uv sync`, Ollama + model version, what happens on a different model version), decide which data/outputs to commit so the code can rerun from the cached calls (the 60 MB `reviews_clean.csv` may need to be left out or zipped), and give the professor access to the repo.
- [~] **12. Write the texts.** Agent part done 30 Nov: `writeup.md` draft 2 (analysis + verification; §3 rewritten with run twice, blind re-run, M14, rule 12; references), `reflection.md` drafted (~490 words). **Yours, planned for Tue 1 Dec:** rewrite `reflection.md` in your own voice against the syllabus points (send them if you want me to check), add Galiani et al.'s full reference, read `writeup.md` and change what you'd say differently. (Old text:) Note from step 8: `writeup.md` §2.1–2.3 still say "eleven errors" and use the old who-caught-it counts; take the types and counts from the new section "Error types" in `mistakes.md`. Split `writeup.md` into: the analysis, the **error analysis** (from step 8), the **one-page reflection** (in your own voice, following the syllabus points), the verification; fill the `[USER: …]` places and full references.
  *Why 11 before 12:* the README fixes the file names the texts refer to. 12 is the longest step; start it no later than 3 Dec.

- [ ] **12a. Check the app by hand** (yours, your request 30 Nov). Start it (`uv run streamlit run src/10_app.py`, Ollama running) and go through all four tabs: every chart and number shows, the toolbar buttons and the light/dark switch work, and one product test with 30 twins runs to the end and its .xlsx download opens. Note every bug you see; I fix them, then you check again. ~20–30 min.

## E. Final pass (last two days)

- [ ] **13. Requirements check again.** Go through the checklist from step 1: every item has a file, and the README points to it.
- [ ] **14. Read every file and delete the redundant ones** (mainly you), including this `todo.md`. Then the last commit, push, zip the repo, submit on Blackboard.
