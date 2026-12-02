# model_run_check.md: checks of the overnight run before anyone reads the results

Skill `long-model-run`, "After it finished". Run: `src/run_overnight.sh` (since 1 Dec `src/run_model_pipeline.sh`), started 2026-11-19 22:31 in the macOS Terminal app, finished 2026-11-20 02:23 (log `data/derived/logs/overnight_20261119_2231.log`). Checked by the agent on 2026-11-20.

## 1. Log, end to end

All 6 steps ran in order (L2 22:31–23:49, extraction 23:49–02:16, check 02:16, L3 02:16–02:22, analysis 02:22–02:23). No error or traceback. The only warnings are two `ResourceWarning: unclosed socket` lines at the end of each persona step (the Ollama connection not closed at exit; no effect on results). No OneDrive conflict copy of the cache.

## 2. Invalid answers per step (from `data/derived/model_calls.jsonl`)

| Calls | Number | Invalid JSON |
|---|---|---|
| L2 personas (`persona_L2_persona_v1`) | 3,000 | 0 |
| L3 personas (`persona_L3_persona_v1`) | 82 | 0 |
| Behaviour extraction (`behaviour_extraction_v4_gated`) | 1,821 | 0 |

The extraction sent 1,821 reviews; 1,179 of 3,000 had no cue word and were not sent (the cue gate, `results/05_extract_behaviour/summary.csv`). No retries were needed.

## 3. Leak and leakage checks

- **Leak check of the prompts** (`results/07_make_personas/leak_check.csv`): 0 of 3,000 L2 and 0 of 82 L3 prompts contain the review title, a 40-character piece of the review text, or a rating word. Confirmed by reading 10 prompts (below).
- **Leakage regression** (`results/06_check_behaviour/leakage.csv`): the kept traits add ΔR² = 0.0014 to the real rating beyond the L2 attributes (flag if > 0.1): not flagged.

## 4. Ten prompts and answers read by hand

8 random L2 and 2 random L3 calls (Python `random.seed(20595)`), read with the real rating next to them.

- **No leaks.** Each prompt holds only the trip facts (traveller type, airline, seat, route, month, haul, direct or stopover, aircraft; L3 adds "You hold elite status in a frequent-flyer programme").
- **Answers are well formed** and the reason matches the rating's tone. The reasons are invented and generic ("poor legroom in economy", "poor in-flight entertainment"); one invents a precise detail ("only one functional screen out of five").
- **Middle ratings with a negative reason.** 9 of the 10 answers do not recommend, mostly with a 4–7. Over all 3,000 L2 answers, 6 is the most common rating (1,264 = 42%), no answer is a 1 (the lowest is 2, 18 times), and 6 goes with "not recommended" in 1,216 of 1,264 cases. The real ratings of the same 3,000 reviews are U-shaped: 35.6% give a 1 (`results/09_compare/pairs.csv`, `overall_rating`). This is the mechanism behind H1 and H2, not a parsing error: in all 10 calls read, the parsed rating equals the number in the model's raw answer.
- **Fit to the real review is poor at the extremes:** a real 10 (SpiceJet, "a pleasant journey") got a 4; real 1s got 4–7.

## 5. A data issue found on the way (not fixed)

85 of the 3,000 L2 prompts have odd route text, carried over from how reviewers typed their route: airport codes in title case ("Paris Cdg", "New York Jfk", 3-letter codes like "Dxb To Cmn") and a few typos from the raw data ("San Vioa Lax"). The meaning stays clear in all examples read. Not fixed: changing the prompts now, after the answers are in, would be a change made after seeing results. Worth one sentence in the limitations.
