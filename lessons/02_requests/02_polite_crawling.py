# Phase 4, Script 2: Polite Crawling
#
# WHY "POLITE" CRAWLING MATTERS
# -----------------------------
# When you crawl a website in a loop, you're sending many requests very fast.
# That can:
#   1. Overload the server (every request costs CPU and memory)
#   2. Look like a DDoS attack — the server may ban your IP address
#   3. Violate the site's terms of service
#
# Two simple habits make you a "polite" crawler:
#
# HABIT 1 — time.sleep(n): pause between requests
#   Adds a delay so the server isn't hammered. Even 0.5–1 second helps a lot.
#
# HABIT 2 — User-Agent header: identify yourself
#   By default, requests sends no User-Agent, which looks suspicious.
#   A real browser sends something like "Mozilla/5.0 ...".
#   Adding a descriptive User-Agent tells the server who you are.
#   Some servers block requests with no User-Agent — adding one fixes that too.

import time
import requests
from bs4 import BeautifulSoup

# --- Polite crawling settings ---
HEADERS = {
    # Identifies our crawler to the server.
    # "(educational crawler)" makes it clear this is a learning project,
    # not a malicious bot. In production, add your contact email too.
    "User-Agent": "Mozilla/5.0 (educational crawler)"
}

DELAY_SECONDS = 1  # Wait 1 second between pages — respectful to the server

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def scrape_page(url):
    # Pass headers= so every request carries our User-Agent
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


def page_url(page_number):
    return f"http://books.toscrape.com/catalogue/page-{page_number}.html"


# --- Crawl pages 1–3 with polite delays ---
print(f"Polite crawler — {DELAY_SECONDS}s delay between pages\n")

overall_start = time.time()

for page_num in range(1, 4):
    page_start = time.time()

    url = page_url(page_num)
    books = scrape_page(url)

    elapsed = time.time() - page_start
    print(f"Page {page_num}: {len(books)} books | request took {elapsed:.2f}s")

    # Pause AFTER scraping, BEFORE the next request.
    # No need to sleep after the last page — use a check.
    if page_num < 3:
        print(f"  → sleeping {DELAY_SECONDS}s to be polite...")
        time.sleep(DELAY_SECONDS)

total_time = time.time() - overall_start
print(f"\nAll done! Total time: {total_time:.1f}s for 3 pages")
print("Without sleep, this would finish in ~0.3s but risks being blocked.")
print("With sleep, we take ~3s — a small price for being a good citizen.")
