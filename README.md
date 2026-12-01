# ✈️ Synthetic passengers vs. real passengers

**Individual AI Project · 20595 Business Analytics · Bocconi University · 2026**

> Can an airline ask an LLM instead of its passengers? Each of 3,000 real Skytrax reviewers gets a **digital twin**: a local LLM (`llama3.1:8b`) told the reviewer's own trip facts, then asked to rate that same flight. The twins' answers are compared with what the real passengers said, and an app lets anyone try a new product on the twins.

---

## 🖥️ The app: try a new product on the synthetic passengers

The project comes with an interactive app (Streamlit). Start it with **one command** and it opens in your browser:

```bash
uv run streamlit run src/10_app.py
```

| Tab | What you can do |
|---|---|
| 📊 **Results** | explore real vs. synthetic passengers in interactive charts: the rating distributions, the segment gaps, all 30 airlines side by side, and every hypothesis with its verdict |
| 🔍 **Why the twins fail** | ten reasons, from the research literature and from this study, each tied to this study's own numbers and marked as tested, seen, or not tested |
| 🧪 **Try a new product** | describe a product in one sentence (e.g. *"free high-speed Wi-Fi for the whole flight"*), pick which passengers should answer (airline, seat class, flight length, traveller type), and see how their twins' ratings and recommendations change, with a confidence interval, the real reviewers' ratings for scale, and a placebo benchmark; the answers can be downloaded as .xlsx |
| ℹ️ **About the study** | the data, the method and the limitations in plain words |

**How the product test works:** each twin has already answered once *without* the product. It is asked again with one added sentence, *"On this flight, the airline offered something new: …"*, with the same prompt and the same random seed otherwise, so the change in its answer comes from that sentence alone. A placebo check (`src/11_placebo.py`) tests whether the twins react to *what* the product is or just to hearing about something new. At least 30 twins are asked, because single answers are noisy.

**Needs:** the 📊, 🔍 and ℹ️ tabs work right after `uv sync`; the 🧪 product test also needs [Ollama](https://ollama.com) running with `llama3.1:8b` (30 twins take about 3–4 minutes on a laptop). The toolbar has a light/dark switch. Code: [`src/10_app.py`](src/10_app.py).

---

## 🗺️ Where to find each part of the hand-in

### 🎓 By grading axis

| Axis (weight) | What is marked | Where to find it |
|---|---|---|
| 📊 **Analysis** (50%) | the analysis fits the data and the question; the results are interpreted correctly | [`analysis.md`](analysis.md) §1 (question, theory, data, method, results, interpretation, limitations); [`plan.md`](plan.md) (hypotheses and the results that would reject them, fixed **before** any model answer); the code in [`src/`](src/) and every table and figure in [`results/`](results/) |
| 💭 **Reflection** (30%) | what went wrong, why, and what it implies for relying on the agent next time | [`reflection.md`](reflection.md) (one page); [`mistakes.md`](mistakes.md) (the error analysis: every mistake, its type, who caught it, and how it became a rule or a skill) |
| ✅ **Verification** (20%) | what was checked, how, and against what; evidence that the agent's output was tested, not accepted | [`analysis.md`](analysis.md) §3 (overview); the records in [`docs/verification/`](docs/verification/): the user's hand checks, every headline number traced, the analysis run twice and re-run blind, the check of the model run |

### 📬 By the four items the hand-in asks for

| Item | Where |
|---|---|
| 1. 🤖 **Code of the agents** | [`src/`](src/) (the pipeline and the agents inside it), [`AGENTS.md`](AGENTS.md) and [`.claude/skills/`](.claude/skills/) (the coding agent's instructions and skills), [`docs/agent_briefs/`](docs/agent_briefs/) (the instructions given to the two Claude sub-agents); see [§ The agents](#-the-agents) |
| 2. 📖 **README** | this page |
| 3. 🐞 **Error analysis** | [`mistakes.md`](mistakes.md) |
| 4. 💭 **Reflection** | [`reflection.md`](reflection.md) |

Plus 🖥️ the **app**, [`src/10_app.py`](src/10_app.py) (see the top of this page).

---

## 🤖 The agents

**1. The coding agent: Claude Code**, which wrote and ran this project with the user. What makes it behave the same way in every session:
- 📜 [`AGENTS.md`](AGENTS.md): the single instruction file, loaded at the start of every session (`CLAUDE.md` only imports it). 13 rules: the brief's six starter rules, and rules 7–13, each added after a logged mistake.
- 🧰 [`.claude/skills/`](.claude/skills/): six skills, loaded only when their task comes up (`log-mistake`, `trace-number`, `design-hand-check`, `long-model-run`, `fresh-rerun`, `handover`). Each names at its top the mistake or requirement it grew from; the chain mistake → rule → skill is in [`mistakes.md`](mistakes.md). OpenCode reads `.claude/skills/` too.

**2. The agents inside the code.** Each is a model with one job, fixed instructions and a fixed output format; every call is logged and cached by [`src/llm_log.py`](src/llm_log.py) (prompt, answer, model, digest, seed, temperature).

| Agent | Model | Job | Code |
|---|---|---|---|
| 🏷️ Behaviour labeller | `llama3.1:8b`, temperature 0 | codes 3 pre-flight behaviours from the review text; the codebook is its instructions, the taxonomy its only allowed answers, and every code needs a verbatim quote | [`05_extract_behaviour.py`](src/05_extract_behaviour.py) |
| 🕵️ Blind second coder | Claude, a sub-agent with its own context | codes the same 200 check reviews without seeing the first coder's labels | [`docs/agent_briefs/second_coder.md`](docs/agent_briefs/second_coder.md) |
| 🧑‍✈️ Synthetic passengers (twins) | `llama3.1:8b`, temperature 0.8, one seed per review | one twin per real reviewer rates the flight 1–10, says whether it would recommend the airline, and gives a reason | [`07_make_personas.py`](src/07_make_personas.py), [`08_run_personas.py`](src/08_run_personas.py) |
| 🧪 Product tester | `llama3.1:8b` | re-asks the same twins with one new product added (exploratory; with a placebo check) | [`10_app.py`](src/10_app.py), [`11_placebo.py`](src/11_placebo.py) |
| 🔁 Fresh-session analyst | Claude Code, a new session with no memory | redid the whole analysis from `plan.md` alone, blind to the results, and listed its own choices | [`docs/agent_briefs/blind_rerun.md`](docs/agent_briefs/blind_rerun.md) → [`12_fresh_rerun.py`](src/12_fresh_rerun.py) |

**♻️ What generalises beyond airlines:** the twin design (copy a real respondent's facts, never invent demographics), the labeller with codebook + taxonomy + verbatim evidence, `llm_log.py` (log and cache any model call), and the rules and skills, which are about how to work with an agent, not about airlines.

---

## 🚀 How to run it

**Requirements:** macOS/Linux, [uv](https://docs.astral.sh/uv/) (it installs Python 3.14 and the exact package versions from `uv.lock`). [Ollama](https://ollama.com) only for the model steps.

```bash
git clone https://github.com/LenEdwinW/business-analytics-analysis.git
cd business-analytics-analysis
uv sync                                    # exact package versions from uv.lock
```

### ① Rerun the analysis from the stored model answers (no model needed, minutes)

All model answers are in the repo (`data/derived/model_calls.jsonl`, `synthetic.csv`, `behaviour.csv`), so every number can be rebuilt without running a model:

```bash
uv run python src/01_clean_reviews.py      # cleaning: 64,740 -> 64,540 reviews
uv run python src/02_add_haul.py           # route distances
uv run python src/03_describe.py           # data report
uv run python src/04_sample.py             # the 3,000-review sample (seed 20595)
uv run python src/06_check_behaviour.py    # behaviour labels vs. the checked truth (kappa)
uv run python src/07_make_personas.py      # the twins' prompts + leak check
uv run python src/09_compare.py            # H1-H5 with bootstrap CIs  -> results/09_compare/
uv run python src/13_compare_rerun.py      # first run vs. the blind re-run
```

Expected: every file in `results/` comes out identical to the committed one (Excel files: same cell values). Tested on 2026-11-30 step by step in this folder and on a fresh clone from GitHub, and again after the clean-up of 2026-12-01 ([`docs/verification/run_twice.md`](docs/verification/run_twice.md)).

### ② Replay the model steps from the cache (Ollama running, minutes)

```bash
ollama pull llama3.1:8b                    # digest must start with 46e0c10c039e (ollama list)
uv run python src/05_extract_behaviour.py  # every answer comes from the log: "0 sent"
uv run python src/08_run_personas.py       # every answer comes from the log: "0 sent"
```

### ③ Re-run the model yourself (Ollama, ~7–8 hours)

`llm_log.py` stops if the installed model is not the exact version used here (digest `46e0c10c039e`), so a different version can never mix with the stored answers. To re-run with your own version, allow it explicitly; every call is then sent again and logged next to the old ones:

```bash
LLM_ALLOW_OTHER_DIGEST=1 bash src/run_model_pipeline.sh    # 07 -> 08 (L2) -> 05 -> 06 -> 07 -> 08 (L3) -> 09
```

Start it in a normal terminal, with the computer plugged in (it keeps the Mac awake). On other hardware or another model build, the answers will differ one by one; the metrics should be close, not identical. The blind second coder (Claude) is not re-run by script: its labels are stored in `data/derived/second_coder/`.

### 🖥️ The app

```bash
uv run streamlit run src/10_app.py         # see § The app at the top
```

---

## 📁 Every file

```
my-analysis/
├── README.md            📖 this page
├── plan.md              📐 question, hypotheses, rejection rules (fixed before any model answer), design, decision log
├── analysis.md          📊 the report: analysis (§1) and verification (§3); §2 points to the reflection
├── reflection.md        💭 the one-page reflection
├── mistakes.md          🐞 error analysis: 19 agent mistakes, error types, mistake → rule → skill
├── AGENTS.md            📜 the instruction file for any AI agent (CLAUDE.md only imports it)
├── CLAUDE.md               one line: @AGENTS.md
├── .claude/skills/      🧰 six skills, one SKILL.md each
│
├── docs/                ✍️ written by hand (with the agent)
│   ├── definitions/        read by the scripts and the agents (frozen v1.0, moved here unchanged on 1 Dec)
│   │   ├── taxonomy.json      every category and its allowed codes
│   │   └── codebook.md        labelling rules for the 3 behaviours (definition, examples, what not to code)
│   ├── verification/       the evidence for the verification axis
│   │   ├── hand_checks.md     the user's six hand checks: what, against what, result
│   │   ├── numbers_traced.md  every headline number: file, script, independent recomputation
│   │   ├── run_twice.md       the analysis run twice (step by step, and by an agent alone) + choices made without asking
│   │   └── model_run_check.md checks of the overnight model run (log, invalid answers, leaks, 10 calls read)
│   ├── agent_briefs/       the instructions given to the two Claude sub-agents, exactly as they got them
│   │   ├── second_coder.md    the blind second coder (200 check reviews)
│   │   └── blind_rerun.md     the blind fresh-session re-run of the analysis
│   └── handover.md         the agent's memory between chats (removed at hand-in)
│
├── data/
│   ├── README.md           every file and column, the cleaning rules, and the ontology (things, relations, rules)
│   ├── raw/                original files, never edited (Skytrax reviews, airports, the user's filled check sheets)
│   └── derived/            everything the scripts make; the model log model_calls.jsonl (every model call, including app tests)
│
├── src/                 🐍 one script per step, numbered in run order
│   ├── 01_clean_reviews.py    raw reviews -> reviews_clean.csv (64,740 -> 64,540 reviews)
│   ├── 02_add_haul.py         route distances and haul via OurAirports
│   ├── 03_describe.py         first data report (describes only)
│   ├── 04_sample.py           30 airlines x 100 reviews; the 200 check reviews
│   ├── 05_extract_behaviour.py  the behaviour labeller (local model)
│   ├── 06_check_behaviour.py  blind check sheet; model vs. checked truth (kappa); leakage regression
│   ├── 07_make_personas.py    the twins' prompts (L2, L3) + automatic leak check
│   ├── 08_run_personas.py     the twins answer (local model)
│   ├── 09_compare.py          the analysis: H1-H5, bootstrap CIs, figures
│   ├── 10_app.py              optional Streamlit app
│   ├── 11_placebo.py          exploratory: placebo test of the app's product test
│   ├── 12_fresh_rerun.py      written by the blind fresh session
│   ├── 13_compare_rerun.py    first run vs. fresh re-run
│   ├── 14_check_placebo.py    independent check of the placebo CIs (AGENTS.md rule 12)
│   ├── ── helpers, unnumbered because they are not steps of the pipeline ──
│   ├── llm_log.py             used by 05, 08, 10, 11: the only way a script calls a model; logs and caches every call
│   ├── check_identical.py     used once for the run twice: compares a re-run's outputs with the first run's
│   └── run_model_pipeline.sh  runs every model step and the analysis in one go (~7–8 h)
│
├── results/             📊 tables and figures; one folder per script, named like the script
├── pyproject.toml, uv.lock, .python-version   exact environment (Python 3.14)
├── .streamlit/config.toml                     the app's colours (light and dark)
└── .gitattributes, .gitignore                 data stored byte for byte; the virtual environment and secrets kept out
```

---

## 📚 Data and licences

- **Reviews:** Mendeley, "Airline Travel Reviews Data (Skytrax)", 64,740 reviews of 109 airlines, 2015–2025, **CC BY 4.0**. No reviewer names, ages or countries.
- **Airports:** [OurAirports](https://ourairports.com/data/), public domain.
- **Model:** Meta `llama3.1:8b` (Llama 3.1 Community Licence), run locally through Ollama: the twins and the behaviour labeller never sent data anywhere. The blind second coder and the coding agent (Claude) did read review texts.

*Built with Claude Code as the coding agent; every agent mistake is in [`mistakes.md`](mistakes.md).*
