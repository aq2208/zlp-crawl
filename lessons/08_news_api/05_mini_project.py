"""
Lesson 08-05: Mini Project — Combining Multiple News Sources
=============================================================
GOAL: Aggregate news from two completely different collection methods
      into ONE unified dataset, then analyze it together.

Sources:
  1. Hacker News front page  (HTML scraping  → has scores/engagement data)
  2. BBC News RSS feed        (XML parsing    → has structured metadata, no scores)

WHY COMBINE SOURCES?
  Different sources cover different topics and audiences.
  By merging them you can:
    - Compare what "tech people" (HN) discuss vs mainstream news (BBC)
    - See if a story appears on both → indicates broad significance
    - Build a richer dataset for trend analysis

Unified schema (every article gets these fields regardless of source):
  title         : headline text
  url           : full link to the article
  source        : "Hacker News" or "BBC News"
  score_or_none : integer score (HN only), or None for BBC
"""

import requests
import urllib.request
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup
import csv
import os

# ─────────────────────────────────────────────────────────────────────────────
# SOURCE 1: Hacker News (HTML scraping)
# ─────────────────────────────────────────────────────────────────────────────

def scrape_hacker_news():
    """Scrape the HN front page and return a list of story dicts."""
    print("Scraping Hacker News front page...")
    headers = {"User-Agent": "Mozilla/5.0 (educational crawler)"}
    resp = requests.get("https://news.ycombinator.com/", headers=headers, timeout=10)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    stories = []
    for row in soup.find_all("tr", class_="athing"):
        titleline = row.find("span", class_="titleline")
        if not titleline:
            continue
        link_tag = titleline.find("a")
        if not link_tag:
            continue

        title = link_tag.text.strip()
        url = link_tag["href"]

        # Score is in the next sibling row
        subtext_row = row.find_next_sibling("tr")
        score_span = subtext_row.find("span", class_="score") if subtext_row else None
        score_text = score_span.text if score_span else "0 points"
        score = int(score_text.split()[0]) if score_text and score_text[0].isdigit() else 0

        stories.append({
            "title":         title,
            "url":           url,
            "source":        "Hacker News",
            "score_or_none": score,
        })

    print(f"  → Got {len(stories)} stories from Hacker News")
    return stories


# ─────────────────────────────────────────────────────────────────────────────
# SOURCE 2: BBC News RSS (XML parsing)
# ─────────────────────────────────────────────────────────────────────────────

def parse_bbc_rss():
    """Parse BBC News RSS feed and return a list of article dicts."""
    print("Fetching BBC News RSS feed...")
    rss_url = "https://feeds.bbci.co.uk/news/rss.xml"
    req = urllib.request.Request(rss_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as response:
        raw_xml = response.read()

    root = ET.fromstring(raw_xml)
    channel = root.find("channel")
    items = channel.findall("item")

    articles = []
    for item in items:
        title_el = item.find("title")
        link_el  = item.find("link")
        title = title_el.text.strip() if title_el is not None and title_el.text else "No title"
        link  = link_el.text.strip()  if link_el  is not None and link_el.text  else ""

        articles.append({
            "title":         title,
            "url":           link,
            "source":        "BBC News",
            "score_or_none": None,  # RSS doesn't carry engagement metrics
        })

    print(f"  → Got {len(articles)} articles from BBC News")
    return articles


# ─────────────────────────────────────────────────────────────────────────────
# MAIN: combine, save, summarize
# ─────────────────────────────────────────────────────────────────────────────

hn_stories  = scrape_hacker_news()
bbc_articles = parse_bbc_rss()

# Merge into one list — Python list concatenation keeps the order
combined = hn_stories + bbc_articles
print(f"\nCombined total: {len(combined)} articles")

# ── Save to CSV ────────────────────────────────────────────────────────────────
os.makedirs("reports", exist_ok=True)
OUTPUT_FILE = "reports/news_combined.csv"

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["title", "url", "source", "score_or_none"])
    writer.writeheader()
    writer.writerows(combined)

print(f"Saved to {OUTPUT_FILE}")

# ── Summary ────────────────────────────────────────────────────────────────────
print("\n── Summary ───────────────────────────────────────────────────────────")
print(f"Total articles : {len(combined)}")

# Count by source
source_counts = {}
for art in combined:
    src = art["source"]
    source_counts[src] = source_counts.get(src, 0) + 1

print("Articles by source:")
for src, count in source_counts.items():
    print(f"  {src:<20} : {count}")

# Top 5 HN stories by score (BBC has no score, so we skip None values)
hn_with_scores = [a for a in combined if a["score_or_none"] is not None]
hn_with_scores.sort(key=lambda x: x["score_or_none"], reverse=True)

print("\nTop 5 Hacker News stories by score:")
for i, story in enumerate(hn_with_scores[:5], start=1):
    short = story["title"][:60] + "…" if len(story["title"]) > 60 else story["title"]
    print(f"  {i}. [{story['score_or_none']:>4} pts]  {short}")

print(f"\nData saved to: {OUTPUT_FILE}")
print("Open it in Excel or load with pandas for further analysis!")
