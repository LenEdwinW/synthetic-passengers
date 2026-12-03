"""10_app.py: a small UI for the results and for trying a new product on the synthetic passengers.

Optional part of plan.md §9 (built 2026-11-20 at the user's request, after draft 1 of the write-up; redesigned
the same day: interactive charts, explanations). It is NOT part of the analysis: it adds no numbers to results/
and changes no file the analysis reads. Every number it shows is read from results/ or computed for display
from results/09_compare/pairs.csv; numbers for the write-up come from the results files themselves (rule 3).

Input   results/09_compare/hypotheses.csv, metrics.csv, pairs.csv, exploratory_airline_means.csv   (09_compare.py)
        results/11_placebo/summary.csv   the placebo benchmark for the product test (11_placebo.py)
        data/derived/sample.csv          the 3,000 real reviewers (04_sample.py)
        data/derived/prompts.jsonl       their L2 persona prompts (07_make_personas.py)
        data/derived/synthetic.csv       their L2 answers WITHOUT the product (08_run_personas.py)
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
     share with and without, the real reviewers' own ratings for scale, and the placebo benchmark.
The analysis found the twins unreliable (no usable levels or ranking; gaps compressed), so every test
result is shown with that warning, taken live from results/09_compare/metrics.csv.

Chart colours: the validated reference palette of the dataviz skill (slots 1-3, checked light and dark,
all pairs): blue = real passengers / with product, orange = synthetic twins, aqua = third category.
"""

import html
import importlib
import io
import time
import sys
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

sys.path.insert(0, str(Path(__file__).parent))
make_personas = importlib.import_module("07_make_personas")   # airline display names
run_personas = importlib.import_module("08_run_personas")     # SCHEMA, TEMPERATURE, valid()

RES = Path("results/09_compare")
PLACEBO = Path("results/11_placebo/summary.csv")
MENTIONS = Path("results/14_check_placebo/mentions.csv")   # does the reason name the product (14_check_placebo.py)
SAMPLE = Path("data/derived/sample.csv")
PROMPTS = Path("data/derived/prompts.jsonl")
SYNTH = Path("data/derived/synthetic.csv")
SEED, N_BOOT = 20595, 2000
PURPOSE = "app_product_v1"
# At least 30 twins per test: adding ANY sentence reshuffles single answers (only 23-30% keep their
# rating in results/11_placebo/), so with 10 twins the noise is as large as a real effect.
MIN_TWINS = 30

BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#9a9993"
LIGHT_SLOTS = ("#2a78d6", "#eb6834", "#1baf7a")   # dataviz reference palette, light steps (validated)
DARK_SLOTS = ("#3987e5", "#d95926", "#199e70")    # same hues, dark steps (validated against the dark surface)


def set_palette(dark):
    """Charts use the light or the dark steps of the same three hues, following the app theme."""
    global BLUE, ORANGE, AQUA
    BLUE, ORANGE, AQUA = DARK_SLOTS if dark else LIGHT_SLOTS
REAL, TWIN = "Real passengers", "Synthetic twins"
SEAT = {"economy_class": "Economy", "premium_economy": "Premium economy", "business_class": "Business",
        "first_class": "First"}
HAUL = {"short_haul": "Short haul (< 1,500 km)", "medium_haul": "Medium haul (1,500–4,000 km)",
        "long_haul": "Long haul (> 4,000 km)", "unknown": "Unknown distance"}
TRAVELLER = {"solo_leisure": "Solo leisure", "couple_leisure": "Couple leisure", "family_leisure": "Family leisure",
             "business": "Business trip"}
MODEL_NAMES = {"full_service": "Full-service", "low_cost": "Low-cost", "hybrid": "Hybrid"}
EXAMPLES = {"📶 Free Wi-Fi": "free high-speed Wi-Fi for the whole flight",
            "🧳 Carry-on fee": "a fee of 20 euros for every carry-on bag",
            "🎨 New headrest logo": "a new logo printed on the headrest covers",
            "🛏️ Lie-flat beds": "lie-flat beds with direct aisle access for every seat"}

CSS = """
<style>
/* hide Streamlit's own toolbar (Deploy button, ⋮ menu); the app's toolbar drives the same menu items */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stToolbarActions"] {display: none !important;}
[data-testid="stMainMenuPopover"], div[data-baseweb="popover"]:has([data-testid^="stMainMenuItem"]) {opacity: 0 !important;}
.block-container {max-width: 1150px; padding-top: 3.4rem;}
.lead {font-size: 1.15rem; line-height: 1.55; opacity: .9;}
.kicker {text-transform: uppercase; letter-spacing: .08em; font-size: .75rem; font-weight: 600; opacity: .6;
         margin-bottom: .2rem;}
.pill {display: inline-block; padding: .1rem .55rem; border-radius: 999px; font-size: .8rem; font-weight: 600;}
.pill.yes {background: rgba(27,175,122,.18);}
.pill.no {background: rgba(227,73,72,.18);}
.pill.maybe {background: rgba(237,161,0,.22);}
.pill.na {background: rgba(154,153,147,.25);}
.cards {display: grid; gap: 1rem; margin: .4rem 0 1.1rem;}
.cards.c2 {grid-template-columns: repeat(2, minmax(0, 1fr));}
.cards.c3 {grid-template-columns: repeat(3, minmax(0, 1fr));}
@media (max-width: 760px) {.cards.c2, .cards.c3 {grid-template-columns: 1fr;}}
.card {border-radius: 14px; padding: 1rem 1.15rem 1.05rem; border: 1px solid color-mix(in srgb, var(--accent) 30%, transparent);
       border-top: 4px solid var(--accent); background: color-mix(in srgb, var(--accent) 8%, transparent);}
.card-head {display: flex; align-items: center; gap: .6rem; margin-bottom: .5rem;}
.card-icon {display: inline-flex; align-items: center; justify-content: center; flex: 0 0 2.1rem; height: 2.1rem;
            border-radius: 10px; background: color-mix(in srgb, var(--accent) 22%, transparent); font-size: 1.1rem;
            font-weight: 700;}
.card-title {font-weight: 700; font-size: 1.03rem; line-height: 1.25;}
.card-body {font-size: .94rem; line-height: 1.5;}
.card-body p {margin: 0 0 .45rem;}
.card-body ul {margin: .2rem 0 .2rem 1.1rem; padding: 0;}
.card-here {margin-top: .55rem; padding-top: .55rem; border-top: 1px dashed color-mix(in srgb, var(--accent) 40%, transparent);}
.card-foot {margin-top: .6rem;}
.ov {position: fixed; inset: 0; z-index: 999999; display: flex; align-items: center; justify-content: center;
      background: rgba(10, 12, 16, .55); backdrop-filter: blur(4px);}
.ov-box {width: min(460px, 90vw); border-radius: 20px; padding: 1.6rem 1.8rem 1.4rem; text-align: center;
         box-shadow: 0 20px 60px rgba(0,0,0,.35);}
.ov-sky {height: 64px; position: relative; overflow: hidden; margin-bottom: .4rem;}
.ov-plane {position: absolute; top: 14px; left: 0; font-size: 2.4rem; animation: fly 2.6s ease-in-out infinite;}
@keyframes fly {0% {transform: translate(-10%, 8px) rotate(4deg);} 50% {transform: translate(calc(min(460px, 90vw) - 6rem), -6px) rotate(-4deg);}
                100% {transform: translate(-10%, 8px) rotate(4deg);}}
.ov-title {font-size: 1.35rem; font-weight: 700;}
.ov-sub {opacity: .7; margin: .2rem 0 1rem; font-size: .95rem;}
.ov-bar {height: 12px; border-radius: 999px; overflow: hidden;}
.ov-bar > div {height: 100%; border-radius: 999px; transition: width .4s ease;
               background: repeating-linear-gradient(45deg, #2a78d6 0 12px, #3f8ae0 12px 24px);
               background-size: 34px 34px; animation: stripes 1s linear infinite;}
@keyframes stripes {to {background-position: 34px 0;}}
.ov-count {margin-top: .7rem; font-size: .95rem;}
.ov-note {margin-top: .5rem; font-size: .82rem; opacity: .65;}
.st-key-toolbar {gap: .35rem !important;}
.st-key-toolbar button {border-radius: 999px; padding: 0 .7rem; min-height: 1.95rem; height: 1.95rem;}
.st-key-toolbar button p, .st-key-toolbar label p {font-size: .84rem;}
.st-key-toolbar [data-testid="stCheckbox"], .st-key-toolbar label {margin: 0 0 0 .35rem !important; align-items: center;}
.flash {position: fixed; top: 7.5rem; left: 50%; transform: translateX(-50%); z-index: 999990; pointer-events: none;
         display: flex; align-items: center; gap: .6rem; padding: .7rem 1.2rem; border-radius: 999px; font-weight: 600;
         background: #2a78d6; color: #fff; box-shadow: 0 8px 28px rgba(0,0,0,.22); animation: 2.4s ease forwards;}
.flash .spin {display: inline-block; animation: .8s linear 2;}
/* Streamlit reuses the same element on the next click, and a finished animation doesn't restart by itself.
   Two identical animations, alternated on every click, make the browser play it again each time. */
.flash.f0 {animation-name: flash0;} .flash.f1 {animation-name: flash1;}
.flash.f0 .spin {animation-name: spin0;} .flash.f1 .spin {animation-name: spin1;}
@keyframes flash0 {0% {opacity: 0; transform: translate(-50%, -14px);} 12% {opacity: 1; transform: translate(-50%, 0);}
                   80% {opacity: 1;} 100% {opacity: 0; transform: translate(-50%, -8px);}}
@keyframes flash1 {0% {opacity: 0; transform: translate(-50%, -14px);} 12% {opacity: 1; transform: translate(-50%, 0);}
                   80% {opacity: 1;} 100% {opacity: 0; transform: translate(-50%, -8px);}}
@keyframes spin0 {to {transform: rotate(360deg);}}
@keyframes spin1 {to {transform: rotate(360deg);}}
.banner {border-radius: 14px; padding: 1rem 1.2rem; margin: .3rem 0 1rem; font-size: 1.02rem; line-height: 1.5;
         background: linear-gradient(90deg, rgba(42,120,214,.14), rgba(235,104,52,.12));}
</style>
"""

# Helpers that run in the main page. Theme and Record screen have no Python API, so they click Streamlit's own
# (hidden) menu items, retrying until the item is there; the toolbar widgets themselves are plain Streamlit widgets.
JS_HELPERS = """
const P = window.parent.document, sleep = ms => new Promise(r => setTimeout(r, ms));
function isDark() {
  const app = P.querySelector('.stApp'); if (!app) return false;
  const m = getComputedStyle(app).backgroundColor.match(/\\d+/g);
  return !!m && (+m[0] + +m[1] + +m[2]) / 3 < 128;
}
async function menuItem(id) {
  for (let attempt = 0; attempt < 8; attempt++) {
    let el = P.querySelector('[data-testid="stMainMenuItem-' + id + '"]');
    if (!el) {
      const b = P.querySelector('[data-testid="stMainMenuButton"]');
      if (b) b.click();
      for (let i = 0; i < 40 && !el; i++) { await sleep(25); el = P.querySelector('[data-testid="stMainMenuItem-' + id + '"]'); }
    }
    if (el) { el.click(); return true; }
    await sleep(200);
  }
  return false;
}
"""
JS_ACTIONS = {
    "dark": "(async () => { for (let k = 0; k < 5 && !isDark(); k++) { await menuItem('theme-Dark'); await sleep(300); } })();",
    "light": "(async () => { for (let k = 0; k < 5 && isDark(); k++) { await menuItem('theme-Light'); await sleep(300); } })();",
    "print": "(async () => { await sleep(150); window.parent.focus(); window.parent.print(); })();",
    "record": "(async () => { await sleep(250); await menuItem('recordScreencast'); })();",
}
WATCH = [Path(__file__), RES / "metrics.csv", RES / "hypotheses.csv", RES / "pairs.csv", PLACEBO]


def request_js(action):
    st.session_state["js_action"] = action


def toolbar():
    """Top bar: plain Streamlit buttons and switches. A requested page action runs once, in this run."""
    ss = st.session_state
    if "dark" not in ss:   # start from the theme the browser remembers
        ss["dark"] = getattr(st.context.theme, "type", None) == "dark"
    with st.container(key="toolbar", horizontal=True, horizontal_alignment="right", vertical_alignment="center",
                      gap="small"):
        st.button("Rerun", icon=":material/refresh:", help="Run the app again from the top (keeps your inputs)",
                  on_click=lambda: ss.update(flash=("🔄", "App rerun")))
        st.button("Clear cache", icon=":material/cleaning_services:",
                  help="Forget the data the app keeps in memory and read every results file from disk again",
                  on_click=lambda: (st.cache_data.clear(), ss.update(flash=("🧹", "Cache cleared · data reloaded from disk"))))
        st.button("Print", icon=":material/print:", help="Print this page or save it as a PDF",
                  on_click=request_js, args=("print",))
        st.button("Record screen", icon=":material/videocam:", help="Record a video of this tab",
                  on_click=request_js, args=("record",))
        st.toggle("⚡ Auto-refresh", key="auto_rerun",
                  help="When on, the app checks every 2 seconds whether a results file or the app's code has changed "
                       "(for example after a script was rerun) and then reloads itself. Off: it only reloads when "
                       "you press Rerun.")
        st.toggle("🌙 Dark mode", key="dark", on_change=lambda: request_js("dark" if ss["dark"] else "light"))
    action = ss.pop("js_action", None)
    if action:
        ss["js_n"] = ss.get("js_n", 0) + 1   # a new iframe each time, so the script runs exactly once
        components.html(f"<script>/* {ss['js_n']} */{JS_HELPERS}{JS_ACTIONS[action]}</script>", height=0)
    if ss.pop("auto_reloaded", False):
        ss["flash"] = ("⚡", "Files changed · the app reloaded itself")
    flash = ss.pop("flash", None)
    if flash:   # a short banner that slides in and fades out, so every reload is visible
        icon, text = flash
        ss["flash_n"] = ss.get("flash_n", 0) + 1
        st.markdown(f"<div class='flash f{ss['flash_n'] % 2}'><span class='spin'>{icon}</span>{html.escape(text)} · "
                    f"{time.strftime('%H:%M:%S')}</div>", unsafe_allow_html=True)
    if ss.get("auto_rerun"):
        watch_files()


@st.fragment(run_every=2)
def watch_files():
    stamp = tuple(f.stat().st_mtime if f.exists() else 0 for f in WATCH)
    if st.session_state.setdefault("watch_stamp", stamp) != stamp:
        st.session_state["watch_stamp"] = stamp
        st.cache_data.clear()
        st.session_state["auto_reloaded"] = True
        st.rerun(scope="app")


def cards(items, cols=3):
    """Equal-height cards in a CSS grid. items: (icon, title, body_html, accent colour)."""
    html = [f"<div class='cards c{cols}'>"]
    for icon, title, body, accent in items:
        html.append(f"<div class='card' style='--accent:{accent}'><div class='card-head'><span class='card-icon'>"
                    f"{icon}</span><span class='card-title'>{title}</span></div><div class='card-body'>{body}</div></div>")
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)



# ---------------------------------------------------------------------------------------------- data
@st.cache_data
def load_results():
    m = pd.read_csv(RES / "metrics.csv", index_col="metric")
    hyp = pd.read_csv(RES / "hypotheses.csv")
    pairs = pd.read_csv(RES / "pairs.csv")
    air = pd.read_csv(RES / "exploratory_airline_means.csv")
    band = pd.read_csv(RES / "exploratory_by_real_band.csv", dtype={"real_band": str})
    air["airline"] = air["airline_name"].map(make_personas.airline_name)
    air["model"] = air["business_model"].map(MODEL_NAMES)
    placebo = pd.read_csv(PLACEBO) if PLACEBO.exists() else None
    return m, hyp, pairs, air, band, placebo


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


def get_llm():
    """A fresh LLM per test, so its cache is re-read from model_calls.jsonl. A cached (st.cache_resource)
    instance kept the cache from app start and re-sent calls another script had logged since (mistakes.md M12)."""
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


def est(m, key):
    return m.loc[key, "estimate"]


def ci(m, key, fmt="{:+.2f}"):
    return f"[{fmt.format(m.loc[key, 'ci_low'])}, {fmt.format(m.loc[key, 'ci_high'])}]"


def section(kicker, title, text):
    st.markdown(f"<div class='kicker'>{kicker}</div>", unsafe_allow_html=True)
    st.subheader(title)
    st.markdown(text)


# ---------------------------------------------------------------------------------------------- charts
def diagonal(lo=1, hi=10, label="Perfect twin"):
    d = pd.DataFrame({"x": [lo, hi], "y": [lo, hi]})
    line = alt.Chart(d).mark_line(strokeDash=[4, 4], color=GREY, strokeWidth=1.5).encode(x="x:Q", y="y:Q")
    txt = alt.Chart(pd.DataFrame({"x": [hi - 0.2], "y": [hi - 0.2], "t": [label]})).mark_text(
        align="right", dy=-8, color=GREY, fontSize=11).encode(x="x:Q", y="y:Q", text="t:N")
    return line + txt


def chart_distribution(pairs):
    l2 = pairs[pairs["level"] == "L2"]
    rows = []
    for who, col in [(REAL, "overall_rating"), (TWIN, "overall")]:
        vc = l2[col].round().astype(int).value_counts().reindex(range(1, 11), fill_value=0)
        rows += [{"rating": k, "who": who, "n": int(v), "share": v / len(l2)} for k, v in vc.items()]
    d = pd.DataFrame(rows)
    pick = alt.selection_point(fields=["who"], bind="legend")
    return alt.Chart(d).mark_bar(cornerRadiusEnd=4, width={"band": 0.42}).encode(
        x=alt.X("rating:O", title="Overall rating (1 = worst, 10 = best)", axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset("who:N", sort=[REAL, TWIN]),
        y=alt.Y("share:Q", title="Share of answers", axis=alt.Axis(format="%", gridOpacity=.3)),
        color=alt.Color("who:N", scale=alt.Scale(domain=[REAL, TWIN], range=[BLUE, ORANGE]),
                        legend=alt.Legend(orient="top", title=None)),
        opacity=alt.condition(pick, alt.value(1), alt.value(.2)),
        tooltip=[alt.Tooltip("who:N", title=" "), alt.Tooltip("rating:O", title="Rating"),
                 alt.Tooltip("n:Q", title="Answers", format=","), alt.Tooltip("share:Q", title="Share", format=".1%")],
    ).add_params(pick).properties(height=320)


def chart_middle(pairs):
    l2 = pairs[pairs["level"] == "L2"]
    d = (l2.groupby(l2["overall_rating"].round().astype(int))
         .agg(n=("overall", "size"), twin=("overall", "mean")).reset_index().rename(columns={"overall_rating": "real"}))
    base = alt.Chart(d).encode(
        x=alt.X("real:Q", title="What the real passenger gave", scale=alt.Scale(domain=[1, 10]),
                axis=alt.Axis(tickCount=10, grid=False)),
        y=alt.Y("twin:Q", title="What their twin gave (mean)", scale=alt.Scale(domain=[1, 10], nice=False),
                axis=alt.Axis(tickCount=10, gridOpacity=.3)))
    line = base.mark_line(color=ORANGE, strokeWidth=2)
    pts = base.mark_point(filled=True, color=ORANGE, size=90, stroke="white", strokeWidth=2, opacity=1).encode(
        tooltip=[alt.Tooltip("real:Q", title="Real rating"), alt.Tooltip("twin:Q", title="Twins' mean", format=".2f"),
                 alt.Tooltip("n:Q", title="Passengers", format=",")])
    return (diagonal() + line + pts).properties(height=320)


def chart_gaps(m):
    gaps = [("Business vs economy class", "business_vs_economy_class"),
            ("Full-service vs low-cost airline", "full_service_vs_low_cost"),
            ("Business vs leisure traveller", "business_vs_leisure_traveller")]
    rows = []
    for label, k in gaps:
        for who, pre in [(REAL, "gap_real_"), (TWIN, "gap_synthetic_")]:
            key = pre + k
            rows.append({"gap": label, "who": who, "value": est(m, key),
                         "lo": m.loc[key, "ci_low"], "hi": m.loc[key, "ci_high"]})
    d = pd.DataFrame(rows)
    enc = dict(y=alt.Y("gap:N", title=None, sort=[g for g, _ in gaps], axis=alt.Axis(labelLimit=220, labelPadding=12)),
               yOffset=alt.YOffset("who:N", sort=[REAL, TWIN]))
    bars = alt.Chart(d).mark_bar(cornerRadiusEnd=4, height={"band": 0.38}).encode(
        x=alt.X("value:Q", title="Gap in mean rating (points)", axis=alt.Axis(gridOpacity=.3),
                scale=alt.Scale(domain=[-0.5, 2.5])),
        color=alt.Color("who:N", scale=alt.Scale(domain=[REAL, TWIN], range=[BLUE, ORANGE]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=[alt.Tooltip("gap:N", title="Gap"), alt.Tooltip("who:N", title=" "),
                 alt.Tooltip("value:Q", title="Points", format="+.2f"),
                 alt.Tooltip("lo:Q", title="95% CI from", format="+.2f"),
                 alt.Tooltip("hi:Q", title="95% CI to", format="+.2f")], **enc)
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color=GREY).encode(x="x:Q")
    return (bars + zero).properties(height=260)


def chart_airlines(air):
    pick = alt.selection_point(fields=["model"], bind="legend")
    hover = alt.selection_point(fields=["airline"], on="pointerover", empty=False)
    domain = ["Full-service", "Low-cost", "Hybrid"]
    base = alt.Chart(air).encode(
        x=alt.X("mean_real:Q", title="Real passengers' mean rating", scale=alt.Scale(domain=[1, 10]),
                axis=alt.Axis(tickCount=10, grid=False)),
        y=alt.Y("mean_synthetic:Q", title="Twins' mean rating", scale=alt.Scale(domain=[1, 10], nice=False),
                axis=alt.Axis(tickCount=10, gridOpacity=.3)))
    pts = base.mark_point(filled=True, stroke="white", strokeWidth=2, opacity=1).encode(
        color=alt.Color("model:N", scale=alt.Scale(domain=domain, range=[BLUE, ORANGE, AQUA]),
                        legend=alt.Legend(orient="top", title=None)),
        size=alt.condition(hover, alt.value(260), alt.value(110)),
        opacity=alt.condition(pick, alt.value(1), alt.value(.15)),
        tooltip=[alt.Tooltip("airline:N", title="Airline"), alt.Tooltip("model:N", title="Business model"),
                 alt.Tooltip("mean_real:Q", title="Real mean", format=".2f"),
                 alt.Tooltip("mean_synthetic:Q", title="Twins' mean", format=".2f"),
                 alt.Tooltip("rank_real:Q", title="Real rank", format=".0f"),
                 alt.Tooltip("rank_synthetic:Q", title="Twins' rank", format=".0f")],
    ).add_params(pick, hover)
    named = air[air["airline_name"].isin(["singapore-airlines", "qatar-airways", "china-southern-airlines",
                                          "garuda-indonesia"])]
    labels = alt.Chart(named).mark_text(align="left", dx=9, fontSize=11, color="#52514e").encode(
        x="mean_real:Q", y="mean_synthetic:Q", text="airline:N")
    return (diagonal(label="Twins = real") + pts + labels).properties(height=430)


def chart_change(diff):
    vc = pd.Series(diff).round().astype(int).value_counts().sort_index()
    d = pd.DataFrame({"change": vc.index, "twins": vc.values})
    d["direction"] = np.select([d["change"] > 0, d["change"] < 0], ["higher", "lower"], "same")
    return alt.Chart(d).mark_bar(cornerRadiusEnd=4, width={"band": 0.7}).encode(
        x=alt.X("change:O", title="Change in a twin's rating (with − without)", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("twins:Q", title="Twins", axis=alt.Axis(gridOpacity=.3, tickMinStep=1)),
        color=alt.Color("direction:N", scale=alt.Scale(domain=["higher", "same", "lower"], range=[BLUE, GREY, ORANGE]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=[alt.Tooltip("change:O", title="Change"), alt.Tooltip("twins:Q", title="Twins")],
    ).properties(height=260)


def chart_benchmark(placebo, this_label, change, lo, hi):
    names = {"positive": "📶 Free Wi-Fi", "neutral": "🎨 New headrest logo", "negative": "🧳 Carry-on fee"}
    rows = [{"product": names.get(r["product"], r["product"]), "change": r["mean_change"], "lo": r["ci_low"],
             "hi": r["ci_high"], "kind": "Placebo test, 30 twins"} for _, r in placebo.iterrows()]
    rows.append({"product": f"▶ Your test: {this_label}", "change": change, "lo": lo, "hi": hi, "kind": "Your test"})
    d = pd.DataFrame(rows)
    enc = dict(y=alt.Y("product:N", title=None, sort=list(d["product"]), axis=alt.Axis(labelLimit=320)))
    kinds = alt.Scale(domain=["Your test", "Placebo test, 30 twins"], range=[BLUE, GREY])
    err = alt.Chart(d).mark_rule(strokeWidth=2).encode(
        x="lo:Q", x2="hi:Q", color=alt.Color("kind:N", scale=kinds, legend=None), **enc)
    pts = alt.Chart(d).mark_point(filled=True, size=120, stroke="white", strokeWidth=2, opacity=1).encode(
        x=alt.X("change:Q", title="Mean change in rating, with 95% CI", axis=alt.Axis(gridOpacity=.3)),
        color=alt.Color("kind:N", scale=kinds, legend=alt.Legend(orient="top", title=None)),
        tooltip=[alt.Tooltip("product:N", title="Product"), alt.Tooltip("change:Q", title="Change", format="+.2f"),
                 alt.Tooltip("lo:Q", title="CI from", format="+.2f"), alt.Tooltip("hi:Q", title="CI to", format="+.2f")],
        **enc)
    zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color=GREY, strokeDash=[4, 4]).encode(x="x:Q")
    return (zero + err + pts).properties(height=200)


# ---------------------------------------------------------------------------------------------- pages
VERDICT_TEXT = {
    "H1": ("Twins rate higher", "Yes, but mostly because they avoid low scores: a real 1 becomes a 6."),
    "H2": ("Twins' answers are narrower", "Clearly: their spread is less than half the real one."),
    "H3 business_vs_economy_class": ("Business beats economy, but less", "Right direction, gap shrunk to well under half."),
    "H3 business_vs_leisure_traveller": ("Business vs leisure travellers", "Not testable: real travellers rate about the same."),
    "H3 full_service_vs_low_cost": ("Full-service beats low-cost, but less?", "Points that way, but with 30 airlines the CI is too wide."),
    "H4": ("Same airline ranking", "Only moderate (ρ 0.49), just under the 0.5 bar set in advance."),
    "H5": ("More persona detail helps", "No: telling a twin about its frequent-flyer membership did not reduce its error."),
}


def pill(verdict):
    v = str(verdict).lower()
    if v.startswith("supported"):
        return "<span class='pill yes'>✓ supported</span>"
    if v == "no":
        return "<span class='pill no'>✗ no</span>"
    return "<span class='pill no'>✗ rejected</span>"


def results_tab(m, hyp, pairs, air):
    st.markdown("<div class='kicker'>The answer in one sentence</div>", unsafe_allow_html=True)
    st.markdown(
        "<p class='lead'>Synthetic passengers know the <b>broad picture</b> (business class is better, some airlines "
        "have a strong brand) but almost nothing about <b>the individual flight</b>: they answer in the middle, too "
        "high on average, far too narrow, and they rank airlines only moderately. As a stand-in for real passenger "
        "ratings, they are <b>not usable</b>.</p>", unsafe_allow_html=True)
    c = st.columns(4)
    c[0].metric("Real passengers, mean rating", f"{est(m, 'mean_real'):.2f}",
                help="3,000 real Skytrax reviews from 30 airlines, rated 1–10.")
    c[1].metric("Their twins, mean rating", f"{est(m, 'mean_synthetic'):.2f}",
                f"{est(m, 'bias_mean_diff'):+.2f} points {ci(m, 'bias_mean_diff')}", delta_color="off", delta_arrow="off",
                help="Each twin knows its passenger's trip (airline, seat, route, date), not how it went. H1.")
    c[2].metric("Spread of twins vs real", f"{est(m, 'sd_ratio'):.0%}",
                f"SD {est(m, 'sd_synthetic'):.2f} vs {est(m, 'sd_real'):.2f}", delta_color="off", delta_arrow="off",
                help="Standard deviation of the twins' ratings divided by the real one. 100% = same spread. H2.")
    c[3].metric("Airline ranking agreement", f"ρ {est(m, 'spearman_rho_airlines'):.2f}",
                f"95% CI {ci(m, 'spearman_rho_airlines', '{:.2f}')}", delta_color="off", delta_arrow="off",
                help="Spearman correlation of the 30 airline means, real vs twins. 1 = same order. H4.")
    st.caption("95% confidence intervals from a cluster bootstrap by airline (2,000 resamples). "
               "Source: `results/09_compare/` (`src/09_compare.py`).")

    st.divider()
    section("Finding 1 · H1 and H2", "Real passengers love it or hate it; twins answer 6",
            "Real reviewers mostly give a **1** or a **high score**: people with a strong experience write reviews. "
            "The twins pile up on **6** and never give a 1. Click a legend entry to show one group only.")
    st.altair_chart(chart_distribution(pairs), width="stretch")
    a, b = st.columns([3, 2], vertical_alignment="center")
    a.altair_chart(chart_middle(pairs), width="stretch")
    b.markdown("**Same passengers, side by side.** Each dot is all passengers who gave one real rating. "
               "If the twins knew how the flight went, the dots would sit on the dashed line.\n\n"
               "Instead the line is almost **flat**: a twin gives about 6 whether its passenger gave a 1 or a 10. "
               "So the twins' higher mean (H1) is not general positivity; it is a **pull to the middle** that "
               "lifts the many real 1s. For passengers who loved their flight, the twins are actually *lower*.")

    st.divider()
    section("Finding 2 · H3", "Group differences point the right way, but shrink",
            "How much better does one group rate than another? Each bar is a gap in mean rating; hover a bar for its 95% CI.")
    a, b = st.columns([3, 2], vertical_alignment="center")
    a.altair_chart(chart_gaps(m), width="stretch")
    b.markdown(f"- **Seat class:** the twins know business is better, but put the gap at "
               f"{est(m, 'gap_ratio_business_vs_economy_class'):.0%} of its real size.\n"
               f"- **Airline type:** full-service beats low-cost for both, but with only 30 airlines the "
               f"interval is too wide to say whether the twins shrink it.\n"
               f"- **Traveller type:** real business and leisure travellers rate about the same, so there is "
               f"no gap to reproduce.")

    st.divider()
    section("Finding 3 · H4", "The twins rank airlines by reputation, not by experience",
            "Each dot is one airline. On the dashed line, the twins would match the real passengers exactly. "
            "Hover a dot for its ranks; click the legend to show one business model.")
    a, b = st.columns([3, 2], vertical_alignment="center")
    a.altair_chart(chart_airlines(air), width="stretch")
    top_real = air.sort_values("rank_real").head(2)
    b.markdown(f"- Almost every dot sits **above** the line: the twins are too generous to most airlines, "
               f"off by {est(m, 'mae_airline_means'):.2f} points on average.\n"
               f"- Strong global brands (Singapore, Qatar) come out on top for the twins.\n"
               f"- The two airlines real reviewers rate best, **{top_real.iloc[0]['airline']}** and "
               f"**{top_real.iloc[1]['airline']}**, end up at ranks {top_real.iloc[0]['rank_synthetic']:.0f} and "
               f"{top_real.iloc[1]['rank_synthetic']:.0f} of 30 for the twins.\n\n"
               f"Ranking agreement ρ = {est(m, 'spearman_rho_airlines'):.2f}: moderate, and far from the 0.7 "
               f"an airline would need to rely on it.")
    with b.expander("All 30 airlines as a table"):
        st.dataframe(air[["airline", "model", "mean_real", "mean_synthetic", "rank_real", "rank_synthetic"]]
                     .rename(columns={"airline": "Airline", "model": "Model", "mean_real": "Real mean",
                                      "mean_synthetic": "Twins' mean", "rank_real": "Real rank",
                                      "rank_synthetic": "Twins' rank"}),
                     hide_index=True, width="stretch")

    st.divider()
    section("Finding 4 · H5", "More detail about the passenger did not make the twins better",
            f"For the {est(m, 'h5_n_trait_subset'):.0f} reviewers who mention a frequent-flyer membership, the twin was "
            "asked twice: once as before, once with one added sentence: *“You hold elite status in a frequent-flyer "
            "programme.”* (54 reviewers) or *“You are a member of a frequent-flyer programme.”* (28).")
    c = st.columns(3)
    c[0].metric("Too high, without membership", f"{est(m, 'h5_bias_L2'):+.2f} points")
    c[1].metric("Too high, with membership", f"{est(m, 'h5_bias_L3'):+.2f} points")
    c[2].metric("Error change (L2 − L3)", f"{est(m, 'h5_mae_diff_L2_minus_L3'):+.2f}",
                f"95% CI {ci(m, 'h5_mae_diff_L2_minus_L3')}", delta_color="off", delta_arrow="off",
                help="Mean absolute error without minus with the membership sentence. Negative = larger error with the sentence; the CI includes 0, so it did not help, but a real increase is not shown.")
    st.markdown("The sentence did not reduce the error; its CI includes 0, so whether it made the error larger is "
                "not shown. The twins did rate higher with it: the model seems to read membership as *“valued "
                "customer, good trip”*, while members who write reviews are often complaining. Only that one "
                "sentence differs, so this is a comparison **inside this model**; it says nothing about real passengers.")

    st.divider()
    section("Scorecard", "Every hypothesis, judged by the rule fixed before the run",
            "The rules are in `plan.md` §3; they were written down before any twin had answered.")
    for _, r in hyp.iterrows():
        if r["hypothesis"] == "Verdict":
            title, plain = r["statement"].split("(")[0].strip(), "Judged by the verdict rule in `plan.md` §3."
        else:
            title, plain = VERDICT_TEXT.get(r["hypothesis"], (r["statement"], ""))
        with st.container(border=True):
            a, b = st.columns([1, 4], vertical_alignment="center")
            a.markdown(f"**{r['hypothesis'].split(' ')[0]}**<br>{pill(r['verdict'])}", unsafe_allow_html=True)
            b.markdown(f"**{title}.** {plain}<br><span style='opacity:.65;font-size:.85rem'>"
                       f"{r['statement']} · {r['estimate [95% CI]']}</span>", unsafe_allow_html=True)


def product_tab(m, twins, placebo):
    st.markdown("<div class='kicker'>What if an airline launched something new?</div>", unsafe_allow_html=True)
    st.markdown("<p class='lead'>Describe a new product or service. The app asks real passengers' twins about "
                "their flight again, this time with your product on board, and shows how their answers change.</p>",
                unsafe_allow_html=True)
    cards([("👥", "1 · Pick the passengers", "Choose who should answer: airline, seat class, flight length and "
                                              "traveller type. The app draws real reviewers from the 3,000.", BLUE),
           ("✍️", "2 · Add one sentence", "Each twin gets its usual prompt plus <i>“On this flight, the airline "
                                         "offered something new: …”</i>. Nothing else changes, not even the random "
                                         "seed.", ORANGE),
           ("⚖️", "3 · Compare", "The twin's answer without the product is already known. The difference per twin is "
                                "the product's effect on <b>this model</b>.", AQUA)], cols=3)

    with st.expander("⚠️ How far can you trust the answer? Read this first"):
        st.markdown(
            f"The twins were tested against 3,000 real reviewers (the Results tab) and failed both usability tests: "
            f"airline ranking ρ {est(m, 'spearman_rho_airlines'):.2f} (0.7 needed), airline means off by "
            f"{est(m, 'mae_airline_means'):.2f} points (0.5 allowed). They rate {est(m, 'bias_mean_diff'):+.2f} "
            f"points too high with {est(m, 'sd_ratio'):.0%} of the real spread, and the clearest real group gap "
            f"(business vs economy) came out at {est(m, 'gap_ratio_business_vs_economy_class'):.0%} of its size.\n\n"
            "A placebo test showed that the twins do tell products apart (a neutral logo changes nothing), but their "
            "**rating goes up easily and hardly down**, while their **recommendation follows both ways**. "
            "So read a result here as *how this model reacts to your description*, not as real demand. "
            "Use it to explore ideas, not to decide.")

    st.markdown("##### Your product")
    if "product_text" not in st.session_state:
        st.session_state["product_text"] = ""
    st.caption("💡 **Examples only.** Click one to fill in the box below, or write your own product. The first "
               "three are the placebo-test products, so their answers are already saved and appear instantly.")
    for col, (label, text) in zip(st.columns(len(EXAMPLES)), EXAMPLES.items()):
        col.button(label, on_click=lambda t=text: st.session_state.update(product_text=t), width="stretch")
    text = st.text_area("Your product, described as the passenger would experience it",
                        key="product_text", placeholder="e.g. a free hot meal on every flight", max_chars=300)

    st.markdown("##### Who should answer?")
    a, b = st.columns(2)
    airlines = ["All 30 airlines"] + sorted(twins["airline"].unique())
    airline = a.selectbox("Airline", airlines)
    seats = a.multiselect("Seat class", list(SEAT), default=list(SEAT), format_func=SEAT.get)
    hauls = b.multiselect("Flight length", list(HAUL), default=list(HAUL), format_func=HAUL.get)
    travs = b.multiselect("Traveller type", list(TRAVELLER), default=list(TRAVELLER), format_func=TRAVELLER.get)

    pool = twins[twins["seat_type"].isin(seats) & twins["haul"].isin(hauls) & twins["type_of_traveller"].isin(travs)]
    if airline != airlines[0]:
        pool = pool[pool["airline"] == airline]
    if len(pool) < MIN_TWINS:
        st.info(f"Only {len(pool)} real reviewers match. Widen the filters to at least {MIN_TWINS}: with fewer "
                f"twins, the noise in single answers is as large as a real effect (`results/11_placebo/`).")
        return
    top = min(100, len(pool))
    a, b = st.columns([3, 2], vertical_alignment="bottom")
    with a:
        n = st.slider("How many twins to ask", MIN_TWINS, top, MIN_TWINS) if top > MIN_TWINS else MIN_TWINS
    b.caption(f"**{len(pool):,}** of {len(twins):,} real reviewers match. Each twin is one model call on this "
              f"laptop (~4–5 s): about **{n * 4.5 / 60:.0f} min**. A repeated test is instant (cached).")

    running = st.session_state.get("running", False)
    st.button("⏳ Asking the twins… please wait" if running else "✈️ Ask the twins", type="primary",
              disabled=running or not text.strip(), width="stretch",
              on_click=lambda: st.session_state.update(running=True, test_error=None))
    if running:   # the click set "running"; this run does the work with the button disabled, then reruns
        try:
            run_test(pool, n, text)
        finally:
            st.session_state["running"] = False
        st.rerun()
    if st.session_state.get("test_error"):
        st.error(st.session_state["test_error"])
    if "test" in st.session_state:
        show_test(st.session_state["test"], placebo)


def overlay(box, i, n, text, eta):
    """Full-screen waiting overlay with an animated plane and a progress bar (re-drawn after every twin)."""
    dark = st.session_state.get("dark", False)
    bg, fg, track = ("#262624", "#f0efec", "#3a3936") if dark else ("#ffffff", "#31333f", "#e8e7e3")
    pct = 100 * i / n
    box.markdown(
        f"<div class='ov'><div class='ov-box' style='background:{bg};color:{fg}'>"
        f"<div class='ov-sky'><span class='ov-plane'>✈️</span></div>"
        f"<div class='ov-title'>Asking the twins…</div>"
        f"<div class='ov-sub'>“{html.escape(text.strip()[:80])}”</div>"
        f"<div class='ov-bar' style='background:{track}'><div style='width:{pct:.0f}%'></div></div>"
        f"<div class='ov-count'><b>{i}</b> of <b>{n}</b> twins answered · {eta}</div>"
        f"<div class='ov-note'>The model runs on this laptop, one twin at a time. Please wait and keep this tab open."
        f"</div></div></div>", unsafe_allow_html=True)


def run_test(pool, n, text):
    box = st.empty()
    overlay(box, 0, n, text, f"about {n * 4.5 / 60:.0f} min")
    try:
        llm = get_llm()
    except Exception as e:  # Ollama not running, model missing, or digest changed
        box.empty()
        st.session_state["test_error"] = f"The local model is not available: {e}. Start the Ollama app and try again."
        return
    draw = pool.sample(n, random_state=SEED)
    add = product_sentence(text)
    rows, t0 = [], time.time()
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
        left = (time.time() - t0) / i * (n - i)
        eta = "done" if i == n else (f"about {left / 60:.0f} min left" if left >= 90 else f"about {left:.0f} s left")
        overlay(box, i, n, text, eta)
    box.empty()
    st.session_state["test"] = {"text": text.strip(), "sentence": add, "rows": pd.DataFrame(rows)}


def show_test(t, placebo):
    d = t["rows"]
    bad = int((~d["valid"]).sum())
    v = d[d["valid"]].copy()
    st.divider()
    st.markdown("<div class='kicker'>Result</div>", unsafe_allow_html=True)
    st.subheader(f"“{t['text']}”")
    st.caption(f"Added to each twin's prompt: “{t['sentence']}” · {len(v)} valid answers"
               + (f", {bad} invalid (left out)" if bad else ""))
    if v.empty:
        st.error("No valid answers.")
        return
    diff = (v["rating_with"] - v["rating_without"]).to_numpy(dtype=float)
    lo, hi = boot_ci(diff)
    rec0, rec1 = v["recommend_without"].mean(), v["recommend_with"].astype(bool).mean()
    c = st.columns(4)
    c[0].metric("Twins without the product", f"{v['rating_without'].mean():.2f}",
                help="Their answer from the main run, before the product existed.")
    c[1].metric("Twins with the product", f"{v['rating_with'].mean():.2f}",
                f"{diff.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]", delta_color="normal" if lo > 0 or hi < 0 else "off",
                delta_arrow="auto" if lo > 0 or hi < 0 else "off",
                help="Mean change with a 95% bootstrap CI over these twins.")
    c[2].metric("Would recommend", f"{rec1:.0%}", f"{(rec1 - rec0) * 100:+.0f} pts (was {rec0:.0%})",
                help="In the placebo test, this reacted more clearly than the rating.")
    c[3].metric("Real passengers' own rating", f"{v['real_rating'].mean():.2f}",
                help="What these reviewers actually gave their (real) flight, for scale.")
    if lo > 0:
        verdict = "📈 The twins rate the flight **higher** with this product: the whole 95% CI is above 0."
    elif hi < 0:
        verdict = "📉 The twins rate the flight **lower** with this product: the whole 95% CI is below 0."
    else:
        verdict = "➖ **No clear change in the rating**: the 95% CI includes 0."
    up, same, down = (diff > 0).mean(), (diff == 0).mean(), (diff < 0).mean()
    st.markdown(f"{verdict} {up:.0%} of the twins rated higher, {same:.0%} the same, {down:.0%} lower.")

    a, b = st.columns([3, 2], vertical_alignment="center")
    with a:
        st.markdown("**How each twin's rating moved**")
        st.altair_chart(chart_change(diff), width="stretch")
    b.caption("Each bar counts the twins whose rating moved by that many points. Even an irrelevant sentence "
              "moves single answers by a point or two (the model samples at temperature 0.8), so read the whole "
              "group, not one twin.")
    if placebo is not None:
        st.markdown("**Compared with the placebo test**")
        st.altair_chart(chart_benchmark(placebo, t["text"][:45], diff.mean(), lo, hi), width="stretch")
        st.caption("Grey: the same 30 twins asked about a useful, a neutral and a negative product "
                   "(`results/11_placebo/`). If your product lands near the neutral one, the twins don't care. "
                   "The example buttons ask the same 30 twins with the same wording, so they reproduce the grey dots.")

    with st.expander(f"Read what the twins said ({len(v)} twins)"):
        show = v[["airline", "seat_type", "real_rating", "rating_without", "reason_without", "rating_with",
                  "reason_with"]].rename(columns={"airline": "Airline", "seat_type": "Seat", "real_rating": "Real",
                                                  "rating_without": "Before", "reason_without": "Reason before",
                                                  "rating_with": "After", "reason_with": "Reason after"})
        st.dataframe(show, hide_index=True, width="stretch")
    st.download_button("⬇️ Download all answers (.xlsx)", to_xlsx(d.drop(columns="valid")),
                       file_name="product_test.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def about_tab(m):
    st.markdown("<div class='kicker'>About this study</div>", unsafe_allow_html=True)
    st.subheader("Can AI “synthetic passengers” stand in for real ones?")
    st.markdown("<div class='banner'>Vendors sell AI personas as a cheap substitute for passenger surveys. This study "
                "tests that claim on real data: 3,000 real airline reviewers each get an AI twin, and the twins' "
                "ratings are compared with the real ones. Course 20595 Business Analytics, Bocconi.</div>",
                unsafe_allow_html=True)
    cards([("🗂️", "The data",
            "<ul><li>64,740 Skytrax airline reviews (2015–2025), cleaned to 64,540.</li>"
            f"<li>A sample of <b>{est(m, 'n'):,.0f} reviews</b>: the 30 airlines with the most reviews, 100 each, "
            "balanced by seat class and traveller type.</li>"
            "<li>Each review gives an overall rating (1–10) and whether the reviewer recommends the airline.</li></ul>",
            BLUE),
           ("🧑‍✈️", "The twins",
            "<ul><li>Every real reviewer gets one <b>digital twin</b>: an AI passenger with the same airline, seat "
            "class, traveller type, route, flight length, month and aircraft.</li>"
            "<li>The twin is told its trip, <i>not</i> how it went, and answers the reviewer's question.</li>"
            "<li>Model: <code>llama3.1:8b</code>, run locally (nothing leaves the laptop), every answer logged.</li></ul>",
            ORANGE),
           ("🎯", "The test",
            "Five hypotheses, each with the result that would reject it, were written down <b>before</b> any twin "
            "answered (<code>plan.md</code> §3): twins rate higher (H1), with less spread (H2), shrink group gaps "
            "(H3), rank airlines like real passengers (H4), and improve with more personal detail (H5). Real and twin "
            "answers are compared pair by pair; the uncertainty comes from a bootstrap that resamples whole airlines.",
            AQUA),
           ("🔎", "How it was checked",
            "Hand checks of the cleaning, the route distances, the behaviour labels and the headline numbers "
            "(recomputed in Excel to the last digit), an automated check that no prompt leaks the review, and a log "
            "of every mistake the AI agent made while building this (<code>mistakes.md</code>, "
            "<code>docs/verification/hand_checks.md</code>).", "#6250d6")], cols=2)


def why_tab(m, pairs, air, band, placebo):
    l2 = pairs[pairs["level"] == "L2"]
    real1 = (l2["overall_rating"] == 1).mean()
    six, ones = (l2["overall"] == 6).mean(), int((l2["overall"] == 1).sum())
    b = band.set_index("real_band")["mean_synthetic"]
    r = air.set_index("airline_name")
    above = int((air["mean_synthetic"] > air["mean_real"]).sum())
    pb = placebo.set_index("product") if placebo is not None else None
    mn = pd.read_csv(MENTIONS).set_index("product") if MENTIONS.exists() else None

    st.markdown("<div class='kicker'>Why the twins fail</div>", unsafe_allow_html=True)
    st.subheader("Ten reasons synthetic passengers don't work here")
    st.markdown("<div class='banner'>The research on AI “respondents” names several reasons why they drift from real "
                "people. Each card below gives one reason and <b>what this study shows about it</b>. The tag says how "
                "sure that is: <span class='pill yes'>tested here</span> = a result of this study, "
                "<span class='pill maybe'>seen here</span> = the data fits it but it wasn't tested directly, "
                "<span class='pill na'>not tested here</span> = a known risk this study couldn't check.</div>",
                unsafe_allow_html=True)

    def body(what, here, tag):
        cls, lab = {"yes": ("yes", "tested here"), "maybe": ("maybe", "seen here"), "na": ("na", "not tested here")}[tag]
        return (f"<p>{what}</p><div class='card-here'><b>In this study:</b> {here}</div>"
                f"<div class='card-foot'><span class='pill {cls}'>{lab}</span></div>")

    placebo_txt = (f"free Wi-Fi raised the twins' rating by {pb.loc['positive', 'mean_change']:+.2f}, a €20 carry-on fee "
                   f"lowered it by only {pb.loc['negative', 'mean_change']:+.2f} (though recommendations fell from "
                   f"{pb.loc['negative', 'recommend_without']:.0%} to {pb.loc['negative', 'recommend_with']:.0%}). "
                   "The rating goes up easily and hardly down." if pb is not None else "see the placebo test.")
    noise_txt = (f"adding one irrelevant sentence changed most twins' ratings: only "
                 f"{pb['share_same'].min():.0%}–{pb['share_same'].max():.0%} kept theirs." if pb is not None else "")
    cards([
        ("🙈", "They never saw the flight",
         body("A twin knows the trip (airline, seat, route, date) but not what happened: the delay, the lost bag, the "
              "kind crew. Those are what drive a real rating.",
              f"the twins' mean barely moves with the real rating: <b>{b['1']:.2f}</b> for passengers who gave a 1, "
              f"<b>{b['10']:.2f}</b> for those who gave a 10. They carry almost no information about the individual "
              "flight.", "yes"), BLUE),
        ("📣", "Reviewers are not average passengers",
         body("People who write online reviews had strong experiences, mostly bad ones. An AI asked to “be a passenger” "
              "imitates a typical traveller, not an angry reviewer.",
              f"<b>{real1:.0%}</b> of the real reviewers gave a 1, the twins <b>{ones}</b> times out of 3,000. Part "
              "of the gap is the real side being extreme, not only the AI being wrong.", "maybe"), ORANGE),
        ("📉", "The “average voice”: too little variety",
         body("Language models produce the most likely answer, so their answers cluster around the middle and lose "
              "the spread of real opinions (Bisbee et al. 2024).",
              f"the twins' spread is <b>{est(m, 'sd_ratio'):.0%}</b> of the real one (H2), and <b>{six:.0%}</b> of "
              "their answers are a 6.", "yes"), AQUA),
        ("😊", "Trained to be pleasant",
         body("Chat models are tuned to be agreeable and positive; they tend to tell people what sounds nice "
              "(sycophancy, Sharma et al. 2023).",
              f"the twins rate {est(m, 'bias_mean_diff'):+.2f} points higher than the real passengers (H1), and in the "
              f"placebo test {placebo_txt}", "yes"), "#eda100"),
        ("📢", "Whatever you tell them becomes the story",
         body("A model takes every sentence of its prompt as important: it can't tell a detail from what the trip "
              "was really about. A real passenger whose flight was late would hardly mention a new logo; a twin, "
              "told about it, makes it the reason for its rating.",
              (f"in the placebo test, the twins' one-sentence reason named the product for free Wi-Fi in "
               f"<b>{mn.loc['positive', 'mention_with']} of {mn.loc['positive', 'n']}</b>, for the €20 carry-on fee in "
               f"<b>{mn.loc['negative', 'mention_with']} of {mn.loc['negative', 'n']}</b>, and even for a new logo on "
               f"the headrests in <b>{mn.loc['neutral', 'mention_with']} of {mn.loc['neutral', 'n']}</b>; without the "
               f"product, <b>{mn['mention_without'].sum()}</b> of {mn['n'].sum()} reasons named it. Counted by keyword "
               "(<code>results/14_check_placebo/mentions.csv</code>); descriptive, not one of the hypotheses."
               if mn is not None else "see the placebo test."), "maybe"), ORANGE),
        ("🌍", "A WEIRD view of the world",
         body("Most training text is English and Western, so models answer like <b>W</b>estern, <b>E</b>ducated, "
              "<b>I</b>ndustrialised, <b>R</b>ich and <b>D</b>emocratic people (Atari et al. 2023). Their picture of "
              "an airline is the one in English-language media.",
              f"the twins put globally famous names on top (Singapore Airlines rank "
              f"{r.loc['singapore-airlines', 'rank_synthetic']:.0f}, Qatar {r.loc['qatar-airways', 'rank_synthetic']:.0f}) "
              f"and miss the two airlines real reviewers liked best, China Southern (real rank "
              f"{r.loc['china-southern-airlines', 'rank_real']:.0f} → twin {r.loc['china-southern-airlines', 'rank_synthetic']:.0f}) "
              f"and Garuda Indonesia ({r.loc['garuda-indonesia', 'rank_real']:.0f} → "
              f"{r.loc['garuda-indonesia', 'rank_synthetic']:.0f}). Not tested directly: that needs each airline's "
              "home region or media presence. The real side is English-language Skytrax reviewers, so it is skewed too.",
              "maybe"), "#6250d6"),
        ("🏷️", "They rate the brand, not the trip",
         body("Without the experience, the model falls back on what it knows: an airline's reputation.",
              f"airline ranking agreement is only ρ = <b>{est(m, 'spearman_rho_airlines'):.2f}</b> (H4); "
              f"{above} of 30 airlines get a higher mean from the twins, off by {est(m, 'mae_airline_means'):.2f} "
              "points on average.", "yes"), "#e87ba4"),
        ("🧩", "Stereotypes instead of individuals",
         body("Personas reproduce what a group is “supposed” to think and flatten differences between and within groups "
              "(Wang, Morgenstern & Dickerson 2025).",
              f"the business-vs-economy gap shrinks to <b>{est(m, 'gap_ratio_business_vs_economy_class'):.0%}</b> of "
              f"its real size (H3). Telling a twin about its frequent-flyer membership made it more positive "
              f"({est(m, 'h5_bias_L2'):+.2f} → {est(m, 'h5_bias_L3'):+.2f} points too high) and did not reduce its "
              "error (H5): membership reads as “valued customer”, while real members often wrote to complain.", "yes"),
         "#008300"),
        ("🎲", "A small model gives noisy answers",
         body("An 8-billion-parameter model on a laptop, sampling at temperature 0.8, gives different answers to "
              "almost the same question. Larger models may do better.",
              f"{noise_txt} Single answers are noise; only averages over 30+ twins mean anything. Whether a larger "
              "model would pass the tests was not tried.", "maybe"), "#e34948"),
        ("🕰️", "Frozen in time",
         body("A model only knows the world up to its training cut-off (for llama3.1, about the end of 2023). It "
              "cannot know a later change in service, and it may have read some of these reviews in training.",
              "a planned check (error before vs after the cut-off, <code>plan.md</code> §9) was kept optional and "
              "not done.", "na"), GREY),
    ], cols=2)

    st.markdown("<div class='kicker'>So what?</div>", unsafe_allow_html=True)
    st.subheader("What this means for an airline")
    cards([("⛔", "Don't use them for",
            "<ul><li>predicting how satisfied passengers will be (levels)</li><li>ranking your airline against "
            "competitors</li><li>sizing differences between customer groups</li></ul>", "#e34948"),
           ("🧪", "Maybe for",
            "<ul><li>brainstorming what passengers might mention</li><li>a first check of the <i>direction</i> of a "
            "clear benefit or cost, read from the recommendation share</li><li>always with 30+ twins and a placebo "
            "product next to it</li></ul>", "#eda100"),
           ("✅", "Do instead",
            "<ul><li>ask a small sample of real passengers</li><li>if twins are used at all, first compare them with "
            "real ratings, as this study does, before trusting them (a correction was not tested here)</li></ul>",
            "#008300")], cols=3)
    st.caption("Sources: Bisbee et al. (2024); Wang, Morgenstern & Dickerson (2025); Argyle et al. (2023), all from the "
               "course reading list. Atari et al. (2023), “Which humans?”, and Sharma et al. (2023) on sycophancy are "
               "outside the list. Every number on this page is read from `results/09_compare/`, "
               "`results/11_placebo/` and `results/14_check_placebo/`.")


def main():
    st.set_page_config(page_title="Synthetic passengers", page_icon="✈️", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    toolbar()
    set_palette(st.session_state["dark"])
    st.title("✈️ Synthetic passengers")
    st.caption("Do AI twins of real airline reviewers rate their flights like the real passengers did?")
    m, hyp, pairs, air, band, placebo = load_results()
    twins = load_twins()
    t1, t2, t3, t4 = st.tabs(["📊 Results", "🔍 Why the twins fail", "🧪 Try a new product", "ℹ️ About the study"])
    with t1:
        results_tab(m, hyp, pairs, air)
    with t2:
        why_tab(m, pairs, air, band, placebo)
    with t3:
        product_tab(m, twins, placebo)
    with t4:
        about_tab(m)


main()
