# Phase 5, Script 2: Filtering and Sorting DataFrames
#
# Two of the most common data operations are:
#   FILTER — keep only rows that match a condition (like SQL WHERE)
#   SORT   — reorder rows by one or more columns (like SQL ORDER BY)
#
# pandas makes both very readable.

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
        from bs4 import BeautifulSoup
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
# FILTERING — df[condition]
# =============================================================================
# The condition inside [] creates a Series of True/False for each row.
# pandas keeps only the rows where the condition is True.
#
# Syntax:  df[df["column"] operator value]

print("=" * 55)
print("FILTER: Books with price > £40")
print("=" * 55)

# df["price"] > 40  produces: True, False, True, ...
# df[...] keeps only the True rows
expensive = df[df["price"] > 40]

print(f"Found {len(expensive)} books over £40 (out of {len(df)} total)\n")
print(expensive.to_string(index=False))


# =============================================================================
# SORTING — df.sort_values()
# =============================================================================
# sort_values() takes one or more column names.
# ascending=True (default) = lowest first
# ascending=False          = highest first
#
# To sort by multiple columns, pass a list for both by= and ascending=:
#   by=["rating", "price"], ascending=[False, True]
#   → sort by rating high→low FIRST, then break ties by price low→high

print("\n" + "=" * 55)
print("SORT: All books — rating descending, then price ascending")
print("(highest rated first; ties broken by cheapest first)")
print("=" * 55)

sorted_df = df.sort_values(
    by=["rating", "price"],
    ascending=[False, True]  # rating: high→low, price: low→high
)

print("\nTop 10 results:")
# reset_index(drop=True) renumbers rows from 0 after sorting (purely cosmetic)
print(sorted_df.head(10).reset_index(drop=True).to_string())


# =============================================================================
# COMBINING FILTER + SORT
# =============================================================================

print("\n" + "=" * 55)
print("COMBINED: Expensive books (>£40) sorted by rating desc")
print("=" * 55)

result = (
    df[df["price"] > 40]          # filter first
    .sort_values("rating", ascending=False)  # then sort
    .reset_index(drop=True)       # clean up the index
)

print(result.to_string())
