"""
Lesson 08-04: NewsAPI — Fetch, Save, and Analyze Articles
==========================================================
This script shows the full workflow for a news data pipeline:
  1. Fetch articles via NewsAPI (or use sample data if no key)
  2. Save to CSV
  3. Load with pandas
  4. Analyze: top sources, articles per day, top words in titles

ENDPOINT USED: /v2/everything (not /v2/top-headlines)
  - /top-headlines → today's front-page stories, filtered by country/category
  - /everything    → historical search across all sources by KEYWORD
                     much more powerful for trend analysis

API CALL:
  GET https://newsapi.org/v2/everything
    ?q=technology        ← keyword to search
    &pageSize=100        ← max articles per request (free tier cap)
    &sortBy=publishedAt  ← newest first
    &apiKey=YOUR_KEY
"""

import os
import csv
import requests
import pandas as pd
from collections import Counter
from datetime import datetime

# ── 1. Configuration ───────────────────────────────────────────────────────────
from config import NEWS_API_KEY as API_KEY
QUERY = "technology"
OUTPUT_FILE = "reports/newsapi_technology.csv"

# ── 2. Fallback sample data ────────────────────────────────────────────────────
# If no API key is available, we use this hardcoded data so the ANALYSIS section
# runs anyway and demonstrates the concept.
# In a real project you'd always use live data, but for learning the analysis
# patterns, fake data works just as well.
SAMPLE_ARTICLES = [
    {"title": "Apple unveils new AI features for iPhone", "source": "TechCrunch",
     "publishedAt": "2024-01-15", "description": "Apple announced..."},
    {"title": "Google launches Gemini Ultra AI model", "source": "The Verge",
     "publishedAt": "2024-01-15", "description": "Google's new model..."},
    {"title": "Microsoft acquires AI startup for $1B", "source": "Reuters",
     "publishedAt": "2024-01-16", "description": "Microsoft announced..."},
    {"title": "OpenAI releases GPT-5 developer preview", "source": "TechCrunch",
     "publishedAt": "2024-01-16", "description": "OpenAI's latest..."},
    {"title": "Meta AI assistant now available globally", "source": "BBC News",
     "publishedAt": "2024-01-17", "description": "Meta expanded..."},
    {"title": "Tesla AI chip outperforms Nvidia in benchmarks", "source": "Reuters",
     "publishedAt": "2024-01-17", "description": "Tesla's in-house chip..."},
    {"title": "Amazon AWS launches new AI developer tools", "source": "The Verge",
     "publishedAt": "2024-01-18", "description": "AWS announced..."},
    {"title": "AI regulation bill passes US Senate committee", "source": "Reuters",
     "publishedAt": "2024-01-18", "description": "A bipartisan bill..."},
    {"title": "Apple Vision Pro sales exceed expectations", "source": "BBC News",
     "publishedAt": "2024-01-19", "description": "Apple's mixed reality..."},
    {"title": "Google AI detects cancer earlier than doctors", "source": "TechCrunch",
     "publishedAt": "2024-01-19", "description": "A new study shows..."},
]

# ── 3. Fetch from NewsAPI (or fall back to sample data) ────────────────────────
os.makedirs("reports", exist_ok=True)

articles = []
using_sample = False

if API_KEY.startswith("YOUR_"):
    print("No API key found — using sample data to demonstrate analysis.")
    print("(Fill in NEWS_API_KEY in config.py and re-run to use live data)")
    print()
    articles = SAMPLE_ARTICLES
    using_sample = True
else:
    print(f"Fetching up to 100 articles about '{QUERY}' from NewsAPI...")
    try:
        response = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": QUERY,
                "pageSize": 100,
                "sortBy": "publishedAt",
                "apiKey": API_KEY,
            },
            timeout=10,
        )
        data = response.json()

        if data.get("status") != "ok":
            print(f"API error: {data.get('code')} — {data.get('message')}")
            print("Falling back to sample data.")
            articles = SAMPLE_ARTICLES
            using_sample = True
        else:
            raw = data["articles"]
            for art in raw:
                # Normalize the date: "2024-01-15T10:30:00Z" → "2024-01-15"
                published = art.get("publishedAt", "")[:10]
                articles.append({
                    "title":       art.get("title", ""),
                    "source":      art["source"]["name"],
                    "publishedAt": published,
                    "description": art.get("description", ""),
                })
            print(f"Fetched {len(articles)} articles.")

    except Exception as e:
        print(f"Request failed ({e}) — falling back to sample data.")
        articles = SAMPLE_ARTICLES
        using_sample = True

# ── 4. Save to CSV ─────────────────────────────────────────────────────────────
with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["title", "source", "publishedAt", "description"])
    writer.writeheader()
    writer.writerows(articles)
print(f"Saved {len(articles)} articles to {OUTPUT_FILE}")

# ── 5. Load with pandas ────────────────────────────────────────────────────────
df = pd.read_csv(OUTPUT_FILE)
print(f"\nDataFrame shape: {df.shape}  (rows × columns)")
print(df.head(3).to_string(index=False))

# ── 6. Analysis: most frequent sources ────────────────────────────────────────
print("\n── Top Sources ────────────────────────────────────────────────────────")
source_counts = df["source"].value_counts()
for source, count in source_counts.head(5).items():
    bar = "█" * count
    print(f"  {source:<30} {count:>3}  {bar}")

# ── 7. Analysis: articles per day ─────────────────────────────────────────────
print("\n── Articles Per Day ───────────────────────────────────────────────────")
daily = df["publishedAt"].value_counts().sort_index()
for date, count in daily.items():
    bar = "█" * count
    print(f"  {date}  {count:>3}  {bar}")

# ── 8. Analysis: top words in titles ──────────────────────────────────────────
# Technique: split each title into words, lowercase, remove short/common words,
# count with collections.Counter. This is a simple but effective way to find
# trending keywords without any NLP library.
STOPWORDS = {"the", "a", "an", "in", "of", "to", "for", "and", "is", "on",
             "at", "by", "as", "its", "with", "from", "that", "this", "are",
             "it", "new", "over", "up", "be", "has", "how", "no"}

all_words = []
for title in df["title"].dropna():
    words = title.lower().split()
    # Strip punctuation and filter stop words + short words
    cleaned = [w.strip(".,!?\"'()[]") for w in words]
    filtered = [w for w in cleaned if w not in STOPWORDS and len(w) > 3]
    all_words.extend(filtered)

word_counts = Counter(all_words)
print("\n── Top 10 Words in Titles ─────────────────────────────────────────────")
for word, count in word_counts.most_common(10):
    bar = "█" * count
    print(f"  {word:<20} {count:>3}  {bar}")

if using_sample:
    print("\nNote: results above are from sample data. Use a real API key for live insights.")
