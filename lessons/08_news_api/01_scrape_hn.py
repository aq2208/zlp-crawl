"""
Lesson 08-01: Scraping Hacker News Front Page
==============================================
Hacker News (news.ycombinator.com) is a tech-focused link aggregator.
It does NOT have an official RSS feed with scores, so HTML scraping is the
only way to get ranking data (points + comment count).

HTML structure (important — this is what we parse):
  <tr class="athing" id="STORY_ID">
    <td class="title">
      <span class="titleline">
        <a href="URL">TITLE</a>
      </span>
    </td>
  </tr>
  <tr>  ← immediately NEXT row after athing
    <td class="subtext">
      <span class="score">NNN points</span>
      <a href="item?id=...">NNN comments</a>
    </td>
  </tr>

WHY scrape HN instead of using an API?
- HN does have an official Firebase API, but it requires fetching each story
  individually (one request per story = 30+ requests for the front page).
- Scraping the HTML front page gets all 30 stories in ONE request.
- Great example of when scraping beats an API for bulk collection.
"""

import requests
from bs4 import BeautifulSoup
import csv
import os

# ── 1. Fetch the page ──────────────────────────────────────────────────────────
URL = "https://news.ycombinator.com/"
headers = {
    # Some sites block requests without a User-Agent.
    # HN is fine without one, but it's good practice to identify your crawler.
    "User-Agent": "Mozilla/5.0 (educational crawler)"
}

print("Fetching Hacker News front page...")
response = requests.get(URL, headers=headers, timeout=10)
response.raise_for_status()  # raise an error if the request failed

soup = BeautifulSoup(response.text, "html.parser")

# ── 2. Parse stories ───────────────────────────────────────────────────────────
# Every story row has class="athing". We find them all at once.
story_rows = soup.find_all("tr", class_="athing")

stories = []

for row in story_rows:
    rank_td = row.find("span", class_="rank")
    rank = rank_td.text.strip(".") if rank_td else ""

    titleline = row.find("span", class_="titleline")
    if not titleline:
        continue
    link_tag = titleline.find("a")
    title = link_tag.text.strip() if link_tag else "No title"
    url = link_tag["href"] if link_tag else ""

    # Score and comment count live in the NEXT sibling <tr> (the "subtext" row).
    # next_sibling gives us the whitespace text node, so we use find_next_sibling.
    subtext_row = row.find_next_sibling("tr")
    score_span = subtext_row.find("span", class_="score") if subtext_row else None
    score_text = score_span.text if score_span else "0 points"
    # "123 points" → 123
    score = int(score_text.split()[0]) if score_text[0].isdigit() else 0

    # Comment count: the last <a> in subtext whose href starts with "item?"
    comment_count = 0
    if subtext_row:
        for a_tag in subtext_row.find_all("a"):
            href = a_tag.get("href", "")
            if href.startswith("item?"):
                text = a_tag.text.strip()
                if "comment" in text:
                    comment_count = int(text.split()[0]) if text[0].isdigit() else 0

    stories.append({
        "rank": rank,
        "title": title,
        "url": url,
        "score": score,
        "comments": comment_count,
    })

# ── 3. Print top 10 as a table ─────────────────────────────────────────────────
print(f"\nTop 10 Hacker News Stories")
print("-" * 80)
print(f"{'Rank':<5} {'Score':<7} {'Comments':<10} Title")
print("-" * 80)
for s in stories[:10]:
    # Truncate long titles so the table fits the terminal
    short_title = s["title"][:55] + "…" if len(s["title"]) > 55 else s["title"]
    print(f"{s['rank']:<5} {s['score']:<7} {s['comments']:<10} {short_title}")

print(f"\nTotal stories scraped: {len(stories)}")

# ── 4. Save to CSV ─────────────────────────────────────────────────────────────
os.makedirs("reports", exist_ok=True)
OUTPUT_FILE = "reports/hn_stories.csv"

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["rank", "title", "url", "score", "comments"])
    writer.writeheader()
    writer.writerows(stories)

print(f"\nSaved {len(stories)} stories to {OUTPUT_FILE}")
