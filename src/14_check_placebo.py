"""14_check_placebo.py: independent check of the placebo test's numbers (AGENTS.md rule 12, mistakes.md M14).

11_placebo.py made the three exploratory rating changes and their 95% CIs quoted in analysis.md §1.7. This
script recomputes them WITHOUT using 11's code or its pairs.csv:
  - the answers are rebuilt from the raw model log (data/derived/model_calls.jsonl): the answer WITH the
    product = the logged app_product_v1 call whose prompt ends in the product sentence; the answer WITHOUT
    = the logged persona_L2 call with the same review id (item_id). The 30 twins = the reviews that have a
    logged call for all three products.
  - the mean change, the up / same / down shares and the recommend shares are recomputed;
  - the CI is recomputed twice: (a) its own percentile bootstrap over the twins (2,000 resamples, a fresh
    numpy generator with seed 20595, so it need not match 11's draws digit for digit), (b) a paired t interval,
    a method that uses no resampling at all.
Input   data/derived/model_calls.jsonl, results/11_placebo/summary.csv (only to compare against)
Output  results/14_check_placebo/check.csv   per product: 11's value and this script's, for every number
        results/14_check_placebo/report.md   the same in words, plus the mention count below
        results/14_check_placebo/mentions.csv        EXPLORATORY (added 2026-12-01 after the user's app check):
                                                     how many twins name the product in their one-sentence reason,
                                                     with it and without it
        results/14_check_placebo/mentions_check.xlsx every reason with its keyword flag, to check the rule by hand
                                                     (AGENTS.md rules 7 and 9)

Run from the project root:  uv run python src/14_check_placebo.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

LOG = Path("data/derived/model_calls.jsonl")
FIRST = Path("results/11_placebo/summary.csv")
OUT = Path("results/14_check_placebo")
MENTION = {  # name: keywords that mean a reason names the product (case-insensitive regex)
    "neutral": r"logo|headrest",
    "negative": r"\bfee\b|carry-?on|euro",
    "positive": r"wi-?fi|internet",
}
PRODUCTS = {  # name: the sentence the product test appends (analysis.md §1.7)
    "neutral": "a new logo printed on the headrest covers.",
    "negative": "a fee of 20 euros for every carry-on bag.",
    "positive": "free high-speed Wi-Fi for the whole flight.",
}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    calls = [json.loads(line) for line in LOG.open()]
    l2 = {c["item_id"]: c["parsed"] for c in calls if c["purpose"] == "persona_L2_persona_v1"}
    with_ = {}
    for c in calls:
        if c["purpose"] != "app_product_v1":
            continue
        for name, sentence in PRODUCTS.items():
            if c["prompt"].endswith("something new: " + sentence):
                with_[(name, c["item_id"])] = c["parsed"]  # duplicates in the log are identical (M12)
    twins = sorted(set.intersection(*[{i for (n, i) in with_ if n == name} for name in PRODUCTS]))
    print(f"[twins] reviews with a logged answer for all 3 products: {len(twins)}")

    first = pd.read_csv(FIRST).set_index("product")
    rows, mentions, sheet = [], [], []
    for name in PRODUCTS:
        r_without = pd.Series([l2[i]["reason"] for i in twins])
        r_with = pd.Series([with_[(name, i)]["reason"] for i in twins])
        m_without = r_without.str.contains(MENTION[name], case=False, regex=True)
        m_with = r_with.str.contains(MENTION[name], case=False, regex=True)
        mentions.append({"product": name, "description": PRODUCTS[name].rstrip("."), "n": len(twins),
                         "mention_with": int(m_with.sum()), "mention_without": int(m_without.sum())})
        sheet += [{"product": name, "reason_without": a, "names_product_without": bool(x),
                   "reason_with": b, "names_product_with": bool(y)}
                  for a, x, b, y in zip(r_without, m_without, r_with, m_with)]
        d = pd.DataFrame([{"without": l2[i]["overall"], "with": with_[(name, i)]["overall"],
                           "rec_without": bool(l2[i]["recommended"]), "rec_with": bool(with_[(name, i)]["recommended"])}
                          for i in twins])
        ch = (d["with"] - d["without"]).to_numpy(dtype=float)
        rng = np.random.default_rng(20595)
        boot = np.array([rng.choice(ch, size=len(ch), replace=True).mean() for _ in range(2000)])
        b_lo, b_hi = np.percentile(boot, [2.5, 97.5])
        t_lo, t_hi = stats.t.interval(0.95, len(ch) - 1, loc=ch.mean(), scale=stats.sem(ch))
        f = first.loc[name]
        rows.append({"product": name, "n": len(ch),
                     "mean_change_11": f.mean_change, "mean_change_14": round(ch.mean(), 3),
                     "ci_11": f"[{f.ci_low:+.2f}, {f.ci_high:+.2f}]",
                     "ci_14_bootstrap": f"[{b_lo:+.2f}, {b_hi:+.2f}]", "ci_14_t": f"[{t_lo:+.2f}, {t_hi:+.2f}]",
                     "up_same_down_11": f"{f.share_up:.0%} / {f.share_same:.0%} / {f.share_down:.0%}",
                     "up_same_down_14": f"{(ch > 0).mean():.0%} / {(ch == 0).mean():.0%} / {(ch < 0).mean():.0%}",
                     "recommend_11": f"{f.recommend_without:.0%} -> {f.recommend_with:.0%}",
                     "recommend_14": f"{d.rec_without.mean():.0%} -> {d.rec_with.mean():.0%}"})
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "check.csv", index=False)
    men = pd.DataFrame(mentions)
    men.to_csv(OUT / "mentions.csv", index=False)
    pd.DataFrame(sheet).to_excel(OUT / "mentions_check.xlsx", index=False)
    md = ["# Independent check of the placebo test (rule 12)", "",
          "Made by `src/14_check_placebo.py` from the raw model log, without `11_placebo.py`'s code or `pairs.csv`. "
          "Bootstrap = own percentile bootstrap over the twins (2,000, seed 20595); t = paired t interval.", "",
          "| Product | n | Change (11 / 14) | CI 11 | CI 14 bootstrap | CI 14 t | Up / same / down (11 / 14) | Recommend (11 / 14) |",
          "|---|---|---|---|---|---|---|---|"]
    md += [f"| {r.product} | {r.n} | {r.mean_change_11:+.2f} / {r.mean_change_14:+.2f} | {r.ci_11} | {r.ci_14_bootstrap} | "
           f"{r.ci_14_t} | {r.up_same_down_11} / {r.up_same_down_14} | {r.recommend_11} / {r.recommend_14} |"
           for r in res.itertuples()]
    md += ["", "## EXPLORATORY: does the twin's reason name the product? (added 2026-12-01)", "",
           "Keyword rule per product (`MENTION` in the script); every reason and its flag is in `mentions_check.xlsx`.", "",
           "| Product | n | Reason names it, with the product | … without it (baseline) |", "|---|---|---|---|"]
    md += [f"| {r.product} ({r.description}) | {r.n} | {r.mention_with} | {r.mention_without} |" for r in men.itertuples()]
    (OUT / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
