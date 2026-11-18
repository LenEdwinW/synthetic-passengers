# Synthetic passengers vs. real passengers

Individual AI Project, 20595 Business Analytics (Bocconi). Do LLM "synthetic passengers" (digital twins of real Skytrax reviewers) rate their flights the way the real passengers did? The design is in `plan.md`.

## What every file is for

```
my-analysis/
├── README.md        this map
├── plan.md          the research question, hypotheses, design, and decision log (the plan governs the analysis)
├── mistakes.md      where the agent went wrong, how it was caught, the lesson (graded: reflection)
├── AGENTS.md        working rules for any AI agent in this project (the brief's system prompt)
├── CLAUDE.md        extra notes and rules for Claude Code specifically
│
├── docs/            definitions written by hand (with the agent), not generated
│   ├── taxonomy.json    every category and its allowed codes; scripts and prompts read it
│   ├── codebook.md      labelling rules for the 3 behaviours (for the model, the second coder and the user's check)
│   ├── hand_checks.md   the user's hand tasks and what they found (verification evidence)
│   └── handover.md      state and open points for a new chat
│
├── data/
│   ├── README.md        every data file and column: meaning, units, missing share, cleaning rules
│   ├── raw/             original files, never edited (not in git)
│   └── derived/         everything the scripts make from raw (not in git)
│
├── src/             the analysis, one script per step, numbered in run order
│   ├── 01_clean_reviews.py   raw reviews → data/derived/reviews_clean.csv
│   ├── 02_add_haul.py        route distances → data/derived/route_haul.csv
│   ├── 03_describe.py        first data report (describes only, changes no data)
│   ├── 04_sample.py          30 airlines × 100 reviews; the 200 hand-label reviews
│   ├── 05_extract_behaviour.py  local model codes the 3 behaviours (quote + cue-word check)
│   ├── 06_check_behaviour.py --build: blind check sheet (model vs. Claude second coder); then model vs. checked truth (κ, cue-gate misses, leakage)
│   ├── 07_make_personas.py   builds the L2/L3 persona prompts; automatic leak check
│   ├── 08_run_personas.py    sends the prompts to the model (--pilot 50 for a test run)
│   ├── 09_compare.py         the analysis: H1–H5 with cluster-bootstrap CIs, figures (--pilot for a test)
│   ├── llm_log.py            helper: the only way scripts call the model; logs and caches every call
│   └── prompts/second_coder.md  the logged prompt for the blind Claude second coder (plan.md §5.3)
│
├── results/         tables and figures; one subfolder per script, named like the script
│   ├── 01_clean_reviews/     cleaning log, column summary, rows flagged for a hand check
│   ├── 02_add_haul/          match rates, 30-route sample for the hand check
│   ├── 03_describe/          data_report.md, tables per airline and segment, 3 figures
│   ├── 04_sample/            sample vs. eligible per segment; size of the hand-label halves
│   ├── 05_extract_behaviour/ code counts, invalid/downgraded answers, the 40-review test run
│   ├── 07_make_personas/     leak check, example prompts to read by hand
│   ├── 08_run_personas/      pilot report (50 personas)
│   └── 09_compare/           results; pilot/ holds the pipeline test on the 50 pilot answers (not a result)
│
├── pyproject.toml   Python dependencies (managed by uv)
├── uv.lock          exact versions of every package (the reproducibility record)
├── .python-version  Python 3.14
└── .gitignore       keeps data, the virtual environment and secrets out of git
```

## How to run

```bash
uv sync                                   # install the exact package versions
uv run python src/01_clean_reviews.py     # then each script in number order
uv run python src/02_add_haul.py
uv run python src/03_describe.py
uv run python src/04_sample.py
```

Both raw files must be in `data/raw/` first (see `data/README.md`). The local model runs through Ollama (`llama3.1:8b`).
