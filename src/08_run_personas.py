"""08_run_personas.py: send the persona prompts to the local model (plan.md §5.4-5.5).

Input   data/derived/prompts.jsonl (07_make_personas.py), data/derived/sample.csv (for the pilot report)
Output  data/derived/synthetic.csv                  raw_row, level, overall, recommended, reason, valid
        results/08_run_personas/pilot_report.md     (with --pilot) parsing, speed, spread vs. real
        (every call is logged in data/derived/model_calls.jsonl by llm_log.py)

Run from the project root:
  uv run python src/08_run_personas.py --pilot 50     50 random L2 prompts (seed 20595)
  uv run python src/08_run_personas.py                all prompts (pilot calls are reused from the cache)

Settings: llama3.1:8b, temperature 0.8 (plan.md §5.4, confirmed 2026-11-18), seed = raw_row (same seed for L2
and L3 of the same review, so the two levels differ only in the prompt), JSON schema output.
"""

import argparse
import json
import time
from pathlib import Path

import pandas as pd

from llm_log import LLM

PROMPTS = Path("data/derived/prompts.jsonl")
SAMPLE = Path("data/derived/sample.csv")
OUT_CSV = Path("data/derived/synthetic.csv")
OUT = Path("results/08_run_personas")
SEED = 20595
TEMPERATURE = 0.8
SCHEMA = {"type": "object", "required": ["reason", "overall", "recommended"],
          "properties": {"reason": {"type": "string"},
                         "overall": {"type": "integer", "enum": list(range(1, 11))},
                         "recommended": {"type": "boolean"}}}


def valid(a):
    return (isinstance(a, dict) and isinstance(a.get("overall"), int) and 1 <= a["overall"] <= 10
            and isinstance(a.get("recommended"), bool))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", type=int, default=0)
    args = ap.parse_args()

    prompts = pd.read_json(PROMPTS, lines=True)
    print(f"[load] prompts.jsonl: {len(prompts):,} prompts ({prompts.level.value_counts().to_dict()})")
    if args.pilot:
        n = len(prompts)
        prompts = prompts[prompts.level == "L2"].sample(args.pilot, random_state=SEED)
        print(f"[pilot] {n:,} -> {len(prompts):,} prompts: random L2 pilot")

    llm = LLM()
    rows, t0 = [], time.time()
    for i, p in enumerate(prompts.itertuples(index=False), 1):
        ans, rec = llm.ask(purpose=f"persona_{p.level}_{p.prompt_version}", item_id=int(p.raw_row),
                           system=p.system, prompt=p.prompt, schema=SCHEMA,
                           temperature=TEMPERATURE, seed=int(p.seed))
        ok = valid(ans)
        rows.append({"raw_row": p.raw_row, "level": p.level, "overall": ans["overall"] if ok else None,
                     "recommended": ans["recommended"] if ok else None,
                     "reason": ans.get("reason") if ok else None, "valid": ok, "seconds": rec["seconds"]})
        if i % 100 == 0 or i == len(prompts):
            el = time.time() - t0
            print(f"  {i:,}/{len(prompts):,}, {llm.sent} sent, {llm.cached} cached, {el / 60:.1f} min, "
                  f"~{el / i * (len(prompts) - i) / 60:.0f} min left", flush=True)
    out = pd.DataFrame(rows)

    if not args.pilot:
        out.drop(columns="seconds").to_csv(OUT_CSV, index=False)
        print(f"wrote {OUT_CSV}: {len(out):,} rows, {out.valid.mean():.1%} valid")
        return

    # Pilot report
    OUT.mkdir(parents=True, exist_ok=True)
    real = pd.read_csv(SAMPLE, usecols=["raw_row", "overall_rating", "recommended", "seat_type"]
                       ).rename(columns={"recommended": "real_recommended"})
    m = out.merge(real, on="raw_row")
    v = m[m.valid]
    sent = out[out.seconds > 0]
    dist = pd.DataFrame({"synthetic": v["overall"].value_counts(), "real": v["overall_rating"].value_counts()}
                        ).reindex(range(1, 11)).fillna(0).astype(int)
    dist.index.name = "rating"
    dist.to_csv(OUT / "pilot_distribution.csv")
    m.to_csv(OUT / "pilot_pairs.csv", index=False)
    md = f"""# Pilot: {len(out)} random L2 personas

Made by `src/08_run_personas.py --pilot {args.pilot}` (llama3.1:8b, temperature {TEMPERATURE}, seed = raw_row).
This is a check of the pipeline, **not a result**: 50 reviews are too few for any conclusion.

- **Valid answers:** {out.valid.sum()} of {len(out)}.
- **Speed:** {sent.seconds.mean():.1f} s per call on average (while the behaviour extraction was running at the same time).
- **Overall rating, synthetic vs. real (same 50 passengers):**
  - mean {v.overall.mean():.2f} vs. {v.overall_rating.mean():.2f}
  - SD {v.overall.std():.2f} vs. {v.overall_rating.std():.2f}
  - distinct values used: {v.overall.nunique()} vs. {v.overall_rating.nunique()}
- **Recommend:** {v.recommended.astype(bool).mean():.0%} synthetic vs. {(v.real_recommended == 'yes').mean():.0%} real.

| Rating | Synthetic | Real |
|---|---|---|
""" + "\n".join(f"| {k} | {r.synthetic} | {r.real} |" for k, r in dist.iterrows()) + """

## Five example answers

""" + "\n".join(f"- real {int(x.overall_rating)}, synthetic {x.overall}: \"{x.reason}\"" for x in v.head(5).itertuples())
    (OUT / "pilot_report.md").write_text(md + "\n")
    print(md)


if __name__ == "__main__":
    main()
