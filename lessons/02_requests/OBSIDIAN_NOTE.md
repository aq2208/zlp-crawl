---
vault_path: "Data Engineering/01 - Web Scraping/Handling Pagination.md"
tags: [web-scraping, pagination, python, requests]
phase: 4
---

# Handling Pagination

## What is Pagination?
Most websites split their content across multiple pages — this is called **pagination**. A crawler must visit every page to collect the full dataset.

## URL Patterns for Pagination

The most common approach: the page number appears directly in the URL.

```
# Pattern style 1 — path segment (books.toscrape.com)
http://books.toscrape.com/catalogue/page-1.html
http://books.toscrape.com/catalogue/page-2.html
http://books.toscrape.com/catalogue/page-50.html

# Pattern style 2 — query string (very common)
https://example.com/products?page=1
https://example.com/products?page=2

# Pattern style 3 — offset
https://example.com/api/items?offset=0&limit=20
https://example.com/api/items?offset=20&limit=20
```

**How to crawl any of these:**
```python
for page_num in range(1, 51):   # 1 to 50 inclusive
    url = f"http://books.toscrape.com/catalogue/page-{page_num}.html"
    books = scrape_page(url)
```

## "Next" Button Approach

When you don't know the total number of pages, follow the "next" link dynamically:

```python
url = "http://books.toscrape.com/"

while url:
    books = scrape_page(url)
    # ... process books ...

    # Find the "next" button
    soup = BeautifulSoup(requests.get(url).text, "html.parser")
    next_btn = soup.find("li", class_="next")
    if next_btn:
        next_href = next_btn.find("a")["href"]
        url = "http://books.toscrape.com/catalogue/" + next_href
    else:
        url = None  # no more pages — loop ends
```

Use this approach when: the total page count is unknown, or the site doesn't use sequential page numbers.

## Polite Crawling Rules

| Rule | How to implement | Why |
|------|-----------------|-----|
| Add delays | `time.sleep(1)` between requests | Avoids overloading the server |
| Set User-Agent | `headers = {"User-Agent": "Mozilla/5.0 (educational crawler)"}` | Identifies your bot; prevents blocks |
| Check robots.txt | Fetch `/robots.txt` before crawling | Respects site's crawling rules |
| Respect rate limits | If you get HTTP 429, slow down | Server is telling you to stop |

```python
import time
import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (educational crawler)"}

for page_num in range(1, 51):
    url = f"http://example.com/page-{page_num}.html"
    response = requests.get(url, headers=HEADERS)
    # ... process ...
    time.sleep(0.5)   # 0.5–1s is usually sufficient
```

## robots.txt

`robots.txt` lives at the root of every well-configured website: `https://example.com/robots.txt`

```
User-agent: *        ← applies to all bots
Disallow: /admin/    ← do NOT crawl /admin/
Allow: /public/      ← you CAN crawl /public/
Crawl-delay: 2       ← wait 2 seconds between requests
```

**Key rules:**
- **Disallow** — you must not crawl those paths
- **Allow** — explicitly permitted (overrides Disallow)
- **Crawl-delay** — honour this if present
- **404** — no robots.txt file; no explicit rules, but still be polite

```python
# Quick check in Python
import requests
r = requests.get("https://example.com/robots.txt")
print(r.status_code, r.text[:500])
```

Python also has a built-in parser:
```python
from urllib.robotparser import RobotFileParser
rp = RobotFileParser()
rp.set_url("https://example.com/robots.txt")
rp.read()
print(rp.can_fetch("*", "https://example.com/products"))  # True/False
```

## Progress Reporting Pattern

Always print progress when crawling many pages so you know it's working:

```python
all_books = []
for page_num in range(1, 51):
    books = scrape_page(page_url(page_num))
    all_books.extend(books)
    print(f"Page {page_num}/50 — scraped {len(books)} books ({len(all_books)} total so far)")
    time.sleep(0.3)
```

## Quick Reference

```python
# Minimal polite paginated crawler
import time, requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (educational crawler)"}

def scrape_all_pages(base_url, total_pages, delay=0.5):
    all_items = []
    for i in range(1, total_pages + 1):
        url = base_url.format(i)
        r = requests.get(url, headers=HEADERS)
        # ... parse with BeautifulSoup, append to all_items ...
        print(f"Page {i}/{total_pages} done ({len(all_items)} items)")
        if i < total_pages:
            time.sleep(delay)
    return all_items
```
