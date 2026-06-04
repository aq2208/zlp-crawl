# Lesson 06-05: Mini Project — Three Charts + File Report
# Consolidate everything from this phase:
#   1. Price distribution histogram
#   2. Rating bar chart
#   3. Scatter plot of price vs rating WITH a trend line (numpy.polyfit)
# All charts are saved to reports/ and the file paths are printed.

import matplotlib.pyplot as plt
import numpy as np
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
created_files = []

# ── Chart 1: Price distribution histogram ────────────────────────────────────
fig1, ax1 = plt.subplots(figsize=(8, 5))
ax1.hist(df["price"], bins=8, color="#4A90D9", edgecolor="white")
ax1.set_xlabel("Price (£)", fontsize=12)
ax1.set_ylabel("Number of Books", fontsize=12)
ax1.set_title("Price Distribution", fontsize=14, fontweight="bold")
plt.tight_layout()
path1 = "reports/mini_price_hist.png"
fig1.savefig(path1, dpi=150)
plt.close(fig1)
created_files.append(path1)

# ── Chart 2: Rating bar chart ─────────────────────────────────────────────────
rating_counts = df["rating"].value_counts().sort_index()

fig2, ax2 = plt.subplots(figsize=(7, 5))
bars = ax2.bar(
    rating_counts.index,
    rating_counts.values,
    color="#E07B54",
    edgecolor="white",
    width=0.6,
)
# Annotate each bar with its count
for bar in bars:
    ax2.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.1,
        str(int(bar.get_height())),
        ha="center",
        va="bottom",
        fontsize=11,
    )
ax2.set_xlabel("Rating (stars)", fontsize=12)
ax2.set_ylabel("Number of Books", fontsize=12)
ax2.set_title("Rating Distribution", fontsize=14, fontweight="bold")
ax2.set_xticks([1, 2, 3, 4, 5])
ax2.set_ylim(0, rating_counts.max() + 2)
plt.tight_layout()
path2 = "reports/mini_rating_bar.png"
fig2.savefig(path2, dpi=150)
plt.close(fig2)
created_files.append(path2)

# ── Chart 3: Scatter — price vs rating + trend line ─────────────────────────
# numpy.polyfit(x, y, deg=1) fits a straight line:
#   coefficients = [slope, intercept]  for  y = slope*x + intercept
# numpy.poly1d(coefficients) builds a callable f(x) from those coefficients.
# WHY trend line: it shows whether higher-rated books tend to cost more/less.
x = df["rating"].values
y = df["price"].values

coeffs = np.polyfit(x, y, deg=1)      # least-squares linear fit
trend_fn = np.poly1d(coeffs)          # f(x) = slope*x + intercept
x_line = np.linspace(x.min(), x.max(), 100)

fig3, ax3 = plt.subplots(figsize=(7, 5))
ax3.scatter(x, y, color="#4A90D9", alpha=0.7, s=60, label="Books")
ax3.plot(
    x_line,
    trend_fn(x_line),
    color="#E07B54",
    linewidth=2,
    label=f"Trend  (slope={coeffs[0]:+.2f})",
)
ax3.set_xlabel("Rating (stars)", fontsize=12)
ax3.set_ylabel("Price (£)", fontsize=12)
ax3.set_title("Price vs Rating", fontsize=14, fontweight="bold")
ax3.set_xticks([1, 2, 3, 4, 5])
ax3.legend()
plt.tight_layout()
path3 = "reports/mini_scatter.png"
fig3.savefig(path3, dpi=150)
plt.close(fig3)
created_files.append(path3)

# ── Summary ───────────────────────────────────────────────────────────────────
print("Charts saved:")
for p in created_files:
    print(f"  {p}")

trend_direction = "higher-rated books cost MORE" if coeffs[0] > 0 else "higher-rated books cost LESS"
print(f"\nTrend line slope: {coeffs[0]:+.2f} — {trend_direction}")
