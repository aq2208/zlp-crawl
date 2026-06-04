# Lesson 07-04: Mini Project — Full Polished HTML Report
# A production-quality self-contained HTML report:
#   - Proper HTML5 structure (<!DOCTYPE>, <head>, viewport meta, <title>)
#   - Sections: Executive Summary, Key Stats cards, Charts, Full Data Table
#   - 3 charts: price distribution, rating distribution, price vs rating scatter
#   - Footer with generation timestamp
#   - All CSS inline (no CDN, no external stylesheets)
#   - Single output file, completely portable

import io
import base64
from datetime import datetime

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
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
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")

# ── data ─────────────────────────────────────────────────────────────────────
df = pd.DataFrame(get_books())

stats = {
    "count":         len(df),
    "avg_price":     round(df["price"].mean(), 2),
    "median_price":  round(df["price"].median(), 2),
    "min_price":     round(df["price"].min(), 2),
    "max_price":     round(df["price"].max(), 2),
    "avg_rating":    round(df["rating"].mean(), 2),
    "pct_high":      round((df["rating"] >= 4).mean() * 100, 1),  # % rated 4–5
}

# ── Chart 1: Price distribution ───────────────────────────────────────────────
fig1, ax1 = plt.subplots(figsize=(7, 4))
n, bins, patches = ax1.hist(df["price"], bins=8, color="#4A90D9", edgecolor="white", linewidth=0.8)
ax1.axvline(stats["avg_price"], color="#E07B54", linewidth=2, linestyle="--", label=f"Mean £{stats['avg_price']}")
ax1.set_xlabel("Price (£)", fontsize=11)
ax1.set_ylabel("Books", fontsize=11)
ax1.set_title("Price Distribution", fontsize=13, fontweight="bold")
ax1.legend()
ax1.yaxis.set_major_locator(mticker.MaxNLocator(integer=True))
plt.tight_layout()
chart1_b64 = fig_to_base64(fig1)
plt.close(fig1)

# ── Chart 2: Rating distribution ─────────────────────────────────────────────
fig2, ax2 = plt.subplots(figsize=(6, 4))
rc = df["rating"].value_counts().sort_index()
colors = ["#d9534f" if v < 3 else "#5cb85c" if v >= 4 else "#f0ad4e" for v in rc.index]
bars = ax2.bar(rc.index, rc.values, color=colors, edgecolor="white", width=0.65)
for bar in bars:
    ax2.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1,
             str(int(bar.get_height())), ha="center", va="bottom", fontsize=11)
ax2.set_xlabel("Stars", fontsize=11)
ax2.set_ylabel("Books", fontsize=11)
ax2.set_title("Rating Distribution", fontsize=13, fontweight="bold")
ax2.set_xticks([1, 2, 3, 4, 5])
ax2.set_ylim(0, rc.max() + 2)
plt.tight_layout()
chart2_b64 = fig_to_base64(fig2)
plt.close(fig2)

# ── Chart 3: Price vs Rating scatter + trend line ─────────────────────────────
x = df["rating"].values
y = df["price"].values
coeffs    = np.polyfit(x, y, 1)
trend_fn  = np.poly1d(coeffs)
x_line    = np.linspace(x.min(), x.max(), 100)

fig3, ax3 = plt.subplots(figsize=(6, 4))
ax3.scatter(x, y, color="#4A90D9", alpha=0.75, s=70, zorder=3, label="Books")
ax3.plot(x_line, trend_fn(x_line), color="#E07B54", linewidth=2,
         label=f"Trend (slope {coeffs[0]:+.1f})")
ax3.set_xlabel("Rating (stars)", fontsize=11)
ax3.set_ylabel("Price (£)", fontsize=11)
ax3.set_title("Price vs Rating", fontsize=13, fontweight="bold")
ax3.set_xticks([1, 2, 3, 4, 5])
ax3.legend()
plt.tight_layout()
chart3_b64 = fig_to_base64(fig3)
plt.close(fig3)

# ── HTML template ─────────────────────────────────────────────────────────────
TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{ page_title }}</title>
  <style>
    /* ── Reset ── */
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    /* ── Tokens ── */
    :root {
      --blue:   #4A90D9;
      --orange: #E07B54;
      --dark:   #2c3e50;
      --bg:     #f0f3f8;
      --card:   #ffffff;
      --text:   #333;
      --muted:  #777;
      --border: #e2e8f0;
    }

    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
           background: var(--bg); color: var(--text); line-height: 1.55; }

    /* ── Header ── */
    header { background: var(--dark); color: #fff; padding: 36px 48px; }
    header h1 { font-size: 2rem; font-weight: 700; }
    header .sub { margin-top: 6px; color: rgba(255,255,255,.65); font-size: 0.95rem; }

    /* ── Layout ── */
    .container { max-width: 1020px; margin: 40px auto; padding: 0 24px; }
    section { margin-bottom: 48px; }

    h2 {
      font-size: 1.25rem; font-weight: 700; color: var(--dark);
      border-left: 5px solid var(--blue); padding-left: 12px; margin-bottom: 20px;
    }

    /* ── Executive summary ── */
    .summary-box {
      background: var(--card); border-radius: 10px; padding: 24px 28px;
      border-left: 6px solid var(--orange);
      box-shadow: 0 2px 8px rgba(0,0,0,.07);
      font-size: 0.95rem; line-height: 1.8;
    }

    /* ── Stat cards ── */
    .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 16px; }
    .card {
      background: var(--card); border-radius: 10px; padding: 20px 16px;
      box-shadow: 0 2px 8px rgba(0,0,0,.07); text-align: center;
    }
    .card .val  { font-size: 1.75rem; font-weight: 800; color: var(--blue); line-height: 1.1; }
    .card .lbl  { font-size: 0.78rem; color: var(--muted); margin-top: 5px; }

    /* ── Charts ── */
    .chart-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; }
    .chart-card {
      background: var(--card); border-radius: 10px; padding: 16px;
      box-shadow: 0 2px 8px rgba(0,0,0,.07); text-align: center;
    }
    .chart-card img { max-width: 100%; border-radius: 6px; }
    .chart-card .caption { font-size: 0.8rem; color: var(--muted); margin-top: 8px; }

    /* ── Table ── */
    .table-wrap { overflow-x: auto; border-radius: 10px; box-shadow: 0 2px 8px rgba(0,0,0,.07); }
    table { width: 100%; border-collapse: collapse; background: var(--card); }
    thead th {
      background: var(--dark); color: #fff;
      padding: 11px 16px; text-align: left; font-size: 0.82rem; font-weight: 600;
    }
    tbody td { padding: 10px 16px; font-size: 0.83rem; border-bottom: 1px solid var(--border); }
    tbody tr:last-child td { border-bottom: none; }
    tbody tr:nth-child(even) td { background: #f8fafc; }
    tbody tr:hover td { background: #eef4fb; }

    .badge-high   { color: #2d7a4f; font-weight: 600; }
    .badge-low    { color: #c0392b; }
    .badge-mid    { color: #946b00; }

    /* ── Footer ── */
    footer {
      background: var(--dark); color: rgba(255,255,255,.55);
      text-align: center; padding: 20px; font-size: 0.82rem; margin-top: 48px;
    }
  </style>
</head>
<body>

<header>
  <h1>{{ page_title }}</h1>
  <div class="sub">Source: books.toscrape.com — page 1 &nbsp;|&nbsp; {{ stats.count }} books</div>
</header>

<div class="container">

  <!-- ── Executive Summary ── -->
  <section>
    <h2>Executive Summary</h2>
    <div class="summary-box">
      This report analyses <strong>{{ stats.count }} books</strong> scraped from
      books.toscrape.com (page 1).
      Prices range from <strong>£{{ stats.min_price }}</strong> to
      <strong>£{{ stats.max_price }}</strong>, with a mean of
      <strong>£{{ stats.avg_price }}</strong> and a median of
      <strong>£{{ stats.median_price }}</strong>.
      The average star rating is <strong>{{ stats.avg_rating }} / 5</strong>, and
      <strong>{{ stats.pct_high }}%</strong> of books are rated 4 stars or above.
    </div>
  </section>

  <!-- ── Key Stats ── -->
  <section>
    <h2>Key Stats</h2>
    <div class="cards">
      <div class="card"><div class="val">{{ stats.count }}</div><div class="lbl">Books</div></div>
      <div class="card"><div class="val">£{{ stats.avg_price }}</div><div class="lbl">Mean price</div></div>
      <div class="card"><div class="val">£{{ stats.median_price }}</div><div class="lbl">Median price</div></div>
      <div class="card"><div class="val">£{{ stats.min_price }}</div><div class="lbl">Cheapest</div></div>
      <div class="card"><div class="val">£{{ stats.max_price }}</div><div class="lbl">Most expensive</div></div>
      <div class="card"><div class="val">{{ stats.avg_rating }}</div><div class="lbl">Avg rating</div></div>
      <div class="card"><div class="val">{{ stats.pct_high }}%</div><div class="lbl">Rated 4–5★</div></div>
    </div>
  </section>

  <!-- ── Charts ── -->
  <section>
    <h2>Charts</h2>
    <div class="chart-grid">
      <div class="chart-card">
        <img src="data:image/png;base64,{{ chart1 }}" alt="Price distribution">
        <div class="caption">Price Distribution</div>
      </div>
      <div class="chart-card">
        <img src="data:image/png;base64,{{ chart2 }}" alt="Rating distribution">
        <div class="caption">Rating Distribution</div>
      </div>
      <div class="chart-card">
        <img src="data:image/png;base64,{{ chart3 }}" alt="Price vs Rating">
        <div class="caption">Price vs Rating with Trend Line</div>
      </div>
    </div>
  </section>

  <!-- ── Full Data Table ── -->
  <section>
    <h2>Full Data Table</h2>
    <div class="table-wrap">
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
            <td class="{% if book.rating >= 4 %}badge-high{% elif book.rating <= 2 %}badge-low{% else %}badge-mid{% endif %}">
              {{ "★" * book.rating }}{{ "☆" * (5 - book.rating) }}
            </td>
          </tr>
        {% endfor %}
        </tbody>
      </table>
    </div>
  </section>

</div><!-- /container -->

<footer>
  Generated on {{ generated_at }} &nbsp;·&nbsp;
  Data source: books.toscrape.com &nbsp;·&nbsp;
  Self-contained HTML — no external files
</footer>

</body>
</html>"""

# ── Render ────────────────────────────────────────────────────────────────────
generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

html = Template(TEMPLATE).render(
    page_title="Books Toscrape — Full Report",
    generated_at=generated_at,
    stats=stats,
    chart1=chart1_b64,
    chart2=chart2_b64,
    chart3=chart3_b64,
    books=df.to_dict("records"),
)

output_path = "reports/books_full_report.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Saved {output_path}  ({len(html):,} bytes)")
print(f"Generated at {generated_at}")
