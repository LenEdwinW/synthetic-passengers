# First data report

Made by `src/03_describe.py` from `data/derived/reviews_clean.csv` and `route_haul.csv`. Every number here is computed by that script.

## 1. Size

- **64,540 reviews** of **109 airlines**, reviewed 2015-01-05 to 2025-08-07.
- **Eligible for the sample** (known seat type, traveller type, rating, and review text): **61,927** (96.0%).
- **52 airlines** have at least 300 eligible reviews (plan.md §5.5 needs 30). The 30 largest have between 609 and 5,747 eligible reviews each.

## 2. The outcome: overall rating (eligible reviews)

- Mean **4.28**, median **3**, SD **3.46** on the 1–10 scale.
- **38.0%** give a 1, **11.0%** give a 10, and only **16.4%** give 4–7. The distribution is U-shaped: people with strong experiences write reviews.
- **37.4%** would recommend the airline.

This matters for H2: a synthetic passenger that answers "6 or 7" every time would match the mean poorly and the spread very poorly.

![rating histogram](fig_rating_hist.png)

## 3. Segments (eligible reviews)

| Seat type | n | Mean | SD |
|---|---|---|---|
| economy_class | 47,296 | 3.86 | 3.36 |
| premium_economy | 2,698 | 4.51 | 3.44 |
| business_class | 10,231 | 5.96 | 3.34 |
| first_class | 1,702 | 5.41 | 3.68 |

| Traveller type | n | Mean | SD |
|---|---|---|---|
| business | 10,915 | 4.15 | 3.34 |
| couple_leisure | 15,003 | 4.01 | 3.37 |
| family_leisure | 12,804 | 3.82 | 3.42 |
| solo_leisure | 23,205 | 4.76 | 3.54 |

| Haul | n | Mean | SD |
|---|---|---|---|
| short_haul | 14,457 | 3.95 | 3.42 |
| medium_haul | 13,966 | 3.81 | 3.36 |
| long_haul | 28,449 | 4.84 | 3.48 |
| unknown | 5,055 | 3.37 | 3.23 |

Real segment gaps that H3 will test: business minus economy class = **+2.10** points; business minus solo-leisure traveller = **-0.61** points.

![rating by seat](fig_rating_by_seat.png)

## 4. Time

- Reviews per year fall after 2019 (COVID), recover in 2022–2023 and fall again in 2024; 2025 only runs to August.
- **8.4%** of eligible reviews are for flights in 2024 or later, i.e. after llama3.1's training data (~Dec 2023). That is enough for the optional memorisation check (plan.md §9).

![reviews per year](fig_reviews_per_year.png)

## 5. How often the behaviours might be mentioned (trigger words)

Share of eligible reviews containing at least one trigger word from `docs/definitions/taxonomy.json`. This is an **upper bound**: many hits are false (e.g. "gold members boarded first").

| Behaviour | Reviews with a trigger word | Share |
|---|---|---|
| travel_party | 5,219 | 8.4% |
| loyalty_status | 5,176 | 8.4% |
| airline_familiarity | 1,666 | 2.7% |
| any of the 3 | 11,074 | 17.9% |

With ~3,000 sampled reviews, at most about **540** would have a trigger word. The trait subset for H5 will be smaller.

## 6. The 30 largest airlines (by eligible reviews)

| # | Airline | Eligible | Mean rating | Share economy |
|---|---|---|---|---|
| 1 | american-airlines | 5,747 | 2.28 | 83.8% |
| 2 | united-airlines | 4,329 | 2.75 | 80.8% |
| 3 | british-airways | 3,182 | 4.50 | 53.1% |
| 4 | delta-air-lines | 2,749 | 3.62 | 78.0% |
| 5 | turkish-airlines | 2,319 | 3.91 | 76.4% |
| 6 | qatar-airways | 2,184 | 7.19 | 60.7% |
| 7 | air-canada | 2,039 | 3.43 | 79.9% |
| 8 | lufthansa | 2,019 | 4.71 | 68.7% |
| 9 | emirates | 1,838 | 5.05 | 72.2% |
| 10 | china-southern-airlines | 1,664 | 7.99 | 65.7% |
| 11 | jetblue-airways | 1,450 | 2.80 | 90.0% |
| 12 | etihad-airways | 1,421 | 3.66 | 73.5% |
| 13 | klm-royal-dutch-airlines | 1,343 | 5.02 | 77.3% |
| 14 | singapore-airlines | 1,251 | 6.73 | 63.9% |
| 15 | air-india | 1,155 | 3.50 | 86.5% |
| 16 | air-france | 1,076 | 4.86 | 67.8% |
| 17 | cathay-pacific-airways | 1,042 | 6.41 | 56.0% |
| 18 | malaysia-airlines | 1,031 | 5.20 | 69.9% |
| 19 | jetstar-airways | 967 | 2.91 | 92.7% |
| 20 | swiss-international-air-lines | 803 | 5.02 | 70.2% |
| 21 | alaska-airlines | 797 | 3.78 | 77.8% |
| 22 | thai-airways | 744 | 6.13 | 70.0% |
| 23 | virgin-australia | 692 | 4.59 | 80.6% |
| 24 | airasia | 682 | 3.88 | 97.3% |
| 25 | philippine-airlines | 654 | 4.69 | 79.8% |
| 26 | sas-scandinavian-airlines | 649 | 3.63 | 72.5% |
| 27 | garuda-indonesia | 647 | 7.95 | 56.6% |
| 28 | aer-lingus | 637 | 4.11 | 90.2% |
| 29 | aeromexico | 614 | 3.28 | 78.4% |
| 30 | spicejet | 609 | 3.54 | 97.7% |

Mean ratings range from **2.28** to **7.99**. A wide range makes the ranking test (H4) meaningful.

## 7. Three claims for the hand check (brief, session 1)

Check these yourself in Excel in `data/derived/task3_check.xlsx` (all rows of `reviews_clean.csv`, only the columns needed; the CSV itself breaks in Excel because of its review text, M10). "Eligible" means: `seat_type` and `type_of_traveller` not empty and `has_text` = TRUE (all rows already have a rating). Filter those first, then:
1. The share of eligible reviews with overall rating 1 is 38.0%.
2. The mean overall rating of business-class reviews is 5.96.
3. `american-airlines` has the most eligible reviews: 5,747.
