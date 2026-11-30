# AGENTS.md: instructions for any AI agent in this project

This is the single instruction file for every agent working here (Claude Code, OpenCode, Codex, ...). `CLAUDE.md` only imports this file. Follow it at all times. **A new rule is added every time an agent makes a mistake that must not be repeated** (the history is in `mistakes.md`).

## The project

Course 20595 Business Analytics (Bocconi), "Individual AI Project" (brief: `../Individual-AI-Project-Brief 1.pdf`). Graded: the analysis (50%), the reflection on where the agent went wrong (30%), the verification (20%).

Brief idea 12, "Synthetic customers": LLM personas, digital twins of real Skytrax reviewers, rate their flights, and the answers are compared with the real reviews. `plan.md` v0.4 is the lean scope (H1–H5); don't add scope back without asking. Local model `llama3.1:8b` via Ollama. Deadline: **Sun 6 Dec 2026, 23:59**; hand-in = one GitHub repo (code of the agents, README, error analysis, one-page reflection), its link and a zip on Blackboard. `todo.md` is the road to it until then.

**New chat? Read `docs/handover.md` first**: the current state, the professor's answers, and the next steps. `README.md` is the map of every file; keep it current when adding one.

## Layout and pipeline

- `data/raw/`: original files, read-only (rule 1). `data/derived/`: everything the scripts make. Both are in git since 2026-11-30, stored byte for byte (`.gitattributes`), except `data/derived/reviews_clean.csv` (60 MB), which `01` rebuilds identically. Anything the user makes by hand goes into `data/raw/`, because scripts overwrite `data/derived/`.
- `src/`: scripts **numbered in run order** (`01_...py`, `02_...py`, ...). Each writes tables and figures only into `results/<script name>/`, so every number traces back to one script.
- `docs/`: hand-written definitions. `taxonomy.json` and `codebook.md` are FROZEN (v1.0); a change needs the user's OK and a `plan.md` §14 entry.
- `plan.md` comes before any code: question, theory, the result that would prove the hypothesis wrong. `mistakes.md`: agent errors, graded. `docs/hand_checks.md`: the user's hand checks.
- Read `data/README.md` before working with the data. It lists every column (meaning, units, coding, missing share) and the cleaning choices. Update it when a column or cleaning rule changes.

## Commands

The environment is managed with `uv` (Python 3.14, dependencies pinned in `uv.lock`; `[tool.uv] package = false`, the scripts are plain files). Run everything from the project root, so relative paths resolve.

```bash
uv sync                          # create/refresh .venv from uv.lock
uv run python src/01_<name>.py   # run one script
uv add <package>                 # add a dependency (updates pyproject.toml + uv.lock = the version record)
bash src/run_overnight.sh        # the full model run (see rule 11)
uv run streamlit run src/10_app.py   # the optional UI (results + new-product test; needs Ollama)
```

There are no tests, linter or CI.

## Core rules

1. Never modify anything in `data/raw/`.
2. After every filter, merge or drop, print the number of rows before and after, and the reason.
3. Every number in a write-up comes from a file in `results/`; name the script that made it.
4. Follow `plan.md`. Ask before changing anything in it, and list every analysis choice you make. Edit it only for real design changes, not for bookkeeping.
5. Fix random seeds, and log the prompt, output and model name of every model call. Record the exact model name in `plan.md` before any labels are seen.
6. No causal claims unless the design supports them. Say "I am not sure" when you are not.
7. **Check what a matching rule matched, not only how much** (M3, M5). For every rule that maps text to categories or entities (airport matching, recoding, trigger words, model labels, parsing model answers): print the most frequent matches per rule, and check a random sample against an outside truth before using the result. Never report a coverage or match rate without that check. Save the sample in `results/` so the user can check it too.
8. **State the cost before adding anything** (M4, M7). Before adding a hypothesis, condition, model, tool or a hand task for the user, say what it costs (model calls, hours, the user's minutes) and which grading axis it serves, propose the smallest version that still does the job, and add it only with the user's OK.
9. **Every file the user opens in Excel, to edit or only to read, is `.xlsx` with only the columns the task needs, never CSV** (M6, M10).
10. **A decision written by one script must be read by the next** (M8). When a script writes a file that a later step must obey, the later script reads it and stops if it is missing.
11. **Long runs must outlive the agent** (M9). Start them in the macOS Terminal app, not in the agent's own terminal panel; with unbuffered logging; with OneDrive syncing paused; and check the log after the first few minutes.
12. **Every confidence interval in the write-up is reproduced once by independent code** (M14): a fresh session or a separate short script, not only a re-run of the script that made it. A re-run reproduces its bugs. In a bootstrap that copies clusters, carry the copy's identity into every join, pivot and group-by.
13. **Describe code, model inputs and data origins only from the code or the log** (M11, M13, M16): read the line that computes a number, the prompt that was sent, or the script (or git history) that made a file, before describing it to the user or in any document.

### Details

- **Raw data:** any cleaning, filtering or recoding is done in code and written to `data/derived/`. If a raw file must be replaced, the user adds the new file.
- **Reproducible code:** all steps live in scripts under `src/` (no manual edits to data); scripts run top to bottom and regenerate everything from `data/raw/`; relative paths only; no numbers copied from output into later scripts.
- **Outputs:** derived data → `data/derived/`; scripts → `src/`; tables and figures → `results/`. Never write generated files to `data/raw/` or the project root.
- **Mistakes:** when an error occurs or a wrong approach is taken, log it in `mistakes.md` (skill `log-mistake`), including your own, and propose a rule if it could recur.

## Skills

Repeatable procedures, one Markdown file each, in `.claude/skills/<name>/SKILL.md`. Claude Code loads them on its own when the task matches; any other agent should open the file named below when the task comes up.

| Skill | Use when |
|---|---|
| `log-mistake` | an agent got something wrong (yours included) |
| `trace-number` | a number is about to go into the write-up or a message to the user |
| `design-hand-check` | the user is to check something by hand |
| `long-model-run` | a model run will take longer than ~15 minutes |
| `fresh-rerun` | the brief's fresh-session re-run, or any independent replication |
| `handover` | a work session ends, or the user says they will continue in a new chat |

## Working with this user

- Commit and push directly to `main`. No feature branches or PRs.
- The brief's model restrictions and OpenCode setup steps are for students without Claude Code. They don't apply here.
- Don't start long model runs unless the user asks. The user prefers work that doesn't load the laptop.
- Never show the user a model label for an item they are checking blind before they are done.
- API keys go only in `.env`, which is git-ignored.
