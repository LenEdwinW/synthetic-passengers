---
name: trace-number
description: Traces a number to its source before it goes into the write-up, a report, a slide or a message to the user - finds the results/ file and the script that made it, recomputes it once independently, and cites both. Use for every headline number and every number in the final text.
---

# trace-number

**Where it comes from.** The brief's starter rule 3 (AGENTS.md rule 3) and the headline recomputation of `plan.md` §7.5. Sharpened by M14 (a bootstrap bug that re-running the same script could not reveal) → rule 12, the CI step below.

AGENTS.md rule 3: every number in a write-up comes from a file in `results/`, and the text names the script that made it. This skill makes that checkable.

## Steps

1. **Find the file.** Search `results/` for the number (`grep -rn "<value>" results/`, allowing for rounding). If it isn't in any file, stop: it may not be quoted. Make the script write it first.
2. **Find the script.** `results/<folder>/` is named after the script that wrote it (`results/09_compare/` comes from `src/09_compare.py`). Confirm in the script that it writes that file.
3. **Check it is current.** The results file must be newer than the script and its inputs (`ls -l`). If not, rerun the script before quoting.
4. **Recompute once, independently.** Don't call the script's own function. Recompute from the closest input file (usually `results/09_compare/pairs.csv` or a `data/derived/` file) in a few lines of pandas. Report both values. If they differ beyond rounding, stop and find out why (it may be a mistake: skill `log-mistake`). **Confidence intervals too** (AGENTS.md rule 12): reproduce them once with independent code (a short bootstrap of your own, or the fresh-session re-run); rerunning the script that made them proves nothing, because it repeats its bugs (M14).
5. **Cite it.** In the text: the number with its CI or n, then the source in brackets, e.g. `+1.76 points (95% CI +1.28 to +2.18; results/09_compare/metrics.csv, src/09_compare.py)`.
6. **Keep a list.** Add a row to `docs/verification/numbers_traced.md` (create it if missing; it is a hand-kept verification record like `docs/verification/hand_checks.md`, so it lives in `docs/`, not in `results/`): number, meaning, file, script, independent recomputation, date. The user's own recomputation in Excel (plan.md §7.5) goes in the same table.

## Don'ts

- Don't quote numbers from memory, a chat, or a terminal printout.
- Don't round differently from the file without saying so.
- Don't describe an association as an effect (rule 6).
