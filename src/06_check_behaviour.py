"""06_check_behaviour.py: checks the model's behaviour labels on the 200 check reviews (plan.md §5.3, §7.3).

Method (changed 2026-11-18, plan.md §12; replaces the user labelling all 200 full reviews):
  1. Two coders label the 200 reviews independently: the local model (05_extract_behaviour.py --handlabel)
     and a blind Claude second coder (prompt: docs/agent_briefs/second_coder.md).
  2. --build writes a blind check sheet for the user. It contains, for each (review, trait):
       - every DISAGREEMENT between the two coders,
       - a random sample of AGREEMENTS on a found trait (AGREE_FOUND_N per trait),
       - a random sample of AGREEMENTS on not_mentioned in reviews that contain a strong trigger
         word of that trait (docs/definitions/taxonomy.json; AGREE_NONE_N per trait).
     The user sees only a short passage (the quoted sentence +- 1, or the trigger-word sentences) and
     the question, never which coder said what or what kind of item it is. They pick the code.
  3. Scoring (no flag): truth = the user's code where checked, otherwise the code both coders agreed on.
     The checked agreements estimate how often that assumption is wrong.

Input   data/derived/handlabel_200_key.csv       label_id -> raw_row, half (random / enriched)
        data/derived/behaviour_200.csv           local-model labels (05 --handlabel), or behaviour.csv
        data/derived/second_coder/part1-4.jsonl  Claude labels (written by the second-coder subagent)
        data/derived/sample.csv                  review text (snippets) and the leakage regression
        data/raw/check_sheet_done.xlsx           the user's filled check sheet (scoring only)
Output  --build:  data/derived/check_sheet.xlsx          the sheet the user fills (blind)
                  data/derived/check_sheet_key.csv       check_id -> review, trait, kind, both codes (user: don't open)
                  results/06_check_behaviour/check_sheet_summary.csv   items per trait x kind (counts only)
        scoring:  results/06_check_behaviour/agreement.csv      model vs truth per trait x half: accuracy, kappa
                  results/06_check_behaviour/coders.csv         model vs Claude before adjudication
                  results/06_check_behaviour/agreement_check.csv  how often a checked agreement was overturned
                  results/06_check_behaviour/confusion.csv      truth x model counts per trait
                  results/06_check_behaviour/gate_misses.csv    random half: true traits without a cue word
                  results/06_check_behaviour/leakage.csv        only when the full behaviour.csv exists
                  results/06_check_behaviour/kept_traits.csv    kappa >= 0.6 on the enriched half -> L3
                  results/06_check_behaviour/report.md

Run from the project root:
  uv run python src/06_check_behaviour.py --build      make the check sheet
  uv run python src/06_check_behaviour.py              score it (after the user saved check_sheet_done.xlsx)
(--sheet / --out point to other files, e.g. a dummy filled sheet for a pipeline test.)
"""

import argparse
import importlib.util
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation

KEY = Path("data/derived/handlabel_200_key.csv")
BEHAV_FULL = Path("data/derived/behaviour.csv")
BEHAV_200 = Path("data/derived/behaviour_200.csv")
CODER2 = Path("data/derived/second_coder")
SAMPLE = Path("data/derived/sample.csv")
TAXONOMY = Path("docs/definitions/taxonomy.json")
SHEET = Path("data/derived/check_sheet.xlsx")
SHEET_KEY = Path("data/derived/check_sheet_key.csv")
DONE = Path("data/raw/check_sheet_done.xlsx")
TRAITS = ["travel_party", "loyalty_status", "airline_familiarity"]
KAPPA_MIN = 0.6        # plan.md §5.3 (confirmed 2026-11-18)
LEAK_R2 = 0.10         # plan.md §5.3
AGREE_FOUND_N = 5      # per trait: checked agreements on a found trait
AGREE_NONE_N = 5       # per trait: checked agreements on not_mentioned (review has a trigger word)
SEED = 20595

QUESTION = {
    "travel_party": "Who did the reviewer travel with on THIS trip?\n"
                    "with_children = with a child/baby/toddler | with_elderly_or_reduced_mobility = with an "
                    "elderly person or someone needing assistance | adults_only = says alone/solo, or with "
                    "partner/friends/colleagues | not_mentioned = not said ('we' alone is not enough)",
    "loyalty_status": "Is the REVIEWER (not other passengers) a frequent-flyer member, before this flight?\n"
                      "member_with_status = names an elite tier (Gold, Platinum, ...) | member = member or "
                      "earns/uses miles, no tier | not_mentioned = nothing about their own membership",
    "airline_familiarity": "Had the reviewer flown THIS airline before?\n"
                           "first_time_on_airline = says it is the first time with this airline | "
                           "repeat_customer = has flown it before | not_mentioned = not said "
                           "(comparisons with other airlines don't count)",
}


def load_extract_module():
    """05_extract_behaviour.py, imported, so both scripts use the same cue lists and normalisation."""
    spec = importlib.util.spec_from_file_location("extract", Path(__file__).with_name("05_extract_behaviour.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def kappa(a, b):
    """Cohen's kappa for two label series."""
    a, b = pd.Series(list(a)), pd.Series(list(b))
    if len(a) == 0:
        return float("nan")
    po = (a.values == b.values).mean()
    pe = sum((a == c).mean() * (b == c).mean() for c in set(a) | set(b))
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def allowed_codes(tax):
    return {t: list(tax["variables"][t]["values"]) for t in TRAITS}


def load_model(key):
    path = BEHAV_FULL if BEHAV_FULL.exists() else BEHAV_200
    m = pd.read_csv(path)
    n = len(m)
    m = m[m.raw_row.isin(key.raw_row)]
    print(f"[load] model labels {path}: {n:,} -> {len(m)} rows (the 200 check reviews)")
    assert len(m) == 200, "every check review needs a model label"
    return m[["raw_row", "status"] + TRAITS + [f"{t}_evidence" for t in TRAITS]]


def load_coder2(key, texts, allowed, ex):
    """Claude labels. Codes must be allowed; a found code needs a verbatim quote (>= 3 words) from the review,
    otherwise it is downgraded to not_mentioned (same verbatim rule as the model, but no cue-word rule, so
    Claude can find traits the model's cue gate never asks about)."""
    recs = []
    for f in sorted(CODER2.glob("part*.jsonl")):
        recs += [json.loads(line) for line in f.read_text().splitlines() if line.strip()]
    ids = [r["label_id"] for r in recs]
    assert sorted(ids) == list(range(1, 201)), f"second coder: {len(ids)} records, expected label_id 1-200 once each"
    rows, down = [], {t: 0 for t in TRAITS}
    hay = texts.set_index("label_id").hay.map(ex.norm_text)
    for r in recs:
        row = {"label_id": r["label_id"]}
        for t in TRAITS:
            code, ev = r[t]["code"], r[t].get("evidence", "") or ""
            assert code in allowed[t], f"second coder label_id {r['label_id']} {t}: code {code!r} not allowed"
            evn = ex.norm_text(ev).strip(' "\'')
            if code != "not_mentioned" and (len(evn.split()) < 3 or evn not in hay[r["label_id"]]):
                code, down[t] = "not_mentioned", down[t] + 1
            row[t], row[f"{t}_evidence"] = code, ev if code != "not_mentioned" else ""
        rows.append(row)
    print(f"[load] second coder: 200 reviews; found codes downgraded for a missing/non-verbatim quote: {down}")
    return pd.DataFrame(rows).merge(key, on="label_id"), down


def sentences(header, text):
    head = [f"Title: {header}"] if isinstance(header, str) and header.strip() else []
    body = re.split(r"(?<=[.!?])\s+", str(text).strip()) if isinstance(text, str) else []
    return head + [s for s in body if s]


def window_for(quote, sents, ex):
    """Indices of the smallest run of consecutive sentences containing the quote, plus one each side."""
    q = ex.norm_text(quote).strip(' "\'')
    if not q:
        return []
    for size in (1, 2, 3):
        for i in range(len(sents) - size + 1):
            if q in ex.norm_text(" ".join(sents[i:i + size])):
                return list(range(max(0, i - 1), min(len(sents), i + size + 1)))
    return []


def trigger_window(pattern, sents, cap=4):
    hits = [i for i, s in enumerate(sents) if pattern.search(s)][:cap]
    idx = sorted({j for i in hits for j in (i - 1, i, i + 1) if 0 <= j < len(sents)})
    return idx


def passage(idx, sents):
    out, last = [], None
    for i in idx:
        if last is not None and i > last + 1:
            out.append("[...]")
        out.append(sents[i])
        last = i
    return " ".join(out)


def build(args):
    tax = json.loads(TAXONOMY.read_text())
    allowed = allowed_codes(tax)
    ex = load_extract_module()
    trig = {t: re.compile(r"\b(?:" + "|".join(re.escape(w) for w in tax["variables"][t]["trigger_words"]) + r")\b", re.I)
            for t in TRAITS}
    key = pd.read_csv(KEY)
    s = pd.read_csv(SAMPLE, usecols=["raw_row", "airline_name", "review_header", "review_text"])
    texts = key.merge(s, on="raw_row")
    texts["hay"] = texts.review_header.fillna("") + " " + texts.review_text.fillna("")
    model = load_model(key)
    coder2, _ = load_coder2(key, texts, allowed, ex)
    d = coder2.merge(model, on="raw_row", suffixes=("_claude", "_model")).merge(texts, on=["label_id", "raw_row", "half"])
    assert len(d) == 200

    items = []
    for t in TRAITS:
        m, c = d[f"{t}_model"], d[f"{t}_claude"]
        dis = d[m != c]
        agree_found = d[(m == c) & (m != "not_mentioned")]
        agree_none = d[(m == c) & (m == "not_mentioned") & d.hay.str.contains(trig[t])]
        pick_f = agree_found.sample(min(AGREE_FOUND_N, len(agree_found)), random_state=SEED)
        pick_n = agree_none.sample(min(AGREE_NONE_N, len(agree_none)), random_state=SEED)
        print(f"[{t}] disagreements {len(dis)} (all checked); agreements on a found trait "
              f"{len(agree_found)} -> {len(pick_f)} checked; agreements on not_mentioned with a trigger word "
              f"{len(agree_none)} -> {len(pick_n)} checked")
        for kind, part in [("disagreement", dis), ("agree_found", pick_f), ("agree_none", pick_n)]:
            for r in part.itertuples(index=False):
                sents = sentences(r.review_header, r.review_text)
                idx = set()
                for col in (f"{t}_evidence_model", f"{t}_evidence_claude"):
                    code = getattr(r, col.replace("_evidence", ""))
                    if code not in ("not_mentioned", "invalid"):
                        idx |= set(window_for(getattr(r, col) or "", sents, ex))
                if not idx:  # nothing quoted (agree_none, or an invalid model answer): trigger/cue sentences
                    idx = set(trigger_window(trig[t], sents)) or set(trigger_window(ex.CUE_RE[t], sents))
                items.append({"label_id": r.label_id, "raw_row": r.raw_row, "half": r.half, "trait": t,
                              "kind": kind, "model": getattr(r, f"{t}_model"), "claude": getattr(r, f"{t}_claude"),
                              "airline": r.airline_name, "passage": passage(sorted(idx), sents) or "(no passage found)"})
    it = pd.DataFrame(items)
    # trait by trait (same question in a row is faster); random order within a trait, so kinds are mixed
    it["_t"] = it.trait.map(TRAITS.index)
    it["_r"] = np.random.default_rng(SEED).permutation(len(it))
    it = it.sort_values(["_t", "_r"]).drop(columns=["_t", "_r"]).reset_index(drop=True)
    it.insert(0, "check_id", range(1, len(it) + 1))
    ref = {lid: i for i, lid in enumerate(pd.Series(it.label_id.unique()).sample(frac=1, random_state=SEED), 1)}
    it["review_ref"] = it.label_id.map(ref)
    it.to_csv(SHEET_KEY, index=False)

    wb = Workbook()
    ws = wb.active
    ws.title = "check"
    head = ["check_id", "review_ref", "airline", "question", "passage", "your_code", "needed_full_review", "note"]
    ws.append(head)
    for r in it.itertuples(index=False):
        ws.append([r.check_id, r.review_ref, r.airline, QUESTION[r.trait], r.passage, None, None, None])
    for col, w in zip("ABCDEFGH", [9, 10, 18, 45, 90, 30, 18, 30]):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.freeze_panes = "A2"
    for t in TRAITS:  # one dropdown per trait, applied to that trait's rows
        rows = [i + 2 for i, tt in enumerate(it.trait) if tt == t]
        if not rows:
            continue
        dv = DataValidation(type="list", formula1='"' + ",".join(allowed[t]) + '"', allow_blank=False)
        ws.add_data_validation(dv)
        dv.add(f"F{rows[0]}:F{rows[-1]}")
    dv = DataValidation(type="list", formula1='"yes"', allow_blank=True)
    ws.add_data_validation(dv)
    dv.add(f"G2:G{len(it) + 1}")
    full = wb.create_sheet("full_reviews")
    full.append(["review_ref", "title", "text"])
    for lid, rf in sorted(ref.items(), key=lambda x: x[1]):
        r = texts[texts.label_id == lid].iloc[0]
        full.append([rf, r.review_header, r.review_text])
    full.column_dimensions["C"].width = 120
    for row in full.iter_rows(min_row=2):
        row[2].alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(SHEET)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    summ = it.groupby(["trait", "kind"]).size().rename("n").reset_index()
    summ.to_csv(out / "check_sheet_summary.csv", index=False)
    print(summ.to_string(index=False))
    print(f"wrote {SHEET} ({len(it)} items, {len(ref)} reviews) and {SHEET_KEY}")


def score(args):
    tax = json.loads(TAXONOMY.read_text())
    allowed = allowed_codes(tax)
    ex = load_extract_module()
    key = pd.read_csv(KEY)
    s = pd.read_csv(SAMPLE, usecols=["raw_row", "review_header", "review_text"])
    texts = key.merge(s, on="raw_row")
    texts["hay"] = texts.review_header.fillna("") + " " + texts.review_text.fillna("")
    model = load_model(key)
    coder2, down = load_coder2(key, texts, allowed, ex)
    sk = pd.read_csv(SHEET_KEY)
    done = pd.read_excel(args.sheet, sheet_name="check")
    print(f"[load] filled sheet {args.sheet}: {len(done)} rows; key {len(sk)} rows")
    assert len(done) == len(sk) and (done.check_id.values == sk.check_id.values).all(), "sheet and key don't match"
    assert done.your_code.notna().all(), f"{done.your_code.isna().sum()} items have no code yet"
    chk = sk.merge(done[["check_id", "your_code", "needed_full_review", "note"]], on="check_id")
    bad = chk[[c not in allowed[t] for c, t in zip(chk.your_code, chk.trait)]]
    assert bad.empty, f"codes not allowed for their trait: {bad[['check_id', 'trait', 'your_code']].to_dict('records')}"

    d = coder2.merge(model, on="raw_row", suffixes=("_claude", "_model"))
    rows, conf, coders, overturn = [], [], [], []
    for t in TRAITS:
        user = chk[chk.trait == t].set_index("raw_row").your_code
        agreed = d[f"{t}_model"].where(d[f"{t}_model"] == d[f"{t}_claude"])
        d[f"{t}_truth"] = d.raw_row.map(user).fillna(agreed)
        assert d[f"{t}_truth"].notna().all(), f"{t}: a disagreement was not checked"
        for half in ["random", "enriched", "all"]:
            x = d if half == "all" else d[d.half == half]
            tr, mo, cl = x[f"{t}_truth"], x[f"{t}_model"], x[f"{t}_claude"]
            rows.append({"trait": t, "half": half, "n": len(x), "accuracy": round((tr == mo).mean(), 3),
                         "kappa": round(kappa(tr, mo), 3), "cases_truth": int((tr != "not_mentioned").sum()),
                         "cases_model": int((~mo.isin(["not_mentioned", "invalid"])).sum()),
                         "both_found_same_code": int(((tr == mo) & (tr != "not_mentioned")).sum()),
                         "claude_accuracy": round((tr == cl).mean(), 3), "claude_kappa": round(kappa(tr, cl), 3)})
            coders.append({"trait": t, "half": half, "n": len(x), "raw_agreement": round((mo == cl).mean(), 3),
                           "kappa_model_vs_claude": round(kappa(mo, cl), 3)})
        c = pd.crosstab(d[f"{t}_truth"], d[f"{t}_model"]).stack().reset_index()
        c.columns = ["truth", "model", "n"]
        conf.append(c.assign(trait=t))
        for kind in ["agree_found", "agree_none"]:
            x = chk[(chk.trait == t) & (chk.kind == kind)]
            overturn.append({"trait": t, "kind": kind, "checked": len(x), "overturned_by_user": int((x.your_code != x.model).sum())})
    agree = pd.DataFrame(rows)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    agree.to_csv(out / "agreement.csv", index=False)
    pd.DataFrame(coders).to_csv(out / "coders.csv", index=False)
    ov = pd.DataFrame(overturn)
    ov.to_csv(out / "agreement_check.csv", index=False)
    pd.concat(conf)[["trait", "truth", "model", "n"]].to_csv(out / "confusion.csv", index=False)
    disag = chk[chk.kind == "disagreement"]
    sided = pd.DataFrame([{"trait": t, "disagreements": int((disag.trait == t).sum()),
                           "user_sided_with_model": int(((disag.trait == t) & (disag.your_code == disag.model)).sum()),
                           "user_sided_with_claude": int(((disag.trait == t) & (disag.your_code == disag.claude)).sum()),
                           "user_chose_neither": int(((disag.trait == t) & (disag.your_code != disag.model) & (disag.your_code != disag.claude)).sum()),
                           "needed_full_review": int(((chk.trait == t) & chk.needed_full_review.astype(str).str.lower().eq("yes")).sum())}
                          for t in TRAITS])
    sided.to_csv(out / "disagreements.csv", index=False)

    # What the cue gate missed: random half, a true trait in a review without a cue word for it
    r = d[d.half == "random"].merge(texts[["raw_row", "hay"]], on="raw_row")
    miss = []
    for t in TRAITS:
        found = r[f"{t}_truth"] != "not_mentioned"
        gated_out = ~r.hay.str.contains(ex.CUE_RE[t])
        miss.append({"trait": t, "true_cases_random_half": int(found.sum()), "missed_by_cue_gate": int((found & gated_out).sum())})
    pd.DataFrame(miss).to_csv(out / "gate_misses.csv", index=False)

    # Leakage check (needs the model labels of all 3,000 reviews)
    leak_line = "**Leakage check:** not run yet; needs the full `behaviour.csv` (05 without --handlabel)."
    if BEHAV_FULL.exists():
        full = pd.read_csv(SAMPLE).merge(pd.read_csv(BEHAV_FULL)[["raw_row"] + TRAITS], on="raw_row")
        full["flown_year"] = pd.to_datetime(full.flown_month).dt.year.fillna(0).astype(int).astype(str)
        full["is_connecting"] = full.is_connecting.astype(str)
        base = "overall_rating ~ C(airline_name) + C(seat_type) + C(type_of_traveller) + C(haul) + C(is_connecting) + C(flown_year)"
        r2_base = smf.ols(base, data=full).fit().rsquared
        r2_full = smf.ols(base + " + " + " + ".join(f"C({t})" for t in TRAITS), data=full).fit().rsquared
        pd.DataFrame([{"n": len(full), "r2_L2_attributes": round(r2_base, 4), "r2_plus_traits": round(r2_full, 4),
                       "delta_r2": round(r2_full - r2_base, 4), "flag_leakage": r2_full - r2_base > LEAK_R2}]).to_csv(out / "leakage.csv", index=False)
        leak_line = (f"**Leakage check:** R² {r2_base:.3f} with L2 attributes, {r2_full:.3f} with the traits added "
                     f"(Δ {r2_full - r2_base:+.3f}; flag if > {LEAK_R2}): {'FLAGGED' if r2_full - r2_base > LEAK_R2 else 'not flagged'}.")

    enr = agree[agree.half == "enriched"].set_index("trait")
    kept = pd.DataFrame({"trait": TRAITS, "kappa_enriched": [enr.loc[t, "kappa"] for t in TRAITS]})
    kept["keep_in_L3"] = kept.kappa_enriched >= KAPPA_MIN
    kept.to_csv(out / "kept_traits.csv", index=False)

    md = ["# Behaviour labels: model vs. checked truth", "", "Made by `src/06_check_behaviour.py`. Truth = the user's code "
          "where checked (all disagreements + sampled agreements), otherwise the code both coders agreed on.", "",
          "| Trait | Half | n | Model accuracy | Model κ | Cases (truth) | Cases (model) | Claude κ |", "|---|---|---|---|---|---|---|---|"]
    md += [f"| {x.trait} | {x.half} | {x.n} | {x.accuracy:.2f} | {x.kappa:.2f} | {x.cases_truth} | {x.cases_model} | {x.claude_kappa:.2f} |"
           for x in agree.itertuples()]
    md += ["", "**Checked agreements overturned by the user:** "
           + "; ".join(f"{o.trait} {o.kind}: {o.overturned_by_user} of {o.checked}" for o in ov.itertuples()), "",
           "**Disagreements, whose side the user took:** "
           + "; ".join(f"{x.trait}: model {x.user_sided_with_model}, Claude {x.user_sided_with_claude}, neither {x.user_chose_neither} (of {x.disagreements})" for x in sided.itertuples()), "",
           f"**Claude quotes failing the verbatim rule (downgraded):** {down}", "",
           f"**Kept in L3** (model κ ≥ {KAPPA_MIN} on the enriched half): " + (", ".join(kept[kept.keep_in_L3].trait) or "none"), "",
           "**Cue gate (random half):** " + "; ".join(f"{m['trait']}: {m['missed_by_cue_gate']} of {m['true_cases_random_half']} true cases had no cue word" for m in miss), "",
           leak_line, "",
           "Caveat: agreements that were not checked are assumed correct; `agreement_check.csv` shows how often a "
           "checked agreement was wrong. Both coders are models, so errors they share are only caught by that sample."]
    (out / "report.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", action="store_true", help="write the blind check sheet")
    ap.add_argument("--sheet", default=str(DONE), help="the filled check sheet (scoring)")
    ap.add_argument("--out", default="results/06_check_behaviour")
    args = ap.parse_args()
    build(args) if args.build else score(args)


if __name__ == "__main__":
    main()
