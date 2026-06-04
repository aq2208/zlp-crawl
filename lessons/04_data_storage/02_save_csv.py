# Session 3, Script 2: Save data to CSV
#
# CSV (Comma-Separated Values) is the best format for tabular data.
# Every spreadsheet app (Excel, Google Sheets) opens it directly.
# pandas also loads CSVs instantly.
#
# When to use CSV:
#   - Flat/tabular data (rows and columns, like a spreadsheet)
#   - Sharing with non-programmers who use Excel
#   - Input for pandas analysis
#
# When NOT to use CSV:
#   - Nested data (a book with multiple authors → JSON is better)

import csv
import requests
from bs4 import BeautifulSoup

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def scrape_page(url: str) -> list[dict]:
    response = requests.get(url)
    response.encoding = "utf-8"
    soup = BeautifulSoup(response.text, "html.parser")
    books = []
    for book in soup.find_all("article", class_="product_pod"):
        price_raw   = book.find("p", class_="price_color").text
        rating_word = book.find("p", class_="star-rating")["class"][1]
        books.append({
            "title":  book.h3.a["title"],
            "price":  float(price_raw.replace("£", "").strip()),
            "rating": RATING_MAP.get(rating_word, 0),
        })
    return books


books = scrape_page("http://books.toscrape.com/")
output_path = "reports/books.csv"

# --- Save to CSV ---
with open(output_path, "w", newline="", encoding="utf-8") as f:
    # fieldnames defines the column order
    writer = csv.DictWriter(f, fieldnames=["title", "price", "rating"])
    writer.writeheader()   # writes the first row: title,price,rating
    writer.writerows(books)  # writes all data rows

print(f"Saved {len(books)} books to {output_path}")

# --- Load it back to verify ---
with open(output_path, "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    loaded = list(reader)

print(f"Loaded back: {len(loaded)} rows")
print(f"First row:   {loaded[0]}")
# Notice: values loaded from CSV are always strings, even numbers.
# That's why pandas (Phase 5) is useful — it infers types automatically.
print(f"\nNote: price came back as a string: {type(loaded[0]['price'])}")
print("That's normal for CSV. pandas fixes this automatically.")
