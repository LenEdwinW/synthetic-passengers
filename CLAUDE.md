# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A data-analysis project for the course 20595 Business Analytics (Bocconi), "Individual AI Project". The student uses an AI agent to analyse one dataset and hands in two things: the analysis (50% of the grade) and a record of where the agent went wrong and how that was found out (reflection 30%, verification 20%). The course brief lives one level up: `../Individual-AI-Project-Brief 1.pdf`.

**`AGENTS.md` holds the binding working rules. Read it and follow it.** It is the student's own system prompt and gets a new rule each time an agent makes a mistake, so it can change. Don't copy its rules into this file.

## Current state

- Chosen idea: brief idea 12, "Synthetic customers". LLM personas (digital twins of real Skytrax reviewers) rate their flights, and the answers are compared with the real reviews. `plan.md` v0.4 is the **lean scope** (H1–H5); don't add scope back without asking. Its **[OPEN]** items need the user's decision.
- Data is in `data/raw/` (Skytrax xlsx, OurAirports `airports.csv`), documented in `data/README.md`. Done so far: scripts `01`–`09` (+ helper `llm_log.py`, `run_overnight.sh`); the 200-review behaviour check is done (blind check sheet, `data/raw/check_sheet_done.xlsx`); the full model run (`src/run_overnight.sh`) is next. **Final deadline: beginning of December 2026. Don't start long model runs unless the user asks.** `docs/taxonomy.json` and `docs/codebook.md` are FROZEN (v1.0); changes need the user's OK and a §14 entry. The local model is `llama3.1:8b` via Ollama.
- **New chat? Read `docs/handover.md` first** (professor's answers, open decisions, what is not ready yet).
- `mistakes.md` has entries (M1–M6); `README.md` is the file map; `docs/hand_checks.md` tracks the user's hand checks.
- There are no tests, linter or CI.

## Commands

The environment is managed with `uv` and uses Python 3.14 (`.python-version`). Dependencies are pandas, statsmodels, matplotlib, openpyxl and ollama (`pyproject.toml`, pinned in `uv.lock`). `[tool.uv] package = false`: the scripts are plain files, not a package.

```bash
uv sync                          # create/refresh .venv from uv.lock
uv run python src/01_<name>.py   # run one analysis script from the project root
uv add <package>                 # add a dependency (updates pyproject.toml + uv.lock = the version record)
```

Run scripts from the project root so relative paths like `data/raw/...` resolve.

## How the analysis is meant to be organised

- **Pipeline:** `data/raw/` (read-only) → scripts in `src/`, **numbered in the order they run** (`01_...py`, `02_...py`, ...) → `data/derived/` (intermediate data) and `results/<script name>/` (tables and figures; each script writes only into its own folder, so any number traces back to one script). `docs/` holds the hand-written definitions (`taxonomy.json`, `codebook.md`). `README.md` is the map of all files; keep it current when adding one.
- **`plan.md` comes before any code.** It holds the research question, the theory, and the result that would prove the hypothesis wrong. Analysis choices have to follow it, and you must ask before changing it.
- **`mistakes.md`** logs agent errors: what happened, the cause, how it was caught, and the lesson. It is graded material, so log mistakes honestly, including your own. If a mistake could happen again, propose a new rule, and ask the user whether it goes in `AGENTS.md` or in the Claude-specific rules below.
- `data/raw/*` and `data/derived/*` are git-ignored, so the data is never committed. Only the code and the docs are.

## Claude-specific working rules

These come from Claude's own mistakes in this project. They apply on top of `AGENTS.md`.

1. **Check what a matching rule matched, not only how much** (from `mistakes.md` M3, 2026-11-12). This covers every rule that maps text to categories or entities: airport matching, recoding, trigger words, model labels, parsing model answers. For each one, print the most frequent matches per rule, and check a random sample against an outside truth before using the result. Never report coverage or a match rate without that check. Save the sample in `results/` so the user can check it too.

## Git workflow

Commit and push directly to `main`. Don't create feature branches or PRs for this project.

## Notes

- The brief's model restrictions and OpenCode setup steps are for students without Claude Code. They don't apply here; Claude Code is the agent in this project.
- If a script calls a model, record the exact model name in `plan.md` before any labels are seen. API keys go only in `.env`, which is git-ignored.
