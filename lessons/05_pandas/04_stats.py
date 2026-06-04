# Phase 5, Script 4: Understanding Statistics with pandas
#
# GOAL: Learn to interpret df.describe() and related statistical methods.
# You don't need to be a mathematician — just understand what each number
# tells you about your data in plain English.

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
# df.describe() — the 8 summary statistics
# =============================================================================
print("=" * 55)
print("df.describe() — full summary statistics")
print("=" * 55)
print(df.describe())
print()

# Explain each stat line by line:
price = df["price"]
print("Breaking down what each stat means for the PRICE column:")
print(f"  count  = {price.count():.0f}   → number of non-missing values")
print(f"  mean   = {price.mean():.2f}  → average price")
print(f"  std    = {price.std():.2f}  → how spread out prices are (standard deviation)")
print(f"           (a larger std means prices vary a lot)")
print(f"  min    = {price.min():.2f}  → cheapest book")
print(f"  25%    = {price.quantile(0.25):.2f}  → 25% of books cost LESS than this (1st quartile)")
print(f"  50%    = {price.quantile(0.50):.2f}  → half of books cost less, half cost more (median)")
print(f"  75%    = {price.quantile(0.75):.2f}  → 75% of books cost LESS than this (3rd quartile)")
print(f"  max    = {price.max():.2f}  → most expensive book")


# =============================================================================
# MEDIAN vs MEAN — when each matters
# =============================================================================
print("\n" + "=" * 55)
print("MEDIAN vs MEAN — an important distinction")
print("=" * 55)

mean_price  = price.mean()
median_price = price.median()

print(f"  Mean price:   £{mean_price:.2f}")
print(f"  Median price: £{median_price:.2f}")
print()
print("  MEAN  = sum of all prices ÷ number of books")
print("          Sensitive to outliers (one very cheap/expensive book")
print("          pulls the mean toward it).")
print()
print("  MEDIAN = the middle value when sorted.")
print("           NOT affected by outliers — more representative of")
print("           the 'typical' price when data is skewed.")
print()
print("  Rule of thumb:")
print("    - Salaries, house prices, book prices → use MEDIAN")
print("      (a few very high values skew the mean)")
print("    - Symmetric data with no outliers → mean and median are similar")


# =============================================================================
# value_counts() — frequency of each unique value
# =============================================================================
print("\n" + "=" * 55)
print("value_counts() on the 'rating' column")
print("(how many books have each star rating?)")
print("=" * 55)

rating_counts = df["rating"].value_counts().sort_index()
print(rating_counts)
print()

# value_counts() also works on text columns — very useful for categorical data
print("With normalize=True, get percentages instead of counts:")
rating_pct = df["rating"].value_counts(normalize=True).sort_index() * 100
for star, pct in rating_pct.items():
    bar = "█" * int(pct / 5)   # simple text bar chart (each block = 5%)
    print(f"  {star} stars: {pct:5.1f}%  {bar}")
