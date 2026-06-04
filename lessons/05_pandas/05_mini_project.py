# Phase 5, Script 5: Mini Project — 5 Data Insights
#
# GOAL: Apply everything from Phase 5 (filter, sort, groupby, stats)
# to extract 5 meaningful insights from the book dataset.
#
# This is the kind of analysis you'd do in a real data project:
# load the data, ask business questions, answer them with code.

import warnings
warnings.filterwarnings("ignore")

import os
import pandas as pd
import requests
from bs4 import BeautifulSoup

# --- Load or generate data ---
CSV_PATH = "reports/books.csv"

if os.path.exists(CSV_PATH):
    df = pd.read_csv(CSV_PATH)
else:
    RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
    def scrape_page(url):
        r = requests.get(url); r.encoding = "utf-8"
        soup = BeautifulSoup(r.text, "html.parser")
        books = []
        for book in soup.find_all("article", class_="product_pod"):
            books.append({
                "title":  book.h3.a["title"],
                "price":  float(book.find("p", class_="price_color").text.replace("£", "").strip()),
                "rating": RATING_MAP.get(book.find("p", class_="star-rating")["class"][1], 0),
            })
        return books
    df = pd.DataFrame(scrape_page("http://books.toscrape.com/"))

print(f"Dataset: {len(df)} books\n")
print("=" * 60)


# =============================================================================
# INSIGHT 1: Most expensive and cheapest book
# =============================================================================
print("INSIGHT 1: Price extremes")
print("-" * 60)

# idxmax() returns the INDEX (row number) of the maximum value
# df.loc[index] then retrieves that entire row
most_expensive = df.loc[df["price"].idxmax()]
cheapest = df.loc[df["price"].idxmin()]

print(f"  Most expensive: '{most_expensive['title']}'")
print(f"                  £{most_expensive['price']:.2f} | {most_expensive['rating']} stars")
print(f"  Cheapest:       '{cheapest['title']}'")
print(f"                  £{cheapest['price']:.2f} | {cheapest['rating']} stars")
print(f"  Price gap:      £{most_expensive['price'] - cheapest['price']:.2f}")
print()


# =============================================================================
# INSIGHT 2: Average price by star rating
# =============================================================================
print("INSIGHT 2: Average price by star rating")
print("-" * 60)

# groupby + mean: one average per rating group
avg_by_rating = df.groupby("rating")["price"].mean().round(2)

for stars, avg in avg_by_rating.items():
    print(f"  {stars} stars: £{avg:.2f} avg price")

# Find which rating has the highest-priced books on average
top_rating = avg_by_rating.idxmax()
print(f"\n  → {top_rating}-star books are the most expensive on average (£{avg_by_rating[top_rating]:.2f})")
print()


# =============================================================================
# INSIGHT 3: How many books are rated 4+ stars?
# =============================================================================
print("INSIGHT 3: High-rated books (4+ stars)")
print("-" * 60)

# Filter rows where rating is 4 OR 5
high_rated = df[df["rating"] >= 4]
pct = len(high_rated) / len(df) * 100

print(f"  Books with 4+ stars: {len(high_rated)} out of {len(df)} ({pct:.0f}%)")
print(f"  Their titles:")
for _, row in high_rated.sort_values("rating", ascending=False).iterrows():
    print(f"    [{row['rating']} ★] £{row['price']:.2f}  {row['title']}")
print()


# =============================================================================
# INSIGHT 4: Price distribution — under £20, £20–40, £40+
# =============================================================================
print("INSIGHT 4: Price distribution")
print("-" * 60)

# Boolean filters to count books in each price bracket
under_20  = df[df["price"] < 20]
range_20_40 = df[(df["price"] >= 20) & (df["price"] <= 40)]  # & = AND for DataFrames
over_40   = df[df["price"] > 40]

print(f"  Under £20:   {len(under_20):3d} books  ({len(under_20)/len(df)*100:.0f}%)")
print(f"  £20 – £40:   {len(range_20_40):3d} books  ({len(range_20_40)/len(df)*100:.0f}%)")
print(f"  Over £40:    {len(over_40):3d} books  ({len(over_40)/len(df)*100:.0f}%)")
print(f"  Median price: £{df['price'].median():.2f}")
print()


# =============================================================================
# INSIGHT 5: Highest rated AND most expensive book
# =============================================================================
print("INSIGHT 5: Highest rated AND most expensive book")
print("-" * 60)

# Find the max rating, then among those find the most expensive
max_rating = df["rating"].max()
top_rated = df[df["rating"] == max_rating]          # filter to only 5-star books
best = top_rated.loc[top_rated["price"].idxmax()]   # most expensive among them

print(f"  Highest rating in dataset: {max_rating} stars")
print(f"  Number of {max_rating}-star books: {len(top_rated)}")
print(f"  Most expensive among them:")
print(f"    '{best['title']}'")
print(f"    £{best['price']:.2f} | {best['rating']} stars")

print()
print("=" * 60)
print("Analysis complete.")
