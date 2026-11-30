"""llm_log.py: the ONE way any script in this project calls a model (helper, not a pipeline step).

Every call is appended to data/derived/model_calls.jsonl with: time, purpose, item id, model name
and digest, parameters (temperature, seed), the JSON schema, the full prompt, the raw answer, the
parsed answer, token counts and duration (AGENTS.md rule 5; plan.md §5.4).

Cache: a call whose (model digest, prompt, schema, temperature, seed) was already logged is never
sent again; the logged answer is returned. So re-running a script reproduces exactly the same
answers, and an interrupted run continues where it stopped.
"""

import hashlib
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import ollama

LOG = Path("data/derived/model_calls.jsonl")
MODEL = "llama3.1:8b"
EXPECTED_DIGEST = "46e0c10c039e"  # plan.md §5.4; the run stops if the local model changed


def model_digest(model=MODEL):
    """The installed model's digest. Stops if it isn't the one in plan.md, unless LLM_ALLOW_OTHER_DIGEST=1.

    With another digest the cache keys differ, so no logged answer is reused: every call is sent again
    (a full re-run of the model, ~7-8 h), and the new answers are logged with the new digest next to the old.
    """
    m = [x for x in ollama.list().models if x.model == model]
    assert m, f"{model} is not installed in Ollama (run: ollama pull {model})"
    digest = m[0].digest
    if not digest.startswith(EXPECTED_DIGEST):
        msg = f"model digest {digest[:12]} != plan.md {EXPECTED_DIGEST}"
        assert os.environ.get("LLM_ALLOW_OTHER_DIGEST") == "1", (
            msg + ". To re-run the model with this version anyway (all calls are sent again, ~7-8 h), "
            "set LLM_ALLOW_OTHER_DIGEST=1 (README: 'Re-run the model yourself').")
        print(f"WARNING: {msg}; LLM_ALLOW_OTHER_DIGEST=1, so every call is sent to this model again", flush=True)
    return digest


def call_key(digest, system, prompt, schema, temperature, seed):
    blob = json.dumps([digest, system, prompt, schema, temperature, seed], sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()


def load_cache():
    cache = {}
    if LOG.exists():
        with LOG.open() as f:
            for line in f:
                rec = json.loads(line)
                cache[rec["key"]] = rec
    return cache


class LLM:
    def __init__(self, model=MODEL):
        self.model = model
        self.digest = model_digest(model)
        self.cache = load_cache()
        LOG.parent.mkdir(parents=True, exist_ok=True)
        self.sent = 0
        self.cached = 0

    def ask(self, *, purpose, item_id, system, prompt, schema, temperature, seed):
        """Return (parsed_answer_or_None, record). parsed is None if the answer isn't valid JSON."""
        key = call_key(self.digest, system, prompt, schema, temperature, seed)
        if key in self.cache:
            self.cached += 1
            rec = self.cache[key]
            return rec["parsed"], rec
        t0 = time.time()
        r = ollama.chat(model=self.model,
                        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
                        format=schema, options={"temperature": temperature, "seed": seed})
        raw = r.message.content
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            parsed = None
        rec = {"key": key, "time_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
               "purpose": purpose, "item_id": item_id, "model": self.model, "model_digest": self.digest,
               "ollama_model_reported": r.model, "temperature": temperature, "seed": seed,
               "schema": schema, "system": system, "prompt": prompt, "raw": raw, "parsed": parsed,
               "prompt_tokens": r.prompt_eval_count, "output_tokens": r.eval_count,
               "seconds": round(time.time() - t0, 2)}
        with LOG.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        self.cache[key] = rec
        self.sent += 1
        return parsed, rec
