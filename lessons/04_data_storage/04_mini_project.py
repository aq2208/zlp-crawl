# Session 3, Mini-project: Scrape → save to both CSV and SQLite
#
# Real projects often save to multiple formats:
#   CSV  → for quick analysis in pandas / sharing with others
#   SQLite → for persistent storage and SQL queries over time

import csv
import json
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


def save_csv(books: list[dict], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["title", "price", "rating"])
        writer.writeheader()
        writer.writerows(books)
    print(f"  CSV  → {path} ({len(books)} rows)")


def save_sqlite(books: list[dict], path: str) -> None:
    conn = sqlite3.connect(path)
    conn.execute("DROP TABLE IF EXISTS books")  # fresh start each run
    conn.execute("""
        CREATE TABLE books (
            id     INTEGER PRIMARY KEY AUTOINCREMENT,
            title  TEXT,
            price  REAL,
            rating INTEGER
        )
    """)
    conn.executemany(
        "INSERT INTO books (title, price, rating) VALUES (?, ?, ?)",
        [(b["title"], b["price"], b["rating"]) for b in books]
    )
    conn.commit()
    conn.close()
    print(f"  SQLite → {path} ({len(books)} rows)")


def save_json(books: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(books, f, indent=2, ensure_ascii=False)
    print(f"  JSON → {path} ({len(books)} entries)")


if __name__ == "__main__":
    print("Scraping...")
    books = scrape_page("http://books.toscrape.com/")
    print(f"Scraped {len(books)} books\n")

    print("Saving...")
    save_csv(books,    "reports/books.csv")
    save_sqlite(books, "reports/books.db")
    save_json(books,   "reports/books.json")

    print("\nDone. Check the reports/ folder.")
