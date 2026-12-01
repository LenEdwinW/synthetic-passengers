---
name: design-hand-check
description: Designs a check that the user does by hand (labels, a sample to compare against a source, a recomputation) - sizes it in minutes first, proposes the smallest version that still tests the output, keeps it blind, and delivers it as .xlsx. Use before giving the user any manual verification task.
---

# design-hand-check

**Where it comes from.** Grew out of logged mistakes: M7 (a 2–3 h labelling task the user couldn't do carefully) → AGENTS.md rule 8; M6 and M10 (CSVs that broke in the user's Excel) → rule 9; M11 (a wrong instruction for a hand check) → step 6 below.

Verification (20%) needs evidence that the agent's output was **tested rather than accepted**. A check only counts if the user can actually do it carefully. In this project a 2–3 h labelling task was dropped as soon as the user opened it (M7), and a CSV broke in Excel (M6).

## Steps

1. **Say what it tests.** One sentence: which output, against what outside truth (a source website, the raw file, the user's own judgement).
2. **Size it before building it.** Number of items, words to read, estimated minutes (~15 s per short passage, ~1 min per full review, ~1 min per lookup). Show the user the estimate.
3. **Make it as small as possible:**
   - Check where the output is uncertain: disagreements between two coders, rare categories, extreme values. Sample the rest.
   - Show the shortest piece that is enough to decide (the quoted sentence ±1, not the whole document), with the full text one click away.
   - Fix the sample with a seed.
4. **Keep it blind.** The user never sees the agent's or model's answer, which coder said what, or why an item was picked. Mix item types. Keep the key in a separate file the user doesn't open (`*_key.csv`).
5. **Build it as `.xlsx`** (AGENTS.md rule 9; also any file the user only reads in Excel, with only the columns the task needs): one row per item, a dropdown with the allowed codes (from `docs/definitions/taxonomy.json`), a `note` column, wrapped text, frozen header. Write it to `data/derived/`.
6. **Write the instructions** into `docs/verification/hand_checks.md`: file, rules to follow, what not to open, where to save the result. Define every number the user is to check from the line of code that computes it, not from what seems natural (M11, rule 13). The result is original data, so it is saved to **`data/raw/`** (scripts overwrite `data/derived/`).
7. **Ask for approval** of the size and the design (rule 8) before the user starts.
8. **Afterwards:** validate the returned file (every row filled, allowed codes, IDs match the key), score it with a script that writes to `results/`, and record the result line in `docs/verification/hand_checks.md`.
