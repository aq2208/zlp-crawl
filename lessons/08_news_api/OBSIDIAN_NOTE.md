---
vault_path: "Data Engineering/06 - APIs/NewsAPI.md"
tags: [news-crawling, rss, html-scraping, api, python]
phase: 08
---

# News Crawling — RSS, HTML Scraping, and NewsAPI

## Three Ways to Get News Data

| Method | Stability | Data Richness | Requires Key | Best For |
|--------|-----------|---------------|--------------|----------|
| HTML scraping | Fragile (breaks on redesign) | High (anything visible) | No | Sites with no RSS/API; engagement data (scores, comments) |
| RSS feed | Very stable | Medium (publisher-chosen fields) | No | Quick structured feed; official and welcomed |
| NewsAPI | Very stable | High (search + metadata) | Yes (free tier) | Multi-source search; keyword trend analysis |

### Rule of thumb
- Site has RSS? → Use RSS first.  
- Need scores/rankings/comments? → Scrape HTML.  
- Need search across 80,000+ sources? → Use NewsAPI.

---

## Hacker News HTML Structure

HN does not publish scores via RSS, so HTML scraping is the only option for engagement data.

```
<tr class="athing" id="STORY_ID">
  <td class="title">
    <span class="titleline">
      <a href="URL">TITLE</a>
    </span>
  </td>
</tr>
<tr>   ← immediately next sibling row
  <td class="subtext">
    <span class="score">NNN points</span>
    <a href="item?id=...">NNN comments</a>
  </td>
</tr>
```

Key pattern: find all `<tr class="athing">`, then call `.find_next_sibling("tr")` to get the score row.

```python
story_rows = soup.find_all("tr", class_="athing")
for row in story_rows:
    titleline = row.find("span", class_="titleline")
    title = titleline.find("a").text
    url   = titleline.find("a")["href"]

    subtext_row = row.find_next_sibling("tr")
    score_span  = subtext_row.find("span", class_="score")
    score = int(score_span.text.split()[0])  # "123 points" → 123
```

---

## RSS Parsing with Built-in xml.etree.ElementTree

No extra library needed. RSS 2.0 structure:

```xml
<rss version="2.0">
  <channel>
    <item>
      <title>Headline</title>
      <description>Summary…</description>
      <pubDate>Wed, 01 Jan 2025 10:00:00 GMT</pubDate>
      <link>https://…</link>
    </item>
  </channel>
</rss>
```

```python
import xml.etree.ElementTree as ET
import urllib.request

req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=10) as r:
    root = ET.fromstring(r.read())

for item in root.find("channel").findall("item"):
    title   = item.find("title").text
    pubDate = item.find("pubDate").text
    link    = item.find("link").text
```

BBC News RSS: `https://feeds.bbci.co.uk/news/rss.xml`

---

## NewsAPI Setup

### Get a Free API Key
1. Register at https://newsapi.org/register
2. Verify email
3. Copy key from dashboard
4. Set environment variable:
   ```bash
   export NEWS_API_KEY="your_key_here"   # macOS/Linux
   set NEWS_API_KEY=your_key_here        # Windows CMD
   ```

Free tier limits: 100 requests/day, max 100 articles/request = 10,000 articles/day.

### Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/v2/top-headlines` | Today's front-page stories by country/category |
| `/v2/everything` | Historical keyword search across all sources |

### Top Headlines
```python
import requests, os

API_KEY = os.environ.get("NEWS_API_KEY")
resp = requests.get(
    "https://newsapi.org/v2/top-headlines",
    params={"country": "us", "pageSize": 20, "apiKey": API_KEY}
)
articles = resp.json()["articles"]
```

### Keyword Search
```python
resp = requests.get(
    "https://newsapi.org/v2/everything",
    params={"q": "technology", "pageSize": 100, "sortBy": "publishedAt", "apiKey": API_KEY}
)
```

### Response Structure
```json
{
  "status": "ok",
  "totalResults": 3842,
  "articles": [
    {
      "source": { "id": "bbc-news", "name": "BBC News" },
      "author": "Name",
      "title": "Headline",
      "description": "Short summary",
      "url": "https://…",
      "publishedAt": "2024-01-15T10:30:00Z",
      "content": "First 200 chars…"
    }
  ]
}
```

---

## Combining Multiple News Sources

When merging sources with different schemas, define a **unified schema** upfront:

```python
# Every article from any source gets these exact fields
article = {
    "title":         str,
    "url":           str,
    "source":        str,   # "Hacker News" / "BBC News" / etc.
    "score_or_none": int | None,  # None when source doesn't provide scores
}
```

This lets you:
- `pd.read_csv()` and analyze all articles together
- Filter by source when needed
- Avoid `KeyError` crashes on missing fields

### Pattern for combining
```python
hn_stories   = scrape_hacker_news()   # returns list of dicts
bbc_articles = parse_bbc_rss()        # returns list of dicts
combined     = hn_stories + bbc_articles  # simple list concatenation
```

---

## Simple Keyword Analysis (no NLP library)

```python
from collections import Counter

STOPWORDS = {"the", "a", "an", "in", "of", "to", "for", "and", "is", ...}

all_words = []
for title in df["title"].dropna():
    words = [w.strip(".,!?") for w in title.lower().split()]
    all_words.extend(w for w in words if w not in STOPWORDS and len(w) > 3)

top_words = Counter(all_words).most_common(10)
```

`collections.Counter` is built-in and much faster than a manual loop for word counting.

---

## Lesson Files

| File | Topic |
|------|-------|
| `01_scrape_hn.py` | HTML scraping — Hacker News front page with scores |
| `02_scrape_rss.py` | RSS parsing — BBC News with built-in xml library |
| `03_newsapi_intro.py` | NewsAPI setup, endpoint, response structure |
| `04_newsapi_analysis.py` | Fetch → CSV → pandas → source/date/keyword analysis |
| `05_mini_project.py` | Combine HN + BBC → unified CSV + summary stats |
