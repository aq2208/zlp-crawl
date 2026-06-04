"""
Lesson 08-02: Parsing RSS Feeds with xml.etree.ElementTree
===========================================================
WHAT IS RSS?
RSS (Really Simple Syndication) is a structured XML format that news sites
publish voluntarily so that readers, apps, and bots can consume their content
without scraping HTML.

WHY RSS BEATS HTML SCRAPING for news:
  ✓ Stable format — the XML structure changes far less often than website HTML
  ✓ Official — the site WANTS you to use it; no risk of getting blocked
  ✓ No JavaScript rendering needed — pure text response
  ✓ Built-in metadata: pubDate, description, categories
  ✗ Limited data — only what the site decides to include (no view counts, etc.)

WHEN TO USE WHAT:
  - RSS  → when the site publishes one (most major news outlets do)
  - HTML scrape → when you need data RSS doesn't provide (scores, comments, layout)
  - API  → when you need search, filtering, or high volume (next lessons)

We use Python's BUILT-IN xml.etree.ElementTree — no pip install required.
"""

import urllib.request
import xml.etree.ElementTree as ET

# ── 1. Fetch the RSS feed ──────────────────────────────────────────────────────
RSS_URL = "https://feeds.bbci.co.uk/news/rss.xml"

print(f"Fetching BBC News RSS feed from:\n  {RSS_URL}\n")

# urllib.request is built-in — no requests library needed for simple fetches.
# We add a User-Agent because BBC may reject the default Python UA.
req = urllib.request.Request(RSS_URL, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=10) as response:
    raw_xml = response.read()

# ── 2. Parse the XML ───────────────────────────────────────────────────────────
# An RSS 2.0 feed looks like this:
#
#   <rss version="2.0">
#     <channel>
#       <title>BBC News</title>
#       <item>
#         <title>Article headline</title>
#         <description>Short summary…</description>
#         <pubDate>Wed, 01 Jan 2025 10:00:00 GMT</pubDate>
#         <link>https://www.bbc.com/news/…</link>
#       </item>
#       <item>…</item>
#     </channel>
#   </rss>
#
# ET.fromstring() parses the raw bytes into a tree we can navigate.
root = ET.fromstring(raw_xml)

# The channel element holds all <item> children.
# BBC uses an XML namespace on some tags, but title/description/link/pubDate
# are in the default namespace so we can find them directly.
channel = root.find("channel")
items = channel.findall("item")

# ── 3. Extract fields from each <item> ────────────────────────────────────────
def get_text(element, tag, default="N/A"):
    """Helper: safely get text from a child tag, return default if missing."""
    child = element.find(tag)
    return child.text.strip() if child is not None and child.text else default

articles = []
for item in items:
    articles.append({
        "title":       get_text(item, "title"),
        "description": get_text(item, "description"),
        "pubDate":     get_text(item, "pubDate"),
        "link":        get_text(item, "link"),
    })

# ── 4. Print first 5 articles ─────────────────────────────────────────────────
print(f"Found {len(articles)} articles in the feed.\n")
print("── First 5 Articles ──────────────────────────────────────────────────")
for i, art in enumerate(articles[:5], start=1):
    print(f"\n[{i}] {art['title']}")
    print(f"    Date   : {art['pubDate']}")
    print(f"    URL    : {art['link']}")
    # Keep description short for readability
    desc = art["description"]
    if len(desc) > 120:
        desc = desc[:120] + "…"
    print(f"    Summary: {desc}")

print("\nDone. RSS parsing requires zero extra libraries — just built-in Python!")
