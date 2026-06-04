# Phase 4, Script 3: robots.txt
#
# WHAT IS robots.txt?
# -------------------
# robots.txt is a plain text file that website owners put at the ROOT of
# their site (always at /robots.txt). It tells crawlers (bots, spiders)
# which pages they're ALLOWED or NOT ALLOWED to crawl.
#
# Example robots.txt content:
#   User-agent: *          ← applies to ALL bots
#   Disallow: /admin/      ← don't crawl /admin/
#   Allow: /public/        ← you CAN crawl /public/
#   Crawl-delay: 2         ← wait 2 seconds between requests
#
# WHY RESPECT robots.txt?
# -----------------------
# 1. Legal/ethical: scraping pages marked Disallow can violate Terms of Service.
# 2. Practical: many sites actively block scrapers that ignore it.
# 3. Professional: respecting robots.txt is standard engineering practice.
#
# ALWAYS check robots.txt before building a large-scale crawler.
# The Python library "robotparser" (built into Python!) can parse it for you.

import requests

# --- Check books.toscrape.com ---
ROBOTS_URL = "http://books.toscrape.com/robots.txt"

print(f"Fetching: {ROBOTS_URL}\n")
print("=" * 50)

response = requests.get(ROBOTS_URL)
response.encoding = "utf-8"
print(f"HTTP status: {response.status_code}")

# --- Interpret the result ---
print("\nWhat this means:")
if response.status_code == 200:
    print(response.text)
    if "Disallow: /" in response.text and "Allow: /" not in response.text:
        print("  WARNING: All crawling is disallowed. Do not scrape this site.")
    elif "Disallow:" not in response.text or response.text.strip() == "":
        print("  All crawling is ALLOWED (no Disallow rules found).")
    else:
        print("  Partial restrictions — read the rules above carefully.")
elif response.status_code == 404:
    # books.toscrape.com returns 404 — it has no robots.txt.
    # A missing robots.txt means no explicit restrictions are stated,
    # but you should still crawl responsibly (use delays, check Terms of Service).
    print("  robots.txt not found (404). No explicit rules stated.")
    print("  This does NOT mean 'anything goes' — check the site's Terms of Service.")
    print("  books.toscrape.com is a practice/demo site built to be scraped safely.")
else:
    print(f"  Unexpected status {response.status_code}. Investigate before crawling.")

print("=" * 50)

# --- Show what a real robots.txt looks like (using a well-known site) ---
# Wikipedia has a very detailed robots.txt — a good learning example.
print("\n--- Real-world example: Wikipedia's robots.txt (first 40 lines) ---\n")
wiki_response = requests.get(
    "https://en.wikipedia.org/robots.txt",
    headers={"User-Agent": "Mozilla/5.0 (educational crawler)"},
)
wiki_response.encoding = "utf-8"
lines = wiki_response.text.splitlines()[:40]
print("\n".join(lines))
print("... (truncated — the full file is very long)\n")

print("=" * 50)
print("\nKEY TAKEAWAYS:")
print("  1. Always fetch /robots.txt before writing a production crawler.")
print("  2. A 404 means no rules, not free reign — still be polite.")
print("  3. Look for 'Crawl-delay' — some sites request longer pauses.")
print("  4. Python has urllib.robotparser.RobotFileParser to automate rule-checking.")
