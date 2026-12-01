"""07_make_personas.py: build the persona prompts (plan.md §5.2-5.4) and check them for leaks.

Input   data/derived/sample.csv, docs/definitions/taxonomy.json, data/derived/behaviour.csv (for L3, if present),
        results/06_check_behaviour/kept_traits.csv (which traits passed the check; required for L3)
Output  data/derived/prompts.jsonl                   one line per prompt: raw_row, level, seed, system, prompt
        results/07_make_personas/example_prompts.md  10 random L2 prompts (+ up to 5 L3) to read by hand
        results/07_make_personas/leak_check.csv      result of the automated leak check per level

Run from the project root:  uv run python src/07_make_personas.py

L2 = digital twin: airline name + traveller type + seat + route + connecting/direct + haul +
     month and year flown + aircraft (when the free-text field names an aircraft type). All traits come from ONE real reviewer.
L3 = L2 + the KEPT behaviours found in the review (kappa >= 0.6 in 06; only for reviews with at least one; plan.md §5.3).
The prompt never contains the review text, its title, or any rating (leak check below).
Prompt wording for each code comes from docs/definitions/taxonomy.json ('prompt_text').
"""

import json
import re
from pathlib import Path

import pandas as pd

SAMPLE = Path("data/derived/sample.csv")
BEHAV = Path("data/derived/behaviour.csv")
KEPT = Path("results/06_check_behaviour/kept_traits.csv")
TAXONOMY = Path("docs/definitions/taxonomy.json")
OUT_JSONL = Path("data/derived/prompts.jsonl")
OUT = Path("results/07_make_personas")
SEED = 20595
TRAITS = ["travel_party", "loyalty_status", "airline_familiarity"]
PROMPT_VERSION = "persona_v1"

SYSTEM = (
    "You are taking part in a research study on air travel. You will be told who you are and which "
    "flight you took. Imagine you are this passenger and have just taken this flight. You are now writing "
    "your review of it on the Skytrax airline review website.\n"
    "Answer as this passenger would. Give your main reason in one short sentence, your overall rating of "
    "the flight on a scale from 1 (worst) to 10 (best), and whether you would recommend the airline.\n"
    "Answer with JSON only."
)

# Display names where simple title-casing of the Skytrax slug is wrong
AIRLINE_NAMES = {"klm-royal-dutch-airlines": "KLM Royal Dutch Airlines", "sas-scandinavian-airlines": "SAS Scandinavian Airlines",
                 "airasia": "AirAsia", "jetblue-airways": "JetBlue Airways", "spicejet": "SpiceJet",
                 "aeromexico": "Aeromexico", "swiss-international-air-lines": "Swiss International Air Lines"}


def airline_name(slug):
    return AIRLINE_NAMES.get(slug, slug.replace("-", " ").title())


def place(token):
    if pd.isna(token):
        return None
    t = str(token).strip("_")
    return t.upper() if len(t) == 3 else t.replace("_", " ").title()


AIRCRAFT_RE = re.compile(r"(boeing|airbus|embraer|bombardier|mcdonnell|fokker|\b(a ?3[0-9]{2}|a2[0-9]{2}|b7[0-9]7|7[0-9]7|e1[0-9]{2}|e[0-9]{2,3}|erj|crj|atr|q400|dash|md-?[0-9]{2}|rj[0-9]{2}))", re.I)


def aircraft(text):
    """Clean the free-text aircraft field; None unless it names an aircraft type (e.g. not 'cz3062')."""
    if pd.isna(text):
        return None
    t = re.sub(r"\s+", " ", str(text).replace("_", " ")).strip(" /")
    if not AIRCRAFT_RE.search(t) or len(t) > 60:
        return None
    t = re.sub(r"\ba (\d{3})", r"a\1", t)                                           # a 380 -> a380
    t = re.sub(r"\b([abe])(\d{3})", lambda m: m.group(1).upper() + m.group(2), t)   # a330 -> A330

    def word(w):
        if re.fullmatch(r"(atr|crj|erj|rj|md|q)[0-9-]*[a-z]*", w, re.I):
            return w.upper()                                                     # atr72 -> ATR72
        return w if any(c.isdigit() for c in w) else w.capitalize()
    return " ".join(word(w) for w in t.split(" "))


def l2_text(r, tax):
    v = tax["variables"]
    parts = [f"You are {v['type_of_traveller']['values'][r.type_of_traveller]['prompt_text']}."]
    flight = f"You flew {airline_name(r.airline_name)} {v['seat_type']['values'][r.seat_type]['prompt_text']}"
    o, d, via = place(r.origin), place(r.destination), place(r.via)
    if o and d:
        flight += f" from {o} to {d}" + (f" via {via}" if via else "")
    if pd.notna(r.flown_month):
        flight += " in " + pd.Timestamp(r.flown_month).strftime("%B %Y")
    parts.append(flight + ".")
    extra = []
    if r.haul in v["haul"]["values"]:
        extra.append(v["haul"]["values"][r.haul]["prompt_text"])
    if pd.notna(r.is_connecting):
        key = "connecting" if str(r.is_connecting) == "True" else "direct"
        extra.append(v["is_connecting"]["values"][key]["prompt_text"])
    for e in extra:  # taxonomy wording, e.g. "on a long-haul flight", "on a direct flight"
        parts.append(f"You were {e}.")
    ac = aircraft(r.aircraft)
    if ac:
        parts.append(f"The aircraft was: {ac}.")
    return " ".join(parts)


def l3_text(base, b, tax, kept):
    v = tax["variables"]
    adds = [v[t]["values"][b[t]]["prompt_text"] for t in kept
            if b[t] not in ("not_mentioned", "invalid") and v[t]["values"][b[t]]["prompt_text"]]
    return base + " " + " ".join(adds) if adds else None


def leak_problems(prompt, r):
    """Return the list of leak problems for one prompt (empty = clean)."""
    probs = []
    head = str(r.review_header).strip('" ').lower()
    if len(head) >= 8 and head in prompt.lower():
        probs.append("review title in prompt")
    text = " ".join(str(r.review_text).split())
    for i in range(0, max(len(text) - 40, 1), 200):      # several 40-character pieces of the text
        if text[i:i + 40].lower() in prompt.lower():
            probs.append("review text in prompt")
            break
    if re.search(r"\b(rated?|rating|recommend|stars?)\b", prompt, re.I):
        probs.append("rating word in persona part")
    return probs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tax = json.loads(TAXONOMY.read_text())
    s = pd.read_csv(SAMPLE)
    print(f"[load] sample.csv: {len(s):,} reviews")
    behav = None
    if BEHAV.exists():
        behav = pd.read_csv(BEHAV).set_index("raw_row")
        if len(behav) != len(s):
            print(f"behaviour.csv has {len(behav):,} of {len(s):,} rows (extraction not finished): no L3 yet")
            behav = None
    kept = []
    if behav is not None:
        assert KEPT.exists(), "run 06_check_behaviour.py first: L3 may only use traits that passed the check"
        k = pd.read_csv(KEPT)
        kept = [t for t in TRAITS if bool(k.set_index("trait").loc[t, "keep_in_L3"])]
        print(f"[L3] traits kept by 06: {kept or 'none'}; dropped: {[t for t in TRAITS if t not in kept] or 'none'}")

    lines, checks = [], []
    for r in s.itertuples(index=False):
        base = l2_text(r, tax)
        items = [("L2", base)]
        if behav is not None and kept:
            l3 = l3_text(base, behav.loc[r.raw_row], tax, kept)
            if l3:
                items.append(("L3", l3))
        for level, p in items:
            probs = leak_problems(p, r)
            checks.append({"raw_row": r.raw_row, "level": level, "problems": "; ".join(probs)})
            lines.append({"raw_row": int(r.raw_row), "level": level, "prompt_version": PROMPT_VERSION,
                          "seed": int(r.raw_row), "system": SYSTEM, "prompt": p})
    chk = pd.DataFrame(checks)
    bad = chk[chk["problems"] != ""]
    summary = chk.groupby("level").agg(prompts=("raw_row", "size"),
                                       with_problems=("problems", lambda x: (x != "").sum())).reset_index()
    summary.to_csv(OUT / "leak_check.csv", index=False)
    print(summary.to_string(index=False))
    assert bad.empty, f"leak check failed:\n{bad.head()}"

    with OUT_JSONL.open("w") as f:
        for line in lines:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")
    df = pd.DataFrame(lines)
    ex = df[df.level == "L2"].sample(10, random_state=SEED)
    ex3 = df[df.level == "L3"]
    ex3 = ex3.sample(min(5, len(ex3)), random_state=SEED) if len(ex3) else ex3
    md = ["# Example persona prompts (read by hand: do they leak anything? do they read naturally?)\n",
          "Made by `src/07_make_personas.py`. System prompt used for every call:\n", "> " + SYSTEM.replace("\n", "\n> "), ""]
    for x in pd.concat([ex, ex3]).itertuples():
        md += [f"**{x.level}, raw_row {x.raw_row}**", "", "> " + x.prompt, ""]
    (OUT / "example_prompts.md").write_text("\n".join(md))
    print(f"wrote {OUT_JSONL}: {len(df):,} prompts ({(df.level == 'L2').sum():,} L2, {(df.level == 'L3').sum():,} L3)")


if __name__ == "__main__":
    main()
