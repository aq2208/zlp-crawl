# Lesson 1b: Understanding HTML structure with BeautifulSoup
#
# Raw HTML is hard to read. BeautifulSoup turns it into a tree
# you can navigate — like a file system for a webpage.

import requests
from bs4 import BeautifulSoup

url = "http://books.toscrape.com/"
response = requests.get(url)
response.encoding = "utf-8"  # fix encoding so £ and other symbols display correctly

# Parse the raw HTML
soup = BeautifulSoup(response.text, "html.parser")

# --- The page title ---
print("=== Page Title ===")
print(soup.title.text)

# --- All h3 headings (book titles) ---
print("\n=== Book Titles (first 5) ===")
headings = soup.find_all("h3")
for h in headings[:5]:
    # The title is inside an <a> tag inside the <h3>
    print(h.find("a")["title"])

# --- All prices ---
print("\n=== Prices (first 5) ===")
prices = soup.find_all("p", class_="price_color")
for p in prices[:5]:
    print(p.text)
