# Lesson 06-03: Interactive Charts with Plotly Express
# Learn how to create interactive, browser-based charts and save them as
# self-contained HTML files.
# WHY plotly: the charts are interactive (hover tooltips, zoom, pan).
# Sharing one HTML file is far easier than hosting a live web server.

import plotly.express as px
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
df = pd.DataFrame(get_books())

# ── Chart 1: Price distribution histogram ────────────────────────────────────
# px.histogram groups continuous values into bins automatically
fig_price = px.histogram(
    df,
    x="price",
    nbins=8,                        # number of bins
    title="Price Distribution of Books",
    labels={"price": "Price (£)", "count": "Number of Books"},
    color_discrete_sequence=["steelblue"],
)
fig_price.update_layout(bargap=0.1) # small gap between bars for readability

# write_html saves a standalone .html file with all JS/CSS bundled inside.
# WHY not fig.show(): show() opens a browser window which blocks script execution.
fig_price.write_html("reports/chart_price_interactive.html")
print("Saved reports/chart_price_interactive.html")

# ── Chart 2: Rating counts bar chart ─────────────────────────────────────────
# We need to count occurrences of each rating first, then plot the counts.
rating_counts = (
    df["rating"]
    .value_counts()
    .sort_index()
    .reset_index()
)
rating_counts.columns = ["rating", "count"]
rating_counts["rating"] = rating_counts["rating"].astype(str)  # treat as category

fig_rating = px.bar(
    rating_counts,
    x="rating",
    y="count",
    title="Number of Books per Rating",
    labels={"rating": "Rating (stars)", "count": "Number of Books"},
    color_discrete_sequence=["coral"],
)

fig_rating.write_html("reports/chart_rating_interactive.html")
print("Saved reports/chart_rating_interactive.html")

print("\nOpen the HTML files in any browser to explore the interactive charts.")
