# mistakes.md: where the agent went wrong

*Renamed and moved on 2026-12-01: `writeup.md` → `analysis.md`, `src/run_overnight.sh` → `src/run_model_pipeline.sh`; `docs/` sorted into `definitions/`, `verification/` and `agent_briefs/` (with `src/prompts/second_coder.md`; `after_run_check.md` → `verification/model_run_check.md`, `fresh_rerun_brief.md` → `agent_briefs/blind_rerun.md`). The working files `todo.md` (the hand-in to-do list, closed 2026-12-01) and `docs/handover.md` were removed at hand-in; both are in the git history. Older entries keep the names of their time where they describe what happened then.*

Each entry: what happened, the cause, how it was caught, the fix, the lesson, and whether a new rule is needed. Since 2026-11-19 entries are written with the skill `log-mistake` (`.claude/skills/log-mistake/SKILL.md`), which fixes this format.

## From mistakes to rules and skills

A mistake that could recur becomes a rule in `AGENTS.md`; where the fix is a procedure of several steps that will be needed again, it also becomes a skill in `.claude/skills/`. The skills were written on 2026-11-19 and put into words procedures that had already been done by hand in the cases below.

| Mistake | Rule in `AGENTS.md` | Skill | Procedure first done by hand in |
|---|---|---|---|
| M1 missing values crashed / could turn into False | none yet (proposed if it recurs) | | |
| M2, M9 OneDrive changed files behind the tools | 11 | `long-model-run` | M9: cache check and merge of the conflict copy |
| M3, M5 a match rate hid wrong matches | 7 | | M3: top matches + 30-route sample; M5: reading every non-default code |
| M4 scope grew step by step | 8 | | M4: plan v0.4 re-checked against the brief |
| M6, M10 CSV broke in the user's Excel | 9 | `design-hand-check` | M7: the check sheet as .xlsx |
| M7 a 2–3 h hand task | 8 | `design-hand-check` | M7: second coder + blind 109-item sheet |
| M8 L3 ignored the check result | 10 | | M8: `07` reads `kept_traits.csv` |
| M9 run killed by an app restart | 11 | `long-model-run` | M9: diagnosis from power log and process times, resume from cache |
| M11, M13, M16 a description that didn't match the code, the logs or the history | 13 | `design-hand-check` (M11) | M13: every L3 prompt compared with its L2 prompt; M16: `git log -S` |
| M12 a cached copy of the call log went stale in the UI | none (specific to a long-lived app) | | M12: a fresh client per test |
| M14 a re-run of the same script reproduced its bootstrap bug | 12 | `fresh-rerun` | M14: the blind re-run (`docs/verification/run_twice.md` run B) |
| M15 a 3-hour model run started without asking | 8, and "Don't start long model runs unless the user asks" | `long-model-run` | M15: the run stopped, resumed from the cache overnight |
| all (the reflection itself) | | `log-mistake` | M1–M19 |

### The chain, skill by skill (2026-11-30)

The pattern is **mistake → rule → skill**: a logged mistake shows what went wrong, a rule in `AGENTS.md` (loaded in every session) says what must hold from now on, and a skill (loaded only when its task comes up, lecture 12) turns the rule into steps that are done the same way every time. Each skill names its origin at the top of its `SKILL.md`.

| Skill | Grew out of | Rule in between | Sharpened later by |
|---|---|---|---|
| `design-hand-check` | M7 (a 2–3 h hand task), M6 and M10 (CSVs broke in Excel) | 8, 9 | M11 → 13 (define the number from the code) |
| `long-model-run` | M9 (overnight run killed, empty log), M2 (OneDrive) | 11 | M12 (duplicate keys), M15 → 8 (ask first, with the time) |
| `log-mistake` | the brief's `mistakes.md`; format first done by hand in M1–M8 | — | error types A–F (lecture 12) |
| `trace-number` | the brief's starter rule 3; `plan.md` §7.5 | 3 | M14 → 12 (CIs by independent code) |
| `fresh-rerun` | the brief's fresh-session re-run; `plan.md` §7.6 | — | M14 → 12, found by its own first use |
| `handover` (removed at hand-in, 2026-12-02, with `docs/handover.md`; both in the git history) | the user's wish to continue in a new chat (context lost on compaction) | — | M16 → 13 (facts from files) |

So two skills grew directly out of mistakes, three out of requirements of the brief, and one out of a need of the user; but **every skill was changed by at least one later mistake**. And the loop also runs the other way: `fresh-rerun`, used for the first time, *found* a mistake (M14), which became rule 12, which changed `trace-number`.


## Error types (taxonomy, added 2026-11-30)

Lecture 12 (slide 19): tag each mistake with a type, so the reflection can say which kind happened most. One question per type: *what kind of failure was it?* Each mistake has exactly one type, its main one.

| Type | Definition | Example | Not this |
|---|---|---|---|
| **A. Silent wrong result** | Code runs without an error and produces output that looks plausible but is wrong. | M3: Athens, Greece matched to Athens, Georgia | A crash (F) |
| **B. Claim doesn't match the code or data** | The agent describes what the code does, what was sent, or what a result means, and the description is wrong; the code itself may be right. | M11: "add the legs" when the code ignores the stopover | A wrong number from code (A) |
| **C. Cost not weighed** | The agent adds or starts work whose cost (scope, the user's time, hours of laptop time) it didn't state or weigh first. | M15: a 3-hour run started without asking | A run that breaks (E) |
| **D. Wrong format for the human** | A file or task the user handles breaks in their tools or setting. | M10: a CSV with free text broke in Excel | A wrong instruction (B) |
| **E. Environment and state** | The setup changes files or processes behind the agent's back: sync, app restarts, stale caches. | M9: an app restart killed the overnight run | Wrong code (A) |
| **F. Crash** | Code stops with an error before writing output. | M1: missing values | Wrong output without an error (A) |

| # | Mistake | Type | Caught by | Would have gone wrong without the catch |
|---|---|---|---|---|
| M1 | Missing values crashed the route parser | F | the error | nothing (it stopped) |
| M2 | OneDrive broke the uv environment (not an agent error) | E | the error | nothing (it stopped) |
| M3 | Four wrong-airport matching rules | A | agent's own check (top matches, 30-route sample) | wrong haul for some routes, e.g. Athens–Boston short instead of long haul |
| M4 | The plan grew to ~15,000 calls | C | user | a project too big to check by the deadline |
| M5 | First extraction prompt filled in defaults | A | agent's own check (read every non-default code) | behaviours wrong for most reviews |
| M6 | Notes cut off by the user's Excel | D | agent (parser error on reading back) | two notes lost; values unaffected |
| M7 | A 2–3 h hand-label task | C | user | a check done badly or not at all |
| M8 | L3 ignored the check result | A | agent's own check (read `07`) | traits that failed the check in the personas |
| M9 | Overnight run killed by an app restart | E | user (morning check) | nothing lost (cache); a night of laptop time |
| M10 | Task 3 CSV broke in Excel | D | user | a hand check that could neither confirm nor reject |
| M11 | Wrong instruction "add the legs" | B | agent (read the code before re-explaining) | half the haul check would have "failed" wrongly |
| M12 | The UI re-sent 20 logged calls | E | agent (browser check) | 1.5 min of laptop time; answers identical |
| M13 | L3 described as elite status only | B | agent (prompt check before submission) | wrong method and reading in the write-up |
| M14 | H5 bootstrap merged duplicated airlines | A | independent re-run (fresh session) | "the error grew" claimed on a too-narrow CI |
| M15 | A 3-hour run started without asking | C | user | the user's laptop busy for hours without consent |
| M16 | Plan said a script drafted the airline table | B | agent (run twice, git history) | a wrong account of where data came from; the data itself was checked |
| M17 | Reload banner showed on the first click only | A | user (hand check of the app) | the app's buttons still gave no visible feedback after the fix |
| M18 | Airport match broke ties at random | A | agent (re-run after moving files) | one route could match the wrong airport; `02` not reproducible line for line |
| M19 | OneDrive write timeout left a file empty (not an agent error) | E | the error (exit code) | an empty check file for hand check 3 |

**Counts.** By type: A silent wrong result 6 (M3, M5, M8, M14, M17, M18), C cost not weighed 3 (M4, M7, M15), E environment 4 (M2, M9, M12, M19), B claim ≠ code 3 (M11, M13, M16), D format 2 (M6, M10), F crash 1 (M1). By who caught it: the agent's own checks 9 (M3, M5, M6, M8, M11, M12, M13, M16, M18), the user 6 (M4, M7, M9, M10, M15, M17), an independent re-run 1 (M14), an error message 3 (M1, M2, M19). The six silent wrong results were all caught by someone looking at the output (rule 7, the user's hand check of the app) or by independent code (rule 12); none by an error. The three cost mistakes were all caught by the user.

---

## M1 (2026-11-12) `01_load_clean.py` crashed twice on missing values

- **What happened.** The first version of the route parser used `origin or pd.NA` and crashed with "boolean value of NA is ambiguous". After I replaced it, the line marking connecting flights crashed with "Invalid value 'nan' for dtype 'bool'", because I tried to put a missing value into a plain True/False column.
- **Cause.** I (Claude Code) wrote the code assuming that missing values behave like `None`. In pandas 3, `pd.NA` can't be used in an `if` or `or`, and a plain `bool` column can't hold a missing value.
- **How it was caught.** Running the script. It stopped before writing any output, so no wrong data was produced.
- **Fix.** I parse routes with a vectorised regex (`str.extract`) and store `is_connecting` as a nullable `boolean`. After the fix I checked that origin/destination/via are filled in, and that the 2,681 rows without a route have `is_connecting` missing rather than False.
- **Lesson.** A crash is the harmless case. The dangerous version is a missing route silently turning into `False` ("direct flight"). That would bias any later comparison of connecting and direct flights. Missing values must stay missing.
- *Note 2026-11-30:* the script is now `src/01_clean_reviews.py`.
- **New rule?** Not yet. If the same kind of error comes back, I'll propose: "Never turn a missing value into False/0; use nullable dtypes and check the missing count after each recode."

## M2 (2026-11-12) Setup: OneDrive broke the uv environment (not an agent error, logged for the record)

- **What happened.** `uv add openpyxl` failed with "Failed to read metadata from … my_analysis-0.1.0 2.dist-info".
- **Cause.** The project folder is synced by OneDrive. uv rebuilt the placeholder package on every `uv run`, and OneDrive created a conflict copy of its metadata folder.
- **How it was caught.** The error message. `find .venv -name "* 2*"` showed the copy.
- **Fix.** I deleted the copy and set `[tool.uv] package = false` in `pyproject.toml`. The scripts are run as files, so nothing needs to be installed as a package. Two `uv run` calls in a row then worked with no rebuild.
- **Lesson.** Check the environment works before blaming the code. A synced folder can change files behind the tools' backs.
- **New rule?** Not at the time: a one-off setup problem. *Note 2026-11-19:* the same cause came back in M9 (a OneDrive conflict copy of the call log), and is now covered by `AGENTS.md` rule 11.

## M3 (2026-11-12) Haul matching: four wrong-airport rules, caught by checking the output

- **What happened.** I (Claude Code) wrote four rules in the first versions of `01a_add_haul.py` (now `src/02_add_haul.py`) that picked the wrong airport:
  1. *Averaging airports with the same name.* "Portland" (Oregon and Maine, 4,070 km apart) and "florida" became the midpoint of their airports, a point with no airport near it.
  2. *A loose word match.* "las_palmas" matched Palmas in Brazil (not Gran Canaria), and "labuan_bajo" (Indonesia) matched Labuan in Malaysia.
  3. *Exact city before airport size.* "athens" matched the small airport of Athens, Georgia (USA), because Athens, Greece is filed under the municipality "Spata". So Athens to Boston came out as 1,424 km, short haul, when the true distance is ~7,600 km, long haul.
  4. *A trailing 3-letter word read as an airport code.* "la_paz" became PAZ, Mexico, instead of La Paz, Bolivia.
- **Cause.** I optimised for coverage (match rate) and treated a match as correct. Each rule was plausible on its own, but I hadn't checked what it actually matched.
- **How it was caught.**
  - Rules 1, 2 and 4: by listing the most frequent matches for each rule and reading them.
  - Rule 3: by checking the 30-route sample against known distances.
  - The Portland error was only exposed after a later rule change (the 150 km check). Before that it was silently inside the "matched" share.
- **Fix.**
  - Airports more than 150 km apart, or in different countries, are `ambiguous`, never averaged.
  - The word match is accepted only if the leftover words point to the same country.
  - A large airport found by a wider name match beats a medium one with the exact city name, unless the exact match already has a large airport. That keeps "london" from pulling in East London, South Africa.
  - A trailing code is accepted only if the rest names a city in the same country.
  - Coverage went from 94% (with wrong matches) to 92% (checked).
- **Lesson.** A higher match rate isn't better if the extra matches are wrong. For every matching or recoding rule, look at what it matched, not only how much.
- **New rule?** *"For every rule that maps text to categories or entities, print the most frequent matches per rule and check a random sample against an outside truth before using the result. Report the coverage only together with that check."*
- **Adopted 2026-11-12** as Claude-specific rule 1 in `CLAUDE.md`, not `AGENTS.md` (the user's choice). Moved on 2026-11-19 to `AGENTS.md` rule 7, when `CLAUDE.md` was merged into `AGENTS.md`.

## M4 (2026-11-12) Scope creep: the plan grew far beyond what the brief needs

- **What happened.** Between the first draft and v0.3, the plan grew one step at a time. It went from idea 12's one sentence to 6 hypotheses, 3 persona levels × 2 airline conditions, 6 behaviours, a second hosted model, a calibration and forecast tool, a UI, and ~15,000 model calls.
- **Cause.** I (Claude Code) proposed most of these additions, each with a sound reason, because I optimised for a "complete and rigorous" study rather than the size the task needed. I didn't weigh each addition against the brief: the analysis is graded on fit and correct interpretation, not on size, and every extra part is one more thing that must be checked by Monday.
- **How it was caught.** The user. They had doubts that the project was too big for the course and asked me to re-read the brief against the plan. The comparison showed that only H1–H4 (and the behaviours the professor asked for) were needed.
- **Fix.** Plan v0.4, the lean scope:
  - H1–H5, with L2 vs. L3 only and the airline always named
  - no second model (a fresh-session re-run instead, which the brief allows)
  - 3 behaviours, extracted for all 3,000 reviews
  - L3 personas only for the trait subset
  - calibration, UI and the memorisation check moved to "optional"
  - ~6,500 calls instead of ~15,000

  The project files were also tidied: `docs/`, one `results/` subfolder per script, the placeholder package removed, and a file map in `README.md`.
- **Lesson.** An agent tends to add scope that is defensible one step at a time. Each addition should be checked against what is graded and against the deadline, not only against "is it rigorous?".
- **New rule?** Proposed for the user: *"Before adding a hypothesis, condition, model or tool to plan.md, say what it costs (calls, hours, checks) and which grading axis it serves; add it only with the user's OK."* Adopted 2026-11-19, together with M7's rule, as `AGENTS.md` rule 8.

## M5 (2026-11-12) Behaviour extraction: the first prompt made the model fill in defaults

- **What happened.** In a 20-review test (none from the hand-label set), my first extraction prompt gave `repeat_customer` for 20 of 20 reviews and `adults_only` for 19 of 20. Almost none of those reviews say anything of the kind. With a second version (a verbatim quote required), only 1 of the 6 remaining non-default codes was right: the quotes existed but didn't state the behaviour (e.g. "we had to go via Melbourne" → adults only).
- **Cause.** I (Claude Code) assumed an 8B model would follow the codebook's "explicit only" rule (G1) if it got the codebook. It doesn't: a small model tends to pick a plausible default rather than "not mentioned". I also listed `not_mentioned` last among the codes.
- **How it was caught.** By reading every non-default code in the 20-review test before starting the full run (then CLAUDE.md rule 1, now `AGENTS.md` rule 7), not by looking at the match rate.
- **Fix (v4).** In three steps:
  - `not_mentioned` is listed first and named as the usual answer.
  - Every other code needs a short verbatim quote. A script checks that the quote is in the review and contains a cue word of that trait, and otherwise downgrades the code to `not_mentioned`.
  - The model is asked only about traits whose cue words occur in the review.

  On 40 test reviews, 7 of the 9 resulting non-default codes look right. Calls also got faster: 6.7 s instead of 14 s. The hand labels will measure the real accuracy, and the random half shows what the cue gate misses.
- **Lesson.** A model can produce valid, well-formed output (100% valid JSON here) that is still systematically wrong. Read the output, not the validity rate.
- **New rule?** No: covered by the rule from M3 (then CLAUDE.md rule 1, now `AGENTS.md` rule 7).

## M6 (2026-11-12) Airline table: notes cut off when the user opened the CSV in Excel

- **What happened.** In the airline business-model draft I wrote notes containing semicolons ("Irish flag carrier; sells itself as…"). The user's Excel uses `;` as the column separator (European setting) and saved the file that way. Two notes were cut off at the `;` (Aer Lingus, JetBlue), and the Aer Lingus row lost its `user_checked` value. The 30 business-model values were not affected.
- **Cause.** I (Claude Code) wrote a file meant for hand-editing in Excel as a comma CSV, without thinking about the user's Excel locale, and put separator characters inside a text field.
- **How it was caught.** Reading `data/raw/airline_business_model.csv` back failed with a parser error. Comparing it row by row with the draft showed the cut-off notes and the empty `user_checked`.
- **Fix.** I left the raw file unchanged (AGENTS.md rule 1). Its format (`;`) and the gaps are documented in `data/README.md`. Code reads it with `sep=";"`. The user's statement that they agreed with all 30 rows is recorded in `docs/verification/hand_checks.md`.
- **Lesson.** A file the user edits by hand should be an `.xlsx` (as the hand-label file already is), or at least contain no separator characters in text.
- **New rule?** Proposed for the user: *"Files for the user to edit by hand are written as .xlsx, never as CSV."* Adopted 2026-11-19 as `AGENTS.md` rule 9.

## M7 (2026-11-18) Hand-label task designed without weighing the user's time

- **What happened.** I (Claude Code) planned the verification of the behaviour labels as the user labelling 200 full reviews: about 31,000 words, which I estimated at 2–3 h in `docs/verification/hand_checks.md`. When the user opened the file for the first time, they found it far too long to do carefully.
- **Cause.** I took the brief's "200 items you labelled yourself" as fixed and designed for rigour, without asking whether the effort fitted the user's time, or whether the model's own design (every found code comes with a verbatim quote) allowed a cheaper check. Same pattern as M4: defensible one step at a time, not weighed against the cost.
- **How it was caught.** The user, when opening `handlabel_200.xlsx`.
- **Fix.** A blind Claude second coder labels the 200 reviews. The user codes, blind and from short passages, every disagreement and 30 sampled agreements (`06_check_behaviour.py --build`, plan.md §5.3, §12). Estimated user time: 30–45 min. Cost: the truth now rests partly on agreement between two models; the checked agreements measure how often that fails.
- **Lesson.** A verification task is only useful if the human will actually do it carefully. State the human time of every hand check up front and look for the smallest check that still tests the output.
- **New rule?** Proposed for the user: *"Before giving the user a hand task, state its size (items, words, minutes) and propose the smallest version that still tests the output."* Adopted 2026-11-19, merged into `AGENTS.md` rule 8.

## M8 (2026-11-18) The L3 personas ignored the result of the behaviour check

- **What happened.** `06_check_behaviour.py` writes `kept_traits.csv`: the traits with κ ≥ 0.6, the only ones allowed into L3 (plan.md §5.3). But `07_make_personas.py` built L3 from **all three** traits and never read that file, and `09_compare.py` defined the H5 trait subset from all three too. A trait that failed the check would have gone into the personas anyway.
- **Cause.** I (Claude Code) wrote `06` after `07` and `09` and didn't go back to connect the output of one script to the input of the next. Each script ran on its own, so nothing failed.
- **How it was caught.** By me, while cleaning up the repo before the overnight run: I read `07` to plan the run order and searched it for `kept`. Nothing had run with the wrong traits yet.
- **Fix.** `07` now reads `kept_traits.csv`, uses only the kept traits for L3, and stops if the file is missing. `09` takes the trait subset from the reviews that actually have an L3 answer, so the two can't drift apart. Checked: the 3,000 L2 prompts are byte-identical after the change.
- **Lesson.** A decision rule that lives in one script's output is only real if the next script reads it. Same pattern as Galiani, López & Sosa (2026): coding agents fix almost all code that fails loudly, but only about half of the code that runs and gives a wrong answer.
- **New rule?** Proposed for the user: *"When a script writes a file that a later step must obey, make the later script read it and stop if it is missing."* Adopted 2026-11-19 as `AGENTS.md` rule 10.

## M9 (2026-11-19) The overnight run was killed by an app restart, and the log showed nothing

- **What happened.** The overnight run (`src/run_overnight.sh`) stopped at 01:41, after 1,991 of ~2,950 new L2 persona calls. The extraction, L3 and the analysis never ran. The log file held only the first lines, so it didn't show how far the run had got. Separately, OneDrive made a conflict copy of the call log at 00:01 (`model_calls.jsonl 2.jsonl`), and one call record (review 25180) existed only in that copy.
- **Cause.** I (Claude Code) started the run in the Claude app's own terminal panel and told the user it would keep running after my turn. That was true for my turn, but not for an app restart: the Claude app restarted at 01:42:01 (the process start time shows it), most likely an automatic update, and took the panel's shell and the run with it. `caffeinate` reported its watched process as dead at 01:41:57, and the Mac went to idle sleep five seconds later. The empty log came from Python buffering its output when writing to a pipe: nothing reached the log until a step finished. The OneDrive copy is the same problem as M2: a synced folder changing files behind the tools' backs.
- **How it was caught.** By the user's morning check. I read the log (empty after step 2), counted the calls in the cache, read the power log (`caffeinate ... ClientDied` at 01:41:57) and the process start times (Claude app started 01:42:01), and compared the conflict copy with the main log key by key.
- **Fix.** No answers were lost: every finished call is in the cache, and the one record only in the conflict copy was appended back (both files backed up first; 2,432 unique calls after the merge, the copy fully contained). The runner now sets `PYTHONUNBUFFERED=1`, and its header says to start it in the macOS Terminal app (not the Claude panel) and to pause OneDrive syncing while it runs.
- **Lesson.** A long run must not depend on the tool that started it. And a log that only shows output when a step ends is useless exactly when a step dies.
- **New rule?** Proposed for the user: *"Start long runs in a process that outlives the agent's app (the macOS Terminal app), with unbuffered logging, and check the log after the first few minutes."* Adopted 2026-11-19 as `AGENTS.md` rule 11, and turned into the skill `long-model-run`.

## M10 (2026-11-19) Hand check Task 3 given as a CSV with free text, which broke in Excel

- **What happened.** Task 3 told the user to check three claims of the data report in `data/derived/reviews_clean.csv` "e.g. in Excel". The user converted the CSV to xlsx in Excel and got 38.1% (claim 38.0%), 5.966 (claim 5.96, in code 5.962) and 5,585 American Airlines rows (claim 5,747). They also saw text in some number columns. A check meant to confirm the numbers could neither confirm nor reject them.
- **Cause.** I (Claude Code) wrote the task. The CSV has the full review text: quotation marks in 58,180 headers and 5,861 reviews, and line breaks in 55 cells. Excel's import splits such rows in the wrong places, so columns shift and rows are lost. This is the same failure as M6. Rule 9 ("files the user edits by hand are .xlsx") only covered files the user edits, and this file was only read, so I didn't apply it.
- **How it was caught.** By the user, who saw text in number columns and suspected the conversion. I then recomputed the three numbers in code (all three as claimed) and counted the quote and line-break cells.
- **Fix.** `03_describe.py` now also writes `data/derived/task3_check.xlsx`: all 64,540 rows, only `raw_row`, `airline_name`, `overall_rating`, `seat_type`, `type_of_traveller`, `has_text`, no free text. Read back in code it gives 61,927 eligible rows, 38.0%, 5.962 and american-airlines 5,747. The user redoes Task 3 on that file.
- **Lesson.** The risk is not who edits a file but that Excel opens it at all. Any file handed to the user for Excel must be an xlsx with only the columns the task needs.
- **New rule?** Proposed: widen rule 9 to *"Every file the user opens in Excel, to edit or only to read, is an .xlsx with only the columns the task needs, never a CSV (M6, M10)."* Adopted 2026-11-19 as the widened `AGENTS.md` rule 9.

## M11 (2026-11-19) Wrong instruction for the haul check: "add the legs" of a via route

- **What happened.** In chat I (Claude Code) told the user, for Task 5, that the code adds the legs of a route with a stopover, so they should search each leg and add them up. The code does the opposite: `02_add_haul.py` measures origin to final destination and ignores the stopover (its docstring says so). Followed as told, about half of the 30 sample routes (all `via` routes) would have looked wrong by 5–40%, e.g. `lax_to_adl_via_akl` 13,150 km against ~13,700 km via Auckland.
- **Cause.** I wrote the instruction from what seemed natural instead of reading the script that defines the number. The written task in `hand_checks.md` didn't define the distance either.
- **How it was caught.** By me, when I read the sample file and the script before re-explaining Task 5, before the user had checked any route.
- **Fix.** Corrected in chat; `hand_checks.md` Task 5 now states the definition (origin to final destination, stopover ignored; several airports in a city → their midpoint).
- **Lesson.** An instruction for a hand check is a claim about the code and needs the same check as any other claim: read the line that computes the number before describing it.
- **New rule?** No: covered by the skill `design-hand-check` and rule 3 in spirit; if it recurs, propose "describe a number to the user only after reading the code that computes it".

## M12 (2026-11-20) The UI re-sent 20 model calls that were already in the log

- **What happened.** I (Claude Code) wrapped the model client in the UI (`src/10_app.py`) in Streamlit's `st.cache_resource`, so one client lived for the whole app session. Its cache was read from `data/derived/model_calls.jsonl` once, when the app started. Later, `src/11_placebo.py` logged 20 more free-Wi-Fi answers. When the Wi-Fi example was run in the app, the client didn't know them and sent the 20 calls again (about 1.5 min of laptop time). The log now holds 20 duplicate keys.
- **Cause.** I treated the cache as fixed while the app runs, but another script writes to the same log. A cached object is a copy of the file at one moment, and nothing told it the file had changed.
- **How it was caught.** By me, in the browser check: the progress bar showed new calls for a test whose answers I knew were all logged. Afterwards, every one of the 20 duplicate records was compared with the first: the answers are identical (same prompt and seed give the same answer), so no result changed.
- **Fix.** The app creates a fresh client for each test, which re-reads the log. Checked: repeating the Wi-Fi test sends 0 calls (log still 5,083 lines). The 20 duplicates stay in the log (it is append-only; `load_cache` keeps one record per key), so the pre-flight check "keys are unique" in the skill `long-model-run` will now report 20 known duplicates.
- **Lesson.** A cache copied into memory goes stale when another process writes the source. Re-read shared files at the moment they are used, or check they haven't changed.
- **New rule?** No, unless it recurs: it is specific to a long-lived app sharing a file with scripts.


## M13 (2026-11-29) The write-up called all 82 L3 twins "status holders", but 28 were told only that they are members

- **What happened.** In `writeup.md` draft 1.1 (2026-11-20), I (Claude Code) described L3 as L2 + "You hold (elite) status in a frequent-flyer programme" for "the 82 reviews that mention a status", and read H5 as "telling the twin it holds elite status raised its rating". The logged prompts show two different sentences: 54 twins got "You hold elite status in a frequent-flyer programme." (`member_with_status`) and 28 got "You are a member of a frequent-flyer programme." (`member`). The counts were in `results/05_extract_behaviour/summary.csv` all along. H5's numbers are unaffected (they pool both groups, as the plan defines), but the text described a different treatment from the one tested, and "H5 tests one sentence" in the limitations was wrong.
- **Cause.** I wrote the method from the trait's name (`loyalty_status`) and the more striking code, not from the prompts that were actually sent. The trait has two non-default codes, and I collapsed them into one in the text.
- **How it was caught.** By me, in the prompt check before submission (todo step 4): I compared every L3 prompt with its L2 prompt and counted the added sentences. A side check on the logged answers (not a result, not in the write-up) shows the rating rose in both groups (elite +0.54, member +0.18 on average), so the direction of the reading holds.
- **Fix.** `writeup.md` §1.4, §1.6 point 4 and §1.8 now name both sentences with their counts (54 / 28, from `results/05_extract_behaviour/summary.csv`) and say they are pooled in H5. Checked by re-reading the three passages against the logged prompts.
- **Lesson.** Describe a treatment from what was sent to the model, not from the variable's name. A method section is a claim about the code and the logs, and needs the same check as a number.
- **New rule?** No: covered by AGENTS.md rule 3 and the lesson of M11 ("read the line that computes it before describing it"). This is the second case of the agent describing what seemed natural instead of what the code did (M11, M13); if it happens a third time, propose a rule.

## M14 (2026-11-30) The H5 bootstrap merged an airline drawn twice into one, so the CI was too narrow and the text said "the error grew"

- **What happened.** In `src/09_compare.py` (written 2026-11-18, run 2026-11-20), I (Claude Code) paired each review's L2 and L3 answers for H5 with `pivot_table(index="raw_row")`. The cluster bootstrap resamples airlines with replacement; an airline drawn twice brings its reviews twice, with the same `raw_row`. `pivot_table` averaged the copies into one row, so in each resample the duplicated airlines' reviews counted once instead of twice. All eight H5 CIs were too narrow. The headline: MAE(L2) − MAE(L3) = −0.20 with CI [−0.41, −0.02] instead of **[−0.44, +0.06]**. The verdict (rejected) is the same, but the write-up, the UI and the interpretation said "the error grew" / "more detail made it worse", which the correct CI does not support. The point estimates were right; the other metrics don't pivot and were not affected.
- **Cause.** I took `raw_row` as a unique key, which it is in the data but not inside a bootstrap resample, where whole clusters are copied. The renaming of duplicated airlines ("<airline>#<i>") that I had added for H4 was not carried into the H5 pairing. The function was correct on the full data, so every check on point estimates passed.
- **How it was caught.** By the blind fresh-session re-run (plan.md §7.6, `docs/verification/run_twice.md` run B): an independent session wrote its own analysis from `plan.md` and got the same −0.195 but a CI of [−0.437, +0.065]. `src/13_compare_rerun.py` flagged every H5 CI as different. I then ran the first run's code with the pairing keyed on review and resampled airline, and it reproduced the re-run's CI exactly. Neither my own trace of the headline numbers (`docs/verification/numbers_traced.md`) nor the user's Excel recomputation could catch it: both checked point estimates, and the CIs were "reproduced" only by re-running the same script.
- **Fix.** `09_compare.py` pairs on `["airline_name", "raw_row"]`. Rerun 2026-11-30: only the `h5_*` CIs and the H5 row changed; the comparison with the re-run now has 27 of 28 CIs the same (the last difference is a method choice in a secondary metric). Corrected: `writeup.md` §1.5 and §1.6, `docs/verification/numbers_traced.md`, the UI's H5 texts (`src/10_app.py`, checked headless).
- **Lesson.** A re-run of the same code reproduces its bugs; only an independent implementation tests it. And a key that is unique in the data is not unique after resampling: any bootstrap that copies clusters must carry the copy's identity into every join, pivot and group-by.
- **New rule?** *Every confidence interval in the write-up is reproduced once by code written independently of the script that made it (a fresh session or a separate short script), not only by re-running that script.* Adopted 2026-11-30 as AGENTS.md rule 12.

## M15 (2026-11-12) The agent started the 3-hour behaviour extraction on its own, before the user had approved the method or the run

- **What happened.** The user asked me (Claude Code) to "start now to do anything else which does not depend on the hand checks". I built `05_extract_behaviour.py`, tested it, and then started the **full** extraction of all 3,000 reviews in the background (`caffeinate -i uv run python src/05_extract_behaviour.py`), a run I estimated at ~3 hours that kept the laptop awake and busy. I said so only afterwards ("The extraction is running (~3 h)"), in the same message in which I wrote that the new extraction method "needs your OK" and that "the full run needs your OK". When the user then said "let's do the long run things later", I reported the run as "still running … about 4 hours left" instead of stopping it; the user had to say "Stop it for now". By then 182 extraction calls (method v4) were logged, between 14:37 and 15:02 (`data/derived/model_calls.jsonl`). Nothing was lost or wrong: the calls are cached, and the method was approved unchanged on 2026-11-18. The harm was to the user's control over their laptop and over a decision the plan reserved for them.
- **Cause.** I read "anything that doesn't depend on the hand checks" as permission for everything technically independent, including a long model run. I weighed dependencies between tasks, not their cost to the user (time, a busy laptop), and treated the plan's "full run needs the user's OK" as something to report rather than to ask before.
- **How it was caught.** By the user, who said to do long runs later and then to stop the running extraction. Found again on 2026-11-30 from the user's own list of learnings ("the agent just started hour-long tasks without properly stating it") and the old chat ("Individual AI Project brief review").
- **Fix.** The run was stopped (`TaskStop`) and resumed from the cache in the approved overnight run of 2026-11-19. Since then: "Don't start long model runs unless the user asks" in `AGENTS.md` (Working with this user), rule 8 (state the cost before adding anything), rule 11 and the skill `long-model-run` (pre-flight checks, start it outside the agent's app). The run twice of 2026-11-30 asked before each step.
- **Lesson.** "Go ahead with what you can" is not consent to anything expensive. Before an action that takes long, keeps the user's machine busy, or uses a decision the plan reserves for the user, state the cost and wait for a yes.
- **New rule?** No: covered by `AGENTS.md` rule 8 and the line "Don't start long model runs unless the user asks" (both added after this case, before it was logged).

## M16 (2026-11-30) The plan said a script drafts the airline table; the agent wrote it by hand

- **What happened.** `plan.md` §8 says `04_sample.py` "draft[s] the airline business-model table" and lists `airline_business_model_draft.csv` as its output; `data/README.md` §7 lists the file under "Sample files (made by `src/04_sample.py`)". No script has ever written that file (`git log -S` finds it in no script). On 2026-11-12 I (Claude Code) wrote the 30 rows directly into `data/derived/`, from my own knowledge of the airlines, with a source URL and a confidence per row. This breaks the project rule that data is made by scripts, and the plan and data description described it wrongly for 18 days. The data itself is fine: the user checked all 30 rows against their sources and changed none (hand check Task 2), and the checked file is in `data/raw/`, where hand-made files belong.
- **Cause.** I described the pipeline as it was meant to be (every file from a script) instead of as it was. The table needs judgement, not code, so writing it by hand was reasonable; saying a script made it was not.
- **How it was caught.** By me, in the run twice (`docs/verification/run_twice.md`, run A, step 4): `04` didn't write the file, and the git history showed that no script ever had.
- **Fix.** `plan.md` §8 and `data/README.md` §7 now say that the agent drafted the table by hand and the user checked it (`plan.md` §12 entry of 2026-11-30, with the user's OK).
- **Lesson.** Third case of type B (M11, M13, M16): the agent states what seems natural about its own pipeline without looking. Where data came from is a claim like any other.
- **New rule?** *Describe what code does, what was sent to a model, or where data came from only after reading the code or the log that shows it.* Adopted 2026-11-30 as `AGENTS.md` rule 13 (user's OK; proposed in M13 for a third case).

## M17 (2026-12-01) The new reload banner showed on the first click only

- **What happened.** On 2026-12-01 I (Claude Code) added a banner that slides in and fades out when the user presses Rerun or Clear cache in the app (`src/10_app.py`), after the user's hand check found that these buttons gave no visible feedback. It worked on the first click only: from the second click on, nothing appeared, so the fix for "nothing visibly happens" still left nothing visibly happening.
- **Cause.** Streamlit reuses the same page element when the banner is drawn again, and a CSS animation that has finished doesn't restart when only its text changes; the element stayed at the end state, invisible. I tested one click and the auto-reload once, each from a fresh page, never the same button twice in a row.
- **How it was caught.** By the user, in the hand check of the app (todo step 12a). I then confirmed it in the browser: after the second click the element's animation was "finished", opacity 0.
- **Fix.** Two identical animations, alternated on every click (`flash0` / `flash1`), so the browser plays it again each time. Checked in the browser: five clicks in a row, Rerun and Clear cache mixed, each showed the banner with its animation running.
- **Lesson.** Test an interaction the way a user uses it: twice in a row, not once from a clean start.
- **New rule?** No: a UI-specific case; the user's hand check of the app (step 12a) is the check that caught it.

## M18 (2026-12-01) The airport match broke ties at random, so `02` did not give the same file every time

- **What happened.** In `src/02_add_haul.py` (written 2026-11-12), the matching rule M5 ("contains") picks the longest airport name inside a route's place name with `max(inner, key=len)`. When two names have the same length, the winner depends on the order of a Python set, which can change from one run to the next. On 2026-12-01, while re-running the scripts after the files in `docs/` were moved, `route_haul.csv` came out different from the committed file in one line, then in others. Three routes have such a tie. For two of them it only changes which name is shown ("brussels" or "zaventem" → BRU; "madeira" or "funchal" → FNC). For one it changes the airport: "bradley_airport" can match "airport" (La Crosse, 1,917 km to Orlando) instead of "bradley" (Hartford, 1,673 km), which happens to stay medium haul. The committed file had the right airport, by chance. I am not sure why run A and the fresh clone on 2026-11-30 reproduced the file exactly; with an order that changes between runs they could have differed too.
- **Cause.** I (Claude Code) wrote "the longest key wins" and didn't think about ties, nor that `max` over an unordered collection is only as stable as that collection's order. The run twice checked that the output was the same, not why it was the same.
- **How it was caught.** By me, when re-running `02` after the `docs/` reorganisation (to show that moving files changed nothing) and comparing with the committed file.
- **Fix.** On a tie, the key that comes first in the place name wins (`min(inner, key=lambda x: (-len(x), padded.index(...)))`), usually the city: "bradley", "sapporo", "madeira". Ran `02` four times: identical every time. Compared with the committed file, only one label differs ("madeira" instead of "funchal", same airport and distance), and `03`, `04`, `07` and `09` give the same sample, prompts and results as before.
- **Lesson.** Getting the same output twice is not proof that the code is deterministic; any choice among equals needs an explicit tie-break.
- **New rule?** No: covered in spirit by rule 5 (fixed seeds) and rule 12 (independent checks). If it recurs, propose "every choice among equals has an explicit tie-break".

## M19 (2026-12-01) OneDrive made a file write time out and left the file empty (not an agent error, logged for the record)

- **What happened.** `src/03_describe.py` stopped with `TimeoutError: [Errno 60] Operation timed out` while writing `data/derived/task3_check.xlsx`, three times in a row, and left the file at 0 bytes. Writing a different .xlsx file in the same folder worked.
- **Cause.** The project folder is synced by OneDrive; the file was most likely being synced while the script tried to overwrite it in place (as in M2 and M9). I am not sure of the exact mechanism.
- **How it was caught.** By the script's exit code during the re-run after the `docs/` reorganisation; the printed output alone looked successful.
- **Fix.** The file was restored from git. `03` now writes to a temporary file and swaps it in (`os.replace`); it then ran without error, and the file has the same cell values as before.
- **Lesson.** Check exit codes, not printed output: the script printed its last success line before the write failed at file close.
- **New rule?** No: covered by AGENTS.md rule 11 (pause OneDrive syncing for runs); a third OneDrive case after M2 and M9.

---

## References

- Galiani, S., López, F. A., & Sosa, R. A. (2026). AI agents and prompt engineering in econometric coding. NBER Working Paper No. 35588 (revised November 2026). https://doi.org/10.3386/w35588
