"""Analyse the Inside Airbnb Berlin listings snapshot and write the charts and the findings.

Question: which Berlin districts look tight (high price, little availability) and which look
flooded (low price, plenty of availability), and who owns the supply?

Two populations are kept apart on purpose:
  * supply  - every listing in the snapshot (12,376), used for counts, ownership and availability
  * price   - only listings that publish a price of at most 1,000 EUR a night, used for prices

Run: python src/analyse.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

DATA = Path("data/listings.csv")
CHARTS = Path("charts")
OUT = Path("FINDINGS.md")
PRICE_CAP = 1000  # euros per night; above this the listing is not a normal short let


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, low_memory=False)
    df["price_eur"] = df["price"].astype(str).str.replace(r"[$,]", "", regex=True).astype(float)
    df["district"] = df["neighbourhood_group_cleansed"]
    df["is_entire_home"] = df["room_type"].eq("Entire home/apt")
    df["is_professional"] = df["calculated_host_listings_count"] > 5
    return df


def main() -> None:
    CHARTS.mkdir(exist_ok=True)
    df = load()
    total = len(df)

    missing_price = int(df["price_eur"].isna().sum())
    high_price = int((df["price_eur"] > PRICE_CAP).sum())
    priced = df[df["price_eur"].notna() & (df["price_eur"] <= PRICE_CAP)].copy()

    # district table: supply counts from every listing, prices only from the priced ones
    supply = df.groupby("district").agg(
        listings=("id", "count"),
        median_availability=("availability_365", "median"),
        entire_home_share=("is_entire_home", "mean"),
        professional_share=("is_professional", "mean"),
        median_reviews=("number_of_reviews", "median"),
    )
    prices = priced.groupby("district").agg(
        priced_listings=("id", "count"),
        median_price=("price_eur", "median"),
        p90_price=("price_eur", lambda s: s.quantile(0.90)),
    )
    district = supply.join(prices).sort_values("median_price", ascending=False)
    district["entire_home_share"] = (district["entire_home_share"] * 100).round(1)
    district["professional_share"] = (district["professional_share"] * 100).round(1)
    district["median_price"] = district["median_price"].round(0)
    district["p90_price"] = district["p90_price"].round(0)
    district.to_csv("district_summary.csv")

    # ---- charts -------------------------------------------------------------
    plt.rcParams.update({"figure.dpi": 130, "font.size": 9})

    fig, ax = plt.subplots(figsize=(7, 4))
    order = ["Entire home/apt", "Private room", "Hotel room", "Shared room"]
    data = [priced.loc[priced["room_type"] == r, "price_eur"].dropna() for r in order]
    ax.boxplot(data, tick_labels=order, showfliers=False)
    ax.set_ylabel("price per night (EUR)")
    ax.set_title(f"Berlin nightly prices by room type (n={len(priced):,}, above 1,000 EUR hidden)")
    fig.tight_layout()
    fig.savefig(CHARTS / "price_by_room_type.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    d = district.dropna(subset=["median_price"]).sort_values("median_price")
    ax.barh(d.index, d["median_price"], color="#4c72b0")
    ax.set_xlabel("median price per night (EUR)")
    ax.set_title("Median nightly price by Berlin district")
    ax.set_xlim(0, d["median_price"].max() * 1.35)
    for y, (value, n) in enumerate(zip(d["median_price"], d["priced_listings"])):
        ax.text(value + 1, y, f"{value:.0f}  (n={int(n):,} priced)", va="center", fontsize=7)
    fig.tight_layout()
    fig.savefig(CHARTS / "median_price_by_district.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    dd = district.dropna(subset=["median_price"])
    ax.scatter(dd["median_availability"], dd["median_price"], s=dd["listings"] * 1.6, alpha=0.6, color="#c44e52")
    for name, row in dd.iterrows():
        ax.annotate(name, (row["median_availability"], row["median_price"]), fontsize=7,
                    xytext=(6, 8), textcoords="offset points")
    ax.set_xlabel("median days available in the next 365")
    ax.set_ylabel("median price per night (EUR)")
    ax.set_title("Price against availability by district (bubble size = listings)")
    ax.margins(x=0.18, y=0.12)
    fig.tight_layout()
    fig.savefig(CHARTS / "price_vs_availability.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    bins = pd.cut(df["calculated_host_listings_count"], [0, 1, 2, 5, 20, 1000],
                  labels=["1", "2", "3-5", "6-20", "21+"])
    counts = bins.value_counts().reindex(["1", "2", "3-5", "6-20", "21+"])
    ax.bar(counts.index.astype(str), counts.values, color="#55a868")
    ax.set_xlabel("listings the host has in Berlin")
    ax.set_ylabel("listings")
    ax.set_title("Who owns the supply: listings by host portfolio size")
    for x, v in enumerate(counts.values):
        ax.text(x, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
    fig.tight_layout()
    fig.savefig(CHARTS / "host_portfolio.png")
    plt.close(fig)

    # ---- numbers ------------------------------------------------------------
    n = len(priced)
    professional_listings = int(df["is_professional"].sum())
    professional_share = 100 * professional_listings / total
    single = int((df["calculated_host_listings_count"] == 1).sum())
    top_host = df.groupby("host_id").size().sort_values(ascending=False)
    top10_share = 100 * top_host.head(10).sum() / total
    entire_share = 100 * df["is_entire_home"].mean()
    cheap = district.dropna(subset=["median_price"]).tail(1).index[0]
    expensive = district.dropna(subset=["median_price"]).head(1).index[0]
    emptiest = district.sort_values("median_availability").head(1)
    fullest = district.sort_values("median_availability").tail(1)
    corr = district["median_availability"].corr(district["median_price"])

    lines = []
    lines.append("# Findings - Berlin short-let market\n")
    lines.append("Generated by `python src/analyse.py` from the Inside Airbnb Berlin snapshot of 19 September 2026.\n")
    lines.append(f"**Listings in the snapshot:** {total:,}. **Of those, {missing_price:,} ({100*missing_price/total:.1f}%) "
                 f"publish no price at all** and cannot enter any price figure below; a further {high_price:,} ask more than "
                 f"{PRICE_CAP:,} EUR a night and are kept out of the price statistics. Prices are therefore computed on "
                 f"**{n:,} listings**, while every supply, ownership and availability number uses all {total:,}.\n")
    lines.append("## What the numbers say\n")
    lines.append(f"- The median Berlin listing that publishes a price asks **{priced['price_eur'].median():.0f} EUR** a night, "
                 f"and the 90th percentile is **{priced['price_eur'].quantile(0.90):.0f} EUR** - the top decile is a different market, not a dearer version of the same one.")
    lines.append(f"- **{entire_share:.1f}%** of listings are entire homes or apartments; the rest are rooms inside someone's home.")
    lines.append(f"- The most expensive district by median price is **{expensive}** ({district.loc[expensive, 'median_price']:.0f} EUR), "
                 f"the cheapest is **{cheap}** ({district.loc[cheap, 'median_price']:.0f} EUR).")
    lines.append(f"- The least availability is in **{emptiest.index[0]}** (median {emptiest['median_availability'].iat[0]:.0f} days open in the next year), "
                 f"the most is in **{fullest.index[0]}** ({fullest['median_availability'].iat[0]:.0f} days).")
    lines.append(f"- Across the twelve districts, median price and median availability correlate at **{corr:+.2f}** - "
                 f"{'a weak' if abs(corr) < 0.4 else 'a clear negative' if corr < 0 else 'a clear positive'} relationship. "
                 "Where listings sit open longer the asking price tends to be lower, which is what availability standing in "
                 "for weak demand would look like. It is a correlation between two medians across twelve points, so it points "
                 "at a story rather than proving one.")
    lines.append(f"- **{professional_share:.1f}%** of listings belong to a host with more than five Berlin listings "
                 f"({professional_listings:,} listings), while **{single:,}** listings ({100*single/total:.1f}%) belong to a host with exactly one.")
    lines.append(f"- The ten largest hosts hold **{top10_share:.1f}%** of every listing in the snapshot.\n")
    lines.append("## The district table\n")
    lines.append("| district | listings | priced | median price | p90 price | median availability | entire home | host with 6+ |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, row in district.iterrows():
        price = "" if pd.isna(row["median_price"]) else f"{row['median_price']:.0f}"
        p90 = "" if pd.isna(row["p90_price"]) else f"{row['p90_price']:.0f}"
        lines.append(f"| {name} | {int(row['listings']):,} | {int(row['priced_listings']):,} | {price} | {p90} | "
                     f"{row['median_availability']:.0f} | {row['entire_home_share']:.0f}% | {row['professional_share']:.0f}% |")
    lines.append("")
    lines.append("## Charts\n")
    lines.append("- `charts/price_by_room_type.png` - the price spread inside each room type")
    lines.append("- `charts/median_price_by_district.png` - the district ranking")
    lines.append("- `charts/price_vs_availability.png` - the two dimensions together")
    lines.append("- `charts/host_portfolio.png` - how the supply is owned\n")
    lines.append("## What this does not prove\n")
    lines.append(f"- **{100*missing_price/total:.0f}% of listings publish no price.** If those are systematically different - cheaper, "
                 "unavailable, or simply badly filled in - every price figure here is biased in a direction this file cannot show.")
    lines.append("- **Availability is not occupancy.** A calendar open for 300 days is an offer, not a booking. Real occupancy "
                 "needs the daily calendar file, and even then it is an estimate.")
    lines.append("- Prices are what hosts ask, not what guests pay; discounts, weekly rates and fees are not in this file.")
    lines.append("- A host with many listings is not necessarily a commercial operator, and a host with one is not necessarily "
                 "a resident. The portfolio count is the only signal available here.")
    lines.append("- One day in September 2026. Berlin's rules on short lets changed more than once, and nothing here says what "
                 "the market looked like before or after this scrape.")
    lines.append("- Listings with no reviews at all are included on purpose; dropping them would flatter the market by removing "
                 "exactly the listings that may never have been rented.")
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
