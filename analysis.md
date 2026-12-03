# Synthetic passengers vs. real passengers: analysis and verification

*Every number names its source file and the script that made it; all of them are listed in `docs/verification/numbers_traced.md`. The error analysis is [`mistakes.md`](mistakes.md), the one-page reflection [`reflection.md`](reflection.md).*

---

## 1. Analysis

### 1.1 Question

Vendors sell LLM "personas" as a cheap substitute for passenger surveys. Before an airline relies on them, it needs to know whether they answer like real passengers. I asked: **how closely do synthetic passengers, built as digital twins of real Skytrax reviewers, reproduce those reviewers' overall ratings of their flights, in level, spread, segment differences and airline ranking? And does adding pre-flight behaviours taken from the review text make them more accurate?** (`plan.md` §1–2).

### 1.2 Theory and hypotheses

LLMs learn an "average" voice. When they role-play a person, they tend to be agreeable, give typical answers with little variation (Bisbee et al. 2024), and flatten the differences between and within groups (Wang, Morgenstern & Dickerson 2025). Richer individual backstories can improve the match with real people (Argyle et al. 2023). In marketing, synthetic customers' answers can be off in level and sometimes even in direction (Brand, Israeli & Ngwe 2023). The five hypotheses, and the result that would reject each one, were fixed in `plan.md` §3 before any persona answer was seen:

| | Hypothesis | Rejected if (95% CI, cluster bootstrap by airline) |
|---|---|---|
| H1 | Synthetic ratings are higher than real ones | the CI of the mean difference (synthetic − real) includes 0 or is negative |
| H2 | Synthetic ratings have a smaller spread | the CI of the SD ratio includes or exceeds 1 |
| H3 | Real segment gaps are reproduced in direction but compressed | a synthetic gap has the opposite sign, or the CI of the gap ratio includes 1 |
| H4 | Synthetic passengers rank airlines similarly | Spearman's ρ of the 30 airline means < 0.5 |
| H5 | Adding pre-flight behaviours (L3) reduces the error vs. context only (L2) | the CI of MAE(L2) − MAE(L3) includes 0 or is negative |

Verdict rule, also fixed in advance: "usable for ranking airlines" if ρ ≥ 0.7; "usable for predicting levels" only if, in addition, the mean absolute error of the airline means is ≤ 0.5 points.

### 1.3 Data

- **Reviews:** Mendeley "Airline Travel Reviews Data (Skytrax)", CC BY 4.0: 64,740 reviews, 2015–2025. After removing 64 duplicate rows, 20 repeated texts and 116 reviews without an overall rating, 64,540 reviews of 109 airlines remain (`results/01_clean_reviews/cleaning_log.csv`, `src/01_clean_reviews.py`); 61,927 of them have a known seat type, traveller type and review text (`results/03_describe/data_report.md`, `src/03_describe.py`).
- **Sample:** the 30 airlines with the most reviews, 100 reviews each, stratified by seat type × traveller type: **3,000 real passengers** (`src/04_sample.py`, seed 20595).
- **Added data:** route distance and haul class from OurAirports (`src/02_add_haul.py`); each airline's business model (full-service / low-cost / hybrid), drafted by the agent and checked row by row by me.

### 1.4 Method

- **Digital twins.** Each sampled review gets one synthetic twin that copies all of that reviewer's observed trip facts at once: airline, traveller type, seat class, route, haul, direct or connecting, month flown, aircraft. This keeps real combinations of traits and invents nothing (no age, gender or income, which the data doesn't have). This is the **L2** persona.
- **Behaviours (L3).** Three pre-flight traits (travel party, loyalty status, airline familiarity) were extracted from the review text by the local model, with a codebook, a cue-word gate and a verbatim-quote rule (`src/05_extract_behaviour.py`). They were checked on 200 reviews against a blind Claude second coder and my own blind coding of every disagreement and a sample of agreements (§3.1). Only `loyalty_status` passed the threshold set in advance (κ ≥ 0.6 on the enriched half: 0.73; travel party 0.45, airline familiarity 0.41; `results/06_check_behaviour/kept_traits.csv`). L3 = L2 + one sentence about the reviewer's frequent-flyer membership, for the **82 reviews** that mention one: "You hold elite status in a frequent-flyer programme." (54 reviews) or "You are a member of a frequent-flyer programme." (28 reviews; `results/05_extract_behaviour/summary.csv`).
- **Model and question.** `llama3.1:8b` via Ollama, local (digest `46e0c10c039e`), temperature 0.8, a fixed seed per review. Each twin is told who it is and which flight it took, and gives an overall rating 1–10, whether it would recommend the airline, and a one-sentence reason, in JSON. No prompt contains the review text, its title or any rating (checked by script for all 3,082 prompts). Every call is logged and cached in `data/derived/model_calls.jsonl`.
- **Run.** One overnight run, 2026-11-19 22:31 to 2026-11-20 02:23: 3,000 L2 and 82 L3 answers, 0 invalid (`docs/verification/model_run_check.md`).
- **Analysis.** Paired comparison per review; 95% CIs from a cluster bootstrap by airline (2,000 resamples) (`src/09_compare.py`).

### 1.5 Results

Over the 3,000 pairs, real passengers average **4.53** with SD **3.53**; their synthetic twins average **6.29** with SD **1.49**. 41% of the real passengers recommend their airline, 31% of the twins (`results/09_compare/metrics.csv`).

| | Estimate [95% CI] | Verdict |
|---|---|---|
| **H1** higher | mean difference **+1.76** [+1.28, +2.18] | supported |
| **H2** smaller spread | SD ratio **0.42** [0.39, 0.45] | supported |
| **H3** business vs. economy class | real gap +1.90, synthetic +0.77; ratio **0.41** [0.24, 0.60] | supported (compressed) |
| **H3** business vs. leisure traveller | real gap −0.10 [−0.48, +0.22], synthetic −0.22 | rejected by the rule; in fact not testable, the real gap is about zero |
| **H3** full-service vs. low-cost | real gap +1.41, synthetic +0.89; ratio 0.63 [−0.10, 1.60] | rejected: compression not shown (CI too wide) |
| **H4** airline ranking | ρ **0.49** [0.13, 0.75], 30 airlines | rejected (threshold 0.5) |
| **H5** behaviours help | MAE(L2) − MAE(L3) **−0.20** [−0.44, +0.06], n = 82 | rejected: no reduction (the CI includes 0) |
| Usable for ranking? | ρ 0.49 < 0.7 | **no** |
| Usable for levels? | MAE of airline means **1.99** > 0.5 | **no** |

Source: `results/09_compare/hypotheses.csv` and `metrics.csv`, `src/09_compare.py`. Both headline numbers (H1, H4) were recomputed by me in Excel to every digit (§3.1).

**Exploratory** (added after reading the results; descriptive, no CIs; `results/09_compare/exploratory_by_real_band.csv` and `exploratory_airline_means.csv`, `src/09_compare.py`):

| Real rating | 1 | 2–3 | 4–7 | 8–9 | 10 |
|---|---|---|---|---|---|
| n | 1,069 | 509 | 484 | 567 | 371 |
| Mean synthetic rating | 5.99 | 6.23 | 6.54 | 6.42 | 6.67 |

At the airline level, the two airlines real reviewers rate highest, China Southern (real mean 7.88) and Garuda Indonesia (7.86), are ranked 22nd and 12th of 30 by their twins (synthetic means 5.69 and 6.60).

### 1.6 Interpretation

1. **The twins don't know how the flight went, so they answer the middle.** Whatever the real passenger gave, from 1 to 10, the twin's mean stays between 5.99 and 6.67. H1's "positivity" is a by-product: the real ratings are U-shaped, with more than a third of the sample giving a 1, so a pull to 6 raises the mean. For the passengers who loved their flight (real 8–10), the twins are *lower*. And the twins recommend less often than the real passengers (31% vs. 41%). So I would describe H1 as "supported, but the mechanism is regression to the middle, not general positivity". This is what the theory predicts for an "average voice" (Bisbee et al. 2024).
2. **Group-level knowledge is there, but compressed.** The twins know that business class is better than economy, but put the gap at less than half its real size (H3, ratio 0.41). The full-service vs. low-cost gap points the same way, but with only 30 airlines the CI is too wide to tell. The traveller-type gap can't be tested, because real business and leisure travellers rate about the same.
3. **The ranking looks like reputation.** ρ = 0.49 misses the pre-set 0.5 by 0.01, and its CI [0.13, 0.75] is wide, so I don't read much into the miss itself; the verdict stands because the rule was fixed in advance. What matters for an airline is the verdict rule: far below the 0.7 needed to rank airlines, and the airline means are off by about 2 points. The twins rate the airlines with a strong brand highest (Singapore, Qatar, Cathay) and miss the airlines that real reviewers in this sample like but that have a weaker global brand (China Southern, Garuda). This is an interpretation that fits the pattern, not a tested result.
4. **More persona detail did not help.** For the 82 frequent-flyer members (54 of them with an elite tier), the twins were already 2.16 points too high without the membership sentence and 2.57 points too high with it (`h5_bias_L2`, `h5_bias_L3` in `results/09_compare/metrics.csv`). The error did not shrink (H5): its CI [−0.44, +0.06] includes 0, so the sentence did not help, and whether it made the error larger is not shown. (A first version of this text said "the error grew", from a CI that was too narrow because of a bug the fresh-session re-run found; `mistakes.md` M14.) Because the two prompts differ in that one sentence only, the twins' mean rating on the same 82 reviews was 0.41 points higher with it; in this model, **telling the twin it is a frequent-flyer member or holds elite status raised its rating on average** (a point estimate, no CI computed). That is a controlled comparison inside the model, not a claim about passengers, and it says nothing about other traits or models. A likely reading: the model treats membership as "valued customer, good experience", while members who write reviews are often complaining.

**Answer to the question.** In this setting, synthetic twins are not a substitute for real passenger ratings: they are too high on average, far too narrow, compress real segment gaps, rank airlines only moderately, and don't get better when given more individual detail. They carry some group-level knowledge (seat class, brand reputation), but almost no information about the individual passenger's experience.

**What this means for an airline.** Don't use twins to predict satisfaction levels, rank an airline against competitors, or size differences between customer groups. At most, use them to brainstorm what passengers might mention, or for a first check of the *direction* of a clear benefit or cost, read from the recommendation share, with 30+ twins and a placebo product beside it (§1.7). Otherwise, ask a small sample of real passengers. One more possible reason for the brand pattern in point 3: models see airlines through English-language, Western text (the "WEIRD" bias, Atari et al. 2023), so globally famous brands come out on top; this is not tested here.

### 1.7 A product test built on the twins, and a placebo check (exploratory)

The project's value proposition is a tool an airline team could use before a launch, so I also built one (`src/10_app.py`, a Streamlit app; optional in `plan.md` §9). It shows the results above and lets a user describe a new product. It then draws real reviewers, asks each twin the same question again with one added sentence ("On this flight, the airline offered something new: …"), and reports the paired change. The answers without the product are the cached ones from the main run, so the two answers differ only by that sentence, as in H5. Every result in the app sits under a warning built from the numbers in §1.5.

A tool like this is only worth something if the twins react to *what* the product is, not just to being told about something new. So I tested the same 30 twins with a positive, a neutral and a negative product (`results/11_placebo/summary.csv`, `src/11_placebo.py`; exploratory, added after the main results):

| Product | Rating change [95% CI] | Rated higher / same / lower | Recommend without → with |
|---|---|---|---|
| Free high-speed Wi-Fi for the whole flight | **+1.70** [+1.27, +2.10] | 77% / 23% / 0% | 33% → 100% |
| A new logo printed on the headrest covers | +0.07 [−0.47, +0.60] | 40% / 27% / 33% | 33% → 27% |
| A fee of 20 euros for every carry-on bag | −0.20 [−0.67, +0.27] | 33% / 30% / 37% | 33% → 0% |

1. **The twins tell the products apart:** a neutral feature changes nothing, a useful one raises the rating.
2. **The rating is lopsided.** A benefit raises it by 1.7 points and no twin rates lower, but a cost barely lowers it, although every twin's reason names the fee. This is the same pull to the upper middle as in H1: the model moves up easily and resists moving down. The recommendation follows both directions fully, so in the tool it is the better signal of direction.
3. **Single answers are noisy.** Adding any sentence changes most twins' ratings, by up to 4 points (only 23–30% keep theirs), because the model samples at temperature 0.8. A test with few twins can show an "effect" that is pure noise, so the app now asks at least 30.
4. **Whatever the twin is told becomes the story.** Each twin also gives a one-sentence reason. With the product added, the reason named it for free Wi-Fi in 30 of 30 twins, for the carry-on fee in 30 of 30, and even for the new logo in 10 of 30; without the product, in 0 of 90 (`results/14_check_placebo/mentions.csv`, `src/14_check_placebo.py`; counted by keyword, every reason and its flag in `mentions_check.xlsx`; one more logo reason refers to it only as "new amenities"). A real passenger whose flight was delayed would hardly name a new logo as the reason for their rating. The twin, knowing nothing else about the flight, makes the one new fact its main event. Exploratory and descriptive, noticed during the hand check of the app; it is one more reason the product test measures the model, not demand.
5. **What it cannot show** is how real passengers would react: there are no real ratings for these products. The table describes the model, not demand, and §1.5 says its levels and rankings are not usable.

### 1.8 Limitations

- **One model, one prompt.** A local 8B model at temperature 0.8. Larger models or other prompts may do better; this tests the cheap setup a team would try first, not LLMs in general.
- **The twins can't know the flight.** By design they only know the trip facts, not what happened. Part of the individual-level failure is built in; the group-level results (H3, H4) are the fairer test.
- **No demographics, by choice.** Drawing age, gender and income from an outside population table was considered in the plan (12 Nov) and dropped. The reviewers' own demographics are unknown, so a random draw would give each twin an invented identity, adding noise and stereotypes rather than information. Skytrax reviewers are not the general population, and the added traits could not be checked. The cost: the twins are thinner than demographic personas, which may understate what richer personas could do for individual ratings. The group-level tests (H3, H4) don't depend on it, and Bisbee et al. (2024) found the same too-small spread with demographic personas.
- **Self-selected reviewers.** Skytrax reviewers are not all passengers: the U-shaped real ratings reflect who writes reviews. The comparison is twin vs. that reviewer, not vs. the average passenger.
- **Small H5 subset.** 82 reviews, chosen by whether the reviewer mentions a frequent-flyer membership. Only one of three traits passed the check, so H5 tests one trait, in two wordings (elite status, 54; plain membership, 28) that are pooled.
- **Wide airline-level CIs.** With 30 airlines, H4 and the business-model gap are imprecise.
- **Prompt text.** 85 of 3,000 prompts carry messy route text from how reviewers typed it ("Paris Cdg"); the meaning stays clear (`docs/verification/model_run_check.md` §5).
- **How the twins were asked** (`results/07_make_personas/example_prompts.md`). The prompt gives no hint of how harsh real Skytrax ratings are, each twin answers once at temperature 0.8, and it is framed as "writing your review on the Skytrax website". Each is a reasonable default; none was varied.
- **Possible memorisation.** The model may have seen some of these reviews in training; the planned before/after-cut-off check (`plan.md` §9) is optional and not done.

---

## 2. Reflection

Moved to its own files, as the hand-in asks: the **error analysis** is [`mistakes.md`](mistakes.md) (19 agent mistakes, their types, who caught each, and how each became a rule or skill) and the **one-page reflection** is [`reflection.md`](reflection.md).

---

## 3. Verification

The method, in one line: every output of the agent was tested against something outside it, by me by hand, by a check the agent had to run, or by an agent that had not seen the first run.

### 3.1 What I checked by hand (`docs/verification/hand_checks.md`)

| Check | Against | Result |
|---|---|---|
| Behaviour labels: 109 items coded blind (all 82 disagreements between the model and the Claude second coder + 27 sampled agreements) | my reading of the passage or the full review | gives the truth for κ; I sided with Claude in 69 of 82 disagreements, with the model in 6; 4 of 27 checked agreements overturned (`results/06_check_behaviour/report.md`) |
| Airline business models, 30 rows | each airline's source URL | 0 of 30 changed |
| Three claims of the data report | the data in Excel | match (38.0%, 5.96, 5,747), after a first attempt that failed because Excel misread the CSV (M10) |
| Cleaning, 10 of 30 sample rows | the raw Skytrax file | 10 of 10 match |
| Haul, 10 of 30 routes | an online distance calculator | 10 of 10 within ~5%, haul class right |
| Headline numbers H1 and H4 | my own Excel computation from the pairs | identical to every digit (1.756666667; 0.489541611) |
| The analysis run step by step | each script's output, approved one step at a time | see 3.3 |

### 3.2 What the agent had to check, and where I can see it

- **Leaks:** every prompt checked by script for the review title, pieces of its text and rating words: 0 of 3,082 flagged (`results/07_make_personas/leak_check.csv`); 10 prompts and answers read (`docs/verification/model_run_check.md`).
- **Leakage of the behaviours into the rating:** the traits add ΔR² = 0.001 beyond the L2 attributes (`results/06_check_behaviour/leakage.csv`), far below the 0.10 flag.
- **Matching rules:** for every rule that maps text to categories, the most frequent matches were printed and a sample checked against an outside truth (`AGENTS.md` rule 7); this caught M3 and M5.
- **The prompts themselves:** every prompt family read and every L3 prompt compared with its L2 prompt; this found that the method section described the L3 sentence wrongly (M13).
- **Every headline number traced** to its results file and recomputed independently (`docs/verification/numbers_traced.md`, skill `trace-number`).

### 3.3 The analysis run twice, and re-run blind (`docs/verification/run_twice.md`)

- **Step by step, with my approval of each script** (2026-11-30): all nine scripts from `01` to `09` re-run; **70 of 70 output files identical** to the first run, 0 model calls sent (every answer came from the log). A fresh clone of the repository from GitHub reproduced the results too.
- **By an agent on its own, blind:** a new Claude Code session that had not seen this work got only `plan.md`, the data description and the stored model answers, wrote its own analysis (`src/12_fresh_rerun.py`) without asking anything, and listed 37 choices it made on its own (`results/12_fresh_rerun/choices.md`). Compared by script (`src/13_compare_rerun.py`, `results/13_compare_rerun/comparison.md`): **27 of 28 estimates and all 9 verdicts the same**.
- **What the re-run found:** every H5 confidence interval differed. The cause was a bug in my first run's bootstrap: an airline drawn twice was counted once in the H5 pairing (M14). Fixed; the H5 interval is now [−0.44, +0.06] instead of [−0.41, −0.02], the verdict stays "rejected", but the first draft's claim that the extra detail made the error *grow* had to go. The one remaining difference is a method choice in a secondary metric.
- **The choices the agent made without asking:** 15 in the first run (`docs/verification/run_twice.md`), 37 in the blind re-run (`results/12_fresh_rerun/choices.md`).
- **Every confidence interval reproduced by independent code** (`AGENTS.md` rule 12, after M14): H1–H5 by the blind re-run; the three placebo intervals of §1.7 by `src/14_check_placebo.py` from the raw model log (point estimates identical, intervals within 0.03).

### 3.4 What the checks could not cover

- Agreements between the two coders that I didn't check are assumed right; 4 of the 27 I checked were overturned, so errors both coders share exist in the rest.
- The model answers were replayed from the log, not generated again: the reruns test the pipeline and the analysis, not whether the model would answer the same way a second time (only spot-checked on 2026-11-12: same prompt and seed, same answer).
- My hand checks are samples (10 of 30 rows, 10 of 30 routes); they would miss a rare error.
- The interpretations in §1.6 (regression to the middle, brand reputation) fit the patterns but were not tested as hypotheses.

---

## References

- Argyle, L. P., Busby, E. C., Fulda, N., Gubler, J. R., Rytting, C., & Wingate, D. (2023). Out of one, many: Using language models to simulate human samples. *Political Analysis*, 31(3), 337–351.
- Atari, M., Xue, M. J., Park, P. S., Blasi, D. E., & Henrich, J. (2023). Which humans? PsyArXiv. https://doi.org/10.31234/osf.io/5b26t
- Bisbee, J., Clinton, J. D., Dorff, C., Kenkel, B., & Larson, J. M. (2024). Synthetic replacements for human survey data? The perils of large language models. *Political Analysis*, 32(4), 401–416.
- Brand, J., Israeli, A., & Ngwe, D. (2023). Using GPT for market research. Harvard Business School Working Paper 23-062.
- Wang, A., Morgenstern, J., & Dickerson, J. P. (2025). Large language models that replace human participants can harmfully misportray and flatten identity groups. *Nature Machine Intelligence*, 7, 400–411.
- Data: Skytrax airline reviews, "Airline Travel Reviews Data (Skytrax)", Mendeley Data, CC BY 4.0. OurAirports, public domain.
