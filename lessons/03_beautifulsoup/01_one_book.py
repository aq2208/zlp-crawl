# Session 2, Script 1: Extract every field from a single book
#
# Goal: before looping over all books, understand exactly what
# data is available inside ONE book card and how to get each piece.

import requests
from bs4 import BeautifulSoup

url = "http://books.toscrape.com/"
response = requests.get(url)
response.encoding = "utf-8"
soup = BeautifulSoup(response.text, "html.parser")

# Grab just the first book card
book = soup.find("article", class_="product_pod")

# --- Title ---
# The full title lives in the <a> tag's "title" attribute, not its text.
# (The text is truncated; the attribute has the full title.)
title = book.h3.a["title"]
print(f"Title:        {title}")

# --- Price ---
# Raw value is a string like "£51.77" — we'll clean it later
price_raw = book.find("p", class_="price_color").text
print(f"Price (raw):  {price_raw}")

# --- Star rating ---
# The rating is stored as a CSS class name: "One", "Two", "Three", "Four", "Five"
# book.find("p", class_="star-rating") finds the <p class="star-rating Three">
# ["class"] returns the list ["star-rating", "Three"]
# [1] gets the second item — the actual rating word
rating_word = book.find("p", class_="star-rating")["class"][1]
print(f"Rating (raw): {rating_word}")

# --- Availability ---
availability = book.find("p", class_="instock").text.strip()
print(f"Available:    {availability}")

# --- Link to detail page ---
# href is a relative URL like "catalogue/book-name_123/index.html"
relative_link = book.h3.a["href"]
full_link = "http://books.toscrape.com/" + relative_link
print(f"Link:         {full_link}")
