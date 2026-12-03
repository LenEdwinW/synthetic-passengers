# codebook.md: how to label pre-flight behaviours in a review

**Version 1.0, FROZEN on 2026-11-12** together with `docs/definitions/taxonomy.json`, before any model label was seen (plan.md §5.3). Sections 1 and 2 (the rules) have not changed since. Sections 3 and 4 were rewritten on 2026-11-18, when the checking procedure changed (plan.md §12). Every change is logged in plan.md §12 with the reason.

This codebook covers the **3 extracted behaviours** in `docs/definitions/taxonomy.json`. Sections 1 and 2 are used three ways, word for word:
1. the **instructions in the extraction prompt** of the local model (`05_extract_behaviour.py` copies them at run time),
2. the instructions of the blind **Claude second coder** (`docs/agent_briefs/second_coder.md`), and
3. the rules **you** follow when you settle the check items (`docs/verification/hand_checks.md` Task 1).

The codes are copied from `docs/definitions/taxonomy.json`. If the two ever disagree, the taxonomy wins and this file is corrected.

---

## 1. General rules (apply to every variable)

| # | Rule |
|---|---|
| G1 | **Explicit only.** Code a value only if the reviewer *says* it. Never infer from tone, writing style, seat class, or the airline. If you have to guess, it's `not_mentioned`. |
| G2 | **Before the flight only.** Code what was true *before* this trip: membership, earlier trips, who they travel with. **Never code anything about how the flight went** (delays, staff, food, comfort, bags, compensation). That's the outcome we compare against. |
| G3 | **The reviewer, not others.** "Gold members boarded first" is about other people → not coded. "I'm a Gold member" → coded. A travel companion counts only for `travel_party`. |
| G4 | **This trip.** For `travel_party`, code the trip being reviewed, not other trips they mention. |
| G5 | **One code per variable.** If several fit, use the rule given for that variable (e.g. the precedence for `travel_party`). |
| G6 | **When torn between two codes, choose `not_mentioned`.** A missed trait costs little. A wrong trait puts false information into the persona. |
| G7 | **Header counts.** Read the review title (`review_header`) together with the text. |

---

## 2. Variables

### 2.1 `travel_party`: who they travelled with (this trip)

| Code | Use when the reviewer says they travelled… |
|---|---|
| `with_children` | with a child, baby or toddler (roughly under 16) |
| `with_elderly_or_reduced_mobility` | with an elderly person or someone needing assistance (wheelchair, reduced mobility), or they themselves needed assistance |
| `adults_only` | alone, or with partner, friends or colleagues, and no child or person needing assistance |
| `not_mentioned` | the party isn't described |

- **Precedence (G5):** `with_children` > `with_elderly_or_reduced_mobility` > `adults_only`. "My wife, my 2- and 3-year-old and my mother" → `with_children`.
- "We" alone, without saying who → `not_mentioned`.
- "I" throughout, with no companion mentioned → `not_mentioned`. Silence isn't proof they flew alone (G1). Code `adults_only` for a solo traveller only if they say "I travelled alone" or "solo".
- "Staff ignored priority boarding for families" (about others) → not coded (G3).
- Don't copy `type_of_traveller`: a "family_leisure" review can be adults only.

### 2.2 `loyalty_status`: their own frequent-flyer membership

| Code | Use when the reviewer says… |
|---|---|
| `member_with_status` | they hold an elite tier, in any programme: Gold, Silver, Platinum, Diamond, Executive Platinum, 1K, Elite, "status holder" |
| `member` | they are a programme member, or earn/use miles or points, with no tier named |
| `not_mentioned` | nothing about their own membership |

- **Not coded:** "the announcement said business class and gold members first". That's about other passengers (G3).
- **Not coded:** "Gold Coast to Narita". That's a place.
- **Not coded:** "they offered frequent flyer points as compensation". It happened after the flight and is part of the outcome (G2). If the same review shows they were a member before, code `member`.
- **Not coded:** "the journey is under 900 miles". That's a distance.
- "I'm a gold Flying Blue member" → `member_with_status`, even on a different airline.

### 2.3 `airline_familiarity`: had they flown this airline before?

| Code | Use when the reviewer says… |
|---|---|
| `first_time_on_airline` | "first time with / flying [this airline]" |
| `repeat_customer` | they have flown this airline before: "we used to love KLM", "I always fly them", "my third trip with them", "as usual", "compared to last year's flight with them" |
| `not_mentioned` | nothing about earlier trips with this airline |

- "First time flying with United **and the last**" → `first_time_on_airline`. The "and the last" part is outcome and ignored (G2).
- "First time in their new business class" (but they've flown the airline before) → `repeat_customer`.
- "My first flight on an A380" is about an aircraft, not the airline → `not_mentioned` unless the airline is also named as new to them.
- Comparisons with *other* airlines ("better than Etihad") don't count.

---

## 3. Checking procedure (the 200 check reviews)

1. `src/04_sample.py` draws the **200 check reviews**: 100 random reviews from the sample and 100 "enriched" reviews that contain a trigger word from the taxonomy (`handlabel_200_key.csv` says which half). A trigger word is **not** a label: most hits don't count (G1, G3).
2. Two coders label all 200 independently, each following sections 1 and 2: the local model (`05_extract_behaviour.py --handlabel`) and a blind Claude second coder (`docs/agent_briefs/second_coder.md`), which never sees the model's labels.
3. `06_check_behaviour.py --build` writes the blind check sheet: every (review, trait) where the coders disagree, plus 5 agreements on a found trait and 5 agreements on `not_mentioned` (in reviews with a trigger word) per trait, mixed together. You see a short passage and the question, never who said what.
4. You pick a code for every item, using only the taxonomy codes (`not_mentioned` when the passage doesn't state it), open the full review when needed, and save the sheet as `data/raw/check_sheet_done.xlsx`.

## 4. How agreement is measured

Truth = your code where you checked an item, otherwise the code both coders agreed on. For each variable, `src/06_check_behaviour.py` reports the model's accuracy and Cohen's κ against that truth, **separately for the random half** (accuracy under real conditions) and **the enriched half** (enough real cases for a stable κ). A variable with κ < 0.6 on the enriched half is dropped from persona level L3 (plan.md §5.3). How often you overturned a checked agreement shows how far "both coders agree" can be trusted.

**Why the two halves:** a keyword scan found that behaviours are mentioned in only ~1–6% of reviews. A purely random 200 would contain too few real cases for a stable κ.
