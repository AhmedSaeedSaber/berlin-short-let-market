"""Download the Inside Airbnb Berlin listings snapshot used by this project."""
from pathlib import Path
import urllib.request

URL = "https://data.insideairbnb.com/germany/be/berlin/2026-09-19/data/listings.csv"
TARGET = Path("data/listings.csv")


def main() -> None:
    TARGET.parent.mkdir(exist_ok=True)
    if TARGET.exists() and TARGET.stat().st_size > 0:
        print(f"already have {TARGET} ({TARGET.stat().st_size:,} bytes)")
        return
    print(f"downloading {URL}")
    urllib.request.urlretrieve(URL, TARGET)
    print(f"saved {TARGET} ({TARGET.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
