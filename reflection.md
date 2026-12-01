# Reflection: working with an AI agent on a data analysis

> **DRAFT by the agent (2026-11-30), from my notes and `mistakes.md`.** To do before hand-in: rewrite in my own voice, check it against the syllabus reflection points, keep it to one page, and delete this box.

**What I did.** I tested whether LLM "synthetic passengers" can stand in for real ones: 3,000 Skytrax reviewers each got a digital twin, a local `llama3.1:8b` that knew the reviewer's trip but not how it went. The answer was no: the twins pull every rating towards 6, so they are too high on average and far too uniform, and they rank airlines only moderately. Claude Code was my coding agent: I set the question and the rules that would reject each hypothesis before any model answered; it wrote and ran the code; I checked its work by hand at six points.

**What went wrong, and why.** I logged 19 agent mistakes (`mistakes.md`). The dangerous ones never crashed. An airport rule matched Athens, Greece to Athens, Georgia; an extraction prompt gave 100% valid JSON that was almost all wrong; a bootstrap bug made an interval too narrow and a claim too strong (M3, M5, M14). Behind them is one pattern: the agent optimised what it could see (a match rate, valid output, a finished run) instead of what was true. Two patterns surprised me more. The agent described its own pipeline as it *should* be, not as it was (M11, M13, M16). And it never noticed when it was using too much of my time or my laptop: a 2–3 hour labelling task, a plan grown to 15,000 model calls, a 3-hour run started without asking (M4, M7, M15). I caught all three, the agent none.

**What helped.** Structure, not trust. `AGENTS.md` is the agent's memory between sessions; it grew from six starter rules to thirteen, each new one from a logged mistake. Procedures moved into skills, loaded only when needed, because context is a budget: even connected tools like a Google Drive connector fill it before any work starts. The checks that worked were the ones the agent *had* to run, and above all an independent re-run: a fresh session that had never seen my results redid the analysis from the plan alone, matched 27 of 28 numbers, and found the one bug my own checks and my Excel recomputation missed, because they all re-used the same code.

**What this means for relying on an agent next time.**
1. Trust outputs, not rates: read what a rule matched, and check a sample against something outside the agent.
2. Re-running the same code proves nothing about its correctness; only independent code does (now rule 12).
3. Ask for the cost before anything is added or started; the agent will not weigh my time for me.
4. Treat the agent's descriptions of its own work as claims to verify, like any number (rule 13).
5. Write each lesson down where the next session will find it: a rule if it must always hold, a skill if it is a procedure.

The agent was fast and mostly right, but I only know that because the project was built so that its errors would show.

---
*Sources:* `mistakes.md` (M1–M19, error types, the chain mistake → rule → skill); `docs/verification/run_twice.md`; `results/13_compare_rerun/comparison.md`. Galiani, López & Sosa (2026) describe the same pattern: agents fix code that crashes, but only about half of the code that runs and gives a wrong answer. [USER: full reference from the brief's reading list.]
