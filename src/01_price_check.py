"""Check the price distribution before deciding on a cap: how many zeros, how many absurd highs."""
import pandas as pd

df = pd.read_csv("data/listings.csv", low_memory=False)
p = df["price"].astype(str).str.replace(r"[$,]", "", regex=True).astype(float)
print("total", len(p))
print("missing", int(p.isna().sum()))
print("zero", int((p == 0).sum()))
for cap in (500, 1000, 2000, 5000, 10000):
    print(f"above {cap}: {int((p > cap).sum())}")
print()
print(p.describe(percentiles=[0.5, 0.9, 0.95, 0.99]).to_string())
print()
print("the 15 highest prices:", sorted(p.dropna().nlargest(15).tolist()))
print()
print("room type of the rows above 1000:")
print(df.loc[p > 1000, "room_type"].value_counts().to_string())
print()
print("rows with price 0 by room type:")
print(df.loc[p == 0, "room_type"].value_counts().to_string())
