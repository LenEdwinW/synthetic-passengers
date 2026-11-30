# Synthetic passengers vs. real passengers

Individual AI Project, 20595 Business Analytics (Bocconi). Do LLM "synthetic passengers" (digital twins of real Skytrax reviewers) rate their flights the way the real passengers did? The design is in `plan.md`.

## What every file is for

```
my-analysis/
├── README.md        this map
├── plan.md          the research question, hypotheses, design, and decision log (the plan governs the analysis)
├── mistakes.md      where the agent went wrong, how it was caught, the lesson (graded: reflection)
├── writeup.md       the final project text: analysis, reflection, verification (draft 1, 2026-11-20)
├── AGENTS.md        the single instruction file for any AI agent: project, commands, all rules, the skills list
├── CLAUDE.md        one line, `@AGENTS.md`, so Claude Code loads AGENTS.md
├── .claude/skills/  repeatable procedures, one SKILL.md each: log-mistake, trace-number, design-hand-check,
│                    long-model-run, fresh-rerun, handover (each turns a lesson from mistakes.md into steps)
│
├── docs/            definitions written by hand (with the agent), not generated
│   ├── taxonomy.json    every category and its allowed codes; scripts and prompts read it
│   ├── codebook.md      labelling rules for the 3 behaviours (for the model, the second coder and the user's check)
│   ├── hand_checks.md   the user's hand tasks and what they found (verification evidence)
│   ├── after_run_check.md  agent's checks of the overnight run (log, invalid answers, leaks, 10 calls read)
│   ├── numbers_traced.md   headline numbers with source and independent recomputation (skill trace-number)
│   └── handover.md      state and open points for a new chat
│
├── data/
│   ├── README.md        every data file and column: meaning, units, missing share, cleaning rules
│   ├── raw/             original files, never edited (in git, byte for byte)
│   └── derived/         everything the scripts make from raw (in git, except reviews_clean.csv: rebuilt by 01)
│
├── src/             the analysis, one script per step, numbered in run order
│   ├── 01_clean_reviews.py   raw reviews → data/derived/reviews_clean.csv
│   ├── 02_add_haul.py        route distances → data/derived/route_haul.csv
│   ├── 03_describe.py        first data report (describes only, changes no data); task3_check.xlsx
│   ├── 04_sample.py          30 airlines × 100 reviews; the 200 check reviews
│   ├── 05_extract_behaviour.py  local model codes the 3 behaviours (quote + cue-word check)
│   ├── 06_check_behaviour.py --build: blind check sheet (model vs. Claude second coder); then model vs. checked truth (κ, cue-gate misses, leakage)
│   ├── 07_make_personas.py   builds the L2/L3 persona prompts; automatic leak check
│   ├── 08_run_personas.py    sends the prompts to the model (--pilot 50 for a test run)
│   ├── 09_compare.py         the analysis: H1–H5 with cluster-bootstrap CIs, figures (--pilot for a test)
│   ├── 10_app.py             optional UI (plan.md §9): Results, Why the twins fail, Try a new product, About; own toolbar + light/dark toggle; `uv run streamlit run src/10_app.py` (theme: .streamlit/config.toml)
│   ├── 11_placebo.py         exploratory: do the twins reward any new product? neutral + negative product, same 30 twins
│   ├── llm_log.py            helper: the only way scripts call the model; logs and caches every call
│   ├── prompts/second_coder.md  the logged prompt for the blind Claude second coder (plan.md §5.3)
│   └── run_overnight.sh      the full model run in one go: 07 → 08 (L2) → 05 → 06 → 07 → 08 (L3) → 09
│
├── results/         tables and figures; one subfolder per script, named like the script
│   ├── 01_clean_reviews/     cleaning log, column summary, rows flagged for a hand check
│   ├── 02_add_haul/          match rates, 30-route sample for the hand check
│   ├── 03_describe/          data_report.md, tables per airline and segment, 3 figures
│   ├── 04_sample/            sample vs. eligible per segment; size of the two check halves
│   ├── 05_extract_behaviour/ code counts, invalid/downgraded answers, the 40-review test run
│   ├── 06_check_behaviour/   check-sheet size; model vs. checked truth (κ), kept traits, leakage
│   ├── 07_make_personas/     leak check, example prompts to read by hand
│   ├── 08_run_personas/      pilot report (50 personas)
│   ├── 09_compare/           results; exploratory_*.csv = descriptive tables added after reading the results; pilot/ = pipeline test (not a result)
│   └── 11_placebo/           placebo test of the UI's product test (summary, pairs, report)
│
├── pyproject.toml   Python dependencies (managed by uv)
├── uv.lock          exact versions of every package (the reproducibility record)
├── .python-version  Python 3.14
└── .gitignore       keeps the virtual environment, secrets and the one 60 MB data file out of git
```

## How to run

```bash
uv sync                                          # install the exact package versions
uv run python src/01_clean_reviews.py            # data steps, no model (minutes)
uv run python src/02_add_haul.py
uv run python src/03_describe.py
uv run python src/04_sample.py
uv run python src/05_extract_behaviour.py --handlabel   # model labels for the 200 check reviews (~15 min)
uv run python src/06_check_behaviour.py --build  # blind check sheet; the user fills it -> data/raw/check_sheet_done.xlsx
uv run python src/06_check_behaviour.py          # score the check; writes kept_traits.csv
bash src/run_overnight.sh                        # everything with the model, then the analysis (~7-8 h)
```

The raw files must be in `data/raw/` first (see `data/README.md`). The model runs locally through Ollama (`llama3.1:8b`, digest `46e0c10c039e`). Every model call is logged and cached in `data/derived/model_calls.jsonl`, so a rerun with that file present reproduces the answers without calling the model again.
