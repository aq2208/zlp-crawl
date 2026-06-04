# Phase 4, Script 4: Mini Project — Crawl All 50 Pages
#
# GOAL: Collect all ~1000 books from books.toscrape.com
# and save them to both CSV and SQLite.
#
# DO NOT RUN THIS SCRIPT DIRECTLY in class — it makes 50 HTTP requests
# and takes ~15–20 seconds with our 0.3s delay.
# Instead, run it when you have time or reduce TOTAL_PAGES to test.
#
# What this script teaches:
#   - Applying pagination in a real multi-page crawl
#   - Progress reporting so you know it's working
#   - Saving a large dataset to CSV and SQLite (patterns from Phase 3)

import csv
import sqlite3
import time
import requests
from bs4 import BeautifulSoup

# --- Settings ---
BASE_URL = "http://books.toscrape.com/catalogue/page-{}.html"
TOTAL_PAGES = 50
DELAY = 0.3          # seconds between requests — polite but not too slow
CSV_PATH = "reports/books_all.csv"
DB_PATH = "reports/books_all.db"

HEADERS = {"User-Agent": "Mozilla/5.0 (educational crawler)"}
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

# --- scrape_page helper ---
def scrape_page(url):
    r = requests.get(url, headers=HEADERS)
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


# --- STEP 1: Crawl all pages ---
all_books = []

for page_num in range(1, TOTAL_PAGES + 1):
    url = BASE_URL.format(page_num)
    books = scrape_page(url)
    all_books.extend(books)

    # Progress report: printed for every page so you can see it's working
    print(f"Page {page_num}/{TOTAL_PAGES} — scraped {len(books)} books "
          f"({len(all_books)} total so far)")

    # Be polite — don't hammer the server
    if page_num < TOTAL_PAGES:
        time.sleep(DELAY)

print(f"\nCrawl complete: {len(all_books)} books total\n")


# --- STEP 2: Save to CSV ---
# Same pattern as Phase 3, but now we have ~1000 rows instead of 20
with open(CSV_PATH, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["title", "price", "rating"])
    writer.writeheader()
    writer.writerows(all_books)

print(f"Saved to CSV: {CSV_PATH}")


# --- STEP 3: Save to SQLite ---
# Same pattern as Phase 3 — create table, insert all rows
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# CREATE TABLE IF NOT EXISTS lets us re-run the script safely
cursor.execute("""
    CREATE TABLE IF NOT EXISTS books (
        id     INTEGER PRIMARY KEY AUTOINCREMENT,
        title  TEXT,
        price  REAL,
        rating INTEGER
    )
""")

# Clear old data before re-inserting (so we don't duplicate on re-run)
cursor.execute("DELETE FROM books")

# executemany is more efficient than a loop of execute() for bulk inserts
cursor.executemany(
    "INSERT INTO books (title, price, rating) VALUES (:title, :price, :rating)",
    all_books,
)
conn.commit()
conn.close()

print(f"Saved to SQLite: {DB_PATH}")
print("\nDone! Both files are in the reports/ folder.")
