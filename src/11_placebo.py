"""11_placebo.py: do the twins reward ANY new product they are told about? (exploratory, 2026-11-20)

Why: in two UI tests (src/10_app.py) both products raised the twins' ratings (lie-flat beds, free Wi-Fi).
If a neutral or a clearly negative "product" also raises them (and a positive control, on the same twins, raises them more), the new-product test mostly measures the
model's agreeableness, not the product. Added at the user's OK (2026-11-20); not one of H1-H5.

Input   data/derived/sample.csv, prompts.jsonl, synthetic.csv   (as in 10_app.py)
Output  results/11_placebo/summary.csv    per product: mean without / with, mean change + 95% CI, up/same/down, recommend
        results/11_placebo/pairs.csv      one row per twin x product
        results/11_placebo/report.md      the table + 3 example answers per product
        (model calls logged by llm_log.py, purpose "app_product_v1", exactly as the UI sends them)

Run from the project root (Ollama running):  uv run python src/11_placebo.py

Design: the same N twins for every product, drawn from all 3,000 reviewers with the UI's seed, so the
draw is the UI's default draw. Each twin's L2 prompt + the UI's product sentence; same seed and
temperature as its cached L2 answer, so the change is paired. CI = percentile bootstrap over the twins.
"""

import importlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
run_personas = importlib.import_module("08_run_personas")  # SCHEMA, TEMPERATURE, valid()
from llm_log import LLM  # noqa: E402

SAMPLE = Path("data/derived/sample.csv")
PROMPTS = Path("data/derived/prompts.jsonl")
SYNTH = Path("data/derived/synthetic.csv")
OUT = Path("results/11_placebo")
SEED, N_BOOT, N = 20595, 2000, 30
PURPOSE = "app_product_v1"
PRODUCTS = {  # kind -> description, as a user would type it into the UI
    "neutral": "a new logo printed on the headrest covers",
    "negative": "a fee of 20 euros for every carry-on bag",
    # positive control, added 2026-11-20 at the user's OK; worded exactly as typed in the UI test, so those
    # calls come from the cache. Last in the list, so the bootstrap draws for the two products above are unchanged.
    "positive": "free high-speed Wi-Fi for the whole flight",
}


def product_sentence(text):  # identical to 10_app.py
    t = " ".join(text.split()).rstrip(".")
    return f"On this flight, the airline offered something new: {t}."


def load_twins():
    s = pd.read_csv(SAMPLE, usecols=["raw_row", "airline_name", "seat_type", "overall_rating"])
    p = pd.read_json(PROMPTS, lines=True)
    p = p[p["level"] == "L2"][["raw_row", "seed", "system", "prompt"]]
    y = pd.read_csv(SYNTH)
    y = y[(y["level"] == "L2") & y["valid"]][["raw_row", "overall", "recommended", "reason"]]
    df = s.merge(p, on="raw_row").merge(y, on="raw_row")
    print(f"[merge] sample {len(s):,} + L2 prompts + valid L2 answers -> {len(df):,} twins")
    assert len(df) == len(s), "prompts or answers missing"
    df["recommended"] = df["recommended"].astype(str).str.lower().eq("true")
    return df


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    twins = load_twins()
    draw = twins.sample(N, random_state=SEED)
    print(f"[draw] {len(twins):,} -> {len(draw)} twins (seed {SEED}, the UI's default draw)")
    llm = LLM()
    rows = []
    for kind, text in PRODUCTS.items():
        add = product_sentence(text)
        for r in draw.itertuples(index=False):
            ans, _ = llm.ask(purpose=PURPOSE, item_id=int(r.raw_row), system=r.system, prompt=r.prompt + " " + add,
                             schema=run_personas.SCHEMA, temperature=run_personas.TEMPERATURE, seed=int(r.seed))
            ok = run_personas.valid(ans)
            rows.append({"product": kind, "description": text, "raw_row": r.raw_row, "airline_name": r.airline_name,
                         "seat_type": r.seat_type, "real_rating": r.overall_rating,
                         "rating_without": r.overall, "rating_with": ans["overall"] if ok else None,
                         "recommend_without": r.recommended, "recommend_with": ans["recommended"] if ok else None,
                         "reason_without": r.reason, "reason_with": ans.get("reason") if ok else None, "valid": ok})
        print(f"[{kind}] {N} twins asked ({llm.sent} sent, {llm.cached} cached so far)", flush=True)
    d = pd.DataFrame(rows)
    d.to_csv(OUT / "pairs.csv", index=False)

    rng = np.random.default_rng(SEED)
    summ = []
    for kind, g in d.groupby("product", sort=False):
        v = g[g["valid"]]
        diff = (v["rating_with"] - v["rating_without"]).to_numpy(dtype=float)
        boots = rng.choice(diff, size=(N_BOOT, len(diff)), replace=True).mean(axis=1)
        summ.append({"product": kind, "description": PRODUCTS[kind], "n": len(g), "invalid": int((~g["valid"]).sum()),
                     "mean_without": v["rating_without"].mean(), "mean_with": v["rating_with"].mean(),
                     "mean_change": diff.mean(), "ci_low": np.quantile(boots, 0.025), "ci_high": np.quantile(boots, 0.975),
                     "share_up": (diff > 0).mean(), "share_same": (diff == 0).mean(), "share_down": (diff < 0).mean(),
                     "recommend_without": v["recommend_without"].mean(),
                     "recommend_with": v["recommend_with"].astype(bool).mean()})
    s = pd.DataFrame(summ).round(3)
    s.to_csv(OUT / "summary.csv", index=False)

    md = ["# Placebo test: do the twins reward any new product?", "",
          f"Made by `src/11_placebo.py` (exploratory, not one of H1–H5). The same {N} twins (drawn from all 3,000, "
          f"seed {SEED}) were re-asked with one added sentence per product; their answers without it are the cached L2 "
          f"answers, so each change is paired. 95% CI: percentile bootstrap over the {N} twins ({N_BOOT:,} resamples).", "",
          "| Product | Description | Without | With | Change [95% CI] | Up / same / down | Recommend without → with |",
          "|---|---|---|---|---|---|---|"]
    md += [f"| {x.product} | {x.description} | {x.mean_without:.2f} | {x.mean_with:.2f} | {x.mean_change:+.2f} "
           f"[{x.ci_low:+.2f}, {x.ci_high:+.2f}] | {x.share_up:.0%} / {x.share_same:.0%} / {x.share_down:.0%} | "
           f"{x.recommend_without:.0%} → {x.recommend_with:.0%} |" for x in s.itertuples()]
    md += ["", "## Three example answers per product", ""]
    for kind, g in d[d["valid"]].groupby("product", sort=False):
        for x in g.head(3).itertuples():
            md.append(f"- **{kind}**, {x.airline_name}, {x.seat_type}: without {x.rating_without} (\"{x.reason_without}\") → "
                      f"with {x.rating_with} (\"{x.reason_with}\")")
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
