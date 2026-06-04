# Lesson 07-01: Generating a Markdown Report Programmatically
# Learn how to build a structured text report by constructing a string in
# Python and writing it to a .md file.
#
# WHY markdown: it's plain text (version-control friendly), renders nicely on
# GitHub / Obsidian, and can be converted to PDF/HTML with pandoc.

import pandas as pd
from datetime import datetime

# ── helpers ──────────────────────────────────────────────────────────────────
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def get_books():
    import requests
    from bs4 import BeautifulSoup
    r = requests.get("http://books.toscrape.com/")
    r.encoding = "utf-8"
    soup = BeautifulSoup(r.text, "html.parser")
    books = []
    for b in soup.find_all("article", class_="product_pod"):
        books.append({
            "title": b.h3.a["title"],
            "price": float(b.find("p", class_="price_color").text.replace("£", "").strip()),
            "rating": RATING_MAP.get(b.find("p", class_="star-rating")["class"][1], 0),
        })
    return books

# ── data & stats ─────────────────────────────────────────────────────────────
df = pd.DataFrame(get_books())

count        = len(df)
avg_price    = df["price"].mean()
cheapest     = df.loc[df["price"].idxmin()]
most_exp     = df.loc[df["price"].idxmax()]
avg_rating   = df["rating"].mean()

top5_price   = df.nlargest(5, "price")[["title", "price", "rating"]]
top5_rating  = df.nlargest(5, "rating")[["title", "price", "rating"]]

# ── Build markdown string ─────────────────────────────────────────────────────
# We construct the report section by section using an f-string.
# Triple-quote f-strings preserve newlines, making the structure easy to read.

lines = []

lines.append("# Books Analysis Report")
lines.append(f"\n_Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n")

# ── Summary section ───────────────────────────────────────────────────────────
lines.append("## Summary\n")
# Markdown table: header row, alignment row, then data rows
lines.append("| Metric | Value |")
lines.append("|--------|-------|")
lines.append(f"| Total books scraped | {count} |")
lines.append(f"| Average price | £{avg_price:.2f} |")
lines.append(f"| Cheapest book | {cheapest['title']} (£{cheapest['price']:.2f}) |")
lines.append(f"| Most expensive book | {most_exp['title']} (£{most_exp['price']:.2f}) |")
lines.append(f"| Average rating | {avg_rating:.2f} / 5 |")

# ── Top 5 Most Expensive ──────────────────────────────────────────────────────
lines.append("\n## Top 5 Most Expensive Books\n")
lines.append("| # | Title | Price (£) | Rating |")
lines.append("|---|-------|-----------|--------|")
for rank, (_, row) in enumerate(top5_price.iterrows(), start=1):
    lines.append(f"| {rank} | {row['title']} | £{row['price']:.2f} | {'★' * int(row['rating'])} |")

# ── Top 5 Highest Rated ───────────────────────────────────────────────────────
lines.append("\n## Top 5 Highest Rated Books\n")
lines.append("| # | Title | Price (£) | Rating |")
lines.append("|---|-------|-----------|--------|")
for rank, (_, row) in enumerate(top5_rating.iterrows(), start=1):
    lines.append(f"| {rank} | {row['title']} | £{row['price']:.2f} | {'★' * int(row['rating'])} |")

report_md = "\n".join(lines) + "\n"

# ── Write to file ─────────────────────────────────────────────────────────────
output_path = "reports/books_report.md"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(report_md)

print(f"Saved {output_path}  ({len(report_md):,} chars)")
print("\nFirst 30 lines preview:")
print("\n".join(report_md.splitlines()[:30]))
