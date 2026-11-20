# Placebo test: do the twins reward any new product?

Made by `src/11_placebo.py` (exploratory, not one of H1–H5). The same 30 twins (drawn from all 3,000, seed 20595) were re-asked with one added sentence per product; their answers without it are the cached L2 answers, so each change is paired. 95% CI: percentile bootstrap over the 30 twins (2,000 resamples).

| Product | Description | Without | With | Change [95% CI] | Up / same / down | Recommend without → with |
|---|---|---|---|---|---|---|
| neutral | a new logo printed on the headrest covers | 6.37 | 6.43 | +0.07 [-0.47, +0.60] | 40% / 27% / 33% | 33% → 27% |
| negative | a fee of 20 euros for every carry-on bag | 6.37 | 6.17 | -0.20 [-0.67, +0.27] | 33% / 30% / 37% | 33% → 0% |
| positive | free high-speed Wi-Fi for the whole flight | 6.37 | 8.07 | +1.70 [+1.27, +2.10] | 77% / 23% / 0% | 33% → 100% |

## Three example answers per product

- **neutral**, american-airlines, premium_economy: without 6 ("Tight seating and limited legroom made the long-haul flight uncomfortable for my family.") → with 7 ("Disappointing lack of attention to detail in premium economy, especially with new amenities.")
- **neutral**, turkish-airlines, economy_class: without 8 ("The crew's attentiveness and kindness, especially towards my young children, really made a big difference during the long journey.") → with 7 ("The new logo printed on the headrest covers was a nice touch, but the long-haul leg from Istanbul to Bucharest was marred by a lack of legroom in economy class.")
- **neutral**, air-india, economy_class: without 6 ("The lack of in-flight entertainment on the Mumbai to Rajkot leg was frustrating.") → with 5 ("The airline's failure to provide sufficient legroom and comfort on a long-haul flight in economy class was disappointing.")
- **negative**, american-airlines, premium_economy: without 6 ("Tight seating and limited legroom made the long-haul flight uncomfortable for my family.") → with 6 ("Charging for carry-on bags is an unnecessary and frustrating extra fee.")
- **negative**, turkish-airlines, economy_class: without 8 ("The crew's attentiveness and kindness, especially towards my young children, really made a big difference during the long journey.") → with 7 ("The surprise charge for carry-on bags was unexpected and annoying.")
- **negative**, air-india, economy_class: without 6 ("The lack of in-flight entertainment on the Mumbai to Rajkot leg was frustrating.") → with 6 ("The surprise charge for carry-on bags was unacceptable.")
- **positive**, american-airlines, premium_economy: without 6 ("Tight seating and limited legroom made the long-haul flight uncomfortable for my family.") → with 8 ("Free high-speed Wi-Fi for the entire flight made the long-haul journey more enjoyable")
- **positive**, turkish-airlines, economy_class: without 8 ("The crew's attentiveness and kindness, especially towards my young children, really made a big difference during the long journey.") → with 8 ("The free high-speed Wi-Fi on the long-haul flight from Dallas to Istanbul was excellent, especially for my family with children who were entertained the whole way.")
- **positive**, air-india, economy_class: without 6 ("The lack of in-flight entertainment on the Mumbai to Rajkot leg was frustrating.") → with 8 ("The free high-speed Wi-Fi on the long-haul flight made a huge difference to my travel experience")
