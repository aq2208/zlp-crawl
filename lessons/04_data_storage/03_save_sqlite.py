# Session 3, Script 3: Save data to SQLite
#
# SQLite is a lightweight database stored as a single file (books.db).
# No server needed — Python's built-in sqlite3 module handles everything.
#
# When to use SQLite:
#   - Large datasets (thousands+ rows) where CSV gets slow
#   - You want to query data with SQL (filter, join, aggregate)
#   - Data that gets updated incrementally (append new rows over time)
#
# When NOT to use SQLite:
#   - Quick one-off analysis → CSV + pandas is faster to set up
#   - Multiple programs writing at the same time → use PostgreSQL

import sqlite3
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
db_path = "reports/books.db"

# --- Save to SQLite ---
conn = sqlite3.connect(db_path)   # creates the file if it doesn't exist
cursor = conn.cursor()

# Create the table (only if it doesn't exist yet)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id     INTEGER PRIMARY KEY AUTOINCREMENT,
        title  TEXT NOT NULL,
        price  REAL NOT NULL,
        rating INTEGER NOT NULL
    )
""")

# Insert all rows
# Using ? placeholders keeps you safe from SQL injection
cursor.executemany(
    "INSERT INTO books (title, price, rating) VALUES (?, ?, ?)",
    [(b["title"], b["price"], b["rating"]) for b in books]
)

conn.commit()  # save changes to disk
conn.close()

print(f"Saved {len(books)} books to {db_path}")

# --- Query it back to verify ---
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row  # makes rows behave like dicts

cursor = conn.cursor()

# SQL query: get top 3 most expensive books
cursor.execute("SELECT title, price, rating FROM books ORDER BY price DESC LIMIT 3")
rows = cursor.fetchall()

print("\nTop 3 most expensive:")
for row in rows:
    print(f"  {row['title'][:40]:<40} £{row['price']:.2f}  ★{row['rating']}")

# SQL query: average price
cursor.execute("SELECT AVG(price) as avg_price FROM books")
avg = cursor.fetchone()["avg_price"]
print(f"\nAverage price (from SQL): £{avg:.2f}")

conn.close()
