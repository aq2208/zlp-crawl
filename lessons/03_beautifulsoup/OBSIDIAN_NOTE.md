# BeautifulSoup

> **Copy into vault:** `Data Engineering/01 - Web Scraping/BeautifulSoup.md`

---

## What it does

BeautifulSoup parses raw HTML text into a tree you can search and navigate with Python.

```python
from bs4 import BeautifulSoup
soup = BeautifulSoup(response.text, "html.parser")
```

---

## Finding elements

```python
# First match only
soup.find("p", class_="price_color")

# All matches → returns a list
soup.find_all("article", class_="product_pod")

# CSS selector syntax
soup.select("article.product_pod")        # by class
soup.select("article.product_pod > h3 a") # nested
```

---

## Extracting data from an element

```python
element.text          # the visible text content
element.text.strip()  # text with whitespace removed
element["href"]       # value of an attribute
element["class"]      # returns a list: ["star-rating", "Three"]
element["class"][1]   # second item: "Three"
```

---

## Tree navigation

```python
book = soup.find("article", class_="product_pod")

book.h3           # first <h3> child
book.h3.a         # first <a> inside that <h3>
book.h3.a["title"] # "title" attribute of that <a>
```

---

## The scraping pattern

Every scraping project follows this shape:

```python
results = []

for card in soup.find_all("article", class_="product_pod"):
    results.append({
        "title": card.h3.a["title"],
        "price": card.find("p", class_="price_color").text,
    })
```

---

## Data cleaning

Raw scraped data is always strings. Convert to proper types before analysis.

```python
# Price string → float
price = float("£51.77".replace("£", "").strip())  # → 51.77

# Rating word → int
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
rating = RATING_MAP.get("Three", 0)  # → 3
```

---

## Key takeaways

- Always loop over **cards** (the repeating container), not individual fields
- Extract all fields inside the loop, append a dict to a list
- Clean data immediately after extracting — don't store dirty strings if you can avoid it
- `["class"]` returns a list, so use `[1]` to get the second class name

---

## Links

- [[HTTP & HTML Basics]]
- [[CSS Selectors]]
- [[Handling Pagination]]
- [[JSON & CSV]]

## Practice code

`zlp-crawl/lessons/03_beautifulsoup/`
