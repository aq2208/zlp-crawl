# Session 3, Script 1: Save data to JSON
#
# JSON (JavaScript Object Notation) is the most universal data format.
# It maps directly to Python dicts and lists, so it's the easiest to use.
#
# When to use JSON:
#   - Sharing data with other programs or APIs
#   - Data with nested structure (a book that has a list of authors)
#   - Quick debugging (human-readable)
#
# When NOT to use JSON:
#   - Very large datasets (slow to load everything at once)
#   - Tabular data you want to open in Excel → use CSV instead

import json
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

# --- Save to JSON ---
output_path = "reports/books.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(books, f, indent=2, ensure_ascii=False)
    # indent=2        → pretty-print with 2-space indentation (human readable)
    # ensure_ascii=False → preserve £ and other non-ASCII characters

print(f"Saved {len(books)} books to {output_path}")

# --- Load it back to verify ---
with open(output_path, "r", encoding="utf-8") as f:
    loaded = json.load(f)

print(f"Loaded back: {len(loaded)} books")
print(f"First entry: {loaded[0]}")
