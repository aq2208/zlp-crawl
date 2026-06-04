# Lesson 07-03: HTML Report with Jinja2 + Embedded Charts
# Combine everything: scrape data, compute stats, generate matplotlib charts
# as base64 strings, then render a polished HTML report via a Jinja2 template.
#
# PATTERN used throughout professional data pipelines:
#   data  →  charts (BytesIO → base64)  →  Jinja2 template  →  HTML file

import io
import base64
from datetime import datetime

import matplotlib.pyplot as plt
import pandas as pd
from jinja2 import Template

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

def fig_to_base64(fig) -> str:
    """Render a matplotlib figure to a base64 PNG string (no disk file)."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")

# ── data & stats ─────────────────────────────────────────────────────────────
df = pd.DataFrame(get_books())

stats = {
    "count":      len(df),
    "avg_price":  round(df["price"].mean(), 2),
    "min_price":  round(df["price"].min(), 2),
    "max_price":  round(df["price"].max(), 2),
    "avg_rating": round(df["rating"].mean(), 2),
}

# ── Chart A: price histogram ──────────────────────────────────────────────────
fig_a, ax_a = plt.subplots(figsize=(7, 4))
ax_a.hist(df["price"], bins=8, color="#4A90D9", edgecolor="white")
ax_a.set_xlabel("Price (£)")
ax_a.set_ylabel("Books")
ax_a.set_title("Price Distribution")
plt.tight_layout()
chart_price_b64 = fig_to_base64(fig_a)
plt.close(fig_a)

# ── Chart B: rating bar chart ─────────────────────────────────────────────────
fig_b, ax_b = plt.subplots(figsize=(6, 4))
rc = df["rating"].value_counts().sort_index()
ax_b.bar(rc.index, rc.values, color="#E07B54", edgecolor="white", width=0.6)
ax_b.set_xlabel("Stars")
ax_b.set_ylabel("Books")
ax_b.set_title("Rating Distribution")
ax_b.set_xticks([1, 2, 3, 4, 5])
plt.tight_layout()
chart_rating_b64 = fig_to_base64(fig_b)
plt.close(fig_b)

# ── Jinja2 HTML template ──────────────────────────────────────────────────────
# The template is a plain string — no file required.
# CSS is inline so the HTML is fully self-contained.

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>{{ title }}</title>
  <style>
    /* Reset & base */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      background: #f4f6f9;
      color: #333;
    }

    /* Dark header */
    header {
      background: #2c3e50;
      color: #fff;
      padding: 28px 40px;
    }
    header h1 { font-size: 1.8rem; }
    header p  { margin-top: 6px; opacity: 0.7; font-size: 0.9rem; }

    /* Content wrapper */
    main { max-width: 960px; margin: 32px auto; padding: 0 20px; }

    h2 { font-size: 1.3rem; color: #2c3e50; margin: 32px 0 12px; border-left: 4px solid #4A90D9; padding-left: 10px; }

    /* Stats cards */
    .cards { display: flex; gap: 16px; flex-wrap: wrap; margin-bottom: 24px; }
    .card {
      flex: 1 1 140px;
      background: #fff;
      border-radius: 8px;
      padding: 18px 20px;
      box-shadow: 0 1px 4px rgba(0,0,0,.1);
      text-align: center;
    }
    .card .value { font-size: 1.8rem; font-weight: 700; color: #4A90D9; }
    .card .label { font-size: 0.8rem; color: #888; margin-top: 4px; }

    /* Charts row */
    .charts { display: flex; gap: 20px; flex-wrap: wrap; margin-bottom: 32px; }
    .charts img { flex: 1 1 300px; max-width: 100%; border-radius: 8px; box-shadow: 0 1px 4px rgba(0,0,0,.1); }

    /* Table */
    table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,.1); }
    th { background: #2c3e50; color: #fff; padding: 10px 14px; text-align: left; font-size: 0.85rem; }
    td { padding: 9px 14px; font-size: 0.85rem; border-bottom: 1px solid #eee; }
    /* Alternating row colours */
    tr:nth-child(even) td { background: #f8f9fb; }
    tr:hover td           { background: #eef3fc; }
  </style>
</head>
<body>

<header>
  <h1>{{ title }}</h1>
  <p>Generated: {{ generated_at }}</p>
</header>

<main>

  <h2>Summary Statistics</h2>
  <div class="cards">
    <div class="card"><div class="value">{{ stats.count }}</div><div class="label">Books scraped</div></div>
    <div class="card"><div class="value">£{{ stats.avg_price }}</div><div class="label">Average price</div></div>
    <div class="card"><div class="value">£{{ stats.min_price }}</div><div class="label">Cheapest</div></div>
    <div class="card"><div class="value">£{{ stats.max_price }}</div><div class="label">Most expensive</div></div>
    <div class="card"><div class="value">{{ stats.avg_rating }}</div><div class="label">Avg rating / 5</div></div>
  </div>

  <h2>Charts</h2>
  <div class="charts">
    <img src="data:image/png;base64,{{ chart_price }}" alt="Price distribution">
    <img src="data:image/png;base64,{{ chart_rating }}" alt="Rating distribution">
  </div>

  <h2>All Books</h2>
  <table>
    <thead>
      <tr><th>#</th><th>Title</th><th>Price (£)</th><th>Rating</th></tr>
    </thead>
    <tbody>
    {% for book in books %}
      <tr>
        <td>{{ loop.index }}</td>
        <td>{{ book.title }}</td>
        <td>£{{ "%.2f"|format(book.price) }}</td>
        <td>{{ "★" * book.rating }}</td>
      </tr>
    {% endfor %}
    </tbody>
  </table>

</main>
</body>
</html>"""

# ── Render & write ─────────────────────────────────────────────────────────────
html = Template(TEMPLATE).render(
    title="Books Toscrape — Analysis Report",
    generated_at=datetime.now().strftime("%Y-%m-%d %H:%M"),
    stats=stats,
    chart_price=chart_price_b64,
    chart_rating=chart_rating_b64,
    books=df.to_dict("records"),
)

output_path = "reports/books_report.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Saved {output_path}  ({len(html):,} bytes)")
