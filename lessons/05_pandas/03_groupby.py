# Phase 5, Script 3: GroupBy — Aggregating Data
#
# WHAT IS GROUPBY?
# groupby() splits the DataFrame into groups based on a column's values,
# then lets you apply an aggregation function to each group.
#
# Think of it like: "For EACH unique rating value, compute something."
#
# SQL equivalent:
#   SELECT rating, AVG(price), COUNT(title)
#   FROM books
#   GROUP BY rating
#
# pandas equivalent:
#   df.groupby("rating").agg({"price": "mean", "title": "count"})
#
# Common aggregation functions:
#   "mean"  → average
#   "sum"   → total
#   "count" → how many rows
#   "min"   → smallest value
#   "max"   → largest value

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


# =============================================================================
# BASIC GROUPBY
# =============================================================================
# df.groupby("rating") creates 5 groups (one per star rating 1–5)
# .agg({}) specifies what to compute for each column in each group

print("=" * 55)
print("Average price AND book count per star rating")
print("=" * 55)

summary = df.groupby("rating").agg(
    avg_price=("price", "mean"),   # mean of the price column → named avg_price
    book_count=("title", "count"), # count of titles → named book_count
)

# round() makes the output cleaner
summary["avg_price"] = summary["avg_price"].round(2)

print(summary)
print()

# Reading the output:
# - The index (left column) is the rating group (1, 2, 3, 4, 5)
# - avg_price = average price for all books with that rating
# - book_count = how many books have that rating


# =============================================================================
# SORTING THE RESULT
# =============================================================================
# After groupby, you get a new DataFrame — you can chain .sort_values() on it

print("=" * 55)
print("Same result sorted by avg_price (cheapest to most expensive)")
print("=" * 55)

print(summary.sort_values("avg_price"))
print()


# =============================================================================
# SEPARATE AGGREGATIONS (SIMPLER SYNTAX)
# =============================================================================
# Sometimes you just want one thing at a time — use a single method directly

print("=" * 55)
print("Mean price per rating (simpler one-liner):")
print("=" * 55)

# .groupby().mean() computes mean of ALL numeric columns by default
mean_prices = df.groupby("rating")["price"].mean().round(2)
print(mean_prices)
print()

print("=" * 55)
print("Count of books per rating:")
print("=" * 55)

count_per_rating = df.groupby("rating")["title"].count()
print(count_per_rating)
print()

print("KEY INSIGHT:")
print("  groupby lets you answer 'how does X vary across different Y values?'")
print("  Here: 'how does PRICE vary across different RATINGS?'")
