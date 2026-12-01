#!/usr/bin/env bash
# run_model_pipeline.sh: every model step and the analysis in one go, ~7-8 h on a laptop (plan.md §5.5; called
# run_overnight.sh until 2026-12-01, because it was first run overnight). Run from the project root:
#   bash src/run_model_pipeline.sh
# Order: L2 first, so H1-H4 are safe even if the night is too short. Every model call is cached in
# data/derived/model_calls.jsonl, so if the run stops, starting it again resumes where it stopped.
# Needs: Ollama running with llama3.1:8b, the Mac plugged in. caffeinate keeps it awake while this runs.
# Start it in the macOS Terminal app, NOT in the Claude app's terminal panel: an app restart (e.g. an
# update) kills the panel's processes (mistakes.md M9). Pause OneDrive syncing while it runs: OneDrive
# made a conflict copy of the call log mid-write on 2026-11-19 and one record went missing from it (M9).
# Log: data/derived/logs/model_run_<date>.log (the two runs of 18 and 19 Nov are named overnight_<date>.log) (unbuffered, so progress is visible while it runs)
set -euo pipefail
export PYTHONUNBUFFERED=1
mkdir -p data/derived/logs
LOG="data/derived/logs/model_run_$(date +%Y%m%d_%H%M).log"
exec > >(tee -a "$LOG") 2>&1
caffeinate -i -w $$ &

step() { echo; echo "=== $(date '+%H:%M:%S') $1"; }
curl -sf localhost:11434/api/version > /dev/null || { echo "Ollama is not running: start the Ollama app first"; exit 1; }
test -f results/06_check_behaviour/kept_traits.csv || { echo "run 06_check_behaviour.py (scoring) first"; exit 1; }

step "1/6 build L2 prompts (07; L2 only until behaviour.csv exists)"
uv run python src/07_make_personas.py
step "2/6 L2 personas, all 3,000 (08)"
uv run python src/08_run_personas.py
step "3/6 behaviour extraction, all 3,000 (05)"
uv run python src/05_extract_behaviour.py
step "4/6 behaviour check again, now with the leakage regression (06)"
uv run python src/06_check_behaviour.py
step "5/6 L3 prompts with the kept traits (07) and L3 personas (08; L2 answers come from the cache)"
uv run python src/07_make_personas.py
uv run python src/08_run_personas.py
step "6/6 analysis H1-H5 (09)"
uv run python src/09_compare.py
step "done. Log: $LOG"
