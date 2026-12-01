---
name: long-model-run
description: Prepares, starts and monitors a model run that takes longer than ~15 minutes (persona answers, behaviour extraction, src/run_model_pipeline.sh) - pre-flight checks, starting it outside the agent's app, checking the log early, resuming from the cache. Use whenever a long Ollama run is about to start or has stopped.
---

# long-model-run

**Where it comes from.** Grew out of logged mistakes: M9 (the overnight run killed by an app restart, an empty log) and M2 (OneDrive conflict copies) → AGENTS.md rule 11. Sharpened by M12 (20 duplicate keys in the cache) and M15 (a 3-hour run started without asking → rule 8).

On 2026-11-19 the overnight run was killed at 01:41 by a restart of the agent's own app, the log was empty because of buffered output, and OneDrive made a conflict copy of the call log (M9). Every finished call was safe in the cache, which is why runs are built to resume.

**Only start a long run when the user has asked for it** (AGENTS.md). On 2026-11-12 the agent started a 3-hour extraction on its own and the user had to stop it (M15). Before asking, tell the user the estimate from step 6 below and what it does to their laptop (kept awake, busy for hours).

## Before the start (agent checks, report each as ok / not ok)

1. Ollama answers: `curl -s localhost:11434/api/version`.
2. The model digest is the one in `plan.md` §5.4: `ollama list` shows `llama3.1:8b  46e0c10c039e`.
3. On AC power: `pmset -g batt`.
4. The cache is whole: every line of `data/derived/model_calls.jsonl` parses, keys are unique (except 20 known duplicates from the UI, M12, with identical answers), and there is no OneDrive conflict copy (`ls data/derived | grep " 2"`). If there is one, merge records missing from the main file back in (back up both first), then delete the copy.
5. Inputs the run depends on exist (e.g. `results/06_check_behaviour/kept_traits.csv`; AGENTS.md rule 10).
6. Estimate the time from the cache: calls still to do × measured seconds per call (from the `seconds` field of recent calls).

## The user starts it

- Pause OneDrive syncing (menu bar → Pause syncing → 24 h).
- Open the **macOS Terminal app** (not the agent's terminal panel) and run, from the project root: `bash src/run_model_pipeline.sh`. It keeps the Mac awake (`caffeinate`) and logs unbuffered to `data/derived/logs/`.

## After a few minutes (agent)

- Read the newest log in `data/derived/logs/`: the step has started and progress lines appear.
- Count new calls in the cache and compute the speed; update the time estimate for the user.

## If it stopped

1. Find out why before restarting: the end of the log (Python traceback?), `pmset -g log | grep -E "Sleep|caffeinate"`, the start time of the agent app (`ps -axo pid,lstart,comm | grep -i claude`).
2. Check the cache (step 4 above).
3. Restart with the same command. Cached calls are not sent again.
4. Log the cause (skill `log-mistake`) if it could happen again.

## After it finished

Check the log end to end, the invalid-answer counts per step, the leak and leakage checks, and read 10 example prompts and answers by hand before anyone looks at the results.
