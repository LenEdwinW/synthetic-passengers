# plan.md: Synthetic passengers vs. real passengers

> Status: **v0.4, lean scope** (2026-11-12). All open decisions were settled on 2026-11-18 (§13, §14).
> Under AGENTS.md rule 4, any change to this file needs the user's approval first.
> v0.4 narrows v0.3 to what the brief needs, so every part can be checked properly. What was cut, and why, is in §11 and §13.

---

## 0. Professor feedback (2026-11-11) and how this plan responds

| Feedback | Response |
|---|---|
| "Sounds like a plan." | Core design kept. |
| Use an open-source model if possible; otherwise Claude Haiku is fine. | Local open-source model `llama3.1:8b` via Ollama (§5.4). |
| "Be explicit on the technique." Q1: demographic variables from a joint distribution? | Yes: each persona is a **digital twin** of one real reviewer, so all its traits come **together** from the empirical joint distribution, never drawn one by one (§5.2). |
| Q2: how will you derive behavioural variables? | Three pre-flight behaviours are extracted from the review text with a codebook, checked on 200 reviews by a blind second coder and the user (§5.3), and tested as an experiment (H5). |

---

## 1. Value proposition

> We help **airlines and aviation product teams** decide **whether AI-generated "synthetic passengers" can be trusted to predict how real passengers rate a flight** by **testing synthetic twins of real Skytrax reviewers against what those reviewers actually said, and measuring where the synthetic answers are accurate and where they mislead.**

**Why it matters.** Passenger surveys are slow and expensive, and impossible before a product launches. Vendors sell LLM "personas" as a cheap substitute. Before relying on them, an airline needs to know how biased they are, whether they get the spread of opinions right, whether they at least rank airlines correctly, and for which passenger segments they fail.

**Brief alignment.** Idea 12, "Synthetic customers": *"Personas matching your real respondents answer the same survey; you compare their answers with the real ones."* Readings: set C (Argyle et al. 2023; Bisbee et al. 2024; Wang, Morgenstern & Dickerson 2025; Brand, Israeli & Ngwe).

---

## 2. Research question

**How closely do LLM synthetic passengers reproduce real passengers' overall ratings of their flights, in average level, spread, airline ranking and segment differences? And do pre-flight behaviours taken from the review text make them more accurate?**

---

## 3. Theory and hypotheses

LLMs learn an "average" voice. When they role-play a person, they tend to be **agreeable and positive**, give **typical, low-variance answers**, and reproduce **group stereotypes** better than the variation within groups. They do carry real knowledge about well-known airlines. Conditioning on richer individual backstories can improve the match with real people (Argyle et al. 2023).

| # | Hypothesis | Grounded in |
|---|---|---|
| H1 | Synthetic overall ratings are **higher** than real ones (positivity bias). | Sycophancy/positivity findings; Brand et al. |
| H2 | Synthetic ratings have a **smaller spread** (SD ratio < 1). | Bisbee et al. (2024) |
| H3 | Real **segment gaps** are reproduced **in direction but compressed in size**. | Wang et al. (2025); Argyle et al. (2023) |
| H4 | Synthetic passengers **rank airlines similarly** to real ones. | Argyle et al. (2023) |
| H5 | Adding **pre-flight behaviours** (L3) **reduces the error** compared with context only (L2). | Argyle et al. (2023), backstory conditioning |

### What would prove us wrong (fixed before any persona answer is seen)
All CIs are 95%, from a cluster bootstrap by airline (§6).
- **H1 rejected** if the CI of the mean paired difference (synthetic − real) includes 0 or is negative.
- **H2 rejected** if the CI of the SD ratio includes or exceeds 1.
- **H3 rejected** if a synthetic gap has the opposite sign to the real one, or is as large as it (CI of the gap ratio includes 1).
- **H4 rejected** if Spearman's ρ between real and synthetic airline means is below **0.5**.
- **H5 rejected** if the CI of the MAE difference L2 − L3 on the trait subset (§5.3) includes 0 or is negative.

**Verdict rule.** "Usable for ranking airlines" if ρ ≥ **0.7**. "Usable for predicting levels" only if, in addition, the MAE of airline mean ratings is ≤ **0.5** points. (Confirmed by the user 2026-11-18, before any full-run persona answer.)

---

## 4. Data

| File | What | Status |
|---|---|---|
| `data/raw/Skytrax Airline Review Data.xlsx` | Mendeley "Airline Travel Reviews Data (Skytrax)", CC BY 4.0; 64,740 reviews, 109 airlines, 2015-01 to 2025-08 | Verified 2026-11-12 |
| `data/raw/airports.csv` | OurAirports, public domain; for route distances (haul) | Downloaded 2026-11-12 |
| `data/raw/airline_business_model.csv` | One row per sampled airline: `full_service` / `low_cost` / `hybrid`, with a source URL. The agent drafts it; the user checks every row and puts it here. | Checked by the user 2026-11-12, 0 changes ✅ |

Every column, its meaning, units and missing share are in `data/README.md`. The categories are in `docs/definitions/taxonomy.json`. The data has no reviewer names, country, age or income.

---

## 5. Design

### 5.1 Unit and outcome
Each sampled **real review = one real passenger**. Each gets a **synthetic twin** that answers the same question: **overall rating 1–10** and **recommended yes/no**, plus a one-sentence reason (used only to read examples, never scored). The comparison is **paired**: same passenger situation, one real and one synthetic answer.

### 5.2 Personas: digital twins from the joint distribution (prof Q1)
- Each persona copies **all** observed traits of **one** real reviewer at once. This keeps the real combinations of traveller type, seat class, route and haul, and never creates impossible people (e.g. a family in first class on a 1-hour flight).
- Demographics not in the data (age, gender, income) are **not invented**: they could not be validated.
- **L2 (context) persona:** airline name + traveller type + seat type + route + haul + direct/connecting + month and year flown + aircraft (when known).

### 5.3 Behavioural variables from the review text (prof Q2)
- **Three pre-flight traits**, defined in `docs/definitions/taxonomy.json` and `docs/definitions/codebook.md`:
  - `travel_party`: with children / with an elderly or reduced-mobility person / adults only / not mentioned
  - `loyalty_status`: member with status / member / not mentioned
  - `airline_familiarity`: first time on this airline / repeat customer / not mentioned
- **Never extracted:** anything about how the flight went (delays, food, staff, comfort). That is the outcome, and it would leak the answer.
- **Extraction (method v4, approved 2026-11-18; why: mistakes.md M5):** the local model (§5.4) reads the sampled reviews at temperature 0, with codebook §1–2 as instructions and `not_mentioned` named as the usual answer.
  - *Cue gate:* it is asked only about the traits whose broad cue words (`05_extract_behaviour.py`) occur in the review; a review with no cue word is not sent and gets `not_mentioned`. What the gate misses is measured on the random half of the check set.
  - *Evidence rule:* every code other than `not_mentioned` needs a verbatim quote (≥ 3 words) that is in the review and contains a cue word of that trait; otherwise the code is downgraded to `not_mentioned` and counted.
  - It answers in JSON, and each value is checked against the taxonomy. An invalid answer is retried once; if it is still invalid, it is stored as `invalid` and counted, never fixed by hand.
- **L3 persona** = L2 + the traits found. It is generated **only for the trait subset**: reviews with at least one trait other than `not_mentioned`. For all other reviews, L3 would be identical to L2. The size of the trait subset is reported, and is itself a finding: how much persona detail public reviews contain.
- **Check set (verification).** **200 reviews**: **100 random** + **100 enriched** (reviews containing a trigger word from the taxonomy, because behaviours are rare: ~6% mention children, ~2% a status tier).
  - *Changed 2026-11-18 (§14):* instead of the user labelling all 200 full reviews (~31,000 words, 2–3 h), two coders label them independently: the local model and a **blind Claude second coder** (prompt `docs/agent_briefs/second_coder.md`, codebook §1–2 only, no access to model labels).
  - The user then codes, **blind** (a short passage and the question only, not which coder said what), **every disagreement** plus a check sample of **agreements** (5 per trait on a found trait, 5 per trait on `not_mentioned` in reviews with a trigger word). Sheet: `data/derived/check_sheet.xlsx` from `06_check_behaviour.py --build`.
  - Truth = the user's code where checked, otherwise the code both coders agreed on. The overturn rate of the checked agreements is reported, because errors both models share are only caught there.
  - Accuracy and Cohen's κ of the model vs. truth are reported per trait, separately for each half. A trait with κ < 0.6 on the enriched half is dropped from L3 (confirmed 2026-11-18, before the check was scored).
- **Leakage check.** Mentions can carry mood ("Gold member for 20 years, never again"). Regress the real rating on L2 attributes, then add the traits. If the traits add more than 0.10 R², the L3 result is reported with that caveat.

### 5.4 Model
- **`llama3.1:8b`** via Ollama 0.40.16 (digest `46e0c10c039e`, Q4_K_M, Llama 3.1 Community Licence), on the user's M2 MacBook (16 GB). Nothing leaves the laptop.
- Persona answers: temperature **0.8** (confirmed 2026-11-18 after the pilot), a **fixed seed per call** derived from the review ID, and JSON output. Same seed + same prompt = same answer (checked 2026-11-12).
- **Prompt:** a fixed template in `src/07_make_personas.py`. It contains persona and flight attributes only, **never a real rating or review text**. A script asserts this for every prompt.
- **Logging and cache:** every call goes to `data/derived/model_calls.jsonl` (time, model + digest, parameters, seed, prompt, raw answer, parsed answer, review ID). A call already in the log is never sent again.

### 5.5 Sample and call budget
- **30 airlines** with the most reviews (at least 300 each), **100 reviews per airline = 3,000**, stratified by seat type × traveller type within each airline. Only reviews with a known seat type, traveller type and overall rating. Seed `20595`.
- **Pilot first:** 50 reviews, to check parsing, speed and the answer spread. The full run starts only after the user approves.

| Run | Calls | Time (measured speed, 2026-11-18) |
|---|---|---|
| L2 personas, all 3,000 | 3,000 (50 cached from the pilot) | ~3–4 h (pilot: 11 s/call while extraction ran in parallel; alone faster, not yet measured) |
| Behaviour extraction, all 3,000 | ~2,250 (the cue gate skips ~20%; 330 cached) | ~3–3.5 h (5.6 s/call) |
| L3 personas, trait subset only | ~400–600 (estimate) | ~0.5 h |

One overnight run (`src/run_model_pipeline.sh`, called `run_overnight.sh` until 1 Dec), L2 first so that H1–H4 are safe even if the night is too short. Every call is cached, so an interrupted run resumes where it stopped.

---

## 6. Analysis

| Step | Metric | Hypothesis |
|---|---|---|
| 6.1 Bias | Mean paired difference (synthetic − real) in overall rating; share recommending, real vs. synthetic | H1 |
| 6.2 Spread | SD ratio (synthetic SD / real SD), overall and within airline × seat; distribution plot | H2 |
| 6.3 Segment gaps | Real vs. synthetic gap for business vs. economy class, business vs. leisure traveller, full-service vs. low-cost; gap ratio | H3 |
| 6.4 Ranking | Spearman ρ between real and synthetic airline means (30 airlines) | H4 |
| 6.5 Behaviours | MAE, bias and SD ratio, L2 vs. L3 on the trait subset | H5 |

- **Inference:** cluster bootstrap by airline, 2,000 resamples, seed `20595`.
- **No causal claims.** This measures how valid synthetic answers are. H5 compares two prompts on the same reviews; it says nothing causal about passengers (AGENTS.md rule 6).

---

## 7. Verification (20% of the grade)

1. **Cleaning check.** 30 random rows of `reviews_clean.csv` compared by hand with the raw file.
2. **Haul check.** 30 random matched routes: the script's distance vs. a manual lookup (`results/02_add_haul/haul_check_sample.csv`).
3. **Behaviour labels.** Model labels on the 200 check reviews vs. truth from the second coder + the user's blind check of all disagreements and sampled agreements (accuracy, κ, per half; agreement overturn rate); plus the invalid-answer count. Designed as in skill `design-hand-check`.
4. **Leak check.** An automated assertion that no prompt contains a rating or review text; 10 prompts read by hand; plus the leakage regression (§5.3).
5. **Headline recomputed without the agent.** Mean paired difference and ρ recomputed in a spreadsheet from `results/09_compare/pairs.csv` (skill `trace-number`; record in `docs/verification/numbers_traced.md`).
6. **Fresh-session re-run.** A new agent session re-runs the analysis from `plan.md` alone; the differences are explained (skill `fresh-rerun`).
7. **Run twice (brief).** Once step by step, approving each step, and once by the agent alone; the choices the agent made without asking are listed.

Everything found goes into `mistakes.md` (skill `log-mistake`).

---

## 8. Pipeline

Each script writes its tables into `results/<script name>/`, so every number traces back to one script.

| Script | Does | Main output |
|---|---|---|
| `01_clean_reviews.py` | Load the raw xlsx, deduplicate, recode, strip artefacts, parse route and dates | `data/derived/reviews_clean.csv` |
| `02_add_haul.py` | Route distance and haul class via OurAirports | `data/derived/route_haul.csv` |
| `03_describe.py` | First data report: counts, distributions, missing values | `results/03_describe/data_report.md` |
| `04_sample.py` | Choose the 30 airlines, draw the 3,000 reviews, draw the 200 check reviews | `data/derived/sample.csv`, `handlabel_200_key.csv`, `airline_list.csv` |
| (by hand) | The airline business-model table: drafted by the agent from its own knowledge with a source per row, checked row by row by the user (not made by a script; mistakes.md M16) | `data/derived/airline_business_model_draft.csv` → `data/raw/airline_business_model.csv` |
| `05_extract_behaviour.py` | Extract the 3 traits (local model, logged, checked against the taxonomy) | `data/derived/behaviour.csv` |
| `06_check_behaviour.py` | `--build`: blind check sheet from model vs. second-coder labels; then: model vs. checked truth; leakage regression | `data/derived/check_sheet.xlsx`, `results/06_check_behaviour/` |
| `07_make_personas.py` | Build L2 and L3 prompts; leak check | `data/derived/prompts.jsonl` |
| `08_run_personas.py` | Cached, logged model calls | `data/derived/model_calls.jsonl`, `synthetic.csv` |
| `09_compare.py` | Analysis 6.1–6.5 with bootstrap CIs; figures | `results/09_compare/` |

---

## 9. Optional, only if time is left after the first draft

- **Calibration:** a linear correction (real ≈ a + b × synthetic) fitted on 15 airlines and tested on the other 15.
- **Streamlit UI** that shows the results and lets a user try a new product with personas drawn from similar real reviewers.
- **Memorisation check:** error for flights before vs. after Llama's training cut-off (~Dec 2023). It needs no extra calls, only a split of the existing results.

---

## 10. Analysis choices (AGENTS.md rule 4)

1. Unit = one review; paired digital-twin design.
2. Outcome = overall rating 1–10; recommended yes/no is secondary.
3. Personas copy whole real profiles; no invented demographics.
4. Three pre-flight behaviours extracted from text, checked on 200 stratified reviews (Claude second coder + the user's blind check of disagreements and sampled agreements); κ threshold on the enriched half.
5. Two persona levels: L2 (context) for all; L3 (+ behaviours) for the trait subset only.
6. Airline always named.
7. Model `llama3.1:8b`, temperature 0.8, seed per review; extraction at temperature 0.
8. Sample = 30 airlines × 100 reviews, stratified by seat × traveller type; seed 20595.
9. Inference = cluster bootstrap by airline, 2,000 resamples.
10. Review text is never shown to a persona; it is read only for the behaviour extraction.
11. Haul from great-circle distance via OurAirports; unmatched routes stay `unknown`.
12. All categories live in `docs/definitions/taxonomy.json`, frozen before any model label is seen; an invalid answer is retried once, then stored as `invalid`.
13. Verdict thresholds fixed before any full-run persona answer is seen (2026-11-18).

---

## 11. Known limitations

- Skytrax reviewers self-select: people with strong experiences post more. "Real" means real Skytrax reviewers, not all passengers.
- No age, gender, income or country, so personas are thin on demographics by design.
- Behaviours come only from what reviewers chose to mention, and may carry mood (the leakage check helps but doesn't rule it out). The trait subset is small, so H5 has limited power.
- A real person rates after flying; the model imagines the flight.
- The model may have read some of these reviews in training (the optional memorisation check in §9 would test this).
- An 8B local model is weaker than large hosted models; the results may not hold for the strongest models.
- Only 4 of the 30 airlines are low-cost (6 incl. hybrid), so the full-service vs. low-cost gap (H3) rests on few airlines.
- Haul is unknown for ~8% of reviews (ambiguous or unmatched place names).
- Reviews per airline come in whole pages of 10, so they are not a random sample of each airline's reviews.

**Cut from v0.3 to keep the project checkable (2026-11-12):** the minimal persona L1, the anonymised-airline condition and its memorisation hypothesis, the second model (Claude Haiku; the brief allows a fresh-session re-run instead), the sub-ratings, three of the six behaviours (`flying_frequency`, `fare_or_price_focus`, `itinerary`), alliance and region in the airline table, and the separate 1,000-review behaviour subsample.

---

## 12. Timeline

| When | Target |
|---|---|
| 5–18 Nov | Done: data, cleaning, haul, sample, frozen taxonomy and codebook, airline table, pilot, behaviour check of the 200 |
| Night of 18–19 Nov | Overnight run: L2 personas, behaviour extraction, L3 personas, analysis (§5.5) |
| 19–22 Nov | Read the results; run twice (brief); headline recomputed by hand; fresh-session re-run; hand checks 3–5 |
| 23–30 Nov | `mistakes.md` complete; write-up; repo ready for the professor |
| Beginning of Dec | Final hand-in |

## 13. Open decisions

None. Settled on 2026-11-18: verdict thresholds (§3), κ threshold (§5.3), temperature (§5.4), extraction method v4 (§5.3).

## 14. Decision log

| Date | Decision | By |
|---|---|---|
| 2026-11-10 | Idea 12 (synthetic customers) with Skytrax airline data | User |
| 2026-11-10 | Dataset: Mendeley Skytrax (~64k reviews) | User |
| 2026-11-10 | Sample: 30 airlines, ~3,000 reviews | User |
| 2026-11-10 | Airline attributes: agent drafts, user verifies and places in `data/raw/` | User |
| 2026-11-11 | Professor approves; asks for an explicit persona technique; prefers an open-source model, Haiku allowed | Professor |
| 2026-11-12 | Local open-source model; joint-distribution personas; behaviour extraction; persona-richness experiment | User |
| 2026-11-12 | Dataset verified (CC BY 4.0, all key columns present); cleaning rules in `data/README.md` | User |
| 2026-11-12 | Add `taxonomy.json` as the single source of categories (professor's in-class suggestion) | User |
| 2026-11-12 | Local model `llama3.1:8b` | User |
| 2026-11-12 | Haul via OurAirports; stratified hand labels (100 random + 100 enriched); richness test on the trait subset | User |
| 2026-11-12 | **v0.4 lean scope:** H1–H5 as above; L2 + L3 only; airline always named; no second model (fresh-session re-run instead); 3 behaviours, extracted for all 3,000; L3 only for the trait subset; airline table = business model only; calibration and UI optional. Reason: keep the project at the brief's size so every part can be checked | User |
| 2026-11-12 | `docs/definitions/taxonomy.json` v1.0 and `docs/definitions/codebook.md` v1.0 frozen (before any model label and before sampling) | User |
| 2026-11-12 | Airline business models checked: all 30 agent drafts accepted unchanged | User |
| 2026-11-18 | Behaviour check changed: no full hand-labelling of 200 reviews (too long). Blind Claude second coder + the user codes all disagreements and 30 sampled agreements from short passages (§5.3, §7.3). Codebook §1–2 unchanged; §3 marked as superseded (mistakes.md M7) | User |
| 2026-11-18 | Extraction method v4 (cue gate + verbatim evidence rule) approved as the method of §5.3 | User |
| 2026-11-20 | Build the optional Streamlit UI (§9) now, before the fresh-session re-run and run-twice: `src/10_app.py`, results view + new-product test (N twins re-asked with one added product sentence; the L2 answers without it come from the cache; calls logged as `app_product_v1`). Not part of the analysis; adds nothing to `results/` | User |
| 2026-11-20 | Exploratory placebo test of the UI's product test (`src/11_placebo.py`): the same 30 twins re-asked with a neutral and a negative product (60 calls), then a positive control, free Wi-Fi (20 new calls, 10 cached from the UI test). Not one of H1–H5 | User |
| 2026-11-18 | Temperature 0.8; κ ≥ 0.6 to keep a trait (fixed before the check was scored); verdict thresholds ρ 0.7 / MAE 0.5 / H4 ρ 0.5 confirmed before any full-run persona answer | User |
| 2026-11-30 | §8 corrected: the airline business-model table was drafted by hand, not by `04_sample.py` (mistakes.md M16); no design change | User |
| 2026-12-01 | Repo clean-up, no design change: `docs/` sorted into `definitions/` (taxonomy.json and codebook.md, moved unchanged, byte for byte; their text keeps the old paths, as frozen), `verification/` and `agent_briefs/`; `writeup.md` → `analysis.md`; `run_overnight.sh` → `run_model_pipeline.sh`; `reviews_clean.csv` committed; the pilot test folder of `09` removed | User |
