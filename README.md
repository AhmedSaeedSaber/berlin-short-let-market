# Berlin short-lets, district by district

Personal project. Public data, no employer involved, no employer named.

Somebody asked me where the Berlin short-let market is crowded and who owns it. I took the Inside Airbnb snapshot of 19 September 2026 for Berlin (<https://insideairbnb.com/get-the-data/>): 12,376 listings, 12 districts, one row per listing with price, room type, availability for the next year, reviews and the host's portfolio size.

Most of what came back fits in one table. Everything in it was produced by `src/analyse.py` and written into `FINDINGS.md`; nothing below is typed from memory.

| what | number | what I take from it |
|---|---|---|
| median asking price | 129 EUR a night | the middle of the market, not the market |
| 90th percentile price | 305 EUR | the top tenth is a different market, not a dearer version of this one |
| entire home or apartment | 68.2% of listings | the rest are rooms inside somebody's home |
| dearest district by median | Mitte, 146 EUR | |
| cheapest district by median | Reinickendorf, 86 EUR | |
| fewest open days | Neukölln, 35 of the next 365 | booked up, or not really on offer |
| most open days | Reinickendorf, 248 of 365 | |
| listings with no price at all | 4,219 (34.1%) | a third of the supply tells you nothing about price |
| listings belonging to a host with more than five Berlin listings | 2,933 (23.7%) | a professional minority |
| listings belonging to a host with exactly one | 6,630 (53.6%) | the market is mostly individuals |
| supply held by the ten largest hosts | 6.1% | no ten conglomerates here, just a long tail with a professional edge |
| median price against median availability, across the 12 districts | -0.49 | where listings sit open longer, asking prices tend to be lower |

That last line is the one worth arguing about. It reads like availability standing in for weak demand, and it is a correlation across twelve points, which is not proof of anything.

## The split that decides the answers

Every supply, ownership and availability figure above uses all 12,376 listings. Every price figure uses only the 8,130 that publish a price. Mixing the two would turn "unknown" into "cheap" without anyone noticing, which is why the price cap and the parsing are decided in their own two scripts (`src/00_inspect.py`, `src/01_price_check.py`) before the analysis runs.

## Where this falls apart

A third of the listings publish no price. If those are systematically different, cheaper, unavailable, or just badly filled in, every price number above is biased in a direction this file cannot show. Availability is an offer, not a booking: a calendar open for 300 days says nothing about how many nights were sold. Prices are what hosts ask, before discounts and fees, not what guests pay. A host with many listings is not automatically a company, and a host with one is not automatically a resident. And this is one day in September 2026. Berlin's short-let rules have changed more than once, and nothing here says what the market looked like before or after the scrape.

## Running it

```bash
pip install -r requirements.txt
python src/fetch_data.py    # 31 MB listings.csv from Inside Airbnb, Berlin, 19 Sep 2026
python src/analyse.py       # writes charts/*.png, FINDINGS.md and district_summary.csv
```

`src/fetch_data.py` the download, `src/analyse.py` the analysis, `src/00_inspect.py` and `src/01_price_check.py` the two inspection scripts, `charts/` the four figures, `FINDINGS.md` the generated findings, `district_summary.csv` the district table.
