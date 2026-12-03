---
name: log-mistake
description: Writes an entry in mistakes.md when an agent (including you) got something wrong in this project - a bug, a wrong method, a wrong claim, a broken run, a task badly designed for the user. Use as soon as the error is understood, before moving on.
---

# log-mistake

**Where it comes from.** The project's requirement to keep an error log, `mistakes.md`. The format was first done by hand in M1–M8; the skill fixed it on 2026-11-19. Sharpened by the error types of 2026-11-30 (a taxonomy of agent failures).

`mistakes.md` is the project's error analysis: *what went wrong, why, and what that implies for relying on the agent next time*. An honest entry about your own error is worth more than a clean record.

## Steps

1. **Find the next number.** Read the last `## M<n>` heading in `mistakes.md`; use `M<n+1>`.
2. **Get the facts before writing.** Which file, script, run or claim; the date; what the wrong output was. If you don't know the cause yet, find it first (logs, git history, a test). Don't guess.
3. **Append the entry** in exactly this shape:

```markdown
## M<n> (<YYYY-MM-DD>) <short title: what went wrong, not the fix>

- **What happened.** The concrete error and its effect, with numbers. Who made it: "I (Claude Code)", or the tool or user.
- **Cause.** Why it happened: the assumption that was wrong, not just the line of code.
- **How it was caught.** Who noticed, and by which check. "By the user" is a valid answer.
- **Fix.** What was changed, and how the fix was verified (re-run, comparison, sample).
- **Lesson.** One or two sentences that generalise beyond this case.
- **New rule?** Either "No: covered by AGENTS.md rule <k>" or a proposed rule in one sentence, in italics.
```

4. **Type it and count it.** Pick its one main type from the section "Error types" at the top of `mistakes.md` (A silent wrong result, B claim doesn't match the code or data, C cost not weighed, D wrong format for the human, E environment and state, F crash). Add a row to the overview table there (type, who caught it, what would have gone wrong) and update the counts line. If it leads to a rule or skill, add it to the table "From mistakes to rules and skills".
5. **Ask the user** where a proposed rule goes (`AGENTS.md` core rules, or nowhere). Never add a rule to `AGENTS.md` without their OK. When they agree, add it with its source in brackets, e.g. `(M9)`, and write "Adopted <date> as AGENTS.md rule <k>" into the entry.
6. Commit `mistakes.md` (and `AGENTS.md` if changed) and push to `main`.

## Don'ts

- Don't soften it ("a small issue"). Say what the wrong result would have been.
- Don't log only crashes. The dangerous mistakes are the ones that ran and gave a wrong answer.
- Don't rewrite old entries; add a note under them if something new is learned.
