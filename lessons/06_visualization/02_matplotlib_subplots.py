# Lesson 06-02: Matplotlib Subplots
# Learn how to place multiple charts side-by-side in one figure.
# WHY subplots: a single figure file with multiple panels is easier to share
# than several separate files, and the reader can compare panels at a glance.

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
df = pd.DataFrame(get_books())

# ── Create a 1×2 subplot layout ──────────────────────────────────────────────
# plt.subplots(rows, cols) returns:
#   fig  — the overall canvas object  (used for saving / sizing)
#   axes — array of Axes objects, one per subplot
fig, axes = plt.subplots(1, 2, figsize=(12, 5))
# axes[0] = left panel, axes[1] = right panel

# ── Left panel: price histogram ───────────────────────────────────────────────
# axes[i].method() is the same API as plt.method() but scoped to that panel
axes[0].hist(df["price"], bins=8, color="steelblue", edgecolor="white")
axes[0].set_xlabel("Price (£)")
axes[0].set_ylabel("Number of Books")
axes[0].set_title("Price Distribution")

# ── Right panel: rating bar chart (count per star 1–5) ───────────────────────
rating_counts = df["rating"].value_counts().sort_index()  # Series: {1: n, 2: n, ...}
axes[1].bar(
    rating_counts.index,    # x positions: 1, 2, 3, 4, 5
    rating_counts.values,   # bar heights: counts
    color="coral",
    edgecolor="white",
    width=0.6,
)
axes[1].set_xlabel("Rating (stars)")
axes[1].set_ylabel("Number of Books")
axes[1].set_title("Rating Distribution")
axes[1].set_xticks([1, 2, 3, 4, 5])

# ── Finalize & save ───────────────────────────────────────────────────────────
fig.suptitle("Books Data Overview", fontsize=14, fontweight="bold")
plt.tight_layout()  # adjusts spacing so panels don't overlap

plt.savefig("reports/chart_combined.png", dpi=150)
plt.close()         # free memory; avoid plt.show() in automated scripts
print("Saved reports/chart_combined.png")
