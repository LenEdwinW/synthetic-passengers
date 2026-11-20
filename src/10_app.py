"""10_app.py: a small UI for the results and for trying a new product on the synthetic passengers.

Optional part of plan.md §9 (built 2026-11-20 at the user's request, after draft 1 of the write-up).
It is NOT part of the analysis: it adds no numbers to results/ and changes no file the analysis reads.

Input   results/09_compare/hypotheses.csv, metrics.csv, exploratory_*.csv, fig_*.png   (09_compare.py)
        data/derived/sample.csv       the 3,000 real reviewers (04_sample.py)
        data/derived/prompts.jsonl    their L2 persona prompts (07_make_personas.py)
        data/derived/synthetic.csv    their L2 answers WITHOUT the product (08_run_personas.py)
Output  none on disk except the model calls, which llm_log.py appends to data/derived/model_calls.jsonl
        (purpose "app_product_v1"); the user can download the answers of one test as .xlsx (rule 9).

Run from the project root (Ollama must be running for the product test):
  uv run streamlit run src/10_app.py

How a product test works:
  1. Filter the 3,000 real reviewers (airline, seat, haul, traveller type) and draw N of them (seed 20595).
  2. Each one's twin already answered WITHOUT the product (the L2 answer from the overnight run, cached).
  3. The twin is asked again with ONE added sentence describing the product; same prompt otherwise,
     same seed, same temperature. So the two answers differ only by that sentence (as L2 vs. L3 in H5).
  4. Reported: the mean paired change (with a percentile bootstrap CI over the N twins), the recommend
     share with and without, and the real reviewers' own ratings for scale.
The analysis found the twins unreliable (no usable levels or ranking; gaps compressed), so every test
result is shown with that warning, taken live from results/09_compare/metrics.csv.
"""

import importlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent))
make_personas = importlib.import_module("07_make_personas")   # airline display names
run_personas = importlib.import_module("08_run_personas")     # SCHEMA, TEMPERATURE, valid()

RES = Path("results/09_compare")
SAMPLE = Path("data/derived/sample.csv")
PROMPTS = Path("data/derived/prompts.jsonl")
SYNTH = Path("data/derived/synthetic.csv")
SEED, N_BOOT = 20595, 2000
PURPOSE = "app_product_v1"
# At least 30 twins per test: adding ANY sentence reshuffles single answers (only 23-30% keep their
# rating in results/11_placebo/), so with 10 twins the noise is as large as a real effect.
MIN_TWINS = 30
SEAT = {"economy_class": "Economy", "premium_economy": "Premium economy", "business_class": "Business",
        "first_class": "First"}
HAUL = {"short_haul": "Short haul (< 1,500 km)", "medium_haul": "Medium haul (1,500–4,000 km)",
        "long_haul": "Long haul (> 4,000 km)", "unknown": "Unknown distance"}
TRAVELLER = {"solo_leisure": "Solo leisure", "couple_leisure": "Couple leisure", "family_leisure": "Family leisure",
             "business": "Business trip"}


# ---------------------------------------------------------------------------------------------- data
@st.cache_data
def load_results():
    m = pd.read_csv(RES / "metrics.csv", index_col="metric")["estimate"]
    hyp = pd.read_csv(RES / "hypotheses.csv")
    band = pd.read_csv(RES / "exploratory_by_real_band.csv")
    air = pd.read_csv(RES / "exploratory_airline_means.csv")
    return m, hyp, band, air


@st.cache_data
def load_twins():
    """One row per real reviewer: trip facts, real rating, L2 prompt and the cached L2 answer."""
    s = pd.read_csv(SAMPLE, usecols=["raw_row", "airline_name", "seat_type", "haul", "type_of_traveller",
                                     "overall_rating", "recommended"])
    p = pd.read_json(PROMPTS, lines=True)
    p = p[p["level"] == "L2"][["raw_row", "seed", "system", "prompt"]]
    y = pd.read_csv(SYNTH)
    y = y[(y["level"] == "L2") & y["valid"]][["raw_row", "overall", "recommended", "reason"]]
    y = y.rename(columns={"overall": "base_overall", "recommended": "base_recommended", "reason": "base_reason"})
    df = s.merge(p, on="raw_row").merge(y, on="raw_row")
    assert len(df) == len(s), f"prompts or answers missing: {len(s)} reviewers -> {len(df)} complete"
    df["haul"] = df["haul"].fillna("unknown")
    df["airline"] = df["airline_name"].map(make_personas.airline_name)
    df["base_recommended"] = df["base_recommended"].astype(str).str.lower().eq("true")
    return df


@st.cache_resource
def get_llm():
    from llm_log import LLM
    return LLM()


def product_sentence(text):
    t = " ".join(text.split()).rstrip(".")
    return f"On this flight, the airline offered something new: {t}."


def boot_ci(x):
    rng = np.random.default_rng(SEED)
    means = rng.choice(x, size=(N_BOOT, len(x)), replace=True).mean(axis=1)
    return np.quantile(means, [0.025, 0.975])


def to_xlsx(df):
    buf = io.BytesIO()
    df.to_excel(buf, index=False, sheet_name="answers")
    return buf.getvalue()


# ---------------------------------------------------------------------------------------------- pages
def results_tab(m, hyp, band, air):
    st.subheader("Do synthetic passengers rate flights like real ones?")
    st.write(f"3,000 real Skytrax reviewers, 30 airlines; each got a digital twin (`llama3.1:8b`) that knows its "
             f"trip but not how the flight went. Source: `results/09_compare/` (`src/09_compare.py`).")
    c = st.columns(4)
    c[0].metric("Mean rating, real", f"{m['mean_real']:.2f}")
    c[1].metric("Mean rating, twins", f"{m['mean_synthetic']:.2f}", f"{m['bias_mean_diff']:+.2f}", delta_color="off")
    c[2].metric("Spread (SD) twins / real", f"{m['sd_ratio']:.2f}")
    c[3].metric("Airline ranking, Spearman ρ", f"{m['spearman_rho_airlines']:.2f}")
    st.markdown("**Hypotheses** (rules fixed in `plan.md` §3 before any answer was seen)")
    st.dataframe(hyp, hide_index=True, width="stretch")
    a, b = st.columns(2)
    a.image(str(RES / "fig_distribution.png"), caption="Rating distribution, real vs. twins")
    b.image(str(RES / "fig_airline_means.png"), caption="Airline means, real vs. twins")
    st.markdown("**Exploratory** (added after reading the results; descriptive, no CIs)")
    a, b = st.columns(2)
    a.caption("Twins' mean rating by the real passenger's rating")
    a.dataframe(band[["real_band", "n", "mean_real", "mean_synthetic", "recommend_synthetic"]],
                hide_index=True, width="stretch")
    b.caption("Airlines by real mean, with the twins' rank (1 = best)")
    b.dataframe(air[["airline_name", "business_model", "mean_real", "mean_synthetic", "rank_real", "rank_synthetic"]],
                hide_index=True, width="stretch", height=260)


def warning_box(m):
    st.warning(
        f"**Read every result here with the analysis in mind.** The twins were tested against 3,000 real "
        f"reviewers and failed both usability tests: their airline ranking matched only moderately "
        f"(ρ {m['spearman_rho_airlines']:.2f}, 0.7 needed) and their airline means were off by "
        f"{m['mae_airline_means']:.2f} points on average (0.5 allowed). They rate {m['bias_mean_diff']:+.2f} points "
        f"too high, with {m['sd_ratio']:.0%} of the real spread, and the clearest real group gap "
        f"(business vs. economy class) came out at {m['gap_ratio_business_vs_economy_class']:.0%} of its real size. "
        f"So a change shown here says how **this model** reacts to the description, not how passengers would. "
        f"Use it to explore, not to decide.", icon="⚠️")


def product_tab(m, twins):
    st.subheader("Try a new product on the synthetic passengers")
    warning_box(m)

    text = st.text_area("Describe the new product or service, as the passenger would experience it",
                        placeholder="e.g. lie-flat beds with direct aisle access for every seat",
                        max_chars=300)
    a, b = st.columns(2)
    airlines = ["All 30 airlines"] + sorted(twins["airline"].unique())
    airline = a.selectbox("Airline", airlines)
    seats = a.multiselect("Seat class", list(SEAT), default=list(SEAT), format_func=SEAT.get)
    hauls = b.multiselect("Flight length", list(HAUL), default=list(HAUL), format_func=HAUL.get)
    travs = b.multiselect("Traveller type", list(TRAVELLER), default=list(TRAVELLER), format_func=TRAVELLER.get)

    pool = twins[twins["seat_type"].isin(seats) & twins["haul"].isin(hauls) & twins["type_of_traveller"].isin(travs)]
    if airline != airlines[0]:
        pool = pool[pool["airline"] == airline]
    st.caption(f"{len(pool):,} of {len(twins):,} real reviewers match these filters.")
    if len(pool) < MIN_TWINS:
        st.info(f"Fewer than {MIN_TWINS} reviewers match. Widen the filters: with fewer twins, "
                f"the noise in single answers is as large as a real effect (`results/11_placebo/`).")
        return
    top = min(100, len(pool))
    n = (st.slider("Number of synthetic passengers to ask", MIN_TWINS, top, MIN_TWINS) if top > MIN_TWINS
         else MIN_TWINS)
    st.caption(f"Each one is a new model call on this laptop, about 4–5 s each: ~{n * 4.5 / 60:.0f} min. "
               f"Asking the same product again is instant (cached).")

    if st.button("Ask the twins", type="primary", disabled=not text.strip()):
        try:
            llm = get_llm()
        except Exception as e:  # Ollama not running, model missing, or digest changed
            st.error(f"The local model is not available: {e}. Start the Ollama app and try again.")
            return
        draw = pool.sample(n, random_state=SEED)
        add = product_sentence(text)
        bar, rows = st.progress(0.0, text="Asking the twins..."), []
        for i, r in enumerate(draw.itertuples(index=False), 1):
            ans, rec = llm.ask(purpose=PURPOSE, item_id=int(r.raw_row), system=r.system,
                               prompt=r.prompt + " " + add, schema=run_personas.SCHEMA,
                               temperature=run_personas.TEMPERATURE, seed=int(r.seed))
            ok = run_personas.valid(ans)
            rows.append({"raw_row": r.raw_row, "airline": r.airline, "seat_type": r.seat_type, "haul": r.haul,
                         "traveller": r.type_of_traveller, "real_rating": r.overall_rating,
                         "rating_without": r.base_overall, "rating_with": ans["overall"] if ok else None,
                         "recommend_without": r.base_recommended, "recommend_with": ans["recommended"] if ok else None,
                         "reason_without": r.base_reason, "reason_with": ans.get("reason") if ok else None,
                         "valid": ok, "prompt_with_product": r.prompt + " " + add})
            bar.progress(i / n, text=f"Asked {i} of {n} ({llm.sent} new calls, {llm.cached} from the cache)")
        st.session_state["test"] = {"text": text.strip(), "sentence": add, "rows": pd.DataFrame(rows)}

    if "test" in st.session_state:
        show_test(st.session_state["test"])


def show_test(t):
    d = t["rows"]
    bad = (~d["valid"]).sum()
    v = d[d["valid"]].copy()
    st.markdown(f"#### Result for: *{t['text']}*")
    st.caption(f"Added to each twin's prompt: \"{t['sentence']}\" · {len(v)} valid answers"
               + (f", {bad} invalid (left out)" if bad else ""))
    if v.empty:
        st.error("No valid answers.")
        return
    diff = (v["rating_with"] - v["rating_without"]).to_numpy(dtype=float)
    lo, hi = boot_ci(diff)
    c = st.columns(4)
    c[0].metric("These reviewers, real rating", f"{v['real_rating'].mean():.2f}")
    c[1].metric("Twins without the product", f"{v['rating_without'].mean():.2f}")
    c[2].metric("Twins with the product", f"{v['rating_with'].mean():.2f}")
    c[3].metric("Mean change", f"{diff.mean():+.2f}", f"95% CI {lo:+.2f} to {hi:+.2f}", delta_color="off")
    up, same, down = (diff > 0).mean(), (diff == 0).mean(), (diff < 0).mean()
    rec0, rec1 = v["recommend_without"].mean(), v["recommend_with"].astype(bool).mean()
    if lo > 0:
        verdict = "The twins rate the flight **higher** with this product (the CI is above 0)."
    elif hi < 0:
        verdict = "The twins rate the flight **lower** with this product (the CI is below 0)."
    else:
        verdict = "**No clear change**: the CI includes 0."
    st.markdown(f"{verdict} {up:.0%} of the twins rated higher, {same:.0%} the same, {down:.0%} lower. "
                f"Would recommend: {rec0:.0%} without, {rec1:.0%} with. The CI is a bootstrap over these "
                f"{len(v)} twins only (seed {SEED}).")
    dist = pd.DataFrame({"without": v["rating_without"].value_counts(),
                         "with product": v["rating_with"].value_counts()}).reindex(range(1, 11)).fillna(0)
    dist.index.name = "rating"
    st.bar_chart(dist, stack=False, x_label="Rating (1–10)", y_label="Twins")
    st.markdown("**Five twins, side by side**")
    st.dataframe(v.head(5)[["airline", "seat_type", "real_rating", "rating_without", "reason_without",
                            "rating_with", "reason_with"]], hide_index=True, width="stretch")
    st.download_button("Download all answers (.xlsx)", to_xlsx(d.drop(columns="valid")),
                       file_name="product_test.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def main():
    st.set_page_config(page_title="Synthetic passengers", page_icon="✈️", layout="wide")
    st.title("Synthetic passengers")
    m, hyp, band, air = load_results()
    twins = load_twins()
    t1, t2 = st.tabs(["Results", "Try a new product"])
    with t1:
        results_tab(m, hyp, band, air)
    with t2:
        product_tab(m, twins)


main()
