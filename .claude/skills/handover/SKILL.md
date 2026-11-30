---
name: handover
description: Updates docs/handover.md at the end of a work session so a fresh chat (or another agent) can continue without this conversation - current state, what changed, what waits on whom, the next steps. Use when a session ends, before a long break, or when the user says they will continue in a new chat.
---

# handover

**Where it comes from.** Not from a logged mistake: from the user's wish (2026-11-18) to continue in a new chat without losing what a long chat knew (the brief's "compaction: details get lost"). Sharpened by M16 → rule 13 (facts from files, not memory, step 1).

A chat's context is lost when the session ends or gets compacted. `docs/handover.md` is the memory that survives: AGENTS.md tells every new agent to read it first.

## Steps

1. **Collect the facts** from files, not from memory (AGENTS.md rule 13): `git log --oneline` since the last handover update, `git status`, `todo.md` while it exists (the ordered road to the hand-in), the newest log in `data/derived/logs/`, the last entries in `mistakes.md`, `plan.md` §13–14, `docs/hand_checks.md`, `docs/run_twice.md`.
2. **Update `docs/handover.md`**, keeping its sections:
   - the date in the title
   - *The project in five lines* (change only if the design changed)
   - *Pipeline and status*: one row per step, status `done` / `next` / `waiting on the user`, with the key number where there is one (e.g. "only loyalty_status kept, κ 0.73")
   - *What the user must do next* and *what the agent does next*, each as a short numbered list
   - open decisions, and who decides them
   - the professor's answers and anything still to ask him
   - *Rules that are easy to forget*
3. **Remove what is stale.** Finished items go; history belongs in `plan.md` §14 and `mistakes.md`, not here. Keep it to about one page.
4. **No numbers without a source**: name the `results/` file (skill `trace-number`).
5. If a fact in `AGENTS.md` § The project (scope, model, deadline) is now wrong, fix it too.
6. Commit and push to `main` with a message saying what changed.
