# Berlin short-let market: price, availability and who owns the supply

A personal project on public data. Nothing here comes from an employer, and no employer is named.

**The question.** Which Berlin districts look tight for short-let guests and which look flooded, and who actually owns the supply? The practical version: if I were advising someone on where the market is crowded, what would the data say, and what would it refuse to say?

**The data.** Inside Airbnb's Berlin snapshot of 19 September 2026, the public `listings.csv`: 12,376 listings, 12 districts, one row per listing with price, room type, availability for the next 365 days, review counts and the host's portfolio size. Public download: <https://insideairbnb.com/get-the-data/>.

**The method.** One pandas script (`src/analyse.py`) that parses the price string, keeps two populations apart, and writes four charts plus a generated findings file. Nothing in `FINDINGS.md` is typed by hand.

The split that matters: **every supply, ownership and availability number uses all 12,376 listings, but prices use only the 8,130 that publish one.** 4,219 listings (34.1%) have no price at all, and mixing them in would silently turn "unknown" into "cheap".

**The result, in numbers.**

- Median asking price **129 EUR** a night, 90th percentile **305**. The top decile is a different market, not a dearer version of the same one.
- **68.2%** of listings are entire homes or apartments; the rest are rooms inside someone's home.
- Most expensive district by median price: **Mitte, 146 EUR**. Cheapest: **Reinickendorf, 86 EUR**.
- Median availability runs from **35 days open** in Neukölln to **248 days** in Reinickendorf, out of the next 365.
- Across the twelve districts, median price and median availability correlate at **-0.49**: where listings sit open longer, the asking price tends to be lower. That is what availability standing in for weak demand looks like, and it is a correlation across twelve points, not proof.
- **23.7%** of listings (2,933) belong to a host with more than five Berlin listings; **53.6%** (6,630) belong to a host with exactly one. The ten largest hosts hold **6.1%** of the supply, so this is not a market of ten conglomerates - it is a long tail with a professional minority.

**What the data does not prove.** A third of the listings publish no price, and if those are systematically different - cheaper, unavailable, or just badly filled in - every price figure here is biased in a direction this file cannot show. Availability is an offer, not a booking: a calendar open for 300 days says nothing about how many nights were sold. Prices are what hosts ask, not what guests pay, before discounts and fees. A host with many listings is not necessarily a commercial operator, and one with a single listing is not necessarily a resident. And this is one day in September 2026: Berlin's short-let rules have changed more than once, and nothing here says what the market looked like before or after the scrape.

**How to run it.**

```bash
pip install -r requirements.txt
python src/fetch_data.py    # 31 MB listings.csv from Inside Airbnb, Berlin, 19 Sep 2026
python src/analyse.py       # writes charts/*.png, FINDINGS.md and district_summary.csv
```

**Files.** `src/fetch_data.py` the download, `src/analyse.py` the analysis, `src/00_inspect.py` and `src/01_price_check.py` the two inspection scripts that decided how the price cap should be set, `charts/` the four figures, `FINDINGS.md` the generated findings, `district_summary.csv` the district table, `EXPLAINER.ar.md` a short Arabic walkthrough for talking about this in an interview.

**Arabic walkthrough:** [`EXPLAINER.ar.md`](EXPLAINER.ar.md) - the same project explained in Arabic, with the three questions an interviewer asks (what was the question, what I did, what I would do differently) and my answers to each.
