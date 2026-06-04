# Session 2, Script 3: Cleaning scraped data
#
# Raw scraped data is always messy. Before you can analyze anything,
# you need to convert strings into proper types.
#
# Problems to fix:
#   "£51.77"  → 51.77  (float, so math works on it)
#   "Three"   → 3      (int, so you can sort/average ratings)
#   "In stock\n\n    " → "In stock"  (already handled by .strip())

import requests
from bs4 import BeautifulSoup

url = "http://books.toscrape.com/"
response = requests.get(url)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")

# Map rating words to numbers
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def parse_price(raw: str) -> float:
    # "£51.77" → 51.77
    return float(raw.replace("£", "").strip())

def parse_rating(word: str) -> int:
    # "Three" → 3
    return RATING_MAP.get(word, 0)  # 0 if the word is unexpected

books = []

for book in soup.find_all("article", class_="product_pod"):
    title       = book.h3.a["title"]
    price_raw   = book.find("p", class_="price_color").text
    rating_word = book.find("p", class_="star-rating")["class"][1]

    books.append({
        "title":  title,
        "price":  parse_price(price_raw),    # now a float
        "rating": parse_rating(rating_word), # now an int
    })

# Now you can do math on the data
prices  = [b["price"]  for b in books]
ratings = [b["rating"] for b in books]

print(f"Most expensive: £{max(prices):.2f}")
print(f"Cheapest:       £{min(prices):.2f}")
print(f"Average price:  £{sum(prices) / len(prices):.2f}")
print(f"Average rating: {sum(ratings) / len(ratings):.1f} / 5")
print()

# Show a few cleaned rows
for b in books[:3]:
    print(f"  {b['title'][:40]:<40}  £{b['price']:>6.2f}  ★{b['rating']}")
