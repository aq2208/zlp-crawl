# Phase 5, Script 1: Loading Data into a pandas DataFrame
#
# WHAT IS PANDAS?
# pandas is Python's most popular library for working with tabular data.
# Think of it as "Excel in Python" — but programmable, fast, and handles
# millions of rows without breaking a sweat.
#
# CORE CONCEPT — The DataFrame:
# A DataFrame is a table with named columns and indexed rows.
# It's similar to a SQL table or a spreadsheet, but you can manipulate
# it with Python code.
#
# WHY pandas OVER raw csv.DictReader?
# csv.DictReader gives you a list of dicts where EVERY value is a string.
# You have to manually convert "51.77" → 51.77 yourself.
# pandas reads the file and automatically infers:
#   - "51.77" → float64
#   - "3"     → int64
#   - "Title" → object (string)
# That one advantage saves you a lot of boilerplate code.

import warnings
warnings.filterwarnings("ignore")  # suppress pandas/numpy deprecation noise

import os
import pandas as pd
import requests
from bs4 import BeautifulSoup

# --- Load or generate book data ---
CSV_PATH = "reports/books.csv"

if os.path.exists(CSV_PATH):
    # Happy path: the CSV from Phase 3 already exists
    df = pd.read_csv(CSV_PATH)
    print(f"Loaded from {CSV_PATH}\n")
else:
    # Fallback: scrape page 1 on-the-fly (no file write needed)
    print("reports/books.csv not found — scraping page 1 to generate sample data...\n")

    RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

    def scrape_page(url):
        r = requests.get(url)
        r.encoding = "utf-8"
        soup = BeautifulSoup(r.text, "html.parser")
        books = []
        for book in soup.find_all("article", class_="product_pod"):
            books.append({
                "title":  book.h3.a["title"],
                "price":  float(book.find("p", class_="price_color").text.replace("£", "").strip()),
                "rating": RATING_MAP.get(book.find("p", class_="star-rating")["class"][1], 0),
            })
        return books

    books = scrape_page("http://books.toscrape.com/")
    df = pd.DataFrame(books)   # create DataFrame directly from a list of dicts


# =============================================================================
# EXPLORING A DATAFRAME — the four essential commands every pandas user needs
# =============================================================================

# 1. df.shape — (rows, columns)
#    Always check this first — tells you the size of the dataset
print(f"Shape: {df.shape}")
print(f"  → {df.shape[0]} rows, {df.shape[1]} columns\n")

# 2. df.dtypes — column data types
#    pandas inferred these from the file contents.
#    Compare to csv.DictReader which returns everything as str!
print("Data types (auto-inferred by pandas):")
print(df.dtypes)
print()

# 3. df.head() — first 5 rows (like SQL LIMIT 5)
#    Use this to quickly sanity-check that the data loaded correctly
print("First 5 rows (df.head()):")
print(df.head())
print()

# 4. df.describe() — summary statistics for numeric columns
#    Instantly gives you: count, mean, std, min, max, quartiles
#    This would take 10+ lines to compute manually from a list of dicts
print("Summary statistics (df.describe()):")
print(df.describe())
print()

# BONUS: access a single column like a dict key
print(f"Price column sample: {df['price'].head(3).tolist()}")
print(f"Type of a price value: {type(df['price'].iloc[0])}")
print("\n→ Notice: prices are float64 (numbers), not strings like csv.DictReader returns!")
