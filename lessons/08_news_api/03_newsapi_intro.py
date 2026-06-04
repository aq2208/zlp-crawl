"""
Lesson 08-03: Introduction to NewsAPI
======================================
WHY USE AN API INSTEAD OF SCRAPING?

  HTML scraping  → fragile (breaks when the site redesigns), slow, may get blocked
  RSS feeds      → stable but limited (only what the publisher chose to include)
  NewsAPI        → structured JSON, search by keyword/country/language, 100+ sources

NewsAPI (newsapi.org) aggregates headlines from 80,000+ news sources.
Free tier: 100 requests/day, up to 100 articles per request = 10,000 articles/day.

──────────────────────────────────────────────────────────────────────────────
HOW TO GET A FREE API KEY:
  1. Go to https://newsapi.org/register
  2. Fill in name, email, password
  3. Verify your email
  4. Copy the API key from your dashboard
  5. Set it as an environment variable:
       export NEWS_API_KEY="your_key_here"   # macOS/Linux
       set NEWS_API_KEY=your_key_here        # Windows CMD

Then run this script: python3 03_newsapi_intro.py
──────────────────────────────────────────────────────────────────────────────

API ENDPOINT FORMAT:
  https://newsapi.org/v2/top-headlines?country=us&apiKey=YOUR_KEY

QUERY PARAMETERS:
  country   = us, gb, au, vn, ... (ISO 3166-1 alpha-2)
  category  = business, entertainment, health, science, sports, technology
  pageSize  = 1–100 (number of results; default 20)
  apiKey    = your key

RESPONSE STRUCTURE (JSON):
  {
    "status": "ok",
    "totalResults": 38,
    "articles": [
      {
        "source": { "id": "bbc-news", "name": "BBC News" },
        "author": "Author Name",
        "title": "Headline here",
        "description": "Short summary",
        "url": "https://...",
        "publishedAt": "2024-01-15T10:30:00Z",
        "content": "First 200 chars of article..."
      },
      ...
    ]
  }
"""

import requests
import json
from config import NEWS_API_KEY as API_KEY

# ── 1. Load the API key ────────────────────────────────────────────────────────
# Fill in NEWS_API_KEY in config.py (project root) to activate this script.

# ── 2. Build the request ───────────────────────────────────────────────────────
BASE_URL = "https://newsapi.org/v2/top-headlines"
params = {
    "country": "us",
    "pageSize": 5,      # just 5 for this intro demo
    "apiKey": API_KEY,
}

print("NewsAPI — Top US Headlines Demo")
print("=" * 50)
print(f"Endpoint : {BASE_URL}")
print(f"Params   : country=us, pageSize=5")
print(f"API key  : {'(set)' if not API_KEY.startswith('YOUR_') else '(placeholder — fill in config.py)'}")
print()

# ── 3. Make the request ────────────────────────────────────────────────────────
if API_KEY.startswith("YOUR_"):
    print("⚠  No API key found.")
    print()
    print("To use NewsAPI:")
    print("  1. Register at https://newsapi.org/register (free)")
    print("  2. Copy your API key from the dashboard")
    print("  3. Open config.py in the project root and paste your key into NEWS_API_KEY")
    print("  4. Re-run this script")
    print()
    print("Once set up, you'll see live headlines printed here.")
else:
    try:
        response = requests.get(BASE_URL, params=params, timeout=10)
        data = response.json()

        if data.get("status") != "ok":
            # NewsAPI returns status="error" with a message explaining the problem
            print(f"API error: {data.get('code')} — {data.get('message')}")
        else:
            articles = data["articles"]
            print(f"Total results available: {data['totalResults']}")
            print(f"Articles returned      : {len(articles)}")
            print()
            print("── Top 5 Headlines ───────────────────────────────────────────────")
            for i, art in enumerate(articles, start=1):
                source_name = art["source"]["name"]
                print(f"\n[{i}] {art['title']}")
                print(f"    Source   : {source_name}")
                print(f"    Published: {art['publishedAt']}")
                print(f"    URL      : {art['url']}")

            # Show raw JSON structure for the first article so learners
            # can see exactly what the API returns
            print("\n── Raw JSON (first article) ───────────────────────────────────────")
            print(json.dumps(articles[0], indent=2))

    except requests.exceptions.ConnectionError:
        print("Connection error — check your internet connection.")
    except requests.exceptions.Timeout:
        print("Request timed out — NewsAPI may be slow, try again.")
    except Exception as e:
        print(f"Unexpected error: {e}")
