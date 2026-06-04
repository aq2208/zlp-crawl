# HTTP & HTML Basics

> **Copy this file into your Obsidian vault:**
> `Data Engineering/00 - Fundamentals/HTTP & HTML Basics.md`

---

## What is HTTP?

HTTP (HyperText Transfer Protocol) is the language your browser uses to talk to web servers.

When you type a URL, your browser sends a **request** → the server sends back a **response**.

```
You → GET http://books.toscrape.com/ → Server
You ← 200 OK + HTML content          ← Server
```

### Status Codes

| Code | Meaning |
|------|---------|
| 200  | Success |
| 301/302 | Redirect |
| 404  | Page not found |
| 403  | Forbidden (site blocking you) |
| 429  | Too many requests (slow down) |
| 500  | Server error |

---

## What is HTML?

HTML is the text file the server sends back. It describes the **structure** of a page using **tags**.

```html
<html>
  <head>
    <title>Page Title</title>
  </head>
  <body>
    <h1>Main heading</h1>
    <p class="price">£10.99</p>
    <a href="/page2">Next page</a>
  </body>
</html>
```

Key concepts:
- **Tag**: `<p>`, `<h1>`, `<a>`, `<div>`, `<span>`
- **Attribute**: `class="price"`, `href="/page2"`, `id="main"`
- **Text content**: what's between the opening and closing tag

---

## How to Inspect a Webpage

1. Open any webpage in Chrome/Firefox
2. Right-click an element → **Inspect**
3. Find the HTML for that element
4. Note its **tag name** and **class** — that's what you'll use to scrape it

---

## Python: requests library

```python
import requests

response = requests.get("http://books.toscrape.com/")
print(response.status_code)  # should be 200
print(response.text[:500])   # raw HTML
```

---

## Python: BeautifulSoup

```python
from bs4 import BeautifulSoup

soup = BeautifulSoup(response.text, "html.parser")

# Find ONE element
price = soup.find("p", class_="price_color")
print(price.text)

# Find ALL elements
all_prices = soup.find_all("p", class_="price_color")

# Navigate the tree
book = soup.find("article", class_="product_pod")
title = book.h3.a["title"]
```

---

## Key Takeaways

- A webpage is just a text file (HTML) — Python downloads it as a string
- `requests.get(url)` downloads the page; check `.status_code == 200`
- `BeautifulSoup` parses HTML into a searchable tree
- Use `find()` for the first match, `find_all()` for all matches
- Target elements by their **tag** + **class** attribute

---

## Links

- [[requests library]]
- [[BeautifulSoup]]
- [[CSS Selectors]]

## Practice code

`zlp-crawl/lessons/01_html_basics/`
