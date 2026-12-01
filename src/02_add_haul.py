"""02_add_haul.py: great-circle distance and haul class for every route (plan.md §4).

Input   data/derived/reviews_clean.csv      (from 01_clean_reviews.py)
        data/raw/airports.csv                (OurAirports, public domain; read-only)
        docs/definitions/taxonomy.json                   (haul cut-offs)
Output  data/derived/route_haul.csv          one row per distinct route: matched airports, km, haul
        results/02_add_haul/haul_match.csv   match rates (routes and reviews) and haul shares
        results/02_add_haul/haul_check_sample.csv  30 random matched routes for the hand check (§7)
        results/02_add_haul/haul_check_sample.xlsx the same routes, the copy the user opens in Excel

Run from the project root:  uv run python src/02_add_haul.py

Names are normalised to ASCII lower_snake_case ('Montréal' -> 'montreal'; 'ft' -> 'fort').
Each large or medium airport gets name keys from: its municipality (also each part split at
'(', '/', ','), its name without 'international'/'airport' (also each part split at '/'),
and its OurAirports keywords (split at ',').

Matching rule, per route end (origin, destination), first rule that applies:
  M1 iata      3-letter token that is an IATA code of a non-closed airport ('lhr').
  M2 iata_tail Token ends in such a code after a city, and that city is a name key in the
               same country ('new_york_jfk', 'paris_cdg'; not 'la_paz' -> PAZ, Mexico).
  M3 exact     Token equals a name key ('kuala_lumpur', 'brussels').
  M4 within    Token (4+ letters) appears as whole words inside name keys
               ('delhi' -> 'new_delhi', 'las_palmas' -> 'las_palmas_de_gran_canaria').
               M4 is used when M3 finds nothing, and also when M3 finds only medium airports:
               then a large M4 airport wins ('athens': ATH Greece, not AHN Athens, Georgia, US).
               If M3 finds a large airport, M4 is not used ('london' never pulls in East London, ZA).
  M5 contains  Token contains a name key (4+ letters) as whole words; the longest key wins, and on a tie
               the key that comes first in the token
               ('tokyo_narita' -> 'narita'). Accepted only if the leftover words are
               themselves a name key in the same country ('tokyo') or are 1-2 letters
               ('washington_dc'). Otherwise unmatched ('labuan_bajo' must not become Labuan, MY).
Resolving the candidates of M3-M5: the largest type wins (large before medium). If several
remain, all in one country and within 150 km of each other -> their mean coordinates
(e.g. London: LHR, LGW, STN). Otherwise 'ambiguous', no match (e.g. Barcelona: Spain vs.
Venezuela; 'florida': airports across a whole state).
No match -> haul 'unknown'. Nothing is guessed.
Distance = haversine km, origin to final destination (stopover ignored).
"""

import json
import math
import re
import unicodedata
from pathlib import Path

import pandas as pd

CLEAN = Path("data/derived/reviews_clean.csv")
AIRPORTS = Path("data/raw/airports.csv")
TAXONOMY = Path("docs/definitions/taxonomy.json")
DERIVED = Path("data/derived")
RESULTS = Path("results/02_add_haul")
SEED = 20595

HAUL_CUTS_KM = (1500, 4000)  # must match taxonomy.json haul meanings; checked below
TYPE_RANK = {"large_airport": 0, "medium_airport": 1}


def norm(s):
    """ASCII lower_snake_case: 'Montréal' -> 'montreal', 'Dallas-Fort Worth' -> 'dallas_fort_worth'."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    return re.sub(r"(^|_)ft(_|$)", r"\1fort\2", s)


STRIP_WORDS = r"\b(international|intl|airport|aeropuerto|aeroporto|aeroport|flughafen)\b"


def name_keys(row):
    """All name keys of one airport (see docstring)."""
    keys = set()
    if pd.notna(row.municipality):
        keys.add(norm(row.municipality))
        keys.update(norm(x) for x in re.split(r"[(),/]", row.municipality))
    stripped = re.sub(STRIP_WORDS, " ", str(row.name), flags=re.I)
    keys.add(norm(stripped))
    keys.update(norm(x) for x in stripped.split("/"))
    if pd.notna(row.keywords):
        keys.update(norm(x) for x in str(row.keywords).split(","))
    return {k for k in keys if k and not k.isdigit()}


def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def haul_class(km):
    if pd.isna(km):
        return "unknown"
    if km < HAUL_CUTS_KM[0]:
        return "short_haul"
    if km <= HAUL_CUTS_KM[1]:
        return "medium_haul"
    return "long_haul"


def build_lookups(ap):
    """IATA lookup {code: (lat, lon, label)} and name-key index {key: DataFrame of candidates}."""
    ap = ap[ap["type"] != "closed"]
    iata = ap[ap["iata_code"].notna() & (ap["iata_code"].str.len() == 3)]
    iata_lu = {code.lower(): (lat, lon, f"{code} ({name}, {cc})")
               for code, lat, lon, name, cc in iata[["iata_code", "latitude_deg", "longitude_deg",
                                                      "name", "iso_country"]].itertuples(index=False)}
    iata_cc.update({c.lower(): cc for c, cc in zip(iata["iata_code"], iata["iso_country"])})
    big = ap[ap["type"].isin(TYPE_RANK)].copy()
    big["rank"] = big["type"].map(TYPE_RANK)
    index = {}
    for i, row in zip(big.index, big.itertuples(index=False)):
        for k in name_keys(row):
            index.setdefault(k, []).append(i)
    index = {k: big.loc[sorted(set(v))] for k, v in index.items()}
    return iata_lu, index


MAX_SPREAD_KM = 150
iata_cc = {}  # IATA code -> country, filled by build_lookups


def resolve(cands, key):
    """Pick from candidate airports: largest type; one country and close together -> centroid."""
    top = cands[cands["rank"] == cands["rank"].min()]
    if top["iso_country"].nunique() > 1:
        return ("ambiguous", None, None, f"{key}: " + ",".join(sorted(set(top["iso_country"]))))
    pts = list(zip(top["latitude_deg"], top["longitude_deg"]))
    spread = max((haversine_km(*a, *b) for a in pts for b in pts), default=0)
    if spread > MAX_SPREAD_KM:
        return ("ambiguous", None, None, f"{key}: {len(top)} airports {spread:.0f} km apart")
    codes = ",".join(top["iata_code"].fillna("?"))
    return (None, top["latitude_deg"].mean(), top["longitude_deg"].mean(),
            f"{key} -> {codes} ({top['iso_country'].iloc[0]})")


def match(token, iata_lu, index):
    """Return (method, lat, lon, label) for one route end."""
    if pd.isna(token):
        return ("no_token", None, None, None)
    t = norm(token)
    if len(t) == 3 and t in iata_lu:
        return ("iata", *iata_lu[t])
    parts = t.split("_")
    if len(parts) > 1 and len(parts[-1]) == 3 and parts[-1] in iata_lu:
        city = "_".join(parts[:-1])
        code_cc = iata_cc[parts[-1]]
        if city in index and code_cc in set(index[city]["iso_country"]):
            return ("iata_tail", *iata_lu[parts[-1]])
    padded = f"_{t}_"
    found, method = None, None
    pool = [index[t]] if t in index else []
    exact_has_large = t in index and (index[t]["rank"] == 0).any()
    if len(t) >= 4 and not exact_has_large:
        pool += [index[k] for k in index if k != t and f"_{t}_" in f"_{k}_"]
    if pool:
        cands = pd.concat(pool).drop_duplicates(subset="id")
        best = cands[cands["rank"] == cands["rank"].min()]
        exact_ids = set(index[t]["id"]) if t in index else set()
        method = "exact" if exact_ids >= set(best["id"]) else "within"
        found = (t, cands)
    if found is None:
        inner = [k for k in index if len(k) >= 4 and f"_{k}_" in padded]
        if inner:
            # longest key; on a tie the one that comes first in the text, usually the city ("bradley_airport",
            # "sapporo_chitose"). max(inner, key=len) broke ties by set order, which changed between runs (M18).
            k = min(inner, key=lambda x: (-len(x), padded.index(f"_{x}_")))
            rest = padded.replace(f"_{k}_", "_").strip("_")
            countries = set(index[k]["iso_country"])
            rest_ok = (all(len(w) <= 2 for w in rest.split("_"))
                       or (rest in index and set(index[rest]["iso_country"]) & countries))
            if rest_ok:
                found, method = (k, index[k]), "contains"
    if found is None:
        return ("unmatched", None, None, None)
    amb, lat, lon, label = resolve(found[1], found[0])
    return (amb or method, lat, lon, label)


def main():
    # Check the cut-offs against the taxonomy so the two can't drift apart
    tax = json.loads(TAXONOMY.read_text())["variables"]["haul"]["values"]
    assert "1,500" in tax["short_haul"]["meaning"] and "4,000" in tax["long_haul"]["meaning"], \
        "haul cut-offs in taxonomy.json changed; update HAUL_CUTS_KM"

    reviews = pd.read_csv(CLEAN, usecols=["raw_row", "route", "origin", "destination"])
    print(f"[load] reviews_clean.csv: {len(reviews):,} rows")
    # keep_default_na=False: OurAirports uses 'NA' for North America
    ap = pd.read_csv(AIRPORTS, keep_default_na=False, na_values=[""])
    print(f"[load] airports.csv: {len(ap):,} airports")
    iata_lu, index = build_lookups(ap)
    print(f"lookups: {len(iata_lu):,} IATA codes, {len(index):,} name keys of large/medium airports")

    routes = (reviews.dropna(subset=["route"])
              .groupby(["route", "origin", "destination"], dropna=False)
              .size().rename("n_reviews").reset_index())
    print(f"distinct routes: {len(routes):,} (from {routes['n_reviews'].sum():,} reviews with a route; "
          f"{reviews['route'].isna().sum():,} reviews have no route and are not used here)")

    cache = {}

    def cached(token):
        key = None if pd.isna(token) else token
        if key not in cache:
            cache[key] = match(token, iata_lu, index)
        return cache[key]

    rows = []
    for r in routes.itertuples(index=False):
        om, olat, olon, olab = cached(r.origin)
        dm, dlat, dlon, dlab = cached(r.destination)
        km = haversine_km(olat, olon, dlat, dlon) if olat is not None and dlat is not None else float("nan")
        if km == km and km < 50:  # same airport/city at both ends: not a real flight distance
            km = float("nan")
            om = dm = "same_place"
        rows.append({"route": r.route, "origin": r.origin, "destination": r.destination,
                     "n_reviews": r.n_reviews, "origin_method": om, "origin_airport": olab,
                     "destination_method": dm, "destination_airport": dlab,
                     "distance_km": round(km, 0) if km == km else float("nan"),
                     "haul": haul_class(km)})
    out = pd.DataFrame(rows)
    out.to_csv(DERIVED / "route_haul.csv", index=False)

    # Summary: by route and weighted by reviews
    out["matched"] = out["haul"] != "unknown"
    ends = pd.concat([out["origin_method"], out["destination_method"]]).value_counts()
    summary = []
    for label, col in [("routes", None), ("reviews", "n_reviews")]:
        w = out[col] if col else pd.Series(1, index=out.index)
        for h, share in (w.groupby(out["haul"]).sum() / w.sum()).items():
            summary.append({"unit": label, "measure": f"haul={h}", "share": round(share, 4)})
    for m, n in ends.items():
        summary.append({"unit": "route_ends", "measure": f"method={m}", "share": round(n / ends.sum(), 4)})
    pd.DataFrame(summary).to_csv(RESULTS / "haul_match.csv", index=False)

    matched = out[out["matched"]]
    hchk = matched.sample(30, random_state=SEED)[
        ["route", "origin_airport", "destination_airport", "distance_km", "haul"]]
    hchk.to_csv(RESULTS / "haul_check_sample.csv", index=False)
    hchk.to_excel(RESULTS / "haul_check_sample.xlsx", index=False)  # the copy the user opens (rule 9, M10)

    rev_share = matched["n_reviews"].sum() / out["n_reviews"].sum()
    print(f"matched routes: {len(matched):,} of {len(out):,} ({len(matched) / len(out):.1%}); "
          f"reviews covered: {matched['n_reviews'].sum():,} of {out['n_reviews'].sum():,} ({rev_share:.1%})")
    print("route-end methods:", ends.to_dict())
    print("haul (reviews):", out.groupby("haul")["n_reviews"].sum().to_dict())


if __name__ == "__main__":
    main()
