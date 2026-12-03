# Reflection: working with an AI agent on a data analysis

**What I did.** I tested whether LLM "synthetic passengers" can stand in for real ones: 3,000 Skytrax reviewers each got a digital twin, a local `llama3.1:8b` that knew the reviewer's trip but not how it went. The answer was no: the twins pull every rating towards 6, so they are too high on average and far too uniform, and they rank airlines only moderately. Claude Code was my coding agent: I set the question and the rules that would reject each hypothesis before any model answered; it wrote and ran the code; I checked its work by hand at six points.

**What went wrong, and why.** I logged 19 agent mistakes in `mistakes.md` and sorted them into six types, from most to least frequent:
- **Silent wrong results (6).** Code ran without an error and gave output that looked plausible but was wrong, for example a matching rule that linked places with the same name, or an extraction prompt that gave valid answers that were mostly defaults. These are the most dangerous, because nothing tells you to look.
- **Environment and state (4).** The setup changed things behind the agent's back: cloud sync broke or emptied files, and an app restart killed a long run.
- **Cost not weighed (3).** The agent added or started work without saying what it would cost: scope creep, where the plan grew far beyond what I could check before the deadline; a hand task for me that would have taken hours; and a run of several hours on my laptop started without asking me.
- **Claims that didn't match the code (3).** The agent described its own pipeline as it *should* be rather than as it was: what a script did, what a prompt contained, where a file came from.
- **Wrong format for me (2).** Files it gave me broke in my own tools, such as a CSV that Excel cut apart.
- **A crash (1).** Code stopped with an error; this was the easiest kind to fix.

Behind most of these is one pattern: the agent optimised what it could see (a finished run, valid output, a match rate) instead of what was true or what my time was worth. It never noticed on its own when the cost to me was too high; I caught all three of those mistakes.

**What helped.** Making sure the agent and I worked from the same written state, in every session:
- **A handover file**, updated at the end of every session: where we stood, the professor's answers, what waited on whom, the next steps. Every new chat read it first, so nothing was lost when a chat ended or got compacted. I deleted it at hand-in, because the work is done.
- **Skills** for procedures that must be done the same way every time, loaded only when needed: `log-mistake` (every error written down and typed), `trace-number` (every number traced to its file and recomputed), `design-hand-check` (a hand task sized in minutes before I get it), `long-model-run` and `fresh-rerun`. Most grew out of a mistake via a rule in `AGENTS.md`, which went from six starter rules to thirteen.
- **A to-do list** towards the end, where we decided together what still had to be done for the hand-in and in which order, and I approved each step before it started. Once every item was done, I deleted it too.

The independent re-run also mattered: a fresh session redid the analysis from the plan alone and found the one bug my own checks had missed, because they all re-used the same code.

**What this means for working with an agent next time.**
1. Keep a handover file from day one, update it at the end of every session, and start every new chat by reading it.
2. Turn every repeated procedure into a skill and every repeated mistake into a rule, so the lesson is there in the next session.
3. Plan the work in a shared to-do list and go step by step, with my OK before each step.
4. Ask for the cost (scope, my minutes, laptop hours) before anything is added or started; the agent will not weigh my time for me.
5. Don't take the agent's word for it. A high match rate or a finished run doesn't mean the result is right, so look at a sample of what was actually produced. When it explains what its code does, read the code. And to confirm a number, compute it a second time with separate code, because re-running the same code repeats the same bug.

The agent was fast and mostly right, but I only know that because the project was built so that its errors would show.
