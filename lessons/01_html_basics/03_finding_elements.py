# Lesson 1c: The four ways to find elements in BeautifulSoup
#
# This is the most important skill in scraping:
# knowing HOW to target the exact element you want.

import requests
from bs4 import BeautifulSoup

url = "http://books.toscrape.com/"
response = requests.get(url)
response.encoding = "utf-8"  # fix encoding so £ and other symbols display correctly
soup = BeautifulSoup(response.text, "html.parser")

# --- Method 1: find() — returns the FIRST match ---
print("=== Method 1: find() ===")
first_price = soup.find("p", class_="price_color")
print(first_price.text)

# --- Method 2: find_all() — returns ALL matches as a list ---
print("\n=== Method 2: find_all() ===")
all_prices = soup.find_all("p", class_="price_color")
print(f"Found {len(all_prices)} prices on this page")

# --- Method 3: select() — CSS selector syntax ---
# If you know CSS, this feels natural. If not, don't worry — learn Method 1 & 2 first.
print("\n=== Method 3: select() ===")
# "article.product_pod" means: <article> elements with class "product_pod"
books = soup.select("article.product_pod")
print(f"Found {len(books)} book cards")

# --- Method 4: navigating the tree (parent/child) ---
print("\n=== Method 4: parent/child navigation ===")
first_book = soup.find("article", class_="product_pod")
title = first_book.h3.a["title"]     # go into h3 → a → grab the title attribute
price = first_book.find("p", class_="price_color").text
print(f"Title: {title}")
print(f"Price: {price}")
