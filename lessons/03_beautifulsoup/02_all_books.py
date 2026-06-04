# Session 2, Script 2: Loop over all books → build a list of dicts
#
# The most common scraping pattern:
#   find all cards → loop → extract fields → append to list
#
# A "dict" (dictionary) is perfect for one row of data:
#   {"title": "...", "price": "...", "rating": "..."}
# A list of dicts = a table of data.

import requests
from bs4 import BeautifulSoup

url = "http://books.toscrape.com/"
response = requests.get(url)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")

books = []  # this will hold all 20 books as dicts

for book in soup.find_all("article", class_="product_pod"):
    title        = book.h3.a["title"]
    price_raw    = book.find("p", class_="price_color").text
    rating_word  = book.find("p", class_="star-rating")["class"][1]
    availability = book.find("p", class_="instock").text.strip()
    relative_link = book.h3.a["href"]

    books.append({
        "title":        title,
        "price":        price_raw,
        "rating":       rating_word,
        "availability": availability,
        "link":         "http://books.toscrape.com/" + relative_link,
    })

# Print a summary
print(f"Scraped {len(books)} books\n")

# Show first 3 to inspect the structure
for b in books[:3]:
    print(b)
    print()
