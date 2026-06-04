# Lesson 06-01: Matplotlib Basics
# Learn how to create and save charts from scraped data using matplotlib.
# WHY matplotlib: it's the most widely used Python charting library; outputs
# are static PNG files that can be embedded in reports or emails.

import matplotlib.pyplot as plt
import pandas as pd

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

# ── data ─────────────────────────────────────────────────────────────────────
books = get_books()
df = pd.DataFrame(books)  # DataFrame gives us .sort_values(), .head(), etc.
print(f"Loaded {len(df)} books")

# ── Chart 1: Top 10 books by price (horizontal bar chart) ────────────────────
# WHY horizontal bars: long book titles fit on the y-axis without rotating.
top10 = df.sort_values("price", ascending=False).head(10)

plt.figure(figsize=(10, 6))          # figsize=(width_inches, height_inches)
plt.barh(
    top10["title"],                  # y-axis labels
    top10["price"],                  # bar lengths (x values)
    color="steelblue",
)
plt.xlabel("Price (£)")
plt.ylabel("Book Title")
plt.title("Top 10 Books by Price")
plt.tight_layout()                   # prevents labels from being cut off

plt.savefig("reports/chart_prices.png", dpi=150)
plt.close()                          # close figure to free memory; never use plt.show() in scripts
print("Saved reports/chart_prices.png")

# ── Chart 2: Rating histogram (bar chart showing count per rating 1–5) ───────
# WHY hist for ratings: shows the distribution — are most books rated 1 or 5?
plt.figure(figsize=(7, 5))
plt.hist(
    df["rating"],
    bins=[0.5, 1.5, 2.5, 3.5, 4.5, 5.5],  # center each bar on 1,2,3,4,5
    color="coral",
    edgecolor="white",
    rwidth=0.8,
)
plt.xlabel("Rating (1–5)")
plt.ylabel("Number of Books")
plt.title("Distribution of Book Ratings")
plt.xticks([1, 2, 3, 4, 5])
plt.tight_layout()

plt.savefig("reports/chart_ratings.png", dpi=150)
plt.close()
print("Saved reports/chart_ratings.png")
