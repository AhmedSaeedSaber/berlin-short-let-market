"""First look at the Inside Airbnb Berlin listings file: columns, size, missingness, price shape."""
import pandas as pd

df = pd.read_csv("data/listings.csv", low_memory=False)
print("rows:", len(df), "columns:", len(df.columns))
wanted = [
    "id", "neighbourhood_group_cleansed", "neighbourhood_cleansed", "room_type", "property_type",
    "price", "minimum_nights", "availability_365", "number_of_reviews", "reviews_per_month",
    "host_id", "host_listings_count", "calculated_host_listings_count", "accommodates", "bedrooms",
    "review_scores_rating", "last_scraped", "host_since",
]
print()
print("missing of the columns I care about:")
for c in wanted:
    if c in df.columns:
        print(f"  {c:35s} missing {df[c].isna().sum():6d}  ({100*df[c].isna().mean():5.1f}%)  dtype {df[c].dtype}")
print()
print("price sample:", df["price"].dropna().head(5).tolist())
print("districts:", df["neighbourhood_group_cleansed"].nunique())
print(df["neighbourhood_group_cleansed"].value_counts().to_string())
print()
print("room types:")
print(df["room_type"].value_counts().to_string())
print()
print("calculated_host_listings_count describe:")
print(df["calculated_host_listings_count"].describe().to_string())
