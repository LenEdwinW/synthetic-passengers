# Reflection: working with an AI agent on a data analysis

**What I did.** I tested whether LLM "synthetic passengers" can stand in for real ones: 3,000 Skytrax reviewers each got a digital twin, a local `llama3.1:8b` that knew the reviewer's trip but not how it went. The answer was no: the twins pull every rating towards 6, so they are too high on average and far too uniform, and they rank airlines only moderately. Claude Code was my coding agent: I set the question and the rules that would reject each hypothesis before any model answered; it wrote and ran the code; I checked its work by hand at six points.

**What went wrong, and why.** I logged 19 agent mistakes in `mistakes.md` and sorted them into six types. The most common were silent wrong results: code that ran and gave plausible output that was wrong. Next came problems with the environment (cloud sync, app restarts), and then cost not weighed: scope creep, where the plan grew far beyond what I could check before the deadline, long hand tasks for me, and long runs on my laptop started without asking me first. The agent also described its own pipeline as it *should* be rather than as it was, made files that broke in my tools, and crashed once. Behind most of these is one pattern: the agent optimised what it could see (a finished run, valid output, a match rate) instead of what was true or what my time was worth. It never noticed on its own when the cost to me was too high; I caught all three of those mistakes.

**What helped.** Making sure the agent and I worked from the same written state, in every session:
- **A handover file** (`docs/handover.md`), updated at the end of every session: where we stood, the professor's answers, what waited on whom, the next steps. Every new chat read it first, so nothing was lost when a chat ended or got compacted.
- **Skills** for procedures that must be done the same way every time, loaded only when needed: `log-mistake` (every error written down and typed), `trace-number` (every number traced to its file and recomputed), `design-hand-check` (a hand task sized in minutes before I get it), `long-model-run` and `fresh-rerun`. Most grew out of a mistake via a rule in `AGENTS.md`, which went from six starter rules to thirteen.
- **A to-do list** (`todo.md`) towards the end, where we decided together what still had to be done for the hand-in and in which order, and I approved each step before it started.

The independent re-run also mattered: a fresh session redid the analysis from the plan alone and found the one bug my own checks had missed, because they all re-used the same code.

**What this means for relying on an agent next time.**
1. Keep a handover file from day one, update it at the end of every session, and start every new chat by reading it.
2. Turn every repeated procedure into a skill and every repeated mistake into a rule, so the lesson is there in the next session.
3. Plan the work in a shared to-do list and go step by step, with my OK before each step.
4. Ask for the cost (scope, my minutes, laptop hours) before anything is added or started; the agent will not weigh my time for me.
5. Check outputs, not rates, and treat the agent's descriptions of its own work as claims to verify; only independent code proves a number.

The agent was fast and mostly right, but I only know that because the project was built so that its errors would show.

---
*Sources:* `mistakes.md` (M1–M19, error types, the chain mistake → rule → skill); `docs/verification/run_twice.md`; `results/13_compare_rerun/comparison.md`; `docs/handover.md` and `todo.md` were removed at hand-in and are in the git history. Galiani, López & Sosa (2026) describe the same pattern: agents fix code that crashes, but only about half of the code that runs and gives a wrong answer. [USER: full reference from the brief's reading list.]
