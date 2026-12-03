"""05_extract_behaviour.py: the local model reads each sampled review and codes 3 pre-flight behaviours.

Input   data/derived/sample.csv, docs/definitions/taxonomy.json (frozen), docs/definitions/codebook.md (frozen)
Output  data/derived/behaviour.csv                 raw_row, travel_party, loyalty_status,
                                                   airline_familiarity, status, attempts
        results/05_extract_behaviour/summary.csv   counts per code, invalid answers, seconds per call
        (every call is logged in data/derived/model_calls.jsonl by llm_log.py)

Run from the project root:
  uv run python src/05_extract_behaviour.py                     all 3,000 (resumes from the cache)
  uv run python src/05_extract_behaviour.py --test 20           20 reviews NOT in the hand-label set
  uv run python src/05_extract_behaviour.py --handlabel         only the 200 check reviews ->
                                                                data/derived/behaviour_200.csv
  (--handlabel uses the same prompts as the full run, so its calls are reused from the cache later.)

The user must not open behaviour.csv / behaviour_200.csv: the check sheet (06 --build) is blind.

Method (plan.md §5.3):
  - Instructions = sections 1 and 2 of docs/definitions/codebook.md, copied verbatim at run time, so the model
    and the human labeller follow the same rules.
  - Output is forced into a JSON schema: for each trait an "evidence" quote, then a "code" from
    the taxonomy. Evidence rule (added 2026-11-12 after the 20-review test, mistakes.md M5):
    any code other than not_mentioned needs a verbatim quote from the review (>= 3 words) that is
    found in the title or text AND contains a cue word of that trait (CUES below). Otherwise the
    code is set to not_mentioned and the downgrade is counted.
  - Cue gate: the model is asked only about the traits whose cue words occur in the review; the
    other traits are not_mentioned. A review with no cue word at all is not sent. The cue lists are broad on purpose (recall); whether the gate misses real
    cases is measured on the random half of the 200 check reviews (06_check_behaviour.py).
  - temperature 0, seed = raw_row. An answer outside the codes is retried once with a note listing
    the allowed codes; if still invalid it is stored as 'invalid' and counted, never repaired.
"""

import argparse
import json
import re
import time
from pathlib import Path

import pandas as pd

from llm_log import LLM

SAMPLE = Path("data/derived/sample.csv")
KEY = Path("data/derived/handlabel_200_key.csv")
TAXONOMY = Path("docs/definitions/taxonomy.json")
CODEBOOK = Path("docs/definitions/codebook.md")
OUT_CSV = Path("data/derived/behaviour.csv")
OUT = Path("results/05_extract_behaviour")
TRAITS = ["travel_party", "loyalty_status", "airline_familiarity"]
PURPOSE = "behaviour_extraction_v4_gated"

# Broad cue words per trait (whole words, case-insensitive). Fixed 2026-11-12 before any
# comparison with the check labels; any later change is logged in plan.md §12.
CUES = {
    "travel_party": ["child", "children", "kid", "kids", "son", "sons", "daughter", "daughters", "baby",
                     "infant", "toddler", "family", "wife", "husband", "partner", "spouse", "boyfriend",
                     "girlfriend", "fiance", "fiancee", "friend", "friends", "colleague", "colleagues",
                     "mother", "father", "mum", "mom", "dad", "parents", "grandmother", "grandfather",
                     "elderly", "wheelchair", "mobility", "disabled", "disability", "alone", "solo",
                     "by myself", "group of"],
    "loyalty_status": ["member", "members", "membership", "status", "gold", "silver", "platinum", "diamond",
                       "elite", "miles", "mileage", "points", "frequent flyer", "frequent flier", "loyalty",
                       "tier", "1k", "skymiles", "avios", "aadvantage", "mileageplus", "flying blue",
                       "krisflyer", "skywards", "privilege club", "executive club", "aeroplan", "enrich"],
    "airline_familiarity": ["first time", "never flown", "never flew", "before", "again", "always",
                            "usually", "usual", "previous", "previously", "last time", "regular",
                            "regularly", "many times", "several times", "loyal", "used to", "every time",
                            "often", "frequently", "times with", "trips with", "flights with"],
}
CUE_RE = {t: re.compile(r"\b(?:" + "|".join(re.escape(w) for w in ws) + r")\b", re.I) for t, ws in CUES.items()}


def codebook_rules():
    """Sections 1 and 2 of the codebook, verbatim."""
    text = CODEBOOK.read_text()
    start = text.index("## 1. General rules")
    end = text.index("## 3. Checking procedure")
    return text[start:end].strip()


def ordered_codes(tax, t):
    """not_mentioned first: it is the default answer (codebook G1, G6)."""
    vals = list(tax["variables"][t]["values"])
    return ["not_mentioned"] + [v for v in vals if v != "not_mentioned"]


def build_system(tax):
    codes = "\n".join(f"- {t}: " + ", ".join(ordered_codes(tax, t)) for t in TRAITS)
    return ("You code airline passenger reviews for a research project. For one review, decide three "
            "pre-flight behaviours of the reviewer, following the codebook below exactly.\n\n"
            f"{codebook_rules()}\n\n"
            "Most reviews mention none of these behaviours, so not_mentioned is the usual answer.\n"
            "For each variable, first copy into \"evidence\" the exact words from the review that state "
            "the behaviour (a short verbatim quote). If no words in the review state it, leave "
            "\"evidence\" empty and use not_mentioned. Never code a behaviour without a quote. Keep each "
            "quote short: at most 12 words. Write the JSON compactly on one line.\n\n"
            "Answer with JSON only. Codes per variable:\n" + codes)


def norm_text(s):
    return " ".join(str(s).lower().replace("\u2019", "'").split())


def check_evidence(ans, row, allowed):
    """Apply the evidence rule. Returns (codes, n_downgraded)."""
    hay = norm_text(f"{row.review_header} {row.review_text}")
    codes, down = {}, 0
    for t in TRAITS:
        code, ev = ans[t]["code"], norm_text(ans[t].get("evidence", "")).strip(' "\'')
        if code != "not_mentioned" and (len(ev.split()) < 3 or ev not in hay or not CUE_RE[t].search(ev)):
            code, down = "not_mentioned", down + 1
        codes[t] = code
    return codes, down


def build_prompt(row, asked):
    return (f"Answer only for: {', '.join(asked)}\n"
            f"Airline reviewed: {row.airline_name}\n"
            f"Review title: {row.review_header}\n"
            f"Review text: {row.review_text}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", type=int, default=0, help="run on N reviews outside the hand-label set")
    ap.add_argument("--handlabel", action="store_true", help="run only on the 200 check reviews")
    args = ap.parse_args()

    tax = json.loads(TAXONOMY.read_text())
    assert tax["_meta"]["frozen_on"], "taxonomy must be frozen"
    allowed = {t: ordered_codes(tax, t) for t in TRAITS}

    def schema_for(asked):
        return {"type": "object", "required": asked,
                "properties": {t: {"type": "object", "required": ["evidence", "code"],
                                   "properties": {"evidence": {"type": "string"},
                                                  "code": {"type": "string", "enum": allowed[t]}}}
                               for t in asked}}
    system = build_system(tax)

    sample = pd.read_csv(SAMPLE)
    print(f"[load] sample.csv: {len(sample):,} reviews")
    if args.test:
        hl = set(pd.read_csv(KEY)["raw_row"])
        n = len(sample)
        sample = sample[~sample["raw_row"].isin(hl)].sample(args.test, random_state=1)
        print(f"[test] {n:,} -> {len(sample):,} rows: test reviews outside the hand-label set")
    if args.handlabel:
        hl = set(pd.read_csv(KEY)["raw_row"])
        n = len(sample)
        sample = sample[sample["raw_row"].isin(hl)]
        print(f"[handlabel] {n:,} -> {len(sample):,} rows: only the 200 check reviews")
        assert len(sample) == 200

    llm = LLM()
    rows, secs, t0 = [], [], time.time()
    n_gated_out = 0
    for i, r in enumerate(sample.itertuples(index=False), 1):
        hay = f"{r.review_header} {r.review_text}"
        asked = [t for t in TRAITS if CUE_RE[t].search(hay)]
        if not asked:
            n_gated_out += 1
            rows.append({"raw_row": r.raw_row, **{t: "not_mentioned" for t in TRAITS}, "status": "no_cue",
                         "attempts": 0, "downgraded": 0, **{f"{t}_model": "" for t in TRAITS},
                         **{f"{t}_evidence": "" for t in TRAITS}})
            continue
        prompt = build_prompt(r, asked)
        schema = schema_for(asked)
        ans, rec = llm.ask(purpose=PURPOSE, item_id=int(r.raw_row), system=system, prompt=prompt,
                           schema=schema, temperature=0, seed=int(r.raw_row))
        attempts = 1
        def valid(a):
            return a is not None and all(isinstance(a.get(t), dict) and a[t].get("code") in allowed[t]
                                         for t in asked)
        ok = valid(ans)
        if not ok:  # one retry, with the allowed codes spelled out
            attempts = 2
            note = "\n\nYour previous answer was not valid. Use only these codes:\n" + json.dumps(allowed)
            ans, rec = llm.ask(purpose=PURPOSE + "_retry", item_id=int(r.raw_row), system=system,
                               prompt=prompt + note, schema=schema, temperature=0, seed=int(r.raw_row))
            ok = valid(ans)
        secs.append(rec["seconds"])
        if ok:
            full = {t: ans.get(t, {"code": "not_mentioned", "evidence": ""}) for t in TRAITS}
            codes, down = check_evidence(full, r, allowed)
        else:
            full, down = {}, 0
            codes = {t: ("invalid" if t in asked else "not_mentioned") for t in TRAITS}
        raw_codes = {f"{t}_model": (full[t]["code"] if ok and t in asked else ("" if t not in asked else "invalid"))
                     for t in TRAITS}
        evid = {f"{t}_evidence": (full[t].get("evidence", "") if ok and t in asked else "") for t in TRAITS}
        rows.append({"raw_row": r.raw_row, **codes, "status": "ok" if ok else "invalid",
                     "attempts": attempts, "downgraded": down, **raw_codes, **evid})
        if i % 100 == 0 or i == len(sample):
            el = time.time() - t0
            print(f"  {i:,}/{len(sample):,} done, {llm.sent} sent, {llm.cached} cached, "
                  f"{el / 60:.1f} min elapsed, ~{el / i * (len(sample) - i) / 60:.0f} min left", flush=True)

    out = pd.DataFrame(rows)
    print(f"cue gate: {n_gated_out:,} of {len(sample):,} reviews had no cue word and were not sent")
    if args.test:
        test_file = OUT / "test_run.csv"
        OUT.mkdir(parents=True, exist_ok=True)
        out.merge(sample[["raw_row", "airline_name", "review_header", "review_text"]],
                  on="raw_row").to_csv(test_file, index=False)
        print(f"wrote {test_file} (test reviews only, none from the hand-label set)")
        return
    if args.handlabel:
        out.to_csv(OUT_CSV.with_name("behaviour_200.csv"), index=False)
        print(f"wrote {OUT_CSV.with_name('behaviour_200.csv')} ({len(out)} rows); summary.csv is left to the full run")
        return

    out.to_csv(OUT_CSV, index=False)
    OUT.mkdir(parents=True, exist_ok=True)
    summ = []
    for t in TRAITS:
        for code, n in out[t].value_counts().items():
            summ.append({"variable": t, "code": code, "n": int(n), "share": round(n / len(out), 4)})
    any_trait = (out[TRAITS].apply(lambda c: ~c.isin(["not_mentioned", "invalid"]))).any(axis=1)
    summ += [{"variable": "any trait (trait subset)", "code": "", "n": int(any_trait.sum()),
              "share": round(any_trait.mean(), 4)},
             {"variable": "invalid after retry", "code": "", "n": int((out.status == "invalid").sum()),
              "share": round((out.status == "invalid").mean(), 4)},
             {"variable": "retried", "code": "", "n": int((out.attempts == 2).sum()),
              "share": round((out.attempts == 2).mean(), 4)},
             {"variable": "reviews without any cue word (not sent)", "code": "", "n": int((out.status == "no_cue").sum()),
              "share": round((out.status == "no_cue").mean(), 4)},
             {"variable": "codes downgraded by the evidence rule", "code": "", "n": int(out.downgraded.sum()),
              "share": round(out.downgraded.sum() / (3 * len(out)), 4)},
             {"variable": "mean seconds per call (sent calls)", "code": "", "n": len(secs),
              "share": round(sum(secs) / max(len(secs), 1), 2)}]
    pd.DataFrame(summ).to_csv(OUT / "summary.csv", index=False)
    print(f"wrote {OUT_CSV} ({len(out):,} rows); trait subset = {any_trait.sum():,} reviews")


if __name__ == "__main__":
    main()
