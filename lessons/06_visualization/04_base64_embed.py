# Lesson 06-04: Embedding Charts in HTML Using Base64
# KEY SKILL: encode a chart image directly inside an HTML file so there are
# no external files to manage.
#
# WHY this matters:
#   - An <img src="chart.png"> tag breaks if the PNG file gets moved or deleted.
#   - A base64-encoded image lives INSIDE the HTML as a long text string.
#   - The HTML file becomes completely self-contained — send it by email,
#     copy it to any server, and the chart still shows up perfectly.
#
# HOW it works:
#   1. Create a matplotlib figure as usual.
#   2. Instead of saving to disk, save to an in-memory BytesIO buffer.
#   3. Read the buffer bytes and encode them with base64.
#   4. Paste the encoded string into the HTML <img src="data:image/png;base64,...">

import io
import base64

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

# ── helper: chart → base64 string ────────────────────────────────────────────
def fig_to_base64(fig) -> str:
    """
    Save a matplotlib figure to a BytesIO buffer, then return the base64 string.

    BytesIO is a file-like object that lives in RAM — no disk write needed.
    base64.b64encode() converts raw bytes to an ASCII-safe string.
    .decode("utf-8") turns the bytes returned by b64encode into a plain str
    so we can embed it directly into an HTML string.
    """
    buf = io.BytesIO()                    # in-memory "file"
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    buf.seek(0)                           # rewind to the start before reading
    img_bytes = buf.read()                # raw PNG bytes
    b64_str = base64.b64encode(img_bytes).decode("utf-8")
    return b64_str

# ── data ─────────────────────────────────────────────────────────────────────
df = pd.DataFrame(get_books())

# ── Build chart ───────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(12, 5))

axes[0].hist(df["price"], bins=8, color="steelblue", edgecolor="white")
axes[0].set_title("Price Distribution")
axes[0].set_xlabel("Price (£)")
axes[0].set_ylabel("Books")

rating_counts = df["rating"].value_counts().sort_index()
axes[1].bar(rating_counts.index, rating_counts.values, color="coral", edgecolor="white", width=0.6)
axes[1].set_title("Rating Distribution")
axes[1].set_xlabel("Stars")
axes[1].set_ylabel("Books")
axes[1].set_xticks([1, 2, 3, 4, 5])

fig.suptitle("Books Analysis", fontsize=14, fontweight="bold")
plt.tight_layout()

# Convert the figure to a base64 string (no PNG file written to disk)
chart_b64 = fig_to_base64(fig)
plt.close()  # free memory

# ── Build self-contained HTML ─────────────────────────────────────────────────
# The data URI scheme:  data:<mime_type>;base64,<encoded_data>
# The browser decodes the base64 string and renders it like a normal image.
html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Embedded Chart Demo</title>
  <style>
    body {{ font-family: sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; }}
    h1   {{ color: #2c3e50; }}
    p    {{ color: #555; }}
    img  {{ max-width: 100%; border: 1px solid #ddd; border-radius: 6px; }}
  </style>
</head>
<body>
  <h1>Books Analysis — Self-Contained Report</h1>
  <p>
    The chart below is encoded as base64 <em>inside</em> this HTML file.
    No external PNG file is needed — move or email this file and the chart
    travels with it.
  </p>

  <!-- data URI: browser decodes the base64 string and draws the PNG inline -->
  <img src="data:image/png;base64,{chart_b64}" alt="Books charts">

  <p><em>Generated from books.toscrape.com — page 1, {len(df)} books.</em></p>
</body>
</html>"""

output_path = "reports/embedded_chart.html"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Saved {output_path}  ({len(html):,} bytes)")
print("Open it in a browser — no PNG file needed, the chart is inside the HTML.")
