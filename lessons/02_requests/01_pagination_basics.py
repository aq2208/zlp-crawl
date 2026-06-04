# Phase 4, Script 1: Pagination Basics
#
# WHAT IS PAGINATION?
# Most websites don't show all their data on one page — they split it across
# multiple pages. This is called "pagination". To collect ALL the data,
# we need to visit EVERY page automatically.
#
# HOW books.toscrape.com paginates:
#   Page 1: http://books.toscrape.com/catalogue/page-1.html
#   Page 2: http://books.toscrape.com/catalogue/page-2.html
#   ...
#   Page 50: http://books.toscrape.com/catalogue/page-50.html
#
# The URL pattern is simple: swap the page number in.
# This is the most common pagination style — learn to spot it!

import requests
from bs4 import BeautifulSoup

# --- The scrape_page helper (same one from Phase 3) ---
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


# --- Build the URL for any page number ---
# We use an f-string to insert the page number into the URL template.
def page_url(page_number):
    return f"http://books.toscrape.com/catalogue/page-{page_number}.html"


# --- Crawl pages 1, 2, and 3 ---
print("Crawling pages 1–3 of books.toscrape.com\n")

for page_num in range(1, 4):  # range(1, 4) gives 1, 2, 3
    url = page_url(page_num)
    books = scrape_page(url)

    # Show how many books we got and the title of the first one
    first_title = books[0]["title"]
    print(f"Page {page_num}: scraped {len(books)} books | First: \"{first_title}\"")

# KEY INSIGHT:
# We scraped 3 pages with just a loop — no copy-paste.
# To scrape ALL 50 pages, just change range(1, 4) to range(1, 51).
# That's the power of pagination patterns!
print("\nDone! Pages follow a predictable URL pattern — easy to loop over.")
