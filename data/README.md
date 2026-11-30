# data/README.md: the data in this project

The data files are in the repository (since 2026-11-30), stored byte for byte (`.gitattributes`: no line-ending conversion). One exception: `data/derived/reviews_clean.csv` (60 MB, above GitHub's 50 MB limit for a normal file) is not committed; `src/01_clean_reviews.py` rebuilds it from `data/raw/` in about a minute, identical byte for byte (`docs/run_twice.md`, run A step 1). So after cloning: `uv sync`, then `uv run python src/01_clean_reviews.py`, and every later script runs. Licences: the Skytrax data is CC BY 4.0 (attribution below), OurAirports is public domain.
Every count below comes from `results/01_clean_reviews/` (written by `src/01_clean_reviews.py`) or `results/02_add_haul/` (written by `src/02_add_haul.py`).


## 0. The ontology: what the data describes, how it connects, and which rules always hold

Lecture 12: a data description becomes an ontology once it names the things, their relations and the rules, and "every rule is a check you can run". Column details follow in §1–8.

**Things** (with their key)
- **Real passenger** = one review (`raw_row`): ratings, recommendation, text. One review is one passenger on one trip.
- **Airline** (`airline_name`, the Skytrax slug), with one **business model** (`full_service` / `low_cost` / `hybrid`).
- **Trip**: seat type, traveller type, route (origin, destination, stopover), month flown, aircraft; from the route, the **haul** via **airports** (OurAirports).
- **Trait**: a pre-flight behaviour a review mentions (`travel_party`, `loyalty_status`, `airline_familiarity`), coded from `docs/taxonomy.json`.
- **Twin**: the synthetic passenger of one real passenger, at level **L2** (the trip) or **L3** (the trip + kept traits).
- **Model call**: one prompt to one model with its seed and temperature, and its answer (`data/derived/model_calls.jsonl`).

**Relations**
- A real passenger *flew* a trip *with* an airline; an airline *has* a business model; a trip's route *connects* airports, which *give* its haul.
- A review *mentions* traits (coded by the behaviour labeller, `05`; checked against a second coder and the user, `06`).
- A twin *copies* one real passenger's trip (L2), plus the traits that passed the check (L3); a twin *answers* through one model call.
- A **pair** = one twin's rating next to its real passenger's rating; every hypothesis is computed on pairs (`results/09_compare/pairs.csv`).

**Rules, and the check that enforces each**

| Rule | Checked by |
|---|---|
| One review = one real passenger: `raw_row` is unique in the sample | `04_sample.py` (assert) |
| Every sampled passenger has exactly one L2 twin; an L3 twin only if a kept trait was found | `07_make_personas.py`, `09_compare.py` (assert: every answer matches one review) |
| A twin's prompt never contains the review's title, text or any rating | `07` leak check: 0 problems in 3,082 prompts (`results/07_make_personas/leak_check.csv`) |
| L3 uses only traits with κ ≥ 0.6 | `07` reads `results/06_check_behaviour/kept_traits.csv` and stops without it (AGENTS.md rule 10) |
| A rating is an integer 1–10; a trait code is one of the taxonomy's codes | the JSON schema of every model call (`llm_log.py`); invalid answers retried once, then counted, never repaired |
| A trait describes the passenger **before** the flight, never how it went | codebook rule G2; checked by the user's blind check (`06`), not by code |
| Each airline has exactly one business model | `09_compare.py` (assert: all 30 airlines covered) |
| Haul = straight line from origin to final destination (stopover ignored); an unmatched route stays `unknown` | `02_add_haul.py`; hand check Task 5 |
| An empty cell means missing, never False or 0 | nullable types since M1 (e.g. `is_connecting`) |
| Every model answer is logged with model, digest, prompt, seed and temperature, and the same call is never sent twice | `llm_log.py` (the cache key includes all of them) |

## 1. Raw source: `data/raw/Skytrax Airline Review Data.xlsx`

| | |
|---|---|
| Title | Airline Travel Reviews Data (Skytrax) |
| Authors | Rushikesh Borse, Anirudh Mishra (Great Lakes Institute of Management) |
| Host | Mendeley Data, version 1, published 25 Mar 2026, DOI [10.17632/vgjk58vf8h.1](https://doi.org/10.17632/vgjk58vf8h.1) |
| Licence | CC BY 4.0: use allowed with attribution |
| Original source | Passenger reviews from airlinequality.com (Skytrax). The authors don't describe how they scraped it. |
| Shape | 1 sheet, 64,740 rows × 19 columns |
| Review dates | 2015-01-05 to 2025-08-07 |
| Airlines | 109 (53 with ≥ 300 reviews) |
| File checksum (MD5) | `afb44191d1002ecc911bcc4975015c2d` (checked 2026-11-12) |

**Known quirks of the raw file**
- The Mendeley page says the "date of journey" was removed, but `date_flown` is in the file.
- There are no reviewer names and no reviewer country, so the persona design can't use country (see plan.md §11).
- Almost every airline's review count is a multiple of 10 (e.g. 5,900, 4,520). The scrape probably took whole pages of 10 reviews and stopped at some point. So the rows are not a random sample of each airline's reviews.
- `trip_verified` has 9 spellings of yes/no, plus page labels such as "China Southern Ranking".
- In 3 rows the opening of the review text spilled into `trip_verified`, so `review_text` starts mid-review.
- 12 review texts end with the page label "⚑ <Airline> Ranking".
- `route` mixes airport codes (`lhr_to_can`) and city names (`dubai_to_kochi`) and has ~0.2% irregular strings (`mumbai_tojaipur`).

## 2. Cleaned table: `data/derived/reviews_clean.csv`

Made by `src/01_clean_reviews.py`. One row per review, **64,540 rows × 29 columns**.

### Rows dropped

| Step | Rows before → after | Dropped | Reason |
|---|---|---|---|
| C1 | 64,740 → 64,676 | 64 | Exact duplicate rows |
| C2 | 64,676 → 64,656 | 20 | Same review text posted again, kept first occurrence |
| C3 | 64,656 → 64,540 | 116 | No overall rating (primary outcome) |

Rows that were kept but repaired are listed in `results/01_clean_reviews/flagged_rows.csv` (15 rows) for a manual check.

### Columns

Missing shares are after cleaning (n = 64,540).

| Column | Type | Meaning | Units / coding | Missing |
|---|---|---|---|---|
| `raw_row` | int | Row number in the raw file (0 = first data row) | ID | 0% |
| `airline_name` | text | Airline, Skytrax URL slug | e.g. `british-airways`; 109 values | 0% |
| `review_date` | date | Date the review was posted | YYYY-MM-DD | 0% |
| `review_year` | int | Year of `review_date` | 2015–2025 | 0% |
| `date_flown` | text | Month of travel, as in the raw file | `august_2025` | 4.0% |
| `flown_month` | date | `date_flown` parsed, first day of the month | YYYY-MM-01 | 4.0% |
| `overall_rating` | number | Overall rating of the flight. **Primary outcome.** | 1–10, integers | 0% |
| `recommended` | text | Would recommend the airline | `yes` / `no` | ~0% (1 row) |
| `seat_comfort` | number | Sub-rating | 1–5 | 5.4% |
| `cabin_staff_service` | number | Sub-rating | 1–5 | 5.7% |
| `food_beverages` | number | Sub-rating | 1–5 | 19.5% |
| `inflight_entertainment` | number | Sub-rating | 1–5 | 32.7% |
| `ground_service` | number | Sub-rating | 1–5 | 7.0% |
| `wifi_connectivity` | number | Sub-rating | 1–5 | 63.4% |
| `value_for_money` | number | Sub-rating | 1–5 | ~0% |
| `type_of_traveller` | text | Trip purpose and party | `solo_leisure`, `couple_leisure`, `family_leisure`, `business` | 3.8% |
| `seat_type` | text | Cabin class flown | `economy_class`, `premium_economy`, `business_class`, `first_class` | 0.05% |
| `route` | text | Route as in the raw file | `origin_to_destination[_via_stop]` | 4.2% |
| `origin` | text | Parsed from `route` (code or city name) | lower case | 4.4% |
| `destination` | text | Parsed from `route` | lower case | 4.4% |
| `via` | text | Stopover, if any | lower case | 67.6% (mostly direct flights) |
| `is_connecting` | bool | Route has a `_via_` stop | True / False; missing if no route | 4.2% |
| `aircraft` | text | Aircraft type, free text | e.g. `Boeing 787` | 56.7% |
| `verified` | text | Skytrax verification flag, recoded (C4) | `verified`, `not_verified`, `unknown` | 0% |
| `review_header` | text | Review title | free text | 0% |
| `review_text` | text | Review body; artefacts removed (C5, C6) | free text | 0.2% |
| `has_text` | bool | `review_text` present and non-empty | True / False | 0% |
| `flag_text_in_verified` | bool | Opening of the review spilled into the verified field (C7) | True / False | 0% |
| `flag_ranking_artefact` | bool | Text ended with "⚑ … Ranking" (removed) | True / False | 0% |

`trip_verified` (raw) is replaced by `verified`. The raw sub-rating names `food__beverages` and `wifi__connectivity` are renamed to single underscores.

### Cleaning choices (AGENTS.md rule 4)

- **C1** Drop exact duplicates.
- **C2** Drop repeated review texts and keep the first. The same text posted twice (sometimes under two airlines, e.g. AirAsia and AirAsia X) is one experience.
- **C3** Drop rows without an overall rating.
- **C4** Recode the verified flag. Anything with "not verified" or "unverified" becomes `not_verified`. Anything else containing "verified" becomes `verified`. Everything else, including page labels and missing values, becomes `unknown`.
- **C5** Remove the "⚑ … Ranking" suffix from texts.
- **C6** Remove a leading "Trip Verified |" or "Not Verified |" prefix from texts.
- **C7** Keep and flag rows whose text spilled into the verified field. The text isn't rebuilt.
- **C8** Parse `date_flown` and split `route`. Irregular route strings get missing origin and destination.
- Rows without review text are kept (ratings still usable) and marked `has_text = False`.

## 3. Airport coordinates: `data/raw/airports.csv`

| | |
|---|---|
| Source | OurAirports, https://ourairports.com/data/ (`airports.csv`) |
| Licence | Public domain |
| Downloaded | 2026-11-12 by the user |
| Shape | 86,351 airports × 19 columns |
| File checksum (MD5) | `722cfd448bb680c2774e50f804ca81b4` |
| Used columns | `type`, `name`, `latitude_deg`, `longitude_deg`, `iso_country`, `municipality`, `iata_code`, `keywords` |

**Trap:** the `continent` column uses `NA` for North America. Read it with `keep_default_na=False`, otherwise pandas turns it into a missing value.

## 4. Route distances: `data/derived/route_haul.csv`

Made by `src/02_add_haul.py`. There's one row per distinct `route` (36,223 routes), and later scripts join it to the reviews on `route`. The matching rules (M1–M5) are in the script's docstring. Results are in `results/02_add_haul/haul_match.csv`, and the 30-route check sample is in `results/02_add_haul/haul_check_sample.csv`.

| Column | Meaning | Units / coding |
|---|---|---|
| `route`, `origin`, `destination` | As in `reviews_clean.csv` | text |
| `n_reviews` | Reviews with this route | count |
| `origin_method`, `destination_method` | How the end was matched | `iata`, `iata_tail`, `exact`, `within`, `contains`, `ambiguous`, `unmatched`, `no_token`, `same_place` |
| `origin_airport`, `destination_airport` | Matched airport(s), with IATA code(s) and country; mean coordinates are used if several | text |
| `distance_km` | Great-circle distance from origin to final destination (stopover ignored) | km, rounded |
| `haul` | Class from `docs/taxonomy.json` | `short_haul` < 1,500 km, `medium_haul` 1,500–4,000, `long_haul` > 4,000, `unknown` |

**Coverage:** 57,007 of the 61,859 reviews that have a route get a haul (92.2%). The others are `unknown`:
- **ambiguous:** one name, several countries or far-apart airports, e.g. Barcelona (ES/VE), Portland (OR/ME), Birmingham (GB/US), Kochi (IN/JP)
- **unmatched:** islands and regions ("maui", "aruba", "hawaii"), closed airports ("txl"), typos

## 5. Airline business model: `data/raw/airline_business_model.csv`

The agent drafted one row per sampled airline with a Wikipedia source; the user checked all 30 on 2026-11-12 and changed none (`docs/hand_checks.md`, Task 2).

| | |
|---|---|
| Format | **Semicolon-separated** (`;`), CRLF line ends, UTF-8 (saved by Excel). Read with `pd.read_csv(path, sep=";")`. |
| Shape | 30 rows × 6 columns |
| File checksum (MD5) | `c3d0b41d66d3fb8e16079c53d002d3bd` |
| Values | `full_service` 24, `low_cost` 4 (AirAsia, Jetstar, JetBlue, SpiceJet), `hybrid` 2 (Aer Lingus, Virgin Australia) |

| Column | Meaning |
|---|---|
| `airline_name` | Skytrax slug, as in `reviews_clean.csv` |
| `business_model` | `full_service` / `low_cost` / `hybrid` (codes in `docs/taxonomy.json`) |
| `source_url` | Wikipedia page used to check it |
| `agent_confidence`, `agent_note` | The agent's confidence and reason. The notes for Aer Lingus and JetBlue are cut off at a `;` (mistakes.md M6) |
| `user_checked` | `yes` for 29 rows; empty for Aer Lingus (lost in the same Excel split; the user confirmed all 30 in chat) |

## 6. Files made by the overnight run

- `data/raw/check_sheet_done.xlsx`: the user's filled blind check sheet (109 items, done 2026-11-18). Original data, so it lives in `raw/`.
- `data/derived/behaviour.csv` (05), `prompts.jsonl` (07), `synthetic.csv` (08); log in `data/derived/logs/` (`src/run_overnight.sh`).

## 7. Sample files (made by `src/04_sample.py`)

- `sample.csv`: the 3,000 sampled reviews (30 airlines × 100), with all columns of `reviews_clean.csv` plus `distance_km` and `haul`.
- `handlabel_200_key.csv`: the 200 check reviews: `label_id`, `raw_row`, `half` (random / enriched). The name is kept from the original hand-label plan.
- `airline_list.csv`: the 30 sampled airlines.
- `airline_business_model_draft.csv`: agent's draft (`business_model`, `source_url`, `agent_confidence`, `agent_note`, `user_checked`). **Not made by `04_sample.py`:** the agent wrote it by hand on 2026-11-12; the user checked it (mistakes.md M16).
- `data/derived/model_calls.jsonl`: log of every model call (prompt, output, model, seed).

## 8. Behaviour check files (2026-11-18)

- `behaviour_200.csv` (`05_extract_behaviour.py --handlabel`): local-model labels for the 200 check reviews; same columns as `behaviour.csv`.
- `second_coder/input_200.csv`: what the Claude second coder saw (`label_id`, airline, title, text).
- `second_coder/part1-4.jsonl`: its labels, one line per review (`label_id`, per trait `code` + verbatim `evidence`). Prompt: `src/prompts/second_coder.md`; model: Claude Opus 5.5 (`claude-opus-5-5`) as a Claude Code subagent, run once on 2026-11-18. **Not regenerable by a script** (a subagent is not seeded), so this file is the record.
- `check_sheet.xlsx` (`06 --build`; deleted after the user filled it, rebuilt identically by `--build`): the blind sheet for the user. Sheet `check`: `check_id`, `review_ref`, `airline`, `question`, `passage`, `your_code` (dropdown), `needed_full_review`, `note`. Sheet `full_reviews`: `review_ref`, title, text.
- `check_sheet_key.csv`: `check_id` → `label_id`, `raw_row`, `half`, `trait`, `kind` (disagreement / agree_found / agree_none), both coders' codes.
