---
vault_path: "Data Engineering/04 - Visualization/matplotlib.md"
tags: [data-engineering, visualization, matplotlib, plotly, python]
---

# Visualization with Matplotlib & Plotly

## 1. Matplotlib Basics

### Figure and Axes
```python
import matplotlib.pyplot as plt

# Single figure
plt.figure(figsize=(width_inches, height_inches))
plt.barh(y_labels, x_values)        # horizontal bar chart
plt.hist(data, bins=8)              # histogram
plt.xlabel("X label")
plt.ylabel("Y label")
plt.title("Chart title")
plt.tight_layout()                  # prevent label clipping
plt.savefig("output.png", dpi=150)
plt.close()                         # free memory; NEVER use plt.show() in scripts
```

### Key chart types
| Function | Use case |
|---|---|
| `plt.bar()` | Categorical counts |
| `plt.barh()` | Categorical counts with long labels |
| `plt.hist()` | Continuous distribution |
| `plt.scatter()` | Two numeric variables |
| `plt.plot()` | Time series / trend line |

---

## 2. Subplots — Multiple Panels in One Figure

```python
fig, axes = plt.subplots(rows, cols, figsize=(12, 5))

# Each Axes has the same methods as plt.*  but scoped to that panel
axes[0].hist(data, bins=8)
axes[0].set_title("Left panel")

axes[1].bar(x, y)
axes[1].set_title("Right panel")

fig.suptitle("Overall title")       # title above all panels
plt.tight_layout()
plt.savefig("combined.png", dpi=150)
plt.close()
```

---

## 3. Saving to File vs. BytesIO Buffer

### To file (creates a PNG on disk)
```python
plt.savefig("reports/chart.png", dpi=150)
```

### To BytesIO (in-memory, no disk write)
```python
import io
buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
buf.seek(0)          # rewind to start before reading
img_bytes = buf.read()
```
Use BytesIO when you plan to embed the image in an HTML report or upload it
directly — avoids creating a temporary file.

---

## 4. Base64 Embedding in HTML

```python
import base64

b64 = base64.b64encode(img_bytes).decode("utf-8")
html_img_tag = f'<img src="data:image/png;base64,{b64}" alt="chart">'
```

**Why this matters:**
- An `<img src="chart.png">` tag breaks if the PNG is moved or deleted.
- A base64-encoded image is stored *inside* the HTML as plain text.
- The result is a **completely self-contained** file — safe to email or archive.

---

## 5. Plotly — Interactive Charts

```python
import plotly.express as px

# Histogram
fig = px.histogram(df, x="price", nbins=8, title="Price Distribution")
fig.write_html("chart.html")        # standalone HTML with bundled JS

# Bar chart
fig = px.bar(df_counts, x="rating", y="count")
fig.write_html("chart.html")
```

**Plotly vs matplotlib:**
| | matplotlib | plotly |
|---|---|---|
| Output | Static PNG | Interactive HTML |
| Hover tooltips | No | Yes |
| Zoom / pan | No | Yes |
| File size | ~50 KB | ~3–5 MB (JS bundled) |
| Best for | Reports, emails | Dashboards, exploration |

---

## 6. Trend Line with numpy

```python
import numpy as np

coeffs = np.polyfit(x, y, deg=1)   # [slope, intercept]
trend_fn = np.poly1d(coeffs)       # callable: trend_fn(x) → y

x_line = np.linspace(x.min(), x.max(), 100)
plt.plot(x_line, trend_fn(x_line), label=f"slope={coeffs[0]:+.2f}")
```

---

## Workflow Summary

```
get_books() → DataFrame
    ↓
matplotlib fig  →  savefig("file.png")       # disk file
                →  savefig(BytesIO) + b64     # inline HTML embed
    ↓
plotly fig      →  write_html("file.html")   # interactive standalone
```
