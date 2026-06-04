# Session 2, Mini-project: Full scraper for page 1 → clean data → print table
#
# This combines everything from scripts 1-3 into one clean, complete script.
# This is the pattern you'll reuse for every scraping project.

import requests
from bs4 import BeautifulSoup

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def scrape_books(url: str) -> list[dict]:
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
            "link":   "http://books.toscrape.com/" + book.h3.a["href"],
        })
    return books


def print_table(books: list[dict]) -> None:
    # Header
    print(f"{'#':<4} {'Title':<45} {'Price':>8}  {'Rating'}")
    print("-" * 70)
    # Rows
    for i, b in enumerate(books, start=1):
        stars = "★" * b["rating"] + "☆" * (5 - b["rating"])
        print(f"{i:<4} {b['title'][:44]:<45} £{b['price']:>6.2f}  {stars}")
    # Footer
    print("-" * 70)
    prices = [b["price"] for b in books]
    print(f"{'Total books:':<50} {len(books)}")
    print(f"{'Average price:':<50} £{sum(prices)/len(prices):.2f}")
    print(f"{'Most expensive:':<50} £{max(prices):.2f}")
    print(f"{'Cheapest:':<50} £{min(prices):.2f}")


if __name__ == "__main__":
    books = scrape_books("http://books.toscrape.com/")
    print_table(books)
