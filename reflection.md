# Reflection: working with an AI agent on a data analysis

**What I did.** I tested whether LLM "synthetic passengers" can replace real ones: 3,000 Skytrax reviewers each got a digital twin (local `llama3.1:8b`) that knew the trip but not how it went. They can't: the twins pull every rating towards 6, too high and far too uniform, and rank airlines only moderately. Claude Code was my coding agent: I set the question, the rejection rules and the taxonomy (`taxonomy.json`, every allowed category, frozen before any model answered) up front; it wrote and ran the code, I checked its work by hand at six points.

**What went wrong, and why.** I logged 19 agent mistakes in `mistakes.md`, in six types:
- **Silent wrong results (6):** code ran and gave plausible but wrong output, e.g. places matched by name only, or valid answers that were mostly defaults. Most dangerous: nothing tells you to look.
- **Environment and state (4):** cloud sync broke or emptied files; an app restart killed a long run.
- **Cost not weighed (3):** scope creep (a plan I could never check by the deadline), an hours-long hand task for me, a multi-hour run on my laptop started without asking.
- **Claims not matching the code (3):** the agent described its pipeline as it *should* be, not as it was (what a script did, what a prompt said, where a file came from).
- **Wrong format for me (2):** files that broke in my tools, e.g. a CSV that Excel cut apart.
- **A crash (1):** the easiest kind to fix.

The pattern: the agent optimised what it could see (a finished run, valid output, a match rate), not what was true or what my time was worth. I caught all three cost mistakes; it caught none.

**What helped.** The agent and I worked from the same written state in every session:
- **A handover file**, updated each session (state, who waits on whom, next steps) and read first by every new chat, so nothing was lost when a chat ended or was compacted. Deleted at the end, as the work was done.
- **Skills** for procedures done the same way every time, loaded only when needed: `log-mistake`, `trace-number` (every number traced and recomputed), `design-hand-check` (hand tasks sized in minutes first), `long-model-run`, `fresh-rerun`. Most grew from a mistake via a rule in `AGENTS.md` (6 starter rules became 13).
- **A to-do list** at the end: we decided together what was left and in which order, I approved each step, and deleted the list once all was done.
- **An independent re-run:** a fresh session redid the analysis from the plan alone and found the one bug my checks missed, because they all re-used the same code.

**What this means for working with an agent next time.**
1. Keep a handover file from day one, update it every session, and read it at the start of every new chat.
2. Turn repeated procedures into skills and repeated mistakes into rules, so lessons reach the next session.
3. Plan in a shared to-do list and go step by step, with my OK before each step.
4. Ask for the cost (scope, my minutes, laptop hours) before anything is added or started; the agent won't weigh my time.
5. Don't take the agent's word for it: a finished run or high match rate doesn't make a result right, so look at a sample of the output; read the code it describes; confirm numbers with separate code, since re-running the same code repeats its bugs.

The agent was fast and mostly right, but I only know that because the project was built so that its errors would show.
